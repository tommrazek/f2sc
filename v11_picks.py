"""Path B piece E: the picks and per-feature source properties the converter read from cadmpeg's
v10 arenas, taken from upstream's CADIR v11 `design` (and the native records it still writes).

What the converter reads, and where it comes from here:

- **Picked bodies, faces and edges** (v10: `historical` selections whose ids end in the B-rep slot,
  plus `feature_input_topologies` for their geometry). v11 types each pick as `{native, resolved,
  target, witness}`; `resolved` names B-rep records (`...entity#<slot>`). Where upstream leaves a
  pick unresolved (`resolved` empty: mostly fillet seeds, some hole and profile picks), the pick is
  matched against the state before the feature, read-only through `ledger.State`:
    1. `native-slot`: the feature's native scope lists its input entities with the decoder's own
       slot and the same witness; a slot whose witness equals the pick's, and that exists with
       matching geometry in the state before the feature, is taken.
    2. `state-match`: otherwise, the one record of that kind in the state before the feature whose
       geometry matches the witness (edges: both ends and the interior point; faces: the surface).
    0. `operand` (picks with no witness, and witnessed picks the steps above miss): the native
       operand records the pick names, as the decoder read them: an edge operand's resolved slot,
       an entity selection's face slots, a face operand's candidate faces, the body owning a body
       operand's candidate faces; operand groups expand to their members. The entity must be in
       the state before the feature and unique.
  A Hole whose start pick upstream resolves to a face that does not hold the hole's position takes
  the one planar input face of its scope that does (`hole-start-plane`).
  Picks are unique per (role, kind, slot).
  More than one candidate, or none, leaves the pick unresolved (the converter imports or gaps).
  Each fallback is recorded in `FALLBACKS` (feature, kind, how) so the cases can go upstream.
- **`source_properties`** recovered from native records: `reference:N` (the scope's reference
  members: joints and screw placement read `reference:0`), `hole:*` (hole extent controls),
  `parameter:<name>` (the feature's parameter expressions), `edge_midpoints` (the interior points
  of the picked edges, group order), and for Extrudes from body faces `historical_face_sketch`,
  `historical_face_profiles`, `historical_face_offset` and `extrude_to_distance` (simplified port
  of the fork decoder's `resolve_historical_faces_to_sketch`; see `_face_sketch`).
- **Circular pattern axes** upstream leaves unread (the fork-only 166/167-byte two-seed form):
  `pattern_axis` returns upstream's typed axis when it is read, else `fusion_raw`'s raw axis when
  a `fusion_raw.Raw` is given, else None with a gap note. The fallback goes away once piece R's
  upstream PR lands.

Entry points for D1 (`v11_ops.py`): `resolve(ir)` -> `{feature id: FeaturePicks}`;
`historical(kind, fid, slots)` and `state_id(fid)` build v10-shaped selections that agree with the
topology records `resolve` returns; `pattern_axis(ir, fid, raw)`. Nothing here is wired into the
conversion (step F does that).
"""
from __future__ import annotations

import json
import math
import re

import ledger
import v11_sketch

TOL = 1e-6  # relative, on mm coordinates
ATOL = 1e-4  # mm

#: fallback cases seen by the last `resolve` call: (feature id, pick kind, how)
FALLBACKS: list[tuple[str, str, str]] = []


# ---------- ids the converter joins on ----------
def state_id(fid: str) -> str:
    return f"f3d:history-input:state#{fid}"


def entity_id(kind: str, fid: str, slot: int) -> str:
    """A v10-shaped historical id: the converter reads the slot as the text after the last ':'."""
    return f"f3d:history-input:{kind}#{fid}:{slot}"


def historical(kind: str, fid: str, slots) -> dict:
    """A v10 `historical` selection of `slots` (edges, faces or bodies) for feature `fid`."""
    key = {"edge": "edges", "face": "faces", "body": "bodies"}[kind]
    return {"kind": "historical", "value": {key: [entity_id(kind, fid, s) for s in slots], "state": state_id(fid)}}


def _slot_of(rid: str):
    m = re.search(r"#(\d+)$", rid or "")
    return int(m.group(1)) if m else None


# ---------- picks in a v11 definition ----------
def pick_sites(defn, path=()):
    """Every typed pick in a v11 definition, in definition order: (role path, pick)."""
    if isinstance(defn, dict):
        inner = defn.get("resolved")
        if isinstance(inner, list) and inner and all(isinstance(x, dict) and ("target" in x or "witness" in x) for x in inner):
            # a pick list under `resolved` (`{excluded, resolved: [pick, ...]}`): its picks
            for x in inner:
                yield from pick_sites(x, path)
            return
        if "witness" in defn or ("resolved" in defn and isinstance(defn.get("resolved"), list)) \
                or ("target" in defn and isinstance(defn.get("native"), dict) and defn["native"].get("codec")):
            yield "/".join(p for p in path if p not in ("value", "kind")), defn
            return
        for k, v in defn.items():
            yield from pick_sites(v, path + (k,))
    elif isinstance(defn, list):
        for v in defn:
            yield from pick_sites(v, path)


