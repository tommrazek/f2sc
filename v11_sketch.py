"""Path B, piece B: v10 sketch records from the CADIR v11 `design`.

`design.sketches` / `design.sketch_entities` -> v10 `sketches` / `sketch_entities`:

* sketch `name`: the owner feature's name (v11 keeps the name on the feature only);
* `placement`: `{kind: resolved, frame: {origin, normal, u_axis}}` from `plane.resolved`
  (`z_axis` -> normal, `x_axis` -> u_axis);
* entity `geometry`: `definition.value` for a free entity, `definition.value.solved` for a
  defined (projected / derived) one, in v10's shape (`arc` start/end -> start_angle/end_angle,
  `point` -> position, `nurbs` -> curve);
* the sketch origin point, which v11 leaves out of `sketch_entities` (one per sketch), is put
  back with v10's id (the id piece C maps `frame: origin` operands to). The converter skips a
  point at the origin when it draws, but constraints.py reads it as a constraint operand;
* `profiles`: v11 has no loop lists, so they are rebuilt exactly as the v10 fork decoder did
  (cadmpeg a1d303e765, `codec-f3d/src/design/geometry.rs`, `closed_sketch_profiles`): circles
  are one-entity loops; line/arc/open-NURBS curves are joined at endpoints within the document's
  linear tolerance; a component where every node has two curves is walked from its smallest id;
  a branched line/arc component drops duplicate and bridge curves and is traced face by face
  (half-edges ordered counterclockwise at each node), keeping the faces of positive area, each
  rotated to start at its smallest entity id; finally all loops are sorted by their first entity
  id. The same ids in both decoders make the order reproduce.

Entry points: `sketch_records(ir)` -> v10-shaped sketches, `entity_records(ir)` -> v10-shaped
entities, `profile_index(ir)` -> lookup for D1: `{sketch id: {frozenset(entity ids of a loop):
loop index}}`, and `region_profile_indices(index, sketch_id, region)` to turn a v11
`sketch_region` pick into loop indices. Not wired in yet (step F).
"""
from __future__ import annotations

import math
from collections import defaultdict

from v11_params import _origin_ids

TAU = 2 * math.pi
EPS_RAY = 1.0e-9
EPS_NESTED = 1.0e-10


# --- entities ---------------------------------------------------------------------------------

def v10_geometry(definition: dict) -> dict | None:
    """v11 `definition` -> v10 `geometry`."""
    d = definition or {}
    g = d.get("value") if d.get("kind") == "free" else (d.get("value") or {}).get("solved")
    if not isinstance(g, dict):
        return None
    k, v = g.get("kind"), g.get("value") or {}
    if k == "point":
        return {"kind": "point", "position": v}
    if k == "arc":
        return {"kind": "arc", "center": v.get("center"), "radius": v.get("radius"),
                "start_angle": v.get("start"), "end_angle": v.get("end")}
    if k == "nurbs":
        return {"kind": "nurbs", "curve": v}
    return {"kind": k, **v}


def entity_records(ir: dict) -> list[dict]:
    design = ir.get("design") or {}
    out = []
    for e in design.get("sketch_entities") or []:
        out.append({"id": e["id"], "sketch": e.get("sketch"), "native_ref": e.get("native_ref"),
                    "construction": bool(e.get("construction")), "endpoint_refs": [],
                    "geometry": v10_geometry(e.get("definition"))})
    for sk, pid in _origin_ids(ir).items():
        out.append({"id": pid, "sketch": sk, "native_ref": None, "construction": False, "endpoint_refs": [],
                    "geometry": {"kind": "point", "position": {"u": 0.0, "v": 0.0}}})
    out.sort(key=lambda e: e["id"])
    return out


# --- profiles (port of the v10 fork's closed_sketch_profiles) ----------------------------------

def _poles(cv):
    P = cv.get("poles")
    if isinstance(P, dict):
        pts = P.get("points", [])
        return [(q.get("point", q)["u"], q.get("point", q)["v"]) for q in pts], [q.get("weight", 1.0) for q in pts]
    return [(q["u"], q["v"]) for q in P], [1.0] * len(P)


