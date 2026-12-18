"""The six Hermes procedures, one per phase, and the pages that hold them.

Usage: python3 charts.py <out-dir>    writes p0.html ... p5.html and index.html
Each pN.html holds exactly one procedure chart, as verify-procedure-chart.py requires.
"""
import sys
from pathlib import Path

from proc_build import Art, Chart, Col


def phase0():
    c = Chart(0, "HRM-P0", "Lab 04 · a drifted reply refused at the boundary",
              "A drifted reply is refused at the boundary",
              "Lab 04 posts a request to the lab 01 mock, which answers with a drifted body. "
              "MessageSchema rejects the body, and the client drops it.",
              [Col("client", "Client"), Col("mock", "Mock server")],
              [Art("A1", "Request body", "client", "destroy", 24), Art("A2", "Reply body", "mock", "destroy", 196)])
    c.staff(1, "operation", "Builds the request", "client")
    c.paper(1, "origination", "Request created", "client", "A1")
    c.staff(2, "move", "Posts to /v1/messages", "client")
    c.paper(2, "move", "Request moved", "client", "A1")
    c.staff(3, "operation", "Answers with a drifted body", "mock")
    c.paper(3, "destroy", "Request read and dropped", "mock", "A1")
    c.paper(3, "origination", "Reply body created", "mock", "A2")
    c.staff(4, "move", "Returns status 200", "mock")
    c.paper(4, "move", "Reply moved", "mock", "A2")
    c.staff(5, "inspection", "Parses with MessageSchema", "client")
    c.paper(5, "inspection", "Reply refused by the schema", "client", "A2", accent=True)
    c.staff(6, "operation", "Prints the issues", "client")
    c.paper(6, "destroy", "Reply dropped", "client", "A2")
    return c


def phase1():
    c = Chart(1, "HRM-P1", "Lab 07 · a held tool call waits for the operator",
              "A held tool call waits for the operator",
              "Lab 07's runTask gets a tool call from the gateway, holds it at the gate, and waits for the "
              "operator's answer. Each step is appended to the trace file.",
              [Col("loop", "Loop"), Col("operator", "Operator"), Col("gateway", "Gateway")],
              [Art("A1", "Trace file", "loop", "file", 24), Art("A2", "Tool call", "gateway", "destroy", 172)])
    c.staff(1, "operation", "Admits the spec, opens the trace", "loop")
    c.paper(1, "origination", "Trace file opened", "loop", "A1")
    c.staff(2, "operation", "Replies with a tool call", "gateway")
    c.paper(2, "origination", "Tool call created", "gateway", "A2")
    c.staff(3, "move", "Returns the reply", "gateway")
    c.paper(3, "move", "Tool call moved", "gateway", "A2")
    c.staff(4, "inspection", "Gates the call", "loop")
    c.paper(4, "operation", "gate event appended", "loop", "A1")
    c.paper(4, "inspection", "Call held by the gate", "loop", "A2")
    c.staff(5, "move", "Asks the operator", "loop")
    c.paper(5, "move", "Tool call moved", "loop", "A2")
    c.paper(6, "delay", "Call waits for an answer", "operator", "A2", accent=True)
    c.staff(7, "inspection", "Reads the call at the terminal", "operator")
    c.paper(7, "inspection", "Call approved", "operator", "A2")
    c.staff(8, "move", "Answers approved", "operator")
    c.paper(8, "move", "Tool call moved", "operator", "A2")
    c.staff(9, "operation", "Runs the tool", "loop")
    c.paper(9, "operation", "tool_result appended", "loop", "A1")
    c.paper(9, "operation", "Tool run", "loop", "A2")
    c.staff(10, "operation", "Ends the job", "loop")
    c.paper(10, "file", "Trace kept in traces/", "loop", "A1")
    c.paper(10, "destroy", "Call released", "loop", "A2")
    return c


