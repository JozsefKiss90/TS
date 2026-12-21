"""Record real terminal output for the Phase 5 animated page (labs 16-18).

Spec: .scratch/summaries-graph/phase-views-spec.md, decision 3. Same method and code as record_p1.py:
every run executes the lab's own command in a copy of hermes-sdk-lab, lines are timestamped in ms
from the start of the run, and each run lists values the READMEs and lesson maps report, so the
recording says which ones it reproduced. Nothing is invented.

Phase 5's live runs need llama-server on the GPU, so none is repeated here. Every run below is one the
READMEs mark offline: the lab 17 and lab 18 tests (the lab 18 ones start the real bundled Qwen Code CLI
against a local scripted server), and lab 16's live gate, which reads the committed series files.
Test runs use vitest's verbose reporter, so each test's name is on screen; a name states what the test
checks, and the numbers it checks are not printed.

Layout: lab 16's live-gate resolves `--adr docs/adr/...` from the folder above hermes-sdk-lab, so the
sandbox sits in rec-p5/lab-sandbox and rec-p5/docs/adr holds a copy of ADR 0005.

Usage: python3 record_p5.py [--only 18park,18deadline] [--keep-sandbox]
Output: ../recordings/p5.json
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("RECORDER_SANDBOX", "/tmp/claude-1000/s/164102618619/scratchpad/rec-p5/lab-sandbox")
import record_p1 as R  # noqa: E402  (reads RECORDER_SANDBOX at import)

OUT = Path(os.environ.get("RECORDER_OUT", R.HERE.parent / "recordings" / "p5.json"))
L16, L17, L18 = "16-benchmark", "17-local-gateway", "18-agent-sdk"
ADR = "docs/adr/0005-promotion-rule-for-a-live-baseline.md"
LIVE_BASE = "baselines/benchmark-v1.live-qwen38.json"
S17 = "../17-local-gateway/evidence/2026-12-16/series-{}.json"
S18 = "../18-agent-sdk/evidence/2026-12-17/series-1.json"


def vt(run_id, steps, lab, test_file, expect):
    """One vitest file, verbose."""
    argv = ["exec", "vitest", "run", test_file, "--reporter", "verbose"]
    return dict(id=run_id, steps=steps, lab=lab, cmd="pnpm " + " ".join(argv), argv=argv, mock=False, expect=expect)


RUNS = [
    dict(id="17test", steps=[3, 10], lab=L17, cmd="pnpm test", argv=["test"], mock=False,
         expect=["52 passed"]),
    vt("17fixtures", [5, 6, 7, 8], L17, "tests/fixtures.test.ts",
       ["plain gives the recorded result", "tool-ask gives the recorded result",
        "tool-answer gives the recorded result", "unauthorized gives the recorded result",
        "cancelled: an abort during reasoning keeps no partial text",
        "answers the recorded request and refuses a changed one"]),
    vt("17evidence", [12], L17, "tests/live-evidence.test.ts",
       ["every series ran the frozen benchmark on the pinned profile",
        "fails Qwen's reply, which states all three numbers in its own words"]),
    dict(id="16livegate", steps=[13], lab=L16, cmd=f"pnpm live-gate {LIVE_BASE} {S17.format(3)}",
         argv=["live-gate", LIVE_BASE, S17.format(3)], mock=False, expect=["PASSED live gate"]),
    dict(id="16livepromote", steps=[13], lab=L16,
         cmd=f"pnpm live-gate --promote --adr {ADR} --new-failure-frequency 0.05 --output promoted.json "
             + " ".join(S17.format(i) for i in (1, 2, 3)),
         argv=["live-gate", "--promote", "--adr", ADR, "--new-failure-frequency", "0.05",
               "--output", "promoted.json", *(S17.format(i) for i in (1, 2, 3))],
         mock=False, expect=["PROMOTED live baseline"]),
    vt("18offline", [14], L18, "tests/offline-benchmark.test.ts",
       ["earns lab 12's grades on the fake's replies, with every model call in the trace"]),
    vt("18wire", [15], L18, "tests/wire-proxy.test.ts",
       ["forwards a chat call byte for byte and judges the reply with lab 17's parser"]),
    vt("18settings", [16], L18, "tests/sdk-settings.test.ts",
       ["turns off what the CLI would do unasked, pins sampling, and holds the spec's held tools"]),
    dict(id="18gate", steps=[17], lab=L16, cmd=f"pnpm live-gate {LIVE_BASE} {S18}",
         argv=["live-gate", LIVE_BASE, S18], mock=False,
         expect=["REFUSED: new_failure:grounded-audit:ends_as_expected, new_failure:grounded-audit:within_ceiling"]),
    vt("18evidence", [17], L18, "tests/live-evidence.test.ts",
       ["grounded-audit went over its 2,000-token ceiling in every trial, and lab 12 never did",
        "each task cost the SDK loop about twice lab 12's tokens"]),
    vt("18park", [18], L18, "tests/park-probe.test.ts",
       ["ends retry_later, and the CLI still sends a model call the trace never sees",
        "leaves a second record of the job, the CLI's own session file, with the call cancelled",
        "a resumed session with the operator's approval does not run the held tool"]),
    vt("18deadline", [19], L18, "tests/deadline-probe.test.ts",
       ["ends the Hermes job on time, but leaves the CLI running and the model request open"]),
    vt("18adr", [20], L18, "tests/adr-0006.test.ts",
       ["lab 12's loop passes in all three live series of lesson 0029",
        "the SDK loop's live series of lesson 0030 is refused, on the same profile and benchmark"]),
]


def main():
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    R.make_sandbox()
    adr_copy = R.SANDBOX.parent / ADR
    adr_copy.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(R.ROOT / ADR, adr_copy)
    sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout.strip()
    meta = dict(recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"), node=sh("node", "--version"),
                pnpm=sh("pnpm", "--version"), git_head=sh("git", "-C", str(R.ROOT), "rev-parse", "--short", "HEAD"),
                mock_port=R.MOCK_PORT, sandbox="copy of hermes-sdk-lab and of ADR 0005; the repo is not touched",
                note="Real output of each command. Timestamps are ms from the start of the run. "
                     "No run used the mock or the GPU; the live series are read from committed files.")
    runs = []
    for run in RUNS:
        if only and run["id"] not in only:
            continue
        r = R.record(run)
        runs.append(r)
        miss = [e["text"] for e in r["expect"] if not e["found"]]
        print(f"{r['id']:<14} exit={r['exit']!s:<7} {r['duration_ms']:>6} ms  {len(r['lines']):>3} lines  "
              f"{'all expected values found' if not miss else 'MISSING: ' + ', '.join(miss)}", flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(meta=meta, runs=runs), indent=1, ensure_ascii=False))
    print("written", OUT)
    if "--keep-sandbox" not in sys.argv:
        shutil.rmtree(R.SANDBOX.parent)


if __name__ == "__main__":
    main()
