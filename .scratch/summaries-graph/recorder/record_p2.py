"""Record real terminal output for the Phase 2 animated page (labs 09-11).

Spec: .scratch/summaries-graph/phase-views-spec.md, decision 3. Same method and code as record_p1.py:
every run executes the lab's own command in a copy of hermes-sdk-lab, lines are timestamped in ms
from the start of the run, and each run lists the values the lesson maps or READMEs report, so the
recording says which ones it reproduced. Nothing is invented.

The runs follow the dashed "one measured run" boxes of animated_p2.py (steps 4, 6-9, 12-16).
Lab 09 and 10 need no model. Lab 11 part b needs the mock; parts a, c and d run without it.
Step 16 reads back the grounded trace that part b wrote, so 11b runs before 11trace.

Usage: python3 record_p2.py [--only 11a,11b] [--keep-sandbox]
Output: ../recordings/p2.json
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import record_p1 as R

OUT = Path(os.environ.get("RECORDER_OUT", R.HERE.parent / "recordings" / "p2.json"))

RUNS = [
    dict(id="09probe", steps=[4], lab="09-mcp-server", cmd="npx tsx src/server.ts < probe.jsonl",
         argv=["exec", "tsx", "src/server.ts"], stdin_file="probe.jsonl", mock=False,
         expect=['"id":2', '"id":6', "isError"]),
    dict(id="10test", steps=[6, 8], lab="10-graph-evidence", cmd="pnpm test", argv=["test"], mock=False,
         expect=["32 passed", "6 passed"]),
    dict(id="10client", steps=[7], lab="10-graph-evidence", cmd="pnpm client", argv=["client"], mock=False,
         expect=["gate", "kubernetes"]),
    dict(id="10record", steps=[9], lab="10-graph-evidence", cmd="pnpm record", argv=["record"], mock=False,
         expect=["recorded search-gate.json: 3 item(s)", "search-kubernetes.json: 0 item(s)"]),
    dict(id="11a", steps=[12], lab="11-evidence-in-the-loop", cmd="pnpm job a", argv=["job", "a"], mock=False,
         expect=["509", "MOD-004", "MOD-006", "dev-graph-2026-09-09"]),
    dict(id="11d", steps=[13], lab="11-evidence-in-the-loop", cmd="pnpm job d", argv=["job", "d"], mock=False,
         expect=["too_small", "one snapshot", "each id once", "confirmed needs at least two sources"]),
    dict(id="11b", steps=[14], lab="11-evidence-in-the-loop", cmd="pnpm job b", argv=["job", "b"], mock=True,
         expect=["tokensSpent: 494", "tokensSpent: 236", "162 then 248", "33 then 119"]),
    dict(id="11c", steps=[15], lab="11-evidence-in-the-loop", cmd="pnpm job c", argv=["job", "c"], mock=False,
         expect=["no_evidence", "0 model calls"]),
    dict(id="11trace", steps=[16], lab="11-evidence-in-the-loop", cmd="pnpm trace traces/audit-atlas-grounded.jsonl",
         argv=["trace", "traces/audit-atlas-grounded.jsonl"], mock=False,
         expect=["evidence: 2 item(s) from dev-graph-2026-09-09", "MOD-004, MOD-006", "509 chars"]),
]


def main():
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    R.make_sandbox()
    sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout.strip()
    meta = dict(recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"), node=sh("node", "--version"),
                pnpm=sh("pnpm", "--version"), git_head=sh("git", "-C", str(R.ROOT), "rev-parse", "--short", "HEAD"),
                mock_port=R.MOCK_PORT, sandbox="copy of hermes-sdk-lab; the repo is not touched",
                note="Real output of each command. Timestamps are ms from the start of the run, mock start included.")
    runs = []
    for run in RUNS:
        if only and run["id"] not in only:
            continue
        r = R.record(run)
        r["stdin_file"] = run.get("stdin_file")
        runs.append(r)
        miss = [e["text"] for e in r["expect"] if not e["found"]]
        print(f"{r['id']:<10} exit={r['exit']!s:<4} {r['duration_ms']:>6} ms  {len(r['lines']):>3} lines  "
              f"{'all expected values found' if not miss else 'MISSING: ' + ', '.join(miss)}", flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(meta=meta, runs=runs), indent=1, ensure_ascii=False))
    print("written", OUT)
    if "--keep-sandbox" not in sys.argv:
        shutil.rmtree(R.SANDBOX)


if __name__ == "__main__":
    main()
