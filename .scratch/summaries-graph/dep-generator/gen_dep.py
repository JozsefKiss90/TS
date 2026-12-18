"""Generate the per-phase module dependency graphs page (diagram-design dependency type)."""
import json, sys, html
from collections import Counter

S = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/'
DEPS = json.load(open(S + 'deps.json'))
TYPEONLY = json.load(open(S + 'typeonly.json'))

PAPER, INK, MUTED = '#f5f5f5', '#2d3142', '#4f5d75'
W, NW, NH = 1120, 160, 56
COLX = lambda i: 80 + 200 * i
ROWY = lambda r: 80 + 120 * r
MONO, SANS = "'Geist Mono', monospace", "'Geist', sans-serif"
PHASE_LABS = {0: (1, 4), 1: (5, 8), 2: (9, 11), 3: (12, 13), 4: (14, 16), 5: (17, 18)}


def lab_of(path):
    return None if path.startswith('npm:') else int(path[:2])


def esc(s):
    return html.escape(s, quote=True)


class Diagram:
    def __init__(self, phase, slug, title, desc):
        self.phase, self.slug, self.title, self.desc = phase, slug, title, desc
        self.nodes = {}   # key -> dict
        self.edges = []   # (src, dst, pts)

    def node(self, key, path, col, rank, name, sub, x=None):
        self.nodes[key] = dict(path=path, x=COLX(col) if x is None else x, y=ROWY(rank),
                               rank=rank, name=name, sub=sub)

    def edge(self, a, b, pts):
        self.edges.append((a, b, pts))

    def typeonly(self, a, b):
        return TYPEONLY.get(self.nodes[a]['path'] + '|' + self.nodes[b]['path'], False)

    # ---------- checks against the code ----------
    def check(self):
        paths = {k: n['path'] for k, n in self.nodes.items()}
        inv = {v: k for k, v in paths.items()}
        real = {(inv[a], inv[b]) for a in paths.values() for b in DEPS.get(a, []) if b in inv}
        drawn = {(a, b) for a, b, _ in self.edges}
        if real != drawn:
            print(f'P{self.phase} EDGE MISMATCH missing={real - drawn} extra={drawn - real}')
        for a, b, pts in self.edges:
            na, nb = self.nodes[a], self.nodes[b]
            if not on_box(pts[0], na):
                print(f'P{self.phase} {a}->{b} start {pts[0]} not on {a}')
            if not on_box(pts[-1], nb):
                print(f'P{self.phase} {a}->{b} end {pts[-1]} not on {b}')
            if nb['rank'] < na['rank']:
                print(f'P{self.phase} {a}->{b} points upward')
        return real

    # ---------- rendering ----------
    def render(self):
        self.check()
        fanin = Counter(b for _, b, _ in self.edges)
        out_ = Counter(a for a, _, _ in self.edges)
        ranks = sorted({n['rank'] for n in self.nodes.values()})
        bottom = ROWY(max(ranks)) + NH
        leg_y = bottom + 36
        H = leg_y + 68
        o = []
        o.append(f'<svg viewBox="0 40 {W} {H - 40}" xmlns="http://www.w3.org/2000/svg" role="img" '
                 f'aria-labelledby="{self.slug}-title {self.slug}-desc" style="min-width:{W}px">')
        o.append(f'<title id="{self.slug}-title">{esc(self.title)}</title>')
        o.append(f'<desc id="{self.slug}-desc">{esc(self.desc)}</desc>')
        o.append('<defs>'
                 f'<marker id="{self.slug}-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
                 f'<polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker></defs>')
        o.append(f'<rect x="0" y="40" width="{W}" height="{H - 40}" fill="{PAPER}"/>')
        for r in ranks:
            o.append(f'<text x="24" y="{ROWY(r) + 32}" fill="{MUTED}" font-size="8" font-family="{MONO}" '
                     f'letter-spacing="0.18em">RANK {r}</text>')
        segs = []
        for i, (a, b, pts) in enumerate(self.edges):
            for p, q in zip(pts, pts[1:]):
                segs.append((i, p, q))
        for i, (a, b, pts) in enumerate(self.edges):
            d = path_d(pts, [s for s in segs if s[0] != i], f'P{self.phase} {a}->{b}')
            dash = ' stroke-dasharray="5,4"' if self.typeonly(a, b) else ''
            o.append(f'<path data-from="{a}" data-to="{b}" d="{d}" fill="none" stroke="{MUTED}" '
                     f'stroke-width="1"{dash} marker-end="url(#{self.slug}-arrow)"/>')
        for k, n in self.nodes.items():
            o.append(self.box(k, n, fanin[k], out_[k]))
        o.append(self.legend(leg_y, out_))
        o.append('</svg>')
        return '\n'.join(o)

    def box(self, k, n, fin, fout):
        x, y, p = n['x'], n['y'], n['path']
        lab = lab_of(p)
        lo, hi = PHASE_LABS[self.phase]
        if lab is None:
            fill, stroke, sw = 'rgba(45,49,66,0.03)', 'rgba(45,49,66,0.30)', 1
        elif fout == 0:
            fill, stroke, sw = 'rgba(45,49,66,0.05)', MUTED, 0.8
        else:
            fill, stroke, sw = '#ffffff', INK, 1
        tag = 'NPM' if lab is None else f'LAB {lab:02d}'
        new = lab is not None and lo <= lab <= hi
        tw = 24 if lab is None else 40
        if new:
            tagbox = (f'<rect x="{x + 8}" y="{y + 6}" width="{tw}" height="12" rx="2" fill="{INK}"/>'
                      f'<text x="{x + 8 + tw // 2}" y="{y + 15}" fill="{PAPER}" font-size="7" font-family="{MONO}" '
                      f'text-anchor="middle" letter-spacing="0.08em">{tag}</text>')
        else:
            tagbox = (f'<rect x="{x + 8}" y="{y + 6}" width="{tw}" height="12" rx="2" fill="transparent" '
                      f'stroke="rgba(45,49,66,0.40)" stroke-width="0.8"/>'
                      f'<text x="{x + 8 + tw // 2}" y="{y + 15}" fill="{INK}" font-size="7" font-family="{MONO}" '
                      f'text-anchor="middle" letter-spacing="0.08em">{tag}</text>')
        badge = (f'<rect x="{x + NW - 36}" y="{y + 6}" width="28" height="12" rx="2" fill="transparent" '
                 f'stroke="rgba(45,49,66,0.40)" stroke-width="0.8"/>'
                 f'<text x="{x + NW - 22}" y="{y + 15}" fill="{INK}" font-size="8" font-family="{MONO}" '
                 f'text-anchor="middle">{fin} IN</text>')
        return (f'<g data-node="{k}">'
                f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="{PAPER}"/>'
                f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
                f'{tagbox}{badge}'
                f'<text x="{x + NW // 2}" y="{y + 36}" fill="{INK}" font-size="12" font-weight="600" '
                f'font-family="{SANS}" text-anchor="middle">{esc(n["name"])}</text>'
                f'<text x="{x + NW // 2}" y="{y + 50}" fill="{MUTED}" font-size="9" font-family="{MONO}" '
                f'text-anchor="middle">{esc(n["sub"])}</text></g>')

    def legend(self, ly, out_):
        lo, hi = PHASE_LABS[self.phase]
        kinds = set()
        for k, n in self.nodes.items():
            lab = lab_of(n['path'])
            if lab is None:
                kinds.add('npm')
            else:
                kinds.add('new' if lo <= lab <= hi else 'old')
                kinds.add('leaf' if out_[k] == 0 else 'int')
        types = {self.typeonly(a, b) for a, b, _ in self.edges}
        o = [f'<line x1="24" y1="{ly}" x2="{W - 24}" y2="{ly}" stroke="rgba(45,49,66,0.10)" stroke-width="0.8"/>',
             f'<text x="24" y="{ly + 16}" fill="{MUTED}" font-size="8" font-family="{MONO}" letter-spacing="0.18em">LEGEND</text>']
        y = ly + 32
        items = []
        if 'new' in kinds:
            items.append((f'<rect x="{{x}}" y="{y}" width="28" height="12" rx="2" fill="{INK}"/>', 'Lab of this phase'))
        if 'old' in kinds:
            items.append((f'<rect x="{{x}}" y="{y}" width="28" height="12" rx="2" fill="transparent" stroke="rgba(45,49,66,0.40)" stroke-width="0.8"/>', 'Lab of an earlier phase'))
        if 'int' in kinds:
            items.append((f'<rect x="{{x}}" y="{y}" width="28" height="12" rx="2" fill="#ffffff" stroke="{INK}" stroke-width="1"/>', 'Imports a drawn module'))
        if 'leaf' in kinds:
            items.append((f'<rect x="{{x}}" y="{y}" width="28" height="12" rx="2" fill="rgba(45,49,66,0.05)" stroke="{MUTED}" stroke-width="0.8"/>', 'Imports none drawn'))
        if 'npm' in kinds:
            items.append((f'<rect x="{{x}}" y="{y}" width="28" height="12" rx="2" fill="rgba(45,49,66,0.03)" stroke="rgba(45,49,66,0.30)" stroke-width="1"/>', 'npm package'))
        if False in types:
            items.append((f'<line x1="{{x}}" y1="{y + 6}" x2="{{x2}}" y2="{y + 6}" stroke="{MUTED}" stroke-width="1" marker-end="url(#{self.slug}-arrow)"/>', 'Imports a value'))
        if True in types:
            items.append((f'<line x1="{{x}}" y1="{y + 6}" x2="{{x2}}" y2="{y + 6}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="5,4" marker-end="url(#{self.slug}-arrow)"/>', 'Imports types only'))
        items.append((f'<rect x="{{x}}" y="{y}" width="28" height="12" rx="2" fill="transparent" stroke="rgba(45,49,66,0.40)" stroke-width="0.8"/><text x="{{xc}}" y="{y + 9}" fill="{INK}" font-size="8" font-family="{MONO}" text-anchor="middle">2 IN</text>', 'Importers drawn'))
        x = 24
        for shape, text in items:
            o.append(shape.format(x=x, x2=x + 28, xc=x + 14))
            o.append(f'<text x="{x + 36}" y="{y + 9}" fill="{MUTED}" font-size="8.5" font-family="{SANS}">{text}</text>')
            x += 36 + int(len(text) * 4.6) + 16
        if x > W:
            print(f'P{self.phase} legend overflows: {x}')
        return '\n'.join(o)