def _pick_kind(role: str, pick: dict) -> str | None:
    ks = {r.get("kind") for r in pick.get("resolved") or [] if isinstance(r, dict)}
    if len(ks) == 1:
        return ks.pop()
    w = pick.get("witness") or {}
    if "endpoints" in w:
        return "edge"
    if "surface" in w:
        return "face"
    if role.endswith("bodies/picks") or role.endswith("targets/picks") or role.endswith("tools/picks") \
            or role.endswith("target/picks"):
        return "body"
    if "edges" in role:
        return "edge"
    if "face" in role or role.endswith("start/picks") or role.endswith("profile/picks"):
        return "face"
    return None


# ---------- geometry ----------
def _v(d):
    return [d.get("x", 0.0), d.get("y", 0.0), d.get("z", 0.0)] if isinstance(d, dict) else list(d)


def _close(a, b, tol=ATOL):
    return a is not None and b is not None and all(abs(x - y) <= tol + TOL * max(abs(x), abs(y)) for x, y in zip(a, b))


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _curve_at(g, t):
    try:
        return _curve_at_(g, t)
    except (KeyError, TypeError):
        return None


def _curve_at_(g, t):
    k = g.get("kind")
    if k == "line":
        o, d = _v(g["origin"]), _v(g["direction"])
        return [o[i] + t * d[i] for i in range(3)]
    if k in ("circle", "ellipse"):
        c, ax, x = _v(g["center"]), _v(g["axis"]), _v(g["ref_direction"])
        y = _cross(ax, x)
        ra = g.get("radius") or g.get("major_radius")
        rb = g.get("radius") or g.get("minor_radius")
        if ra is None:
            return None
        return [c[i] + ra * math.cos(t) * x[i] + rb * math.sin(t) * y[i] for i in range(3)]
    return None


def _tangent_at(g, t):
    try:
        return _tangent_at_(g, t)
    except (KeyError, TypeError):
        return None


def _tangent_at_(g, t):
    k = g.get("kind")
    if k == "line":
        return _v(g["direction"])
    if k in ("circle", "ellipse"):
        ax, x = _v(g["axis"]), _v(g["ref_direction"])
        y = _cross(ax, x)
        return [-math.sin(t) * x[i] + math.cos(t) * y[i] for i in range(3)]
    return None