def phase2():
    c = Chart(2, "HRM-P2", "Lab 11 · evidence fetched over MCP and admitted as a pack",
              "Evidence crosses MCP and is admitted as a pack",
              "The lab 10 MCP server answers a search, lab 11's adapter parses the bundle, and the context pack "
              "is built, admitted and handed to lab 07's runTask.",
              [Col("server", "MCP server"), Col("adapter", "Adapter"), Col("pack", "Context pack"),
               Col("loop", "Loop")],
              [Art("A1", "Evidence bundle", "server", "destroy", 24), Art("A2", "Context pack", "pack", "move", 156)])
    c.staff(1, "operation", "Sends one search per query", "pack")
    c.staff(2, "operation", "Answers search_evidence", "server")
    c.paper(2, "origination", "Bundle created", "server", "A1")
    c.staff(3, "move", "Returns structuredContent", "server")
    c.paper(3, "move", "Bundle moved", "server", "A1")
    c.staff(4, "inspection", "Parses with EvidenceBundleSchema", "adapter")
    c.paper(4, "inspection", "Bundle parsed", "adapter", "A1")
    c.staff(5, "move", "Returns the bundle", "adapter")
    c.paper(5, "move", "Bundle moved", "adapter", "A1")
    c.staff(6, "operation", "Merges items, skips repeats", "pack")
    c.paper(6, "information-take-off", "Items taken off", "pack", "A1", target="A2")
    c.paper(6, "origination", "Pack built", "pack", "A2")
    c.staff(7, "inspection", "Admits the pack", "pack")
    c.paper(7, "destroy", "Bundle released", "pack", "A1")
    c.paper(7, "inspection", "Pack admitted", "pack", "A2", accent=True)
    c.staff(8, "move", "Dispatches the job with it", "pack")
    c.paper(8, "move", "Pack moved", "pack", "A2")
    c.staff(9, "move", "Sends the pack with call 1", "loop")
    c.paper(9, "move", "Pack sent to the model", "loop", "A2")
    return c


def phase3():
    c = Chart(3, "HRM-P3", "Lab 12 · a parked job waits for a verdict between processes",
              "A parked job waits for a verdict",
              "Lab 12's first run parks at awaiting_approval and exits. The operator lists the queue and writes a "
              "verdict into the checkpoint, and a third process resumes the job.",
              [Col("first", "First run"), Col("operator", "Operator"), Col("resumed", "Resumed run")],
              [Art("A1", "Checkpoint file", "first", "file", 24), Art("A2", "Trace file", "first", "file", 184)],
              handoff_y={1: 10, 2: -12})
    c.staff(1, "operation", "Runs until graph_health is held", "first")
    c.paper(1, "origination", "Checkpoint saved", "first", "A1")
    c.paper(1, "origination", "Trace started", "first", "A2")
    c.staff(2, "move", "Parks the job and exits", "first")
    c.paper(2, "move", "Checkpoint left on disk", "first", "A1")
    c.paper(2, "move", "Trace left on disk", "first", "A2")
    c.paper(3, "delay", "Checkpoint waits for a verdict", "operator", "A1", accent=True)
    c.staff(4, "inspection", "Lists the queue (Part H)", "operator")
    c.paper(4, "inspection", "Checkpoint listed", "operator", "A1")
    c.staff(5, "operation", "Writes the verdict (Part I)", "operator")
    c.paper(5, "item-change", "Verdict written in", "operator", "A1")
    c.staff(6, "move", "Starts the resume (Part J)", "operator")
    c.paper(6, "move", "Checkpoint moved", "operator", "A1")
    c.staff(7, "inspection", "Reads the checkpoint back", "resumed")
    c.paper(7, "inspection", "Checkpoint admitted", "resumed", "A1")
    c.paper(7, "operation", "Trace reopened to append", "resumed", "A2")
    c.staff(8, "operation", "Runs the job to its end", "resumed")
    c.paper(8, "file", "Last checkpoint saved", "resumed", "A1")
    c.paper(8, "file", "Trace kept in traces/", "resumed", "A2")
    return c