def on_box(p, n):
    x, y = p
    bx, by = n['x'], n['y']
    on_v = x in (bx, bx + NW) and by <= y <= by + NH
    on_h = y in (by, by + NH) and bx <= x <= bx + NW
    return on_v or on_h


def seg_len(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def step(frm, to, dist):
    dx = (to[0] > frm[0]) - (to[0] < frm[0])
    dy = (to[1] > frm[1]) - (to[1] < frm[1])
    return (frm[0] + dx * dist, frm[1] + dy * dist)


def path_d(pts, others, name, r=8):
    """Orthogonal path, rounded corners, a hop where a horizontal run crosses another edge's vertical run."""
    for p, q in zip(pts, pts[1:]):
        if p[0] != q[0] and p[1] != q[1]:
            print(f'{name}: diagonal segment {p}->{q}')
    d = [f'M {pts[0][0]},{pts[0][1]}']
    n = len(pts)
    cur = pts[0]
    for i in range(1, n):
        p, q = pts[i - 1], pts[i]
        if i < n - 1:
            nxt = pts[i + 1]
            rr = min(r, seg_len(p, q) / 2, seg_len(q, nxt) / 2)
            end = step(q, p, rr)
        else:
            rr, end = 0, q
        if p[1] == q[1]:
            sx = 1 if q[0] > p[0] else -1
            xs = []
            for _, a, b in others:
                if a[0] == b[0]:
                    lo, hi = sorted((a[1], b[1]))
                    if lo < p[1] < hi and min(cur[0], end[0]) < a[0] < max(cur[0], end[0]):
                        xs.append(a[0])
                elif a[1] == b[1] and abs(a[1] - p[1]) < 12:
                    lo, hi = sorted((a[0], b[0]))
                    if max(lo, min(p[0], q[0])) < min(hi, max(p[0], q[0])):
                        print(f'{name}: horizontal run within 12px of another at y={p[1]}/{a[1]}')
            for hx in sorted(xs, key=lambda v: sx * v):
                if abs(hx - cur[0]) < 10 or abs(hx - end[0]) < 10:
                    print(f'{name}: hop at x={hx} too close to a corner')
                d.append(f'H {hx - 8 * sx}')
                d.append(f'a 8,8 0 0,{1 if sx > 0 else 0} {16 * sx},0')
            d.append(f'H {end[0]:g}')
        else:
            for _, a, b in others:
                if a[0] == b[0] and abs(a[0] - p[0]) < 12:
                    lo, hi = sorted((a[1], b[1]))
                    if max(lo, min(p[1], q[1])) < min(hi, max(p[1], q[1])):
                        print(f'{name}: vertical run within 12px of another at x={p[0]}/{a[0]}')
            d.append(f'V {end[1]:g}')
        if i < n - 1 and rr:
            after = step(q, nxt, rr)
            d.append(f'Q {q[0]},{q[1]} {after[0]:g},{after[1]:g}')
            cur = after
    return ' '.join(d)


L07 = '07-tool-loop/src/'
L10 = '10-graph-evidence/src/'
L11 = '11-evidence-in-the-loop/src/'
L12 = '12-workflow-graph/src/'
L13 = '13-graph-orchestration/src/'
L14 = '14-reliability/src/'
L16 = '16-benchmark/src/'
L17 = '17-local-gateway/src/'
L18 = '18-agent-sdk/src/'


def phase0():
    g = Diagram(0, 'lab-dependency-evolution-p0', 'Phase 0 lab modules and their imports',
                'Four single-file labs. Labs 02 and 03 import the Anthropic SDK, lab 04 imports Zod, and lab 01 imports nothing.')
    g.node('c1', '01-raw-http/src/client.ts', 0, 0, 'client', 'fetch only')
    g.node('c2', '02-model-client-sdk/src/client.ts', 1, 0, 'client', 'new Anthropic()')
    g.node('c3', '03-streaming-and-cancellation/src/client.ts', 2, 0, 'client', 'messages.stream()')
    g.node('c4', '04-validate-the-boundary/src/client.ts', 3, 0, 'client', 'MessageSchema')
    g.node('sdk', 'npm:@anthropic-ai/sdk', 0, 1, '@anthropic-ai/sdk', '0.113.0 · npm', x=380)
    g.node('zod', 'npm:zod', 3, 1, 'zod', '4.4.3 · npm')
    g.edge('c2', 'sdk', [(360, 136), (360, 164), (432, 164), (432, 200)])
    g.edge('c3', 'sdk', [(560, 136), (560, 164), (488, 164), (488, 200)])
    g.edge('c4', 'zod', [(760, 136), (760, 200)])
    return g


def phase1():
    g = Diagram(1, 'lab-dependency-evolution-p1', 'Phase 1 lab modules and their imports',
                'Lab 07 modules around gateway.ts, which five drawn modules import as types only. Lab 08 imports lab 07 modules.')
    g.node('rf', '08-tested-adapters/src/record-fixtures.ts', 1, 0, 'record-fixtures', 'fixture script')
    g.node('fg', L07 + 'fake-gateway.ts', 4, 0, 'fake-gateway', 'FakeModelGateway')
    g.node('ag', L07 + 'anthropic-gateway.ts', 0, 1, 'anthropic-gateway', 'AnthropicModelGateway')
    g.node('sup', L07 + 'supervisor.ts', 2, 1, 'supervisor', 'runTask')
    g.node('ts', L07 + 'task-spec.ts', 1, 2, 'task-spec', 'admitTaskSpec')
    g.node('tools', L07 + 'tools.ts', 2, 2, 'tools', 'offerTools · runTool')
    g.node('trace', L07 + 'trace.ts', 3, 2, 'trace', 'TracePort')
    g.node('gw', L07 + 'gateway.ts', 2, 3, 'gateway', 'ModelGateway')
    g.edge('rf', 'ag', [(312, 136), (312, 160), (160, 160), (160, 200)])
    g.edge('rf', 'ts', [(352, 136), (352, 320)])
    g.edge('rf', 'sup', [(400, 136), (400, 160), (520, 160), (520, 200)])
    g.edge('sup', 'ts', [(504, 256), (504, 280), (408, 280), (408, 320)])
    g.edge('sup', 'tools', [(544, 256), (544, 320)])
    g.edge('sup', 'gw', [(576, 256), (576, 296), (660, 296), (660, 404), (592, 404), (592, 440)])
    g.edge('sup', 'trace', [(608, 256), (608, 276), (760, 276), (760, 320)])
    g.edge('ag', 'gw', [(160, 256), (160, 468), (480, 468)])
    g.edge('fg', 'gw', [(960, 136), (960, 468), (640, 468)])
    g.edge('tools', 'gw', [(560, 376), (560, 440)])
    g.edge('trace', 'gw', [(760, 376), (760, 420), (624, 420), (624, 440)])
    return g


def phase2():
    g = Diagram(2, 'lab-dependency-evolution-p2', 'Phase 2 lab modules and their imports',
                'evidence.ts has six drawn importers, on both sides of the MCP connection. Lab 11 also imports lab 07 modules.')
    g.node('me', L11 + 'mcp-evidence.ts', 1, 0, 'mcp-evidence', 'McpEvidenceAdapter')
    g.node('bs', L10 + 'build-server.ts', 2, 0, 'build-server', 'buildServer')
    g.node('ea', L10 + 'export-adapter.ts', 3, 0, 'export-adapter', 'JsonExportAdapter')
    g.node('fk', L10 + 'fake-graph.ts', 4, 0, 'fake-graph', 'FakeKnowledgeGraph')
    g.node('cp', L11 + 'context-pack.ts', 1, 1, 'context-pack', 'EvidencePort')
    g.node('gp', L10 + 'graph-port.ts', 3, 1, 'graph-port', 'KnowledgeGraph')
    g.node('sup', L07 + 'supervisor.ts', 0, 2, 'supervisor', 'runTask')
    g.node('ev', L10 + 'evidence.ts', 2, 2, 'evidence', 'EvidenceBundleSchema')
    g.node('ts', L07 + 'task-spec.ts', 0, 3, 'task-spec', 'admitTaskSpec')
    g.edge('me', 'cp', [(360, 136), (360, 200)])
    g.edge('me', 'ev', [(440, 108), (456, 108), (456, 340), (480, 340)])
    g.edge('cp', 'sup', [(296, 256), (296, 272), (160, 272), (160, 320)])
    g.edge('cp', 'ts', [(328, 256), (328, 412), (208, 412), (208, 440)])
    g.edge('cp', 'ev', [(392, 256), (392, 356), (480, 356)])
    g.edge('sup', 'ts', [(160, 376), (160, 440)])
    g.edge('bs', 'ev', [(520, 136), (520, 320)])
    g.edge('bs', 'gp', [(600, 136), (600, 152), (720, 152), (720, 200)])
    g.edge('ea', 'gp', [(760, 136), (760, 200)])
    g.edge('ea', 'ev', [(680, 108), (660, 108), (660, 272), (552, 272), (552, 320)])
    g.edge('fk', 'gp', [(920, 136), (920, 152), (800, 152), (800, 200)])
    g.edge('fk', 'ev', [(1000, 136), (1000, 304), (616, 304), (616, 320)])
    g.edge('gp', 'ev', [(760, 256), (760, 288), (584, 288), (584, 320)])
    return g


def phase3():
    g = Diagram(3, 'lab-dependency-evolution-p3', 'Phase 3 lab modules and their imports',
                'Lab 13 imports lab 12 modules and LangGraph. workflow-graph.ts has four drawn importers.')
    g.node('jt', L13 + 'job-thread.ts', 2, 0, 'job-thread', 'startOnThread')
    g.node('lr', L13 + 'langgraph-runner.ts', 1, 1, 'langgraph-runner', 'runGraph · orchestrate')
    g.node('hd', L12 + 'handlers.ts', 3, 1, 'handlers', 'startJob')
    g.node('lg', 'npm:@langchain/langgraph', 0, 2, '@langchain/langgraph', '1.4.21 · npm')
    g.node('in', L12 + 'interpreter.ts', 2, 2, 'interpreter', 'runGraph · CheckpointPort')
    g.node('gw', L07 + 'gateway.ts', 4, 2, 'gateway', 'ModelGateway')
    g.node('wg', L12 + 'workflow-graph.ts', 2, 3, 'workflow-graph', 'WorkflowGraph')
    g.edge('jt', 'lg', [(480, 100), (136, 100), (136, 320)])
    g.edge('jt', 'lr', [(480, 116), (360, 116), (360, 200)])
    g.edge('jt', 'in', [(560, 136), (560, 320)])
    g.edge('jt', 'wg', [(600, 136), (600, 152), (660, 152), (660, 404), (592, 404), (592, 440)])
    g.edge('jt', 'hd', [(640, 116), (760, 116), (760, 200)])
    g.edge('jt', 'gw', [(640, 100), (992, 100), (992, 320)])
    g.edge('lr', 'lg', [(320, 256), (320, 280), (184, 280), (184, 320)])
    g.edge('lr', 'wg', [(360, 256), (360, 412), (512, 412), (512, 440)])
    g.edge('lr', 'in', [(400, 256), (400, 292), (520, 292), (520, 320)])
    g.edge('hd', 'in', [(720, 256), (720, 292), (600, 292), (600, 320)])
    g.edge('hd', 'wg', [(760, 256), (760, 424), (624, 424), (624, 440)])
    g.edge('hd', 'gw', [(800, 256), (800, 276), (928, 276), (928, 320)])
    g.edge('in', 'wg', [(560, 376), (560, 440)])
    return g


def phase4():
    g = Diagram(4, 'lab-dependency-evolution-p4', 'Phase 4 lab modules and their imports',
                'Labs 14 to 16 import lab 07 gateway.ts and trace.ts. seeded-gateway wraps lab 07 fake-gateway.')
    g.node('er', '15-opentelemetry/src/export-run.ts', 1, 0, 'export-run', 'exportRun')
    g.node('rn', L16 + 'runner.ts', 3, 0, 'runner', 'runGolden · runOnce')
    g.node('cr', L14 + 'cost-report.ts', 0, 1, 'cost-report', 'costReport')
    g.node('rl', L14 + 'run-and-land.ts', 2, 1, 'run-and-land', 'runAndLand')
    g.node('lp', L16 + 'loop.ts', 3, 1, 'loop', 'NamedLoop')
    g.node('sg', L16 + 'seeded-gateway.ts', 4, 1, 'seeded-gateway', 'SeededFakeGateway')
    g.node('tr', L07 + 'trace.ts', 1, 2, 'trace', 'TraceEvent')
    g.node('fg', L07 + 'fake-gateway.ts', 4, 2, 'fake-gateway', 'FakeModelGateway')
    g.node('gw', L07 + 'gateway.ts', 3, 3, 'gateway', 'ModelGateway')
    g.edge('er', 'cr', [(304, 136), (304, 152), (160, 152), (160, 200)])
    g.edge('er', 'tr', [(344, 136), (344, 320)])
    g.edge('cr', 'tr', [(160, 256), (160, 280), (312, 280), (312, 320)])
    g.edge('rl', 'tr', [(560, 256), (560, 280), (376, 280), (376, 320)])
    g.edge('rn', 'tr', [(680, 100), (460, 100), (460, 296), (408, 296), (408, 320)])
    g.edge('rn', 'gw', [(680, 116), (660, 116), (660, 404), (712, 404), (712, 440)])
    g.edge('rn', 'rl', [(720, 136), (720, 160), (560, 160), (560, 200)])
    g.edge('rn', 'lp', [(760, 136), (760, 200)])
    g.edge('rn', 'sg', [(800, 136), (800, 160), (960, 160), (960, 200)])
    g.edge('lp', 'gw', [(760, 256), (760, 440)])
    g.edge('sg', 'gw', [(920, 256), (920, 288), (808, 288), (808, 440)])
    g.edge('sg', 'fg', [(976, 256), (976, 320)])
    g.edge('fg', 'gw', [(960, 376), (960, 468), (840, 468)])
    g.edge('tr', 'gw', [(360, 376), (360, 468), (680, 468)])
    return g


def phase5():
    g = Diagram(5, 'lab-dependency-evolution-p5', 'Phase 5 lab modules and their imports',
                'Lab 17 adds gateways that import lab 07 gateway.ts. Lab 18 reuses lab 17 modules and the lab 16 loop type.')
    g.node('l18', L18 + 'live-trials.ts', 2, 0, 'live-trials', 'runSdkSeries')
    g.node('l17', L17 + 'live-trials.ts', 1, 1, 'live-trials', 'runLiveTrials')
    g.node('wp', L18 + 'wire-proxy.ts', 2, 1, 'wire-proxy', 'startWireProxy')
    g.node('sl', L18 + 'sdk-loop.ts', 4, 1, 'sdk-loop', 'sdkLoop')
    g.node('rec', L17 + 'recording-gateway.ts', 0, 2, 'recording-gateway', 'RecordingGateway')
    g.node('oc', L17 + 'openai-compat-gateway.ts', 2, 2, 'openai-compat-gateway', 'OpenAICompatGateway')
    g.node('lp', L16 + 'loop.ts', 3, 2, 'loop', 'NamedLoop')
    g.node('qw', 'npm:@qwen-code/sdk', 4, 2, '@qwen-code/sdk', '0.1.56 · npm')
    g.node('gw', L07 + 'gateway.ts', 1, 3, 'gateway', 'ModelGateway')
    g.edge('l18', 'l17', [(520, 136), (520, 160), (360, 160), (360, 200)])
    g.edge('l18', 'wp', [(560, 136), (560, 200)])
    g.edge('l18', 'sl', [(640, 108), (960, 108), (960, 200)])
    g.edge('l17', 'rec', [(320, 256), (320, 288), (160, 288), (160, 320)])
    g.edge('l17', 'gw', [(360, 256), (360, 440)])
    g.edge('l17', 'lp', [(400, 256), (400, 300), (728, 300), (728, 320)])
    g.edge('wp', 'oc', [(592, 256), (592, 320)])
    g.edge('wp', 'gw', [(528, 256), (528, 272), (460, 272), (460, 460), (440, 460)])
    g.edge('sl', 'lp', [(912, 256), (912, 284), (792, 284), (792, 320)])
    g.edge('sl', 'qw', [(968, 256), (968, 320)])
    g.edge('oc', 'gw', [(560, 376), (560, 474), (440, 474)])
    g.edge('lp', 'gw', [(760, 376), (760, 488), (440, 488)])
    g.edge('rec', 'gw', [(160, 376), (160, 468), (280, 468)])
    return g


PHASES = [phase0, phase1, phase2, phase3, phase4, phase5]

if __name__ == '__main__':
    for f in PHASES:
        g = f()
        g.render()
        fi = Counter(b for _, b, _ in g.edges)
        print(f'P{g.phase}: nodes={len(g.nodes)} edges={len(g.edges)} top={fi.most_common(2)}')