class View:
    """Read-only lookups on a `ledger.State` (the state before one feature)."""

    def __init__(self, state: "ledger.State"):
        self.s = state
        self.a = state.a
        self._edge_faces = None
        self._face_body = None

    def by_slot(self, arena, slot, doc):
        if not hasattr(self, "_slots"):
            self._slots = {}
        if arena not in self._slots:
            idx = {}
            for rid in self.a[arena]:
                k = (ledger._doc(rid), _slot_of(rid))
                idx[k] = None if k in idx else rid  # a slot in two B-rep histories: ambiguous
            self._slots[arena] = idx
        return self._slots[arena].get((doc, slot))

    def face_of(self, rid, doc):
        """A face named by a native candidate id (any B-rep naming), in this state."""
        if rid in self.a["faces"]:
            return rid
        if "/brep:entity#" in rid:
            return None  # names a B-rep history this state does not hold that face in
        return self.by_slot("faces", _slot_of(rid), doc)

    def point(self, vid):
        p = (self.a["points"].get((self.a["vertices"].get(vid) or {}).get("point")) or {}).get("position")
        return _v(p) if p else None

    def edge(self, eid):
        """v10-shaped edge geometry (without faces)."""
        e = self.a["edges"].get(eid) or {}
        car = e.get("carrier") or {}
        g = ledger._geom(self.a["curves"].get(car.get("curve")))
        ends = e.get("ends") or {}
        s, t = self.point(ends.get("start")), self.point(ends.get("end"))
        rng = car.get("param_range")
        mid = tan = None
        if rng and len(rng) == 2:
            tm = (rng[0] + rng[1]) / 2
            mid, tan = _curve_at(g, tm), _tangent_at(g, tm)
        return {"curve": g, "range": rng, "start": s, "end": t, "interior": mid, "tangent": tan}

    def edge_faces(self):
        if self._edge_faces is None:
            ef = {}
            for f in self.a["faces"].values():
                for lid in (f.get("loops") or {}).get("loops") or []:
                    for cid in ((self.a["loops"].get(lid) or {}).get("boundary") or {}).get("coedges") or []:
                        eid = (self.a["coedges"].get(cid) or {}).get("edge")
                        if eid:
                            ef.setdefault(eid, [])
                            if f["id"] not in ef[eid]:
                                ef[eid].append(f["id"])
            self._edge_faces = ef
        return self._edge_faces

    def face_edges(self, fid):
        f = self.a["faces"].get(fid) or {}
        out = []
        for lid in (f.get("loops") or {}).get("loops") or []:
            for cid in ((self.a["loops"].get(lid) or {}).get("boundary") or {}).get("coedges") or []:
                eid = (self.a["coedges"].get(cid) or {}).get("edge")
                if eid and eid not in out:
                    out.append(eid)
        return out

    def face_body(self, fid):
        if self._face_body is None:
            sb = {}
            for r in self.a["regions"].values():
                for sh in r.get("shells") or []:
                    sb[sh] = r.get("body")
            self._face_body = {f["id"]: sb.get(f.get("shell")) for f in self.a["faces"].values()}
        return self._face_body.get(fid)

    def surface(self, fid):
        f = self.a["faces"].get(fid) or {}
        g = dict(ledger._geom(self.a["surfaces"].get(f.get("surface"))))
        if "ref_direction" in g and "u_axis" not in g:
            g["u_axis"] = g.pop("ref_direction")
        return g, f.get("sense") == "reversed"

    # -- witness matching --
    def edge_matches(self, eid, w):
        e = self.edge(eid)
        ends = [_v(p) for p in w.get("endpoints") or []]
        if len(ends) == 2:
            if not ((_close(e["start"], ends[0]) and _close(e["end"], ends[1]))
                    or (_close(e["start"], ends[1]) and _close(e["end"], ends[0]))):
                return False
        elif ends:
            return False
        if w.get("point") and e["interior"] is not None and not _close(e["interior"], _v(w["point"])):
            return False
        return bool(ends) or (w.get("point") is not None and e["interior"] is not None)

    def face_matches(self, fid, w):
        ws = w.get("surface") or {}
        if not ws:
            return False
        g, _ = self.surface(fid)
        if g.get("kind") != ws.get("kind"):
            return False
        if ws.get("kind") == "plane":
            n, wn = _v(g.get("normal") or {}), _v(ws["normal"])
            if not _close(n, wn, 1e-6):
                return False
            o, wo = _v(g.get("origin") or {}), _v(ws["origin"])
            return abs(sum((o[i] - wo[i]) * wn[i] for i in range(3))) <= ATOL
        for k in ("origin", "axis", "center", "radius", "normal", "apex"):
            if k in ws:
                a, b = g.get(k), ws[k]
                if isinstance(b, (int, float)):
                    if a is None or abs(a - b) > ATOL:
                        return False
                elif not _close(_v(a or {}), _v(b)):
                    return False
        return True

    def matches(self, kind, rid, w):
        return self.edge_matches(rid, w) if kind == "edge" else self.face_matches(rid, w) if kind == "face" else False


# ---------- native scopes ----------
def _native(ir):
    return (ir.get("native") or {}).get("f3d") or {}


def _scopes(ir):
    return {s["id"]: s for s in _native(ir).get("design_parameter_scopes") or [] if "id" in s}


def _scope_props(ir, scope) -> dict:
    """`reference:N`, `hole:*` and `parameter:<name>` of one native scope."""
    sp = {}
    for i, r in enumerate(scope.get("reference_members") or []):
        sp[f"reference:{i}"] = str(r)
    he = scope.get("hole_extent")
    if isinstance(he, dict):
        def val(x):
            return x.get("value") if isinstance(x, dict) else x
        for k, v10k in (("direction_control", "direction_control"), ("extent_control", "extent_control"),
                        ("leading_word", "extent_leading_word"), ("hole_type", "type")):
            if k in he and val(he[k]) is not None:
                sp[f"hole:{v10k}"] = str(val(he[k]))
        if "saved_non_distance_depth" in he and val(he["saved_non_distance_depth"]) is not None:
            sp["hole:saved_non_distance_depth_cm"] = _fmt(val(he["saved_non_distance_depth"]))
    return sp


def _parameter_props(ir) -> dict:
    """{scope record index: {parameter:<name>: expression}}."""
    n = _native(ir)
    prm = {p["record_index"]: p for p in n.get("design_parameters") or [] if "record_index" in p}
    out = {}
    for o in n.get("design_parameter_owners") or []:
        q = prm.get(o.get("parameter_record_index"))
        if q and q.get("name") and q.get("expression") is not None and o.get("scope_record_index") is not None:
            # record indices are per archive member: key by the member prefix too
            out.setdefault((ledger._doc(o.get("id", "")), o["scope_record_index"]), {})[f"parameter:{q['name']}"] = q["expression"]
    return out


def _fmt(x):
    return ledger._fmt(x)


# ---------- the resolver ----------
class FeaturePicks(dict):
    """{"picks": [{"role", "kind", "slot", "how"}], "source_properties": {...},
    "topology": v10 feature_input_topology or None}. `how`: design | native-slot | state-match |
    None (unresolved)."""

    def slots(self, kind):
        return [p["slot"] for p in self["picks"] if p["kind"] == kind and p["slot"] is not None]


