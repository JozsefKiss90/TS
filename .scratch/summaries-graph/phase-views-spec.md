# Phase pages: synchronized views and recorded terminals

Status: decided 2026-12-19. Phase 1 recorder, dock and the three views built 2026-12-19 (`highlevel-generator/dock.py`, `views.py`); awaiting browser review before the workflow for phases 0 and 2 to 5. Phase 2 built 2026-12-21: `recorder/record_p2.py` (9 runs of labs 09-11), dock, the three views and embed mode in `animated_p2.py`; `views.py` gained `timeline_skip`, `module_foreign` and row wrapping, all off for phases 0 and 1. Phase 3 built 2026-12-21: `recorder/record_p3.py` (14 runs of labs 12-13, no mock; lab 12 parts g, h, j, i, j run before f, in lesson 0019's order), dock, the three views and embed mode in `animated_p3.py`, with no change to the shared modules. One diff: lab 13's tests, 74 in the lesson against 107 recorded. Step 14's 19-second operator gap has no recorded counterpart and is stated in the footer. Phase 4 built 2026-12-21: `recorder/record_p4.py` (14 runs of labs 14-16, no mock; the sandbox sits in `rec-p4/` beside a copy of ADR 0003, and the weight and ADR-status edits are undone after their runs), dock, the three views and embed mode in `animated_p4.py`. No diffs: every box value is reproduced. Shared changes, both byte-neutral for phases 0, 1 and 3: `dock.py` shows the ADR copy's path as `docs/adr/...` and cleans run labels; `views.py` fits module names over 21 characters into their box, which also fixes four overflowing names in Phase 2. Phase 5 is built too: `recorder/record_p5.py` records 13 offline runs, because the live runs need the GPU. They are the lab 17 and 18 tests, which start the real Qwen Code CLI against a scripted server, and lab 16's live gate and promotion on the committed series files. One diff, at step 19, shows lesson 0031's 60 s watch beside the probe test's 5 s. `views.py` gained three options that are off by default: `flow_steps`, an end step for `old_flow`, and `class_min_lesson`. Member lines longer than 40 characters now keep whole names, which fixes one line in Phase 2. Label: ready-for-human.

## Decisions

1. **Views on one timeline.** Each phase keeps one animated page (`lab-highlevel-pN-animated.html`). A view switch adds class, dependency and flow views. The existing step slider drives all of them.
   - Class view: each class appears at the first step whose lab introduces it. Timing is computed from `graphify-out/graph.json` (the lab in `source_file`), not written by hand.
   - Dependency view: modules and import arrows appear the same way, timed from `dep-generator/deps.json` and `typeonly.json`.
2. **One flow view, data-flow layout.** Data flow and process merge into one view on the 4-lane grid of `dataflow-generator/dataflow.py`: operator, Hermes code, model and evidence, readers and bench. The process page stays as it is.
3. **Terminals replay recorded runs.** Each dashed "one measured run" box in the high-level view marks a run. At that step the terminal dock plays the run's recorded stdout, and the flow view shows the same run as handoffs between lanes.
   - A recorder script runs each measured lab part against the mock and saves stdout lines with timings as JSON.
   - Phase 5 replays committed fixtures and traces, because live runs need the GPU.
   - No invented request ids or timings. Where a recording is missing, the step shows the box only.
4. **Layout: prototype variant A.** The terminals dock under the diagram, one terminal per flow lane, and open only at steps with a recorded run. The side panel stays.

5. **Lesson and recording both shown.** Where a box quotes a lesson-map number the recording does not reproduce, the box keeps the lesson number and the dock states both. Each difference is a `DIFFS` entry in the phase generator; `highlevel-generator/dock.py` pulls the recorded value from the recording by pattern and fails the build if a lesson value is missing without a diff entry.

## Order of work

1. Phase 1 first: recorder for labs 05 to 08, the three new views, and the dock. Review it in a browser before fanning out.
2. Then phases 0 and 2 to 5 through a workflow, one pipeline per phase, as for the animated series.

## Sources

- Terminal prototype: `prototype-p0-terminals.html` (variant A).
- Animated generators: `highlevel-generator/animated_p0.py` to `animated_p5.py`.
- Static view generators: `dep-generator/`, `dataflow-generator/`, `process-generator/`, plus the class page `lab-class-evolution.html`.
- Open follow-up: wiki term and lesson-map links open raw markdown. Handoff: `.scratch/wiki-link-navigation/handoff.md`.
