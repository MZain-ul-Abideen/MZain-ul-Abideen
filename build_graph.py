"""skills.json -> assets/skills-graph.svg (README) + docs/index.html (interactive)."""
import html; esc = html.escape
import json, math, random
import networkx as nx

W, H = 1000, 720
cfg = json.load(open("skills.json", encoding="utf-8"))
G, meta = nx.Graph(), {}
c = cfg["center"]; G.add_node(c); meta[c] = dict(kind="core", color="#00ff41", cat=c)
n = len(cfg["categories"]); pos = {c: (0, 0)}; random.seed(7)
for i, cat in enumerate(cfg["categories"]):
    a = 2 * math.pi * i / n; cid = "cat:" + cat["id"]
    G.add_node(cid); G.add_edge(c, cid, w=3)
    meta[cid] = dict(kind="cat", color=cat["color"], label=cat["label"], cat=cat["id"])
    pos[cid] = (math.cos(a) * .45, math.sin(a) * .45)
    k = len(cat["skills"])
    for j, s in enumerate(cat["skills"]):
        b = a + (j - (k - 1) / 2) * (1.3 / max(k, 1))
        G.add_node(s); G.add_edge(cid, s, w=1)
        meta[s] = dict(kind="skill", color=cat["color"], label=s, cat=cat["id"])
        pos[s] = (math.cos(b) * .85 + random.uniform(-.03, .03), math.sin(b) * .85 + random.uniform(-.03, .03))
for u, v in cfg["links"]:
    if u in G and v in G: G.add_edge(u, v, w=.2, cross=True)
fixed = [c] + [x for x in G if meta[x]["kind"] == "cat"]
P = nx.spring_layout(G, pos=pos, fixed=fixed, k=.22, iterations=80, seed=3)
xs = [p[0] for p in P.values()]; ys = [p[1] for p in P.values()]
sx = (W / 2 - 70) / max(abs(min(xs)), max(xs)); sy = (H / 2 - 50) / max(abs(min(ys)), max(ys))
XY = {k: (W / 2 + p[0] * sx, H / 2 + p[1] * sy) for k, p in P.items()}
label = lambda k: cfg["center"] if k == c else meta[k]["label"]

o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" font-family="Fira Code,Consolas,monospace">',
'''<defs><filter id="g" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="d" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#00ff41" opacity=".12"/></pattern>
<radialGradient id="v"><stop offset="55%" stop-color="#0d1117" stop-opacity="0"/><stop offset="100%" stop-color="#0d1117"/></radialGradient></defs>
<style>.e{stroke-dasharray:4 7;animation:f 2.2s linear infinite}.x{stroke-dasharray:2 6;animation:f 4s linear infinite reverse}
@keyframes f{to{stroke-dashoffset:-22}}@keyframes b{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
@keyframes p{0%,100%{r:34;opacity:.9}50%{r:42;opacity:.3}}@keyframes s{to{transform:rotate(360deg)}}
.n{animation:b 5s ease-in-out infinite}.r{animation:p 2.6s ease-in-out infinite}.sp{transform-origin:500px 360px;animation:s 40s linear infinite}</style>''',
f'<rect width="{W}" height="{H}" fill="#0d1117"/><rect width="{W}" height="{H}" fill="url(#d)"/>',
f'<g class="sp" opacity=".25" fill="none" stroke="#00ff41" stroke-dasharray="3 9"><circle cx="500" cy="360" r="150"/><circle cx="500" cy="360" r="300"/></g>']
for u, v, d in G.edges(data=True):
    (x1, y1), (x2, y2) = XY[u], XY[v]; col = meta[v if meta[u]["kind"] != "skill" or meta[v]["kind"] == "skill" else u]["color"]
    cross = d.get("cross")
    o.append(f'<line class="{"x" if cross else "e"}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{"#7d8590" if cross else col}" stroke-width="{2 if d["w"]==3 else .9}" opacity="{.35 if cross else .6}"/>')
for i, (k, (x, y)) in enumerate(XY.items()):
    m = meta[k]; dl = f'animation-delay:-{(i * .37) % 5:.2f}s'
    if m["kind"] == "core":
        o.append(f'<g transform="translate({x:.0f},{y:.0f})"><circle class="r" r="34" fill="none" stroke="#00ff41" stroke-width="2"/><circle r="28" fill="#0d1117" stroke="#00ff41" stroke-width="2.5" filter="url(#g)"/><text y="5" text-anchor="middle" font-size="14" font-weight="700" fill="#00ff41">{esc(label(k))}</text></g>')
    elif m["kind"] == "cat":
        o.append(f'<g transform="translate({x:.0f},{y:.0f})"><g class="n" style="{dl}"><circle r="17" fill="#0d1117" stroke="{m["color"]}" stroke-width="2.5" filter="url(#g)"/><circle r="6" fill="{m["color"]}"/><text y="-26" text-anchor="middle" font-size="13" font-weight="700" fill="{m["color"]}">{esc(label(k))}</text></g></g>')
    else:
        o.append(f'<g transform="translate({x:.0f},{y:.0f})"><g class="n" style="{dl}"><circle r="5" fill="{m["color"]}" filter="url(#g)"/><text y="-11" text-anchor="middle" font-size="10.5" fill="#c9d1d9">{esc(label(k))}</text></g></g>')
o.append(f'<rect width="{W}" height="{H}" fill="url(#v)"/><text x="18" y="{H-16}" font-size="11" fill="#00ff41" opacity=".7">$ ./graph --nodes {G.number_of_nodes()} --edges {G.number_of_edges()}</text></svg>')
open("assets/skills-graph.svg", "w", encoding="utf-8").write("\n".join(o))

data = dict(nodes=[dict(id=k, label=label(k), **{a: b for a, b in meta[k].items() if a != "label"}) for k in G],
            links=[dict(source=u, target=v, cross=bool(d.get("cross"))) for u, v, d in G.edges(data=True)],
            cats={x["id"]: x["label"] for x in cfg["categories"]})
html = open("template.html", encoding="utf-8").read().replace("__DATA__", json.dumps(data))
open("docs/index.html", "w", encoding="utf-8").write(html)
print("built", G.number_of_nodes(), "nodes")