def phase4():
    c = Chart(4, "HRM-P4", "Lab 16 · one golden task run, landed and graded",
              "A golden task is landed and graded",
              "Lab 16's runner runs one golden task through the lab 12 loop. Lab 14 lands the trace as "
              "artifact.json, and the task's graders inspect it.",
              [Col("runner", "Runner"), Col("loop", "Loop"), Col("landing", "Landing")],
              [Art("A1", "Trace file", "loop", "file", 24), Art("A2", "artifact.json", "landing", "file", 172),
               Art("A3", "scorecard.json", "runner", "file", 300)])
    c.staff(1, "inspection", "Checks the run name", "runner")
    c.staff(2, "operation", "Runs the golden task", "loop")
    c.paper(2, "origination", "Trace written", "loop", "A1")
    c.staff(3, "move", "Returns the job result", "loop")
    c.paper(3, "move", "Trace moved", "loop", "A1")
    c.staff(4, "inspection", "Parses every trace line", "landing")
    c.paper(4, "inspection", "Trace parsed", "landing", "A1")
    c.staff(5, "operation", "Builds artifact and cost report", "landing")
    c.paper(5, "information-take-off", "Run facts taken off", "landing", "A1", target="A2")
    c.paper(5, "origination", "Artifact built", "landing", "A2")
    c.staff(6, "move", "Writes artifact.json", "landing")
    c.paper(6, "file", "Trace kept in traces/", "landing", "A1")
    c.paper(6, "move", "Artifact moved", "landing", "A2")
    c.staff(7, "inspection", "Reads artifact.json back", "runner")
    c.paper(7, "inspection", "Artifact admitted", "runner", "A2")
    c.staff(8, "inspection", "Applies the task's graders", "runner")
    c.paper(8, "inspection", "Artifact graded", "runner", "A2", accent=True)
    c.staff(9, "operation", "Records the grades", "runner")
    c.paper(9, "information-take-off", "Grades taken off", "runner", "A2", target="A3")
    c.paper(9, "origination", "Scorecard written", "runner", "A3")
    c.staff(10, "operation", "Saves the scorecard", "runner")
    c.paper(10, "file", "Artifact kept", "runner", "A2")
    c.paper(10, "file", "Scorecard filed", "runner", "A3")
    return c


def phase5():
    c = Chart(5, "HRM-P5", "Lab 17 · a live reply recorded, checked in, and replayed",
              "A live reply is recorded and replayed",
              "Lab 17's capture script sends one call through RecordingGateway to llama-server and writes the "
              "replay fixture. A test replays it only for an identical request.",
              [Col("server", "Local server"), Col("recorder", "Recorder"), Col("capture", "Capture"),
               Col("replay", "Replay")],
              [Art("A1", "Model reply", "server", "move", 24), Art("A2", "Replay fixture", "capture", "file", 24)])
    c.staff(1, "inspection", "Checks the server and profile", "capture")
    c.staff(2, "operation", "Forwards the call to the server", "recorder")
    c.staff(3, "operation", "Streams a tool-call reply", "server")
    c.paper(3, "origination", "Reply created", "server", "A1")
    c.staff(4, "move", "Returns the stream", "server")
    c.paper(4, "move", "Reply moved", "server", "A1")
    c.staff(5, "operation", "Stores call, result and time", "recorder")
    c.paper(5, "information-take-off", "Result taken off", "recorder", "A1", target="A2")
    c.staff(6, "operation", "Writes the replay fixture", "capture")
    c.paper(6, "move", "Reply returned", "recorder", "A1")
    c.paper(6, "origination", "Fixture written", "capture", "A2")
    c.staff(7, "move", "Hands the fixture to the tests", "capture")
    c.paper(7, "move", "Fixture moved", "capture", "A2")
    c.paper(8, "delay", "Fixture waits in the repo", "replay", "A2")
    c.staff(9, "inspection", "Parses with RecordingSchema", "replay")
    c.paper(9, "inspection", "Recording admitted", "replay", "A2")
    c.staff(10, "inspection", "Compares the request", "replay")
    c.paper(10, "inspection", "Request matched", "replay", "A2", accent=True)
    c.staff(11, "operation", "Returns the recorded result", "replay")
    c.paper(11, "file", "Fixture stays checked in", "replay", "A2")
    return c


CHARTS = [phase0, phase1, phase2, phase3, phase4, phase5]