def _states_before(ir, want):
    """Yield (feature id, View of the state before it) for the features in `want`, walking each
    evaluation chain back from the current geometry; `writers(fid)` gives body writers."""
    design, geometry = ir.get("design") or {}, ir.get("geometry") or {}
    found = ledger.chains(design)
    stated = {ledger._doc(e["id"]) for _, c in found for _, e in c}
    for doc, fid in ledger.last_body_features(design).items():
        if doc not in stated:
            found.append((fid, []))
    for current, chain in found:
        state = ledger.State(geometry)
        steps = [(current, None)] + chain
        pending = []  # (feature id, {body id: record ids}, writers dict to fill)
        for j, (fid, ev) in enumerate(steps):
            gone, left_normals = set(), []
            if ev is not None:
                d = ((ev.get("content") or {}).get("delta")) or {}
                changed = {r.get("value") for r in d.get("removed") or []}
                for recs in (d.get("records") or {}).values():
                    changed.update(r.get("id") for r in recs)
                # the delta names what steps[j-1] changed: it writes the pending bodies it touches
                writer = steps[j - 1][0]
                for _, reach, out in pending:
                    for b in list(reach):
                        if reach[b] & changed:
                            out[b] = writer
                            del reach[b]
                pending = [p for p in pending if p[1]]
                # faces steps[j-1] consumes: in the state before it, gone after it
                recs_ = (d.get("records") or {}).get("faces") or []
                gone = {r.get("id") for r in recs_ if r.get("id") not in state.a["faces"]}
                # faces it leaves new or changed: their planes' normals, read before rewinding
                left = [r.get("value") for r in d.get("removed") or [] if r.get("kind") == "face"]
                left += [r.get("id") for r in recs_ if r.get("id") in state.a["faces"]]
                vw_ = View(state)
                left_normals = []
                for fid_l in left:
                    g_, _ = vw_.surface(fid_l)
                    if g_.get("kind") == "plane" and g_.get("normal"):
                        left_normals.append(_v(g_["normal"]))
                state.apply(d)
            if j >= 1 and steps[j - 1][0] in want:
                fid_ = steps[j - 1][0]
                view = View(state)
                view.consumed_faces = gone
                view.left_normals = left_normals
                out, reach = {}, {}
                pending.append((fid_, reach, out))
                # the caller names the bodies whose writers it wants (reach is costly)
                yield fid_, view, (out, lambda bs, reach=reach, st=state: reach.update({b: st.reach(b) for b in bs}))
        # the earliest stated state is the state after its item: that item wrote what is left
        if steps:
            for _, reach, out in pending:
                for b in reach:
                    out.setdefault(b, steps[-1][0])


def resolve(ir: dict) -> dict:
    """{feature id: FeaturePicks} for every design feature with picks or recoverable properties."""
    FALLBACKS.clear()
    design = ir.get("design") or {}
    scopes = _scopes(ir)
    params = _parameter_props(ir)
    out = {}
    need_state = set()
    for f in design.get("features") or []:
        fid = f.get("id")
        fp = FeaturePicks(picks=[], source_properties={}, topology=None)
        scope = scopes.get(f.get("native_ref"))
        if scope:
            fp["source_properties"].update(_scope_props(ir, scope))
            fp["source_properties"].update(params.get((ledger._doc(scope["id"]), scope.get("record_index")), {}))
        for role, pick in pick_sites(f.get("definition")):
            kind = _pick_kind(role, pick)
            res = [r for r in pick.get("resolved") or [] if isinstance(r, dict)]
            if res:
                for r in res:
                    fp["picks"].append({"role": role, "kind": r.get("kind"), "slot": _slot_of(r.get("value")),
                                        "id": r.get("value"), "how": "design", "witness": pick.get("witness")})
            elif kind in ("edge", "face", "body") and (pick.get("witness") or _native_ints(pick)):
                # unresolved: matched later against the state before the feature
                fp["picks"].append({"role": role, "kind": kind, "slot": None, "id": None, "how": None,
                                    "witness": pick.get("witness"), "native": _native_ints(pick)})
                need_state.add(fid)
        if any(p["kind"] in ("edge", "face") for p in fp["picks"]):
            need_state.add(fid)
        fp["_scope"] = scope
        fp["_feature"] = f
        out[fid] = fp
    for fid, view, writers in _states_before(ir, need_state):
        _complete(ir, out[fid], fid, view, writers)
    for fid, fp in out.items():
        for p in fp["picks"]:
            if p["how"] is None:
                FALLBACKS.append((fid, p["kind"], "unresolved"))
        _edge_midpoints(fp)
        _face_extrude(ir, fp, fid)
        fp.pop("_scope", None)
        fp.pop("_feature", None)
        finish_topology(fp["topology"])
    return out