def _nurbs_at(cv, t):
    p, U = cv["degree"], cv["knots"]
    pts, w = _poles(cv)
    n = len(pts) - 1
    k = p
    while k < n and U[k + 1] <= t:
        k += 1
    d = [(pts[j][0] * w[j], pts[j][1] * w[j], w[j]) for j in range(k - p, k + 1)]
    for r in range(1, p + 1):
        for j in range(p, r - 1, -1):
            i = j + k - p
            den = U[i + p - r + 1] - U[i]
            a = 0.0 if den == 0 else (t - U[i]) / den
            d[j] = tuple((1 - a) * x + a * y for x, y in zip(d[j - 1], d[j]))
    x, y, ww = d[p]
    return (x / ww, y / ww)


def _endpoints(g):
    k = g["kind"]
    if k == "line":
        return ((g["start"]["u"], g["start"]["v"]), (g["end"]["u"], g["end"]["v"]))
    if k == "arc":
        c, r = g["center"], g["radius"]
        return ((c["u"] + r * math.cos(g["start_angle"]), c["v"] + r * math.sin(g["start_angle"])),
                (c["u"] + r * math.cos(g["end_angle"]), c["v"] + r * math.sin(g["end_angle"])))
    if k == "nurbs" and not g["curve"].get("periodic"):
        cv = g["curve"]
        n = len(_poles(cv)[0])
        return (_nurbs_at(cv, cv["knots"][cv["degree"]]), _nurbs_at(cv, cv["knots"][n]))
    return None


def _tkey(x: float):
    """f64::total_cmp order for finite values (-0.0 before 0.0)."""
    return (x, math.copysign(1.0, x))


def _ray(h, edges):
    e = h // 2
    rev = h % 2 == 1
    g, (s, t) = edges[e][1], edges[e][2]
    if g["kind"] == "arc":
        ccw = (g["end_angle"] >= g["start_angle"]) != rev
        at = g["end_angle"] if rev else g["start_angle"]
        turn = 1.0 if ccw else -1.0
        return math.atan2(turn * math.cos(at), -turn * math.sin(at)), turn / g["radius"]
    a, b = (t, s) if rev else (s, t)
    return math.atan2(b[1] - a[1], b[0] - a[0]), 0.0


