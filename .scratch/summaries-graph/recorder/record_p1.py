"""Record real terminal output for the Phase 1 animated page (labs 05-08).

Spec: .scratch/summaries-graph/phase-views-spec.md, decision 3. Every run executes the lab's own
command; nothing is invented. Runs happen in a copy of hermes-sdk-lab, because parts J-L rewrite
the committed trace files in 07-tool-loop/traces/.

Each run that needs a model gets a fresh mock (01-raw-http/src/mock-server.ts) on MOCK_PORT,
as the lessons measured with a fresh mock per capture. Output lines are timestamped in ms from
the start of the run. Each run lists substrings the lesson maps report; the recorder says which
ones the recording reproduced.

Usage: python3 record_p1.py [--only 07a,07h-y] [--keep-sandbox]
Output: ../recordings/p1.json
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]                                  # /home/jozsef/Code/TS
LAB = ROOT / "hermes-sdk-lab"
OUT = Path(os.environ.get("RECORDER_OUT", HERE.parent / "recordings" / "p1.json"))
SANDBOX = Path(os.environ.get("RECORDER_SANDBOX", "/tmp/claude-1000/s/164102618619/scratchpad/lab-sandbox"))
MOCK_PORT = 8790
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")

# id, page steps, lab dir, display command, argv, needs mock, stdin answer, prep, expected substrings (from lesson maps)
RUNS = [
    dict(id="05a", steps=[2, 3], lab="05-model-gateway", cmd="pnpm job a", argv=["job", "a"], mock=True,
         expect=["landed", "53"]),
    dict(id="05b", steps=[4], lab="05-model-gateway", cmd="pnpm job b", argv=["job", "b"], mock=True,
         expect=["reply refused at the boundary", "invalid_type", "5000 ms of backoff", "aborted"]),
    dict(id="05c", steps=[3], lab="05-model-gateway", cmd="pnpm job c", argv=["job", "c"], mock=False,
         expect=["landed"]),
    dict(id="06a", steps=[8], lab="06-taskspec", cmd="pnpm job a", argv=["job", "a"], mock=True,
         expect=["65"]),
    dict(id="06b", steps=[7], lab="06-taskspec", cmd="pnpm job b", argv=["job", "b"], mock=True,
         expect=["(root)"]),
    dict(id="06c", steps=[7], lab="06-taskspec", cmd="pnpm job c", argv=["job", "c"], mock=False,
         expect=["maxTokens", "custom"]),
    dict(id="07a", steps=[11], lab="07-tool-loop", cmd="pnpm job a", argv=["job", "a"], mock=True,
         expect=["217", "graph_health"]),
    dict(id="07b", steps=[11], lab="07-tool-loop", cmd="pnpm job b", argv=["job", "b"], mock=False,
         expect=["graph_writeback"]),
    dict(id="07c", steps=[10], lab="07-tool-loop", cmd="pnpm job c", argv=["job", "c"], mock=True,
         expect=["65"]),
    dict(id="07d", steps=[12], lab="07-tool-loop", cmd="pnpm job d", argv=["job", "d"], mock=False,
         expect=["gave_up"]),
    dict(id="07e", steps=[13], lab="07-tool-loop", cmd="pnpm job e", argv=["job", "e"], mock=True,
         expect=["over_budget", "191"]),
    dict(id="07f", steps=[13], lab="07-tool-loop", cmd="pnpm job f", argv=["job", "f"], mock=True,
         expect=["out_of_time"]),
    dict(id="07g", steps=[14], lab="07-tool-loop", cmd="pnpm job g", argv=["job", "g"], mock=False,
         expect=["136", "denied"]),
    dict(id="07h-y", steps=[15, 16], lab="07-tool-loop", cmd="pnpm job h", argv=["job", "h"], mock=True, answer="y",
         expect=["221", "wrote patch to atlas"]),
    dict(id="07h-n", steps=[15, 16], lab="07-tool-loop", cmd="pnpm job h", argv=["job", "h"], mock=True, answer="n",
         expect=["229"]),
    dict(id="07i", steps=[16], lab="07-tool-loop", cmd="pnpm job i", argv=["job", "i"], mock=False,
         expect=["out_of_time"]),
    dict(id="07j", steps=[17], lab="07-tool-loop", cmd="pnpm job j", argv=["job", "j"], mock=True,
         expect=["217"]),
    dict(id="07k", steps=[18], lab="07-tool-loop", cmd="pnpm job k", argv=["job", "k"], mock=True,
         expect=["191"]),
    dict(id="07l", steps=[18], lab="07-tool-loop", cmd="pnpm job l", argv=["job", "l"], mock=True,
         expect=["183", "335"]),
    # README step 16: tamper one field of the tight-budget trace, then read it back.
    dict(id="07trace-tampered", steps=[18], lab="07-tool-loop", cmd="pnpm trace traces/tight-budget.jsonl",
         argv=["trace", "traces/tight-budget.jsonl"], mock=False,
         prep=("traces/tight-budget.jsonl", '"tokensSpent":191', '"tokensSpent":"191"'),
         expect=["invalid_type"]),
    dict(id="08test", steps=[19], lab="08-tested-adapters", cmd="pnpm test", argv=["test"], mock=False,
         expect=["29 passed", "6 passed"]),
]


def make_sandbox():
    if SANDBOX.exists():
        shutil.rmtree(SANDBOX)
    SANDBOX.parent.mkdir(parents=True, exist_ok=True)
    # cp -a keeps pnpm's relative node_modules symlinks, which resolve inside the copy.
    subprocess.run(["cp", "-a", str(LAB), str(SANDBOX)], check=True)


class Tap:
    """Reads one pipe in a thread, splits it into timestamped lines, and spots a pending prompt."""

    def __init__(self, stream, src, t0, sink, lock):
        self.buf, self.src, self.t0, self.sink, self.lock = "", src, t0, sink, lock
        self.prompt = threading.Event()
        self.th = threading.Thread(target=self.run, args=(stream,), daemon=True)
        self.th.start()

    def emit(self, text, **extra):
        with self.lock:
            self.sink.append(dict(t_ms=round((time.monotonic() - self.t0) * 1000), src=self.src, text=ANSI.sub("", text), **extra))

    def run(self, stream):
        fd = stream.fileno()
        while True:
            chunk = os.read(fd, 4096)
            if not chunk:
                break
            self.buf += chunk.decode("utf-8", "replace")
            *lines, self.buf = self.buf.split("\n")
            for ln in lines:
                self.emit(ln.rstrip("\r"))
            if "[y/N]" in self.buf:
                # readline prints the prompt without a newline; emit it now so its time is when it appeared
                self.emit(self.buf, prompt=True)
                self.buf = ""
                self.prompt.set()
        if self.buf:
            self.emit(self.buf)


def spawn(argv, cwd, env):
    return subprocess.Popen(["pnpm", "--silent", *argv], cwd=cwd, env=env, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)


def stop(p):
    if p and p.poll() is None:
        os.killpg(p.pid, signal.SIGTERM)
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)


def record(run):
    cwd = SANDBOX / run["lab"]
    env = dict(os.environ, NO_COLOR="1", FORCE_COLOR="0", CI="1",
               ANTHROPIC_BASE_URL=f"http://localhost:{MOCK_PORT}", PORT=str(MOCK_PORT))
    if "prep" in run:
        f, a, b = run["prep"]
        p = cwd / f
        s = p.read_text()
        assert s.count(a) >= 1, f"{run['id']}: prep text not found in {f}"
        p.write_text(s.replace(a, b, 1))
    lines, lock, t0 = [], threading.Lock(), time.monotonic()
    mock = mtap = None
    if run["mock"]:
        mock = spawn(["mock"], cwd, env)
        mtap = Tap(mock.stdout, "mock", t0, lines, lock)
        deadline = time.monotonic() + 30
        while not any("listening" in l["text"] for l in lines if l["src"] == "mock"):
            if time.monotonic() > deadline or mock.poll() is not None:
                stop(mock)
                raise RuntimeError(f"{run['id']}: mock did not start: {lines}")
            time.sleep(0.05)
    client_start = round((time.monotonic() - t0) * 1000)
    cli = spawn(run["argv"], cwd, env)
    ctap = Tap(cli.stdout, "client", t0, lines, lock)
    if run.get("answer"):
        if ctap.prompt.wait(60):
            time.sleep(1.5)                                   # the operator reads the question
            with lock:
                lines.append(dict(t_ms=round((time.monotonic() - t0) * 1000), src="stdin", text=run["answer"]))
            cli.stdin.write((run["answer"] + "\n").encode())
            cli.stdin.flush()
    if run.get("stdin_file"):                              # a lab that pipes a file in, as `cmd < file` does
        cli.stdin.write((cwd / run["stdin_file"]).read_bytes())
        cli.stdin.flush()
    cli.stdin.close()
    try:
        code = cli.wait(180)
    except subprocess.TimeoutExpired:
        stop(cli)
        code = "timeout"
    ctap.th.join(5)
    time.sleep(0.3)                                           # let the mock print its last request line
    stop(mock)
    if mtap:
        mtap.th.join(5)
    lines.sort(key=lambda l: l["t_ms"])
    text = "\n".join(l["text"] for l in lines)
    return dict(id=run["id"], steps=run["steps"], lab=run["lab"], cwd=f"hermes-sdk-lab/{run['lab']}", cmd=run["cmd"],
                mock=run["mock"], answer=run.get("answer"), prep=run.get("prep"), exit=code,
                client_start_ms=client_start, duration_ms=round((time.monotonic() - t0) * 1000), lines=lines,
                expect=[dict(text=e, found=e in text) for e in run["expect"]])


def main():
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    make_sandbox()
    sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout.strip()
    meta = dict(recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"), node=sh("node", "--version"),
                pnpm=sh("pnpm", "--version"), git_head=sh("git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"),
                mock_port=MOCK_PORT, sandbox="copy of hermes-sdk-lab; the repo is not touched",
                note="Real output of each command. Timestamps are ms from the start of the run, mock start included.")
    runs = []
    for run in RUNS:
        if only and run["id"] not in only:
            continue
        r = record(run)
        runs.append(r)
        miss = [e["text"] for e in r["expect"] if not e["found"]]
        print(f"{r['id']:<17} exit={r['exit']!s:<4} {r['duration_ms']:>6} ms  {len(r['lines']):>3} lines  "
              f"{'all expected values found' if not miss else 'MISSING: ' + ', '.join(miss)}", flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(meta=meta, runs=runs), indent=1, ensure_ascii=False))
    print("written", OUT)
    if "--keep-sandbox" not in sys.argv:
        shutil.rmtree(SANDBOX)


if __name__ == "__main__":
    main()