def _complete(ir, fp, fid, view, writers):
    doc = ledger._doc(fid)
    scope = fp.get("_scope") or {}
    natives = [e for st in scope.get("input_states") or [] for e in st.get("entities") or []]
    arena = {"edge": "edges", "face": "faces", "body": "bodies"}
    ops = _operands(ir)
    for p in fp["picks"]:
        if p["how"] is not None or p["kind"] not in arena:
            continue
        w = p["witness"] or {}
        if not w or p["kind"] == "body":
            # 0. no witness: the native operand records the pick names, read by the decoder
            hit = _operand_hit(ops, doc, p, view)
            if hit is None and p["kind"] == "face" and p["role"].endswith("profile/picks"):
                hit = _consumed_profile_face(ops, doc, p, view)
            if hit is not None:
                p.update(slot=_slot_of(hit), id=hit, how="operand")
                FALLBACKS.append((fid, p["kind"], "operand"))
            continue
        # 1. the scope's own slot with the same witness
        cands = {e.get("slot") for e in natives if e.get("entity") == p["kind"] and _same_witness(e.get("witness"), w)}
        cands.discard(None)
        hit = None
        if len(cands) == 1:
            rid = view.by_slot(arena[p["kind"]], next(iter(cands)), doc)
            if rid and view.matches(p["kind"], rid, w):
                hit, how = rid, "native-slot"
        if hit is None:
            # 2. the one record of that kind in the state before whose geometry matches
            m = [rid for rid in view.a[arena[p["kind"]]] if ledger._doc(rid) == doc and view.matches(p["kind"], rid, w)]
            if len(m) == 1:
                hit, how = m[0], "state-match"
        if hit is None and p.get("native"):
            # 3. the native operand records, as for a pick with no witness
            rid = _operand_hit(ops, doc, p, view)
            if rid and view.matches(p["kind"], rid, w):
                hit, how = rid, "operand"
        if hit is not None:
            p.update(slot=_slot_of(hit), id=hit, how=how)
            FALLBACKS.append((fid, p["kind"], how))
    _hole_start(fp, fid, view, scope, doc)
    _dedupe(fp)
    # geometry for every picked edge (midpoints) and the v10 topology of picked faces and edges
    for p in fp["picks"]:
        if p["kind"] == "edge" and p["id"] in view.a["edges"]:
            p["interior"] = view.edge(p["id"])["interior"]
    fp["topology"] = _topology(fid, fp, view, writers)
    fp["_view_faces"] = {p["id"]: view.surface(p["id"]) for p in fp["picks"]
                         if p["kind"] == "face" and p["id"] in view.a["faces"]}
    fp["_view_face_points"] = {p["id"]: [view.edge(e) for e in view.face_edges(p["id"])]
                               for p in fp["picks"] if p["kind"] == "face" and p["id"] in view.a["faces"]}


def _hole_start(fp, fid, view, scope, doc):
    """A Hole's start face must hold the hole's position. Upstream sometimes resolves the start
    pick to another face the scope lists (a concentric cylinder); then the one planar input face
    of the scope that holds the position, normal to the hole direction, is taken instead."""
    hc = scope.get("hole_construction") or {}
    if not hc.get("position") or not hc.get("direction"):
        return
    pos = [x * 10.0 for x in hc["position"]]
    d = hc["direction"]

    def holds(rid):
        g, _ = view.surface(rid)
        if g.get("kind") != "plane":
            return False
        n, o = _v(g["normal"]), _v(g["origin"])
        par = abs(abs(sum(n[i] * d[i] for i in range(3))) - 1) < 1e-6
        return par and abs(sum((pos[i] - o[i]) * n[i] for i in range(3))) <= ATOL
    for p in fp["picks"]:
        if p["kind"] != "face" or not p["role"].endswith("start/picks") or p["id"] not in view.a["faces"]:
            continue
        if holds(p["id"]):
            continue
        cands = {view.by_slot("faces", e.get("slot"), doc) for st in scope.get("input_states") or []
                 for e in st.get("entities") or [] if e.get("entity") == "face"} - {None}
        good = [c for c in cands if holds(c)]
        if len(good) == 1:
            p.update(slot=_slot_of(good[0]), id=good[0], how="hole-start-plane")
            FALLBACKS.append((fid, "face", "hole-start-plane"))


def _native_ints(pick) -> list[int]:
    v = ((pick.get("native") or {}).get("value")) or {}
    return [x for x in v.get("value") or [] if isinstance(x, int)] if v.get("kind") == "integers" else []


_OPS_CACHE: dict = {}