def _order_outgoing(hs, edges):
    hs.sort(key=lambda h: _tkey(_ray(h, edges)[0]))
    n = len(hs)

    def gap(i):
        return (_ray(hs[(i + 1) % n], edges)[0] - _ray(hs[i], edges)[0]) % TAU

    ge = next((i for i in range(n) if gap(i) > EPS_RAY), None)
    if ge is not None:
        hs[:] = hs[ge + 1:] + hs[:ge + 1]
    gs = 0
    for i in range(n):
        if i + 1 == n or gap(i) > EPS_RAY:
            hs[gs:i + 1] = sorted(hs[gs:i + 1], key=lambda h: (_tkey(_ray(h, edges)[1]), edges[h // 2][0], h))
            gs = i + 1


def _branched(component, edges, nodes, tol):
    out = defaultdict(list)
    for e in set(component):
        out[nodes[e][0]].append(2 * e)
        out[nodes[e][1]].append(2 * e + 1)
    for hs in out.values():
        _order_outgoing(hs, edges)
    nxt = {}
    for hs in out.values():
        n = len(hs)
        for i in range(n):
            nxt[hs[(i + 1) % n] ^ 1] = hs[i]
    starts = sorted([h for e in set(component) for h in (2 * e, 2 * e + 1)], key=lambda h: (edges[h // 2][0], h % 2))
    profiles, visited = [], set()
    for start in starts:
        if start in visited:
            continue
        cur, prof, area = start, [], 0.0
        while True:
            if cur in visited:
                if cur != start:
                    prof = []
                break
            visited.add(cur)
            e = cur // 2
            rev = cur % 2 == 1
            g, (s, t) = edges[e][1], edges[e][2]
            fr, to = (t, s) if rev else (s, t)
            if g["kind"] == "arc":
                dth = (g["start_angle"] - g["end_angle"]) if rev else (g["end_angle"] - g["start_angle"])
                r, c = g["radius"], g["center"]
                area += r * r * dth + c["u"] * (to[1] - fr[1]) - c["v"] * (to[0] - fr[0])
            else:
                area += fr[0] * to[1] - fr[1] * to[0]
            prof.append({"entity": edges[e][0], "reversed": rev})
            cur = nxt[cur]
        if prof and area > 2.0 * tol * tol:
            profiles.append(prof)
    return profiles


def _bridges(component, nodes):
    adj = defaultdict(list)
    for e in component:
        a, b = nodes[e]
        adj[a].append((b, e))
        adj[b].append((a, e))
    disc, low, parent, bridges, k = {}, {}, {}, set(), 0
    for e in component:
        root = nodes[e][0]
        if root in disc:
            continue
        disc[root] = low[root] = k
        k += 1
        stack = [[root, 0]]
        while stack:
            top = stack[-1]
            node = top[0]
            if top[1] < len(adj[node]):
                nx, ne = adj[node][top[1]]
                top[1] += 1
                if node in parent and parent[node][1] == ne:
                    continue
                if nx in disc:
                    low[node] = min(low[node], disc[nx])
                else:
                    parent[nx] = (node, ne)
                    disc[nx] = low[nx] = k
                    k += 1
                    stack.append([nx, 0])
            else:
                stack.pop()
                if node in parent:
                    p, pe = parent[node]
                    if low[node] > disc[p]:
                        bridges.add(pe)
                    low[p] = min(low[p], low[node])
    return [e for e in component if e not in bridges]


def _area2(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[i][1] * pts[(i + 1) % len(pts)][0] for i in range(len(pts)))


def _in_poly(pt, poly):
    inside, s = False, poly[-1]
    for e in poly:
        if (s[1] > pt[1]) != (e[1] > pt[1]) and pt[0] < s[0] + (pt[1] - s[1]) * (e[0] - s[0]) / (e[1] - s[1]):
            inside = not inside
        s = e
    return inside


def _tangent_nested(component, edges, nodes, adjacency, tol):
    junction = None
    for e in component:
        for nd in nodes[e]:
            deg = len(adjacency[nd])
            if deg not in (2, 4):
                return None
            if deg > 2:
                if junction is not None and junction != nd:
                    return None
                junction = nd
    if junction is None or len(adjacency[junction]) != 4:
        return None
    dirs = []
    for e in adjacency[junction]:
        s, t = edges[e][2]
        fr, to = (s, t) if nodes[e][0] == junction else (t, s)
        du, dv = to[0] - fr[0], to[1] - fr[1]
        ln = math.hypot(du, dv)
        if not math.isfinite(ln) or ln <= tol:
            return None
        dirs.append((du / ln, dv / ln))

    def same(a, b):
        return a[0] * b[0] + a[1] * b[1] > 1.0 - EPS_NESTED and abs(a[0] * b[1] - a[1] * b[0]) <= EPS_NESTED

    if any(sum(1 for j, o in enumerate(dirs) if j != i and same(d, o)) != 1 for i, d in enumerate(dirs)):
        return None
    cycles = []
    for first in [e for e in component if nodes[e][0] == junction]:
        used, cur, cyc = set(), junction, []
        while True:
            if not cyc:
                e = first
            else:
                cands = [x for x in component if x not in used and nodes[x][0] == cur]
                if not cands:
                    return None
                if len(cands) > 1:
                    cyc = []
                    break
                e = cands[0]
            if e in used:
                cyc = []
                break
            used.add(e)
            cyc.append(e)
            cur = nodes[e][1]
            if cur == junction:
                break
        if cyc and len(cyc) >= 3 and cyc not in cycles:
            cycles.append(cyc)
    if len(cycles) != 2 or set(cycles[0]) & set(cycles[1]) or len(cycles[0]) + len(cycles[1]) != len(component):
        return None
    pts = [[edges[e][2][0] for e in c] for c in cycles]
    areas = [_area2(p) * 0.5 for p in pts]
    if any(not math.isfinite(a) or abs(a) <= tol * tol for a in areas) or (areas[0] > 0) == (areas[1] > 0):
        return None

    def probe(c):
        for e in c:
            if junction in nodes[e]:
                continue
            s, t = edges[e][2]
            return ((s[0] + t[0]) * 0.5, (s[1] + t[1]) * 0.5)
        return None

    def contains(o, i):
        p = probe(cycles[i])
        return p is not None and _in_poly(p, pts[o])

    if abs(areas[0]) > abs(areas[1]) and contains(0, 1):
        outer = 0
    elif abs(areas[1]) > abs(areas[0]) and contains(1, 0):
        outer = 1
    else:
        return None
    prof = []
    for idx, positive in ((outer, True), (1 - outer, False)):
        rev = (areas[idx] > 0) != positive
        c = cycles[idx]
        for pos in range(len(c)):
            e = c[len(c) - 1 - pos] if rev else c[pos]
            prof.append({"entity": edges[e][0], "reversed": rev})
    by_id = {x[0]: x for x in edges}
    pp = []
    for u in prof:
        x = by_id.get(u["entity"])
        if x and x[1]["kind"] == "line":
            pp.append(x[2][1] if u["reversed"] else x[2][0])
    return prof if len(pp) == len(prof) and _area2(pp) * 0.5 > 2.0 * tol * tol else None


def _same_dup(ga, gb, tol):
    if ga["kind"] == "line" and gb["kind"] == "line":
        return True
    if ga["kind"] == "arc" and gb["kind"] == "arc":
        c1, c2 = ga["center"], gb["center"]
        if math.hypot(c1["u"] - c2["u"], c1["v"] - c2["v"]) > tol or abs(ga["radius"] - gb["radius"]) > tol:
            return False
        at = max(tol / max(ga["radius"], tol), 1e-9)
        s1, e1, s2, e2 = ga["start_angle"], ga["end_angle"], gb["start_angle"], gb["end_angle"]
        w1, w2 = e1 - s1, e2 - s2

        def ad(a, b):
            d = (a - b) % TAU
            return min(d, TAU - d)

        same_sweep = abs(abs(w1) - abs(w2)) <= at
        same_dir = (w1 > 0) == (w2 > 0) and ad(s1, s2) <= at and ad(e1, e2) <= at
        opp_dir = (w1 > 0) != (w2 > 0) and ad(s1, e2) <= at and ad(e1, s2) <= at
        return same_sweep and (same_dir or opp_dir)
    return False


def closed_profiles(entities: list[dict], tol: float) -> list[list[dict]]:
    """v10's `profiles` of one sketch from its v10-shaped entities (any order)."""
    if not (math.isfinite(tol) and tol > 0):
        return []
    profiles, edges = [], []
    for e in sorted(entities, key=lambda e: e["id"]):
        g = e.get("geometry")
        if e.get("construction") or not g:
            continue
        if g["kind"] == "circle":
            profiles.append([{"entity": e["id"], "reversed": False}])
        ends = _endpoints(g)
        if ends is not None:
            edges.append((e["id"], g, ends))
    if not edges:
        profiles.sort(key=lambda p: p[0]["entity"])
        return profiles
    pts = [p for _, _, ends in edges for p in ends]
    parent = list(range(len(pts)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    cells = defaultdict(list)
    for i, p in enumerate(pts):
        cu, cv = math.floor(p[0] / tol), math.floor(p[1] / tol)
        for du in (-1, 0, 1):
            for dv in (-1, 0, 1):
                for j in cells.get((cu + du, cv + dv), ()):
                    if math.hypot(p[0] - pts[j][0], p[1] - pts[j][1]) <= tol:
                        a, b = root(i), root(j)
                        if a != b:
                            parent[b] = a
        cells[(cu, cv)].append(i)
    nodes = [(root(2 * k), root(2 * k + 1)) for k in range(len(edges))]
    adjacency = defaultdict(list)
    for k, (a, b) in enumerate(nodes):
        adjacency[a].append(k)
        adjacency[b].append(k)
    # edges are already in id order, so sorting incident lists by id is sorting by index
    for v in adjacency.values():
        v.sort()
    visited = [False] * len(edges)
    for first in range(len(edges)):
        if visited[first]:
            continue
        component, pending, seen = [], [first], set()
        while pending:
            e = pending.pop()
            if e in seen:
                continue
            seen.add(e)
            component.append(e)
            for nd in nodes[e]:
                pending.extend(adjacency[nd])
        if any(len(adjacency[nd]) != 2 for e in component for nd in nodes[e]):
            if all(edges[e][1]["kind"] in ("line", "arc") for e in component):
                pruned = sorted(component)
                deduped, dup = [], {}
                for e in pruned:
                    pair = tuple(sorted(nodes[e]))
                    canon = next((o for o in deduped if tuple(sorted(nodes[o])) == pair
                                  and _same_dup(edges[e][1], edges[o][1], tol)), None)
                    if canon is not None:
                        dup.setdefault(edges[canon][0], []).append((edges[e][0], nodes[e][0] != nodes[canon][0]))
                    else:
                        deduped.append(e)
                pruned = deduped
                while True:
                    deg = defaultdict(int)
                    for e in pruned:
                        for nd in nodes[e]:
                            deg[nd] += 1
                    before = len(pruned)
                    pruned = [e for e in pruned if deg[nodes[e][0]] >= 2 and deg[nodes[e][1]] >= 2]
                    if len(pruned) == before:
                        break
                pruned = _bridges(pruned, nodes)
                bp = []
                for prof in _branched(pruned, edges, nodes, tol):
                    ids = [u["entity"] for u in prof]
                    if len(ids) == len(set(ids)):
                        bp.append(prof)
                if len(bp) > 1 and dup:
                    for canon_id, dups in dup.items():
                        sharing = [i for i, p in enumerate(bp) if any(u["entity"] == canon_id for u in p)]
                        if len(sharing) >= 2:
                            for di, (did, flip) in enumerate(dups):
                                if 1 + di < len(sharing):
                                    for u in bp[sharing[1 + di]]:
                                        if u["entity"] == canon_id:
                                            u["entity"] = did
                                            if flip:
                                                u["reversed"] = not u["reversed"]
                for i, p in enumerate(bp):
                    m = min(range(len(p)), key=lambda j: p[j]["entity"])
                    bp[i] = p[m:] + p[:m]
                bp.sort(key=lambda p: p[0]["entity"])
                if not bp and all(edges[e][1]["kind"] == "line" for e in component):
                    p = _tangent_nested(component, edges, nodes, adjacency, tol)
                    if p:
                        bp.append(p)
                profiles.extend(bp)
            for e in component:
                visited[e] = True
            continue
        component.sort()
        f = component[0]
        start, cur = nodes[f]
        prof = [{"entity": edges[f][0], "reversed": False}]
        visited[f] = True
        while cur != start:
            nx = next((e for e in adjacency[cur] if not visited[e]), None)
            if nx is None:
                prof = []
                break
            s, t = nodes[nx]
            rev = t == cur
            cur = s if rev else t
            visited[nx] = True
            prof.append({"entity": edges[nx][0], "reversed": rev})
        if prof and all(visited[e] for e in component):
            profiles.append(prof)
    profiles.sort(key=lambda p: p[0]["entity"])
    return profiles


# --- sketches ---------------------------------------------------------------------------------

def _tolerance(ir: dict) -> float:
    return float(((ir.get("tolerances") or {}).get("linear")) or 1e-5)


def sketch_records(ir: dict, entities: list[dict] | None = None) -> list[dict]:
    design = ir.get("design") or {}
    names = {f["id"]: f.get("name") for f in design.get("features") or []}
    ents = entity_records(ir) if entities is None else entities
    by_sketch = defaultdict(list)
    for e in ents:
        by_sketch[e["sketch"]].append(e)
    tol = _tolerance(ir)
    out = []
    for s in design.get("sketches") or []:
        r = (s.get("plane") or {}).get("resolved")
        pl = ({"kind": "resolved", "frame": {"origin": r.get("origin"), "normal": r.get("z_axis"), "u_axis": r.get("x_axis")}}
              if r else {"kind": "unresolved"})
        out.append({"id": s["id"], "name": names.get(s.get("owner")), "native_ref": s.get("native_ref"),
                    "placement": pl, "profiles": closed_profiles(by_sketch.get(s["id"], []), tol),
                    "owner": s.get("owner")})
    return out


def profile_index(ir: dict, sketches: list[dict] | None = None) -> dict[str, dict[frozenset, int]]:
    """For D1: sketch id -> {frozenset of a loop's entity ids: index into that sketch's profiles}."""
    out = {}
    for s in sketch_records(ir) if sketches is None else sketches:
        out[s["id"]] = {frozenset(u["entity"] for u in lp): i for i, lp in enumerate(s["profiles"])}
    return out


def region_profile_indices(index: dict, sketch_id: str, region: dict) -> dict:
    """A v11 `sketch_region` target (`{outer: [uses], holes: [[uses]]}`) -> v10 loop indices:
    `{outer: i | None, holes: [i | None, ...]}`. A ring matches the loop made of exactly its
    entities. A ring that uses fragments of curves (a region cut by a crossing curve) or that
    v10 never closed has no v10 loop: None, and D1 has to fall back (e.g. a point in the region).
    """
    table = index.get(sketch_id) or {}

    def ring(uses):
        if not uses or any(u.get("fragment") for u in uses):
            return None
        return table.get(frozenset(u["entity"] for u in uses))

    return {"outer": ring(region.get("outer")), "holes": [ring(h) for h in region.get("holes") or []]}
