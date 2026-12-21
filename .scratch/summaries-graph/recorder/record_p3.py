"""Record real terminal output for the Phase 3 animated page (labs 12-13).

Spec: .scratch/summaries-graph/phase-views-spec.md, decision 3. Same method and code as record_p1.py
and record_p2.py: every run executes the lab's own command in a copy of hermes-sdk-lab, lines are
timestamped in ms from the start of the run, and each run lists values the READMEs report, so the
recording says which ones it reproduced. Nothing is invented.

The runs follow the dashed "one measured run" boxes of animated_p3.py (steps 4, 7, 9, 12, 13, 14,
16, 17, 19). No run needs the mock: labs 12 and 13 drive a scripted fake gateway.
Parts g to j of lab 12 share checkpoint and trace files, so they run in the README's order:
g parks, h lists the queue, j before any answer parks again, i writes the verdict, j resumes.
They run before part f, as lesson 0019 measured them: part f writes checkpoints/audit-atlas.json,
which part h's queue would otherwise list as a third file.
The time between g and j is the recorder's, not an operator's.

Usage: python3 record_p3.py [--only 12g,12h] [--keep-sandbox]
Output: ../recordings/p3.json
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import record_p1 as R

OUT = Path(os.environ.get("RECORDER_OUT", R.HERE.parent / "recordings" / "p3.json"))
L12, L13 = "12-workflow-graph", "13-graph-orchestration"

RUNS = [
    dict(id="12b", steps=[4], lab=L12, cmd="pnpm job b", argv=["job", "b"], mock=False,
         expect=["10 of 26 edges taken", "model calls made by this part: 0"]),
    dict(id="12e", steps=[7], lab=L12, cmd="pnpm job e", argv=["job", "e"], mock=False,
         expect=["kind: 'no_edge'", "step: 5", "1 of the 2 the script held", "step 4, node tool_ran"]),
    dict(id="12g", steps=[12], lab=L12, cmd="pnpm job g", argv=["job", "g"], mock=False,
         expect=["kind: 'parked', step: 4", "job_started > call_started > reply > gate"]),
    dict(id="12h", steps=[12], lab=L12, cmd="pnpm job h", argv=["job", "h"], mock=False,
         expect=["parked-audit.json    step 4, node awaiting_approval, verdict null", "1 waiting for an operator"]),
    dict(id="12j-early", steps=[13], lab=L12, cmd="pnpm job j", argv=["job", "j"], mock=False, expect=["awaiting_approval"]),
    dict(id="12i", steps=[13], lab=L12, cmd="pnpm job i approved", argv=["job", "i", "approved"], mock=False,
         expect=["verdict null", "verdict approved"]),
    dict(id="12j", steps=[14], lab=L12, cmd="pnpm job j", argv=["job", "j"], mock=False,
         expect=["verdict approved", "landed, 2 model calls, 80 tokens"]),
    dict(id="12f", steps=[9], lab=L12, cmd="pnpm job f", argv=["job", "f"], mock=False,
         expect=["step 4, node awaiting_approval", "landed, 3 model calls, 110 tokens", "landed, 2 model calls, 80 tokens"]),
    dict(id="13test", steps=[16], lab=L13, cmd="pnpm test", argv=["test"], mock=False,
         expect=["Tests  107 passed"]),
    dict(id="13a", steps=[16], lab=L13, cmd="pnpm job a", argv=["job", "a"], mock=False,
         expect=["landed, 2 calls, 80 tokens", "lab 12 checkpoints     : 7", "framework checkpoints  : 10"]),
    dict(id="13b", steps=[17], lab=L13, cmd="pnpm job b", argv=["job", "b"], mock=False,
         expect=["parked at awaiting_approval, step 4", "landed, 2 calls, 80 tokens"]),
    dict(id="13c", steps=[17], lab=L13, cmd="pnpm job c", argv=["job", "c"], mock=False,
         expect=["invalid_value", 'framework says waiting : ["awaiting_approval"]']),
    dict(id="13d", steps=[19], lab=L13, cmd="pnpm job d", argv=["job", "d"], mock=False,
         expect=["11 nodes, 17 edges, 3 guards"]),
    dict(id="13e", steps=[19], lab=L13, cmd="pnpm job e", argv=["job", "e"], mock=False,
         expect=["refused: no_edge gating > awaiting_approval", "refused: no_edge started > calling"]),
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
                note="Real output of each command. Timestamps are ms from the start of the run. No run used the mock.")
    runs = []
    for run in RUNS:
        if only and run["id"] not in only:
            continue
        r = R.record(run)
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