PAGES = {
    0: ("Labs 01–04", "Phase 0 · TS/SDK literacy",
        "Lab 04 sends one request to the lab 01 mock, which answers with a drifted body. "
        "<code>MessageSchema.safeParse</code> refuses the body, and nothing downstream reads it.",
        "Charted from Part B of <code>04-validate-the-boundary/src/client.ts</code>. The mock runs with "
        "<code>x-mock-scenario: drift</code>."),
    1: ("Labs 05–08", "Phase 1 · the manual bounded loop",
        "Lab 07's <code>runTask</code> holds a tool call at the gate and asks the operator. The call waits until "
        "someone answers, and each step is appended to the trace file.",
        "Charted from <code>runTask</code> in <code>07-tool-loop/src/supervisor.ts</code> with both options set. "
        "Part H wires the terminal approver, and Part J wires the trace file. No single part wires both."),
    2: ("Labs 09–11", "Phase 2 · Graph RAG through MCP",
        "The evidence bundle crosses the MCP connection and is parsed on arrival. The context pack is built from "
        "it and admitted before any model call.",
        "Charted from Part B of <code>11-evidence-in-the-loop/src/main.ts</code> and "
        "<code>assembleContextPack</code>, for one query. The loop column is lab 07's <code>runTask</code>."),
    3: ("Labs 12–13", "Phase 3 · the workflow graph",
        "A parked job outlives its process. The checkpoint waits on disk until the operator writes a verdict into "
        "it, and a later process resumes from that file.",
        "Charted from Parts G, H, I and J of <code>12-workflow-graph/src/main.ts</code>, each a separate "
        "<code>pnpm job</code> process. Part I writes no trace event."),
    4: ("Labs 14–16", "Phase 4 · reliability and evaluation",
        "A run counts only after it lands. Lab 14 turns the trace into <code>artifact.json</code>, and lab 16's "
        "graders inspect that file, not the live run.",
        "Charted from <code>runOnce</code> and <code>runGolden</code> in <code>16-benchmark/src/runner.ts</code>, "
        "for one task. The cost report written beside the artifact is left out."),
    5: ("Labs 17–18", "Phase 5 · the live loop and the Agent SDK",
        "A live model reply becomes a checked-in file. The replay gateway returns it only when a test sends the "
        "same request again.",
        "Charted from the tool-ask exchange in <code>17-local-gateway/src/capture-main.ts</code> and "
        "<code>ReplayGateway</code> in <code>recording-gateway.ts</code>. Lab 18's Agent SDK loop is left out."),
}