def _operands(ir):
    """{(doc, record index or byte offset): [(kind, payload)]} of the native operand records that
    name B-rep entities, with operand groups expanded to their members."""
    k = id(ir)
    if k in _OPS_CACHE:
        return _OPS_CACHE[k]
    n = _native(ir)
    rec = {}

    def add(r, kind, payload):
        d = ledger._doc(r.get("id", ""))
        for key in (r.get("record_index"), r.get("byte_offset")):
            if key is not None:
                rec.setdefault((d, key), []).append((kind, payload))
    for r in n.get("design_edge_operands") or []:
        if r.get("resolved_edge_slot") is not None:
            add(r, "edge", ("slot", r["resolved_edge_slot"]))
    for r in n.get("design_entity_selection_operands") or []:
        fs = {c.get("face_slot") for c in r.get("historical_face_candidates") or []} - {None}
        if fs:
            add(r, "face", ("slots", fs))
    for r in n.get("design_face_operands") or []:
        refs = r.get("recipe_references") or []
        if isinstance(refs, str):
            refs = json.loads(refs)
        sel = [x for x in refs if x.get("selector") == 6] or refs
        fs = {f for x in sel for f in x.get("candidate_faces") or []}
        if fs:
            add(r, "face", ("ids", fs))
    for r in n.get("design_body_recipe_operands") or []:
        fs = {f for x in r.get("references") or [] for f in x.get("candidate_faces") or []}
        if fs:
            add(r, "body", ("faces", fs))
    for g in n.get("design_construction_operand_groups") or []:
        d = ledger._doc(g.get("id", ""))
        mem = [x for m in g.get("members") or [] for x in rec.get((d, m), [])]
        if mem:
            for key in (g.get("record_index"), g.get("byte_offset")):
                rec.setdefault((d, key), []).extend(mem)
    _OPS_CACHE.clear()
    _OPS_CACHE[k] = rec
    return rec


def _operand_hit(ops, doc, p, view):
    """The one record of the pick's kind the operands name that exists in `view`, or None."""
    found = set()
    for ni in p.get("native") or []:
        for kind, (form, v) in ops.get((doc, ni), []):
            if kind != p["kind"] and not (p["kind"] == "body" and kind == "face"):
                continue
            if form == "slot" and kind == "edge":
                found.add(view.by_slot("edges", v, doc))
            elif form == "slots":
                found |= {view.by_slot("faces", x, doc) for x in v}
            elif form == "ids":
                found |= {view.face_of(x, doc) for x in v}
            elif form == "faces":
                found |= {view.face_body(view.face_of(x, doc)) for x in v}
    found.discard(None)
    if p["kind"] == "body":
        found = {x if x in view.a["bodies"] else view.face_body(x) for x in found} - {None}
    return next(iter(found)) if len(found) == 1 else None


def _consumed_profile_face(ops, doc, p, view):
    """A profile face operand that names several candidate faces (a bounded-face recipe lists
    the picked face with its neighbours): the one planar candidate the feature consumes (in the
    state before it, gone after it), narrowed if need be to the one parallel to a planar face the
    feature leaves new or changed. None unless exactly one."""
    cands = set()
    for ni in p.get("native") or []:
        for kind, (form, v) in ops.get((doc, ni), []):
            if kind == "face" and form == "ids":
                cands |= {view.face_of(x, doc) for x in v}
    cands.discard(None)
    gone = getattr(view, "consumed_faces", set())
    m = [f for f in cands if f in gone and view.surface(f)[0].get("kind") == "plane"]
    if len(m) > 1:
        # a boss cut away takes its sides too: the picked face is the one parallel to a face the
        # feature leaves (the floor of the cut, or the face the boss stood on)
        par = lambda f: any(abs(abs(sum(a * b for a, b in zip(_v(view.surface(f)[0]["normal"]), n))) - 1) < 1e-9
                            for n in getattr(view, "left_normals", []))
        m = [f for f in m if par(f)]
    return m[0] if len(m) == 1 else None


def _dedupe(fp):
    """One pick per (role, kind, slot): rule terms repeat seeds."""
    seen, out = set(), []
    for p in fp["picks"]:
        key = (p["role"], p["kind"], p["slot"])
        if p["slot"] is not None and key in seen:
            continue
        seen.add(key)
        out.append(p)
    fp["picks"] = out


