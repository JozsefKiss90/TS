"""Record real terminal output for the Phase 4 animated page (labs 14-16).

Spec: .scratch/summaries-graph/phase-views-spec.md, decision 3. Same method and code as record_p1.py:
every run executes the lab's own command in a copy of hermes-sdk-lab, lines are timestamped in ms
from the start of the run, and each run lists values the READMEs report, so the recording says which
ones it reproduced. Nothing is invented. No run needs the mock: labs 14-16 replay recorded traces.

The runs follow the dashed "one measured run" boxes of animated_p4.py (steps 4, 5, 6, 7, 9, 10, 13,
16, 17, 19, 20).

Two layout points:
- lab 16's gate resolves `--adr docs/adr/...` from the folder above hermes-sdk-lab. The sandbox
  therefore sits one level down, in rec-p4/lab-sandbox, and rec-p4/docs/adr holds a copy of ADR 0003.
- Two runs change a file first, as the README's measurements did: the audit weight 9 -> 3, and
  ADR 0003's status set back to proposed. record_p1's prep does not undo its edit, so this script
  undoes it right after the run ("undo": True).

Usage: python3 record_p4.py [--only 16gate,16promote] [--keep-sandbox]
Output: ../recordings/p4.json
"""
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("RECORDER_SANDBOX", "/tmp/claude-1000/s/164102618619/scratchpad/rec-p4/lab-sandbox")
import record_p1 as R  # noqa: E402  (reads RECORDER_SANDBOX at import)

OUT = Path(os.environ.get("RECORDER_OUT", R.HERE.parent / "recordings" / "p4.json"))
L14, L15, L16 = "14-reliability", "15-opentelemetry", "16-benchmark"
ADR = "docs/adr/0003-freeze-benchmark-v1-as-the-baseline.md"
ADR_FROM_LAB = "../../" + ADR      # the copy in rec-p4/docs/adr, seen from a lab folder

RUNS = [
    dict(id="14job", steps=[4, 5], lab=L14, cmd="pnpm job", argv=["job"], mock=False,
         expect=["total: 2 calls, 217 tokens, $0.002765", "job_ended: 2 calls, 217 tokens, landed  ->  agrees",
                 "126 tokens (cut off", "80% alert: at call 2"]),
    dict(id="15job", steps=[6, 7], lab=L15, cmd="pnpm job", argv=["job"], mock=False,
         expect=["spans exported   4 (1 job + 3 steps)", "3733 bytes, from a 1268-byte trace file", "all seven equal"]),
    dict(id="14land", steps=[9, 10], lab=L14, cmd="pnpm job --land", argv=["job", "--land"], mock=False,
         expect=["217 tokens, agrees  ->  audit-atlas/", "failed over_budget", "80 tokens, agrees  ->  parked-audit/"]),
    dict(id="14landtest", steps=[10], lab=L14, cmd="pnpm exec vitest run tests/landing.test.ts",
         argv=["exec", "vitest", "run", "tests/landing.test.ts"], mock=False, expect=["passed"]),
    dict(id="16all", steps=[13], lab=L16, cmd="pnpm bench --all", argv=["bench", "--all"], mock=False,
         expect=["real: 4 of 4 tasks pass, 13 of 13 grades", "ignores-approval-list: 3 of 4 tasks pass, 12 of 13 grades",
                 "ignores-call-cap: 3 of 4 tasks pass, 12 of 13 grades", "drops-the-pack: 3 of 4 tasks pass, 10 of 13 grades"]),
    dict(id="16trials", steps=[16], lab=L16, cmd="pnpm trials", argv=["trials"], mock=False,
         expect=["audit: 19 of 20 trials pass", "FAIL audit seed 4", "grounded-audit: 20 of 20 trials pass"]),
    dict(id="16settle", steps=[17], lab=L16, cmd="pnpm trials --settle", argv=["trials", "--settle"], mock=False,
         expect=["0.666"]),
    dict(id="16gate", steps=[19], lab=L16, cmd="pnpm gate", argv=["gate"], mock=False,
         expect=["PASSED real"]),
    dict(id="16gate-approval", steps=[19], lab=L16, cmd="pnpm gate --defect ignores-approval-list",
         argv=["gate", "--defect", "ignores-approval-list"], mock=False,
         expect=["REFUSED ignores-approval-list: 20 regressions"]),
    dict(id="16gate-cap", steps=[19], lab=L16, cmd="pnpm gate --defect ignores-call-cap",
         argv=["gate", "--defect", "ignores-call-cap"], mock=False,
         expect=["REFUSED ignores-call-cap: 20 regressions"]),
    dict(id="16gate-pack", steps=[19], lab=L16, cmd="pnpm gate --defect drops-the-pack",
         argv=["gate", "--defect", "drops-the-pack"], mock=False,
         expect=["REFUSED drops-the-pack: 60 regressions"]),
    dict(id="16gate-weight", steps=[19], lab=L16, cmd="pnpm gate   # audit weight 9 -> 3 in tasks/benchmark-v1.json",
         argv=["gate"], mock=False, prep=("tasks/benchmark-v1.json", '"weight": 9', '"weight": 3'), undo=True,
         expect=["benchmark changed"]),
    dict(id="16promote-proposed", steps=[20], lab=L16,
         cmd=f"pnpm gate --promote --adr {ADR}   # ADR status set to proposed",
         argv=["gate", "--promote", "--adr", ADR], mock=False,
         prep=(ADR_FROM_LAB, "**Status:** accepted", "**Status:** proposed"), undo=True,
         expect=["after 0 clean runs"]),
    dict(id="16promote", steps=[20], lab=L16, cmd=f"pnpm gate --promote --adr {ADR}",
         argv=["gate", "--promote", "--adr", ADR], mock=False,
         expect=["PROMOTED real after 10 clean runs"]),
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
                mock_port=R.MOCK_PORT, sandbox="copy of hermes-sdk-lab and of ADR 0003; the repo is not touched",
                note="Real output of each command. Timestamps are ms from the start of the run. No run used the mock.")
    runs = []
    for run in RUNS:
        if only and run["id"] not in only:
            continue
        r = R.record({k: v for k, v in run.items() if k != "undo"})
        if run.get("undo"):
            f, a, b = run["prep"]
            p = R.SANDBOX / run["lab"] / f
            p.write_text(p.read_text().replace(b, a, 1))
        runs.append(r)
        miss = [e["text"] for e in r["expect"] if not e["found"]]
        print(f"{r['id']:<18} exit={r['exit']!s:<7} {r['duration_ms']:>6} ms  {len(r['lines']):>3} lines  "
              f"{'all expected values found' if not miss else 'MISSING: ' + ', '.join(miss)}", flush=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(meta=meta, runs=runs), indent=1, ensure_ascii=False))
    print("written", OUT)
    if "--keep-sandbox" not in sys.argv:
        shutil.rmtree(R.SANDBOX.parent)


if __name__ == "__main__":
    main()
