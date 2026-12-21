"""Record real terminal output for the Phase 0 animated page (labs 01-04).

Spec: .scratch/summaries-graph/phase-views-spec.md, decision 3. Every run executes the lab's own
command (`pnpm request`) against a fresh mock (01-raw-http/src/mock-server.ts) on MOCK_PORT.
Nothing is invented.

Phase 0 breaks and experiments are edits to the lab's src/client.ts, as listed in each README's
table. A run may carry a list of text replacements; each must match exactly once in the sandbox
copy of client.ts, and the recorder asserts it. The edits are stored in the run, so the page can
show what was changed. client.ts is restored after every run.

The machinery (Tap, spawn, stop, make_sandbox, record) is record_p1.py's, imported unchanged. Only
its sandbox path is pointed at a Phase 0 copy. The output format is p1.json's, plus `edits`.

Usage: python3 record_p0.py [--only 01a,02-retry] [--keep-sandbox]
Output: ../recordings/p0.json
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import record_p1 as rp1  # noqa: E402

ROOT = rp1.ROOT
OUT = Path(os.environ.get("RECORDER_OUT_P0", HERE.parent / "recordings" / "p0.json"))
SANDBOX = Path(os.environ.get("RECORDER_SANDBOX_P0", "/tmp/claude-1000/s/164102618619/scratchpad/lab-sandbox-p0"))
MOCK_PORT = 8790

# record_p1 reads these module globals at call time; point them at the Phase 0 sandbox.
rp1.SANDBOX = SANDBOX
rp1.MOCK_PORT = MOCK_PORT
# The labs fall back to a mock key when ANTHROPIC_API_KEY is unset. Never send a real key, even to the mock.
os.environ.pop("ANTHROPIC_API_KEY", None)

# ---------------------------------------------------------------- edits, verbatim from each client.ts
L01_ABORT = ("  // Uncomment this while testing responsibility ⑥:\n  // setTimeout(() => controller.abort(), 100);",
             "  // Uncomment this while testing responsibility ⑥:\n  setTimeout(() => controller.abort(), 100);")
L01_NO_KEY = ('      "x-api-key": API_KEY,\n', "")
L01_NO_VERSION = ('      "anthropic-version": "2023-06-01",\n', "")
L01_NO_MAX_TOKENS = ("      max_tokens: 100,\n", "")
L01_MESAGES = ("      messages: [\n", "      mesages: [\n")
L01_RATE_LIMIT = ('      "anthropic-version": "2023-06-01",\n',
                  '      "anthropic-version": "2023-06-01",\n      "x-mock-scenario": "rate-limit",\n')

# Lab 02 ships with the 100 ms abort and the 200 ms timeout uncommented. A clean call comments both out.
L02_NO_ABORT = ("  setTimeout(() => controller.abort(), 100);", "  // setTimeout(() => controller.abort(), 100);")
L02_NO_TIMEOUT = ("        timeout: 200,", "        // timeout: 200,")
L02_RATE_LIMIT = ('        // headers: { "x-mock-scenario": "rate-limit" },',
                  '        headers: { "x-mock-scenario": "rate-limit" },')
L02_NO_RETRIES = ("        // maxRetries: 0,", "        maxRetries: 0,")

# id, page steps, lab dir, display command, argv, needs mock, edits to src/client.ts,
# expected substrings (from wiki/lessons/lesson-000N-*.md and the lab READMEs)
REQ = dict(cmd="pnpm request", argv=["request"], mock=True)
RUNS = [
    # Lab 01: the shipped client is the working raw call.
    dict(id="01a", steps=[3, 4, 5], lab="01-raw-http", **REQ, edits=[],
         expect=["200 stop_reason=end_turn", "Stop Reason: end_turn", "Usage:"]),
    # Lab 01 breaks, README table rows 1-6; step 6 names all six responsibilities.
    dict(id="01-no-key", steps=[6], lab="01-raw-http", **REQ, edits=[L01_NO_KEY],
         expect=["401", "authentication_error"]),
    dict(id="01-no-version", steps=[6], lab="01-raw-http", **REQ, edits=[L01_NO_VERSION],
         expect=["400", "invalid_request_error"]),
    dict(id="01-no-max-tokens", steps=[6], lab="01-raw-http", **REQ, edits=[L01_NO_MAX_TOKENS],
         expect=["400", "invalid_request_error"]),
    dict(id="01-mesages", steps=[6], lab="01-raw-http", **REQ, edits=[L01_MESAGES],
         expect=["400"]),
    dict(id="01-rate-limit", steps=[6], lab="01-raw-http", **REQ, edits=[L01_RATE_LIMIT],
         expect=["429", "rate_limit_error", "Retry after: 5"]),
    dict(id="01-abort", steps=[6], lab="01-raw-http", **REQ, edits=[L01_ABORT],
         expect=["AbortError", "client aborted the request mid-flight"]),
    # Lab 02: the shipped file aborts at 100 ms (README row: APIUserAbortError, 1 aborted request).
    dict(id="02-shipped", steps=[7], lab="02-model-client-sdk", **REQ, edits=[],
         expect=["Request aborted by user", "client aborted the request mid-flight"]),
    dict(id="02a", steps=[7], lab="02-model-client-sdk", **REQ, edits=[L02_NO_ABORT, L02_NO_TIMEOUT],
         expect=["200 stop_reason=end_turn", "Stop Reason: end_turn", "Usage:"]),
    # Step 8: default maxRetries. Lesson 0003 map: 3 requests, 10.1 s of silence, one RateLimitError.
    dict(id="02-retry", steps=[8], lab="02-model-client-sdk", **REQ,
         edits=[L02_NO_ABORT, L02_NO_TIMEOUT, L02_RATE_LIMIT],
         expect=["req_mock_0003", "Rate limit error: 429", "retry-after=5"]),
    dict(id="02-no-retry", steps=[8], lab="02-model-client-sdk", **REQ,
         edits=[L02_NO_ABORT, L02_NO_TIMEOUT, L02_RATE_LIMIT, L02_NO_RETRIES],
         expect=["Rate limit error: 429", "retry-after=5"]),
    # README row: { timeout: 200 } gives APIConnectionTimeoutError after ~2 s and 3 aborted requests.
    dict(id="02-timeout", steps=[8], lab="02-model-client-sdk", **REQ, edits=[L02_NO_ABORT],
         expect=["Request timed out", "req_mock_0003"]),
    # Lab 03 runs parts A, B and C in one go as shipped. Lesson 0004 map: 13 events over ~1.4 s;
    # abort at 700 ms, APIUserAbortError ~30 ms later, 41 of 164 characters kept, 2 of 8 deltas logged.
    dict(id="03a", steps=[9, 10], lab="03-streaming-and-cancellation", **REQ, edits=[],
         expect=["event: message_start", "event: message_stop", "stop_reason: end_turn",
                 "message._request_id: undefined", "Caught: APIUserAbortError",
                 '"Hello from the mock. These bytes have the"', "Characters kept: 41",
                 "client aborted the request mid-flight"]),
    # Lab 04 runs parts A, B and C in one go as shipped. Lesson 0005 map: ledger "1142", ceiling breach,
    # 2 issues at stop_reason and usage.output_tokens; clean parse gives 53.
    dict(id="04a", steps=[11, 12, 13, 14], lab="04-validate-the-boundary", **REQ, edits=[],
         expect=["typeof output_tokens (TS says number): string", "tokens spent this run: 1142",
                 "over the 1000-token ceiling? true", "Validation failed with issues: 2",
                 "Path: stop_reason", "Path: usage.output_tokens", "tokens spent this run: 53",
                 "over the 1000-token ceiling? false"]),
]


def apply_edits(run):
    """Apply each (old, new) replacement once to the sandbox client.ts; return the original text."""
    path = SANDBOX / run["lab"] / "src" / "client.ts"
    original = s = path.read_text()
    for old, new in run["edits"]:
        n = s.count(old)
        assert n == 1, f"{run['id']}: edit text found {n} times in {run['lab']}/src/client.ts: {old!r}"
        s = s.replace(old, new)
    path.write_text(s)
    return path, original


def main():
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    rp1.make_sandbox()
    sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout.strip()
    meta = dict(recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"), node=sh("node", "--version"),
                pnpm=sh("pnpm", "--version"), git_head=sh("git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"),
                mock_port=MOCK_PORT, sandbox="copy of hermes-sdk-lab; the repo is not touched",
                note="Real output of each command. Timestamps are ms from the start of the run, mock start included. "
                     "Edits are exact text replacements in the lab's src/client.ts, applied to the sandbox copy only.")
    runs = []
    for run in RUNS:
        if only and run["id"] not in only:
            continue
        path, original = apply_edits(run)
        try:
            r = rp1.record(run)
        finally:
            path.write_text(original)
        r["edits"] = [dict(file="src/client.ts", old=a, new=b) for a, b in run["edits"]]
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