def _same_witness(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def _P(v):
    return None if v is None else {"x": v[0], "y": v[1], "z": v[2]}


def _topology(fid, fp, view, writers):
    """The v10-shaped feature_input_topology: picked faces with their surface and owner, the
    edges of picked faces and picked edges with their geometry, and the owning bodies' writers.
    `body_writers` is filled lazily (the walk finds each writer further back)."""
    eid = lambda k, rid: entity_id(k, fid, _slot_of(rid))  # noqa: E731
    faces = [p["id"] for p in fp["picks"] if p["kind"] == "face" and p["id"] in view.a["faces"]]
    picked_bodies = [p["id"] for p in fp["picks"] if p["kind"] == "body" and p["id"] in view.a["bodies"]]
    edges = [p["id"] for p in fp["picks"] if p["kind"] == "edge" and p["id"] in view.a["edges"]]
    geo_edges = list(edges)
    for f in faces:
        for e in view.face_edges(f):
            if e not in geo_edges:
                geo_edges.append(e)
    ef = view.edge_faces() if geo_edges else {}
    t = {"id": state_id(fid), "input_of": fid, "faces": [eid("face", f) for f in faces],
         "edges": [eid("edge", e) for e in edges], "face_geometry": [], "face_owners": [], "edge_geometry": [],
         "bodies": [], "body_writers": []}
    bodies = list(dict.fromkeys(picked_bodies))
    for f in faces:
        g, rev = view.surface(f)
        t["face_geometry"].append({"face": eid("face", f), "surface": g, "reversed": rev})
        b = view.face_body(f)
        if b:
            t["face_owners"].append({"face": eid("face", f), "body": eid("body", b)})
            bodies.append(b)
    for e in geo_edges:
        x = view.edge(e)
        t["edge_geometry"].append({"edge": eid("edge", e), "carrier": {"curve": x["curve"], "range": x["range"]},
                                   "start": _P(x["start"]), "end": _P(x["end"]), "interior": _P(x["interior"]),
                                   "tangent": _P(x["tangent"]), "faces": [eid("face", f) for f in ef.get(e, [])],
                                   "supports": []})
        for f in ef.get(e, []):
            b = view.face_body(f)
            if b and b not in bodies and e in edges:
                bodies.append(b)
    for b in bodies:
        if eid("body", b) not in t["bodies"]:
            t["bodies"].append(eid("body", b))
    out, want = writers
    want([b for b in bodies if b not in out])
    t["_writers"] = (out, {b: eid("body", b) for b in bodies})
    return t


def finish_topology(t):
    """Fill `body_writers` once the walk is done (call after `resolve`)."""
    if not t or "_writers" not in t:
        return t
    writers, names = t.pop("_writers")
    t["body_writers"] = [{"body": names[b], "writer": writers[b]} for b in names if b in writers]
    return t


def _edge_midpoints(fp):
    pts, seen = [], set()
    for p in fp["picks"]:
        if p["kind"] != "edge" or (p["slot"] is not None and p["slot"] in seen):
            continue  # one point per edge, in first-pick order (rule terms repeat seeds)
        seen.add(p["slot"])
        q = p.get("interior") or ((p.get("witness") or {}).get("point") and _v(p["witness"]["point"]))
        if p["how"] is None and not p.get("witness"):
            continue  # a witness-less rule seed left unresolved: v10 had no point for it either
        if p["how"] is None or not q:
            return  # one edge without a point: none (the converter gaps on a short list anyway)
        pts.append(",".join(_fmt(x) for x in q))
    if pts:
        fp["source_properties"]["edge_midpoints"] = ";".join(pts)


# ---------- Extrude from body faces ----------
def _face_extrude(ir, fp, fid):
    """historical_face_sketch/profiles/offset and extrude_to_distance for an Extrude whose profile
    is body faces: the latest sketch parallel to the faces whose profile loops share the most
    vertices with the faces' boundary (projected along the sketch normal); offset is the face
    plane's distance along the sketch normal; to-distance the fixed along-distance scalar."""
    f = fp.get("_feature") or {}
    op = ((f.get("definition") or {}).get("operation")) or {}
    if op.get("kind") != "extrude":
        return
    faces = [p for p in fp["picks"] if p["kind"] == "face" and p["role"].endswith("profile/picks") and p["id"]]
    vf = fp.pop("_view_faces", {})
    vp = fp.pop("_view_face_points", {})
    scope = fp.get("_scope") or {}
    along = (((scope.get("fixed_extrude_parameters") or {}).get("along_distance") or {}).get("scalar") or {}).get("value")
    if not faces:
        return
    if along is not None:
        rev = bool((scope.get("extrude_prologue") or {}).get("direction_reversed"))
        fp["source_properties"]["extrude_to_distance"] = _fmt(along * 10.0 * (-1 if rev else 1))
    g0 = (vf.get(faces[0]["id"]) or ({}, False))[0]
    if g0.get("kind") != "plane":
        return
    fn, fo = _v(g0["normal"]), _v(g0["origin"])
    pts, circles = [], []
    for p in faces:
        for e in vp.get(p["id"], []):
            for q in (e["start"], e["end"]):
                if q is not None:
                    pts.append(q)
            if (e["curve"] or {}).get("kind") == "circle":
                circles.append((_v(e["curve"]["center"]), e["curve"]["radius"]))
    best = None
    idx = _profile_index(ir)
    ords = _feature_ordinals(ir)
    mine = ords.get(fid)
    for sk in reversed(_sketches(ir)):
        so = ords.get(sk.get("owner"))
        if mine is not None and so is not None and so > mine:
            continue  # a sketch made later in the timeline cannot be the source
        fr = ((sk.get("placement") or {}).get("frame")) or {}
        if not fr.get("normal") or not fr.get("origin"):
            continue
        n, o = _v(fr["normal"]), _v(fr["origin"])
        if abs(sum(n[i] * fn[i] for i in range(3))) < 0.98:
            continue
        off = sum((fo[i] - o[i]) * n[i] for i in range(3))
        proj = [[q[i] - off * n[i] for i in range(3)] for q in pts]
        hit, score = [], 0
        for k, loop in enumerate(idx.get(sk["id"]) or []):
            lp = loop
            pc = [([c[i] - off * n[i] for i in range(3)], r) for c, r in circles]
            s = sum(1 for a in lp if (isinstance(a, tuple) and any(_close(a[1], c, 1e-3) and abs(a[2] - r) <= 1e-3 for c, r in pc))
                    or (not isinstance(a, tuple) and any(_close(a, b, 1e-3) for b in proj)))
            if s and s == len(lp):
                hit.append(k)
                score += s
        if hit and (best is None or score > best[0]):
            best = (score, sk["id"], hit, off)
    if best:
        _, sid, hit, off = best
        sp = fp["source_properties"]
        sp["historical_face_sketch"] = sid
        sp["historical_face_profiles"] = ",".join(map(str, hit))
        if abs(off) > 1e-9:
            sp["historical_face_offset"] = _fmt(off)


_SK_CACHE: dict = {}
_ORD_CACHE: dict = {}


def _feature_ordinals(ir):
    """feature id -> timeline ordinal (piece A's rule)."""
    k = id(ir)
    if k not in _ORD_CACHE:
        import v11_features
        _ORD_CACHE.clear()
        _ORD_CACHE[k] = v11_features._ordinals(ir, (ir.get("design") or {}).get("features") or [])
    return _ORD_CACHE[k]


def _sketches(ir):
    k = id(ir)
    if k not in _SK_CACHE:
        _SK_CACHE.clear()
        _SK_CACHE[k] = v11_sketch.sketch_records(ir)
    return _SK_CACHE[k]


def _profile_index(ir):
    """{sketch id: [loop vertex positions (world)]} from piece B's v10 sketch records."""
    ents = {e["id"]: e for e in v11_sketch.entity_records(ir)}
    out = {}
    for sk in _sketches(ir):
        fr = ((sk.get("placement") or {}).get("frame")) or {}
        if not fr.get("origin") or not fr.get("normal"):
            continue
        o, n = _v(fr["origin"]), _v(fr["normal"])
        x = _v(fr.get("x_axis") or fr.get("u_axis") or {})
        if not any(x):
            continue
        y = _cross(n, x)
        loops = []
        for prof in sk.get("profiles") or []:
            pts = []
            for use in (prof.get("entities") if isinstance(prof, dict) else prof) or []:
                eid = use.get("entity") if isinstance(use, dict) else use
                g = (ents.get(eid) or {}).get("geometry") or {}
                if not g.get("kind"):
                    continue
                if g["kind"] == "circle":  # no ends: stands for itself as (centre, radius)
                    c = g["center"]
                    pts.append(("circle", [o[i] + c["u"] * x[i] + c["v"] * y[i] for i in range(3)], g["radius"]))
                    continue
                for q in v11_sketch._endpoints(g) or []:
                    w = [o[i] + q[0] * x[i] + q[1] * y[i] for i in range(3)]
                    if not any(not isinstance(z, tuple) and _close(w, z) for z in pts):
                        pts.append(w)
            loops.append(pts)
        out[sk["id"]] = loops
    return out


# ---------- circular pattern axes ----------
def pattern_axis(ir: dict, fid: str, raw=None):
    """(axis {origin, dir} in mm, note). Upstream's typed axis when it is read; else the raw axis
    from `fusion_raw.Raw.circular_pattern` (fork PR #1's 166/167-byte two-seed form, until piece R
    lands upstream); else (None, gap note)."""
    f = next((x for x in (ir.get("design") or {}).get("features") or [] if x.get("id") == fid), None)
    if not f:
        return None, "no such feature"
    op = ((f.get("definition") or {}).get("operation")) or {}
    ax = _find_axis(op)
    if ax:
        return ax, "design"
    if raw is not None:
        scope = raw.scope_of(f)
        if scope:
            a, _, _ = raw.circular_pattern(scope)
            if a:
                return a, "raw (fork PR #1 form; retire after piece R)"
    return None, "circular pattern axis not read upstream (two-seed form, piece R)"


def _find_axis(op):
    lay = ((op.get("value") or {}).get("layout")) or {}
    s = json.dumps(lay)
    if '"circular"' not in s and '"axis"' not in s:
        return None
    def walk(o):
        if isinstance(o, dict):
            if "origin" in o and ("direction" in o or "dir" in o):
                d = _v(o.get("direction") or o.get("dir"))
                L = math.sqrt(sum(c * c for c in d))
                if L > 1e-12:
                    return {"origin": _v(o["origin"]), "dir": [c / L for c in d]}
            for v in o.values():
                r = walk(v)
                if r:
                    return r
        elif isinstance(o, list):
            for v in o:
                r = walk(v)
                if r:
                    return r
        return None
    return walk(lay)


def pattern_axes_unread(ir: dict) -> list[str]:
    """Circular pattern features whose axis upstream leaves unread."""
    out = []
    for f in (ir.get("design") or {}).get("features") or []:
        op = ((f.get("definition") or {}).get("operation")) or {}
        if op.get("kind") in ("pattern", "component_pattern") and '"circular"' in json.dumps(op) and not _find_axis(op):
            out.append(f["id"])
    return out