CSS = """*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
:root { --paper:#f5f5f5; --ink:#2d3142; --muted:#4f5d75;
  --sans:'Geist', system-ui, sans-serif; --serif:'Instrument Serif', serif; --mono:'Geist Mono', ui-monospace, monospace; }
body { font-family: var(--sans); background: var(--paper); color: var(--ink); padding: 3rem 2rem; }
.frame { max-width: 1320px; margin: 0 auto; }
.eyebrow { font-family: var(--mono); font-size: .66rem; font-weight: 500; letter-spacing: .18em; text-transform: uppercase; color: var(--muted); margin-bottom: .5rem; }
h1 { font-family: var(--serif); font-weight: 400; font-size: clamp(1.6rem, 2.4vw + .8rem, 2.2rem); letter-spacing: -.02em; line-height: 1.15; margin-bottom: .75rem; }
.lede, .cap { max-width: 72ch; line-height: 1.55; margin-bottom: .75rem; }
.note { max-width: 72ch; line-height: 1.5; font-size: .9rem; color: var(--muted); font-style: italic; margin-bottom: .5rem; }
nav { font-family: var(--mono); font-size: .75rem; margin-bottom: 1.5rem; }
nav a { color: var(--muted); margin-right: 1rem; }
table { border-collapse: collapse; font-size: .88rem; margin: 1rem 0 2rem; }
th, td { text-align: left; padding: .45rem 1.2rem .45rem 0; border-bottom: 1px solid rgba(45,49,66,.12); vertical-align: top; }
th { font-family: var(--mono); font-size: .62rem; font-weight: 500; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
a { color: var(--ink); }
code { font-family: var(--mono); font-size: .86em; }
.scroll { overflow-x: auto; margin-top: 1.25rem; }
.scroll svg { display: block; width: 100%; }
footer { border-top: 1px solid rgba(45,49,66,.12); padding-top: 1.5rem; margin-top: 2.5rem; font-size: .85rem; line-height: 1.6; color: var(--muted); max-width: 80ch; }
footer p + p { margin-top: .6rem; }"""

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="claude:search" content="{search}">
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{css}
</style>
</head>
<body>
<div class="frame">
"""

FOOTER = """<footer>
<p><strong>Reading the chart.</strong> Each row is one step, top to bottom. The left column says what each actor does, and the actor's name is printed under the step. The other columns hold the documents. A document changes column only at a move symbol, with a labelled arrow. Symbols follow AFMAN 38-102 Figure 11.4, so a diamond is an inspection, never a decision.</p>
<p><strong>Mapping to the labs.</strong> Columns are parts of the lab code, and only the operator is a person. Documents are files or values the code passes on, such as a trace file, a checkpoint or a tool call. Destroy marks a value the code stops holding. Nothing is deleted from disk. No step times are charted, because none were measured.</p>
<p><strong>Sources.</strong> Read from <code>hermes-sdk-lab/*/src</code> at commit <code>c30abd1</code>. Each chart was checked with diagram-design's <code>verify-procedure-chart.py</code>, <code>self_check.py</code> and <code>verify_geometry.py</code>.</p>
</footer>
"""


def page(chart, nav):
    eyebrow, h1, cap, note = PAGES[chart.phase]
    search = (f"Procedure chart of one Hermes lab job in phase {chart.phase}, drawn with AFMAN 38-102 symbols: "
              f"{chart.title.lower()}. Also called a process chart or document flow chart.")
    return (HEAD.format(title=f"Phase {chart.phase} · {chart.title}", search=search, css=CSS)
            + f'<nav>{nav}</nav>\n<p class="eyebrow">Procedure chart · {eyebrow}</p>\n<h1>{h1}</h1>\n'
            + f'<p class="cap">{cap}</p>\n<p class="note">{note}</p>\n<div class="scroll">\n{chart.svg()}\n</div>\n'
            + FOOTER + "</div>\n</body>\n</html>\n")


def index(charts):
    rows = []
    for c in charts:
        eyebrow = PAGES[c.phase][0]
        focal = next(a for a in c.acts if a.accent)
        docs = ", ".join(a.name for a in c.arts)
        rows.append(f'<tr><td><a href="p{c.phase}.html">{c.phase}</a></td><td>{eyebrow[5:]}</td>'
                    f'<td><a href="p{c.phase}.html">{c.title}</a></td><td>{docs}</td><td>{focal.name}</td></tr>')
    search = ("Index of six procedure charts, one per phase of a TypeScript teaching lab, that follow one job's "
              "documents through the lab code with AFMAN 38-102 symbols. Also called process charts.")
    return (HEAD.format(title="Hermes lab jobs, phase 0 to phase 5 · procedure charts", search=search, css=CSS)
            + '<p class="eyebrow">Procedure chart · Hermes SDK lab · phases 0–5</p>\n'
            + "<h1>What happens to a job’s documents, phase 0 to phase 5</h1>\n"
            + '<p class="lede">Each chart follows one job through the lab code, one step per row. Phase 0 checks a '
              'reply at the boundary. Phase 1 adds a trace file and a gate that holds a tool call for the '
              'operator. Later phases keep more on disk: evidence, checkpoints, artifacts and recorded replies. The '
              'orange symbol on each chart is the step it exists to show.</p>\n'
            + "<table><thead><tr><th>Phase</th><th>Labs</th><th>Procedure</th><th>Documents</th>"
              "<th>Focal step</th></tr></thead><tbody>\n" + "\n".join(rows) + "\n</tbody></table>\n"
            + FOOTER + "</div>\n</body>\n</html>\n")


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    charts = [f() for f in CHARTS]
    nav = '<a href="index.html">Index</a>' + "".join(f'<a href="p{c.phase}.html">Phase {c.phase}</a>' for c in charts)
    for c in charts:
        (out / f"p{c.phase}.html").write_text(page(c, nav))
        for f in c.findings:
            print(f"P{c.phase} {f}")
        print(f"P{c.phase}: {max(a.step for a in c.acts)} steps, {len(c.acts)} activities, "
              f"{len(c.handoffs())} handoffs, width {c.width}")
    (out / "index.html").write_text(index(charts))


if __name__ == "__main__":
    main(sys.argv[1])
