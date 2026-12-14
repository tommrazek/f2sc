"""The body ledger rebuilt from CADIR v11 evaluations (upstream cadmpeg after #2787).

The converter's body ledger is, for each feature that changes bodies, the solid bodies of its
B-rep history after it ("slot:x,y,z" box centres), the slots it changes (affected) or deletes, and
the slots whose box is exact. cadmpeg's v10 model stated it in each feature's
`source_properties`; v11 states the history as `design.evaluations`: for each timeline item, the
state after it, as a delta (records that differ, records removed) from the state after the next
stated item, the latest one based on the current geometry. Walking each chain back from the
current geometry gives every stated state; comparing neighbouring states gives what each item
changed.

`rebuild(ir, features)` writes `body_centers`, `body_centers_exact`, `affected_bodies` and
`deleted_bodies` into each feature's `source_properties`, and `outputs`, for the features whose
state the document states (and for the item the current geometry is the state after). Features
with no stated state get nothing: the converter then treats them as it treats features cadmpeg
v10 gave no ledger.
"""

import json
import math
import re

ARENAS = ("bodies", "regions", "shells", "faces", "loops", "coedges", "edges", "vertices", "points",
          "curves", "surfaces")
KIND = {"body": "bodies", "region": "regions", "shell": "shells", "face": "faces", "loop": "loops",
        "coedge": "coedges", "edge": "edges", "vertex": "vertices", "point": "points", "curve": "curves",
        "surface": "surfaces"}
# Faces whose extent their boundary edges bound: a body made only of these, with edges the box
# below takes exactly, has an exact box.
BOUNDED_SURFACES = {"plane", "cylinder"}
EXACT_CURVES = {"line", "circle", "ellipse"}
FEATURE = re.compile(r'"(f3d:[^"]*(?:model:feature|design:timeline-item)#[^"]+)"')


def _geom(rec):
    g = (rec or {}).get("geometry") or {}
    if g.get("kind") == "solved" and isinstance(g.get("value"), dict):
        return g["value"]
    return g if g.get("kind") != "procedural" else {"kind": "procedural"}


def _slot(body_id):
    """(history key, slot) of a B-rep body id: `f3d:<member>@brep/<blob>.smbh/brep:entity#7` ->
    (`f3d:<member>@brep/<blob>.smbh/brep:entity`, 7)."""
    key, _, n = body_id.rpartition("#")
    return key, int(n) if n.isdigit() else None


class State:
    """One state of the geometry, changed in place from later to earlier."""

    def __init__(self, geometry):
        self.a = {k: {r["id"]: r for r in geometry.get(k) or [] if "id" in r} for k in ARENAS}
        self.regions_of = {}
        for r in self.a["regions"].values():
            self.regions_of.setdefault(r.get("body"), set()).add(r["id"])
        self.faces_of = {}
        for f in self.a["faces"].values():
            self.faces_of.setdefault(f.get("shell"), set()).add(f["id"])

    def _unindex(self, arena, rec):
        if arena == "regions":
            self.regions_of.get(rec.get("body"), set()).discard(rec["id"])
        elif arena == "faces":
            self.faces_of.get(rec.get("shell"), set()).discard(rec["id"])

    def _index(self, arena, rec):
        if arena == "regions":
            self.regions_of.setdefault(rec.get("body"), set()).add(rec["id"])
        elif arena == "faces":
            self.faces_of.setdefault(rec.get("shell"), set()).add(rec["id"])

    def apply(self, delta):
        """The earlier state: `delta` holds the records that differ in it and the ids it lacks."""
        for r in delta.get("removed") or []:
            arena = KIND.get(r.get("kind"))
            old = self.a.get(arena, {}).pop(r.get("value"), None) if arena else None
            if old:
                self._unindex(arena, old)
        for arena, recs in (delta.get("records") or {}).items():
            if arena not in self.a:
                continue
            for rec in recs:
                old = self.a[arena].get(rec.get("id"))
                if old:
                    self._unindex(arena, old)
                self.a[arena][rec["id"]] = rec
                self._index(arena, rec)

    def solid_bodies(self):
        return [b for b in self.a["bodies"].values() if b.get("kind") in (None, "solid")]

    def reach(self, body_id):
        """The ids of the records of a body (its topology, points and carriers)."""
        out = {body_id}
        for rid in self.regions_of.get(body_id, ()):
            out.add(rid)
            for sid in (self.a["regions"].get(rid) or {}).get("shells") or []:
                out.add(sid)
                for fid in self.faces_of.get(sid, ()):
                    out.add(fid)
                    f = self.a["faces"].get(fid) or {}
                    if f.get("surface"):
                        out.add(f["surface"])
                    for lid in (f.get("loops") or {}).get("loops") or []:
                        out.add(lid)
                        for cid in ((self.a["loops"].get(lid) or {}).get("boundary") or {}).get("coedges") or []:
                            out.add(cid)
                            eid = (self.a["coedges"].get(cid) or {}).get("edge")
                            e = self.a["edges"].get(eid)
                            if not e:
                                continue
                            out.add(eid)
                            if (e.get("carrier") or {}).get("curve"):
                                out.add(e["carrier"]["curve"])
                            # v11 keeps the ends under `ends`; ir_compat moves them beside the fields
                            for vid in (e.get("ends") or {"start": e.get("start"), "end": e.get("end")}).values():
                                if not vid:
                                    continue
                                out.add(vid)
                                p = (self.a["vertices"].get(vid) or {}).get("point")
                                if p:
                                    out.add(p)
        return out

    def box(self, ids):
        """The box of the records `ids` reach and whether it is exact."""
        lo, hi = [math.inf] * 3, [-math.inf] * 3
        exact = True

        def add(p):
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
        for i in ids:
            pt = self.a["points"].get(i)
            if pt:
                q = pt.get("position") or {}
                add((q.get("x", 0.0), q.get("y", 0.0), q.get("z", 0.0)))
                continue
            s = self.a["surfaces"].get(i)
            if s and _geom(s).get("kind") not in BOUNDED_SURFACES:
                exact = False
            e = self.a["edges"].get(i)
            if e:
                car = e.get("carrier") or {}
                g = _geom(self.a["curves"].get(car.get("curve")))
                k = g.get("kind")
                if k == "degenerate":
                    return None, False  # a collapsed edge (an apex): cadmpeg v10 gave no centre either
                if k in ("circle", "ellipse"):
                    for p in _conic_extremes(g, car.get("param_range")):
                        add(p)
                elif k != "line":
                    exact = False
        if lo[0] == math.inf:
            return None, False
        return (lo, hi), exact


def _v(d):
    return [d.get("x", 0.0), d.get("y", 0.0), d.get("z", 0.0)]


def _conic_extremes(g, rng):
    """The points of a circle or ellipse arc where a coordinate is extreme, and its ends."""
    c = _v(g.get("center") or {})
    z = _v(g.get("axis") or g.get("normal") or {})
    x = _v(g.get("ref_direction") or g.get("major_direction") or g.get("x_axis") or {})
    y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]]
    ra = g.get("radius") or g.get("major_radius") or 0.0
    rb = g.get("radius") or g.get("minor_radius") or 0.0
    t0, t1 = rng if rng and len(rng) == 2 else (0.0, 2 * math.pi)
    ts = [t0, t1]
    for k in range(3):
        base = math.atan2(rb * y[k], ra * x[k])
        for t in (base, base + math.pi):
            # every turn of t that falls in [t0, t1]
            n = math.ceil((t0 - t) / (2 * math.pi))
            t += 2 * math.pi * n
            while t <= t1 + 1e-12:
                ts.append(t)
                t += 2 * math.pi
    return [tuple(c[k] + ra * math.cos(t) * x[k] + rb * math.sin(t) * y[k] for k in range(3)) for t in ts]


PRESENTATION = ("color", "visible", "name", "opacity", "material", "appearance")


def _bare(rec):
    return {k: v for k, v in rec.items() if k not in PRESENTATION}


def _near(a, b, tol=1e-6):
    if a is None or b is None:
        return a is b
    return all(abs(p - q) <= tol for p, q in zip(a, b))


def _shares_plane(a, b, tol=1e-6):
    """Do boxes `a` and `b` start or end at one coordinate along some axis?"""
    if a is None or b is None:
        return False
    return any(abs(a[j][i] - b[k][i]) <= tol for i in range(3) for j in (0, 1) for k in (0, 1))


def _fmt(x):
    r = repr(float(x))
    return r[:-2] if r.endswith(".0") else r


def _doc(record_id):
    """The archive member prefix of a record id (`f3d:<member>@`), or "" for the root design."""
    head = record_id.split("#", 1)[0]
    return head.split("@", 1)[0] + "@" if "@" in head else ""


def _measure(state, scope=None):
    """{history key: {slot: (centre or None, exact, record ids, solid, box)}} of the bodies of `state`;
    a centre for the solid bodies only."""
    out = {}
    for b in state.a["bodies"].values():
        key, slot = _slot(b["id"])
        if slot is None or (scope is not None and not scope(key)):
            continue
        ids = state.reach(b["id"])
        solid = b.get("kind") in (None, "solid")
        centre, exact, box = None, False, None
        if solid:
            box, exact = state.box(ids)
            if box is not None:
                centre = tuple((box[0][i] + box[1][i]) / 2 for i in range(3))
        out.setdefault(key, {})[slot] = (centre, exact, ids, solid, box)
    return out


def chains(design):
    """Each evaluation chain, latest first: [(feature id, evaluation)], and the feature the
    current state is the state after (or None)."""
    evs = {e["id"]: e for e in design.get("evaluations") or []}
    later_of = {}  # evaluation id -> the evaluation based on it is earlier
    heads = []
    for e in evs.values():
        base = (e.get("content") or {}).get("base") or {}
        if base.get("kind") == "evaluation" and base.get("value") in evs:
            later_of[base["value"]] = e["id"]
        else:
            heads.append(e)
    out = []
    for h in heads:
        base = (h.get("content") or {}).get("base") or {}
        m = FEATURE.search(json.dumps(base.get("value"))) if base.get("kind") == "current" else None
        chain, e, seen = [], h, set()
        while e and e["id"] not in seen:
            seen.add(e["id"])
            m_ = FEATURE.search(json.dumps(e.get("of")))
            chain.append((m_.group(1) if m_ else None, e))
            e = evs.get(later_of.get(e["id"]))
        out.append((m.group(1) if m else None, chain))
    return out


def rebuild(ir, features, last_feature=None, made=None, owned=None):
    """Write the ledger of `features` (legacy feature records, by id) from `ir`'s evaluations.
    `owned` maps a component (product definition) id to the history keys of its bodies: it
    settles which history a feature works on when its delta changes several alike.
    Returns the number of features given a ledger."""
    design, geometry = ir.get("design") or {}, ir.get("geometry") or {}
    by_id = {f.get("id"): f for f in features}
    final_ids = {b["id"] for b in geometry.get("bodies") or []}
    done = 0
    found = chains(design)
    # A document that states no evaluation has one body item at most: the current state is the
    # state after its last item that makes bodies.
    stated = {_doc(e["id"]) for _, c in found for _, e in c}
    for doc, fid in (last_body_features(design) if last_feature is None else {"": last_feature}).items():
        if doc not in stated:
            found.append((fid, []))
    for current_feature, chain in found:
        state = State(geometry)
        # Latest first: the current state (after `current_feature`), then each evaluation.
        steps = [(current_feature, None)] + chain
        # The document the chain belongs to: an archive member's records are `f3d:<member>@...`,
        # the root design's carry no prefix. Only its bodies are measured.
        docs = {_doc(e["id"]) for _, e in chain} or {_doc(current_feature or "")}
        scope = lambda key: _doc(key) in docs  # noqa: E731
        later = None  # (feature id, measures of the state after it)
        for fid, ev in steps:
            changed = None
            if ev is not None:
                # The delta that takes the later state back to this one names every record the
                # later item changed: those it replaces and those this state lacks.
                d = ((ev.get("content") or {}).get("delta")) or {}
                named = {r.get("value") for r in d.get("removed") or []}
                changed = set(named)
                attr = set()
                for arena, recs in (d.get("records") or {}).items():
                    # A delta can restate a record unchanged (a neighbouring body the later item
                    # leaves alone): only records that differ count as changed, as in cadmpeg v10.
                    # A body record that differs only in presentation (colour, visibility: the
                    # current geometry states them, evaluations do not) changes no shape.
                    known = state.a.get(arena, {})
                    for r in recs:
                        named.add(r.get("id"))
                        k = known.get(r.get("id"))
                        if k == r:
                            continue
                        changed.add(r.get("id"))
                        if arena == "bodies" and k is not None and _bare(k) == _bare(r):
                            attr.add(r.get("id"))
                changed = (changed, named, attr)
                state.apply(d)
            meas = _measure(state, scope)
            if later is not None:
                _write(by_id.get(later[0]), later[1], meas, changed, final_ids, made, owned)
                done += later[0] in by_id
            later = (fid, meas)
        if later is not None:
            # the earliest stated state: no state before it is stated
            _write(by_id.get(later[0]), later[1], None, None, final_ids, made, owned)
            done += later[0] in by_id
    return done


def _write(f, after, before, changed, final_ids, made=None, owned=None):
    """`f`'s ledger from the measures of the state after it and before it, and the record ids
    that differ between them (`before` None: the state before it is not stated)."""
    if not f or not after:
        return
    touched = {}  # bodies of any kind the feature makes or changes
    shaped = {}  # of those, the ones whose shape changed (not only their presentation)
    listed = {}  # bodies the delta names at all (cadmpeg v10's outputs)
    moved = {}  # bodies it changes whose centre moves
    gone = {}
    changed, named, attr = changed or (set(), set(), set())
    deletes = any(set((before or {}).get(k, {})) - set(after.get(k, {})) for k in (before or {}))
    for key, bodies in after.items():
        prev = (before or {}).get(key, {})
        for slot, (_, _, ids, _, _) in bodies.items():
            if before is None:
                continue
            if slot not in prev:
                for m in (touched, shaped, listed):
                    m.setdefault(key, set()).add(slot)
                continue
            both = ids | prev[slot][2]
            # cadmpeg v10 listed a body whose records the delta restates, unless it restates
            # only the body record itself (a neighbour of the bodies the item makes)
            hit = both & changed or (both & named) - {f"{key}#{slot}"}
            if hit and not hit - attr and deletes:
                # only its presentation differs where the item removes bodies (a Remove shows the
                # rest): cadmpeg v10 did not list it
                hit = None
            if hit:
                touched.setdefault(key, set()).add(slot)
                if hit - attr:
                    shaped.setdefault(key, set()).add(slot)
                if not _near(bodies[slot][0], prev[slot][0]):
                    moved.setdefault(key, set()).add(slot)
            if both & named:
                listed.setdefault(key, set()).add(slot)
    for key, bodies in (before or {}).items():
        lost = set(bodies) - set(after.get(key, {}))
        if lost:
            gone[key] = lost
    solid = lambda key, slot, m: m.get(key, {}).get(slot, (None, False, set(), False, None))[3]  # noqa: E731
    affected = {k: {s for s in v if solid(k, s, after)} for k, v in touched.items()}
    for k, v in gone.items():
        affected.setdefault(k, set()).update(s for s in v if solid(k, s, before))
    affected = {k: v for k, v in affected.items() if v}
    centred = {k: {s: v for s, v in b.items() if v[0] is not None} for k, b in after.items()}
    if before is None:
        # The earliest stated state: what came before it is not stated. A history's slots number
        # its bodies in the order they are made, so the feature is taken to make its newest
        # bodies: as many as `made` says its operation makes (new bodies from n profile picks),
        # else one.
        key = max((k for k in centred if centred[k]), key=lambda k: (len(centred[k]), k), default=None)
        if key is None:
            return
        n = (made(f.get("id")) if made else None) or 1
        newest = sorted(centred[key])
        if n == ALL:
            affected = touched = {key: set(newest)}
            n = 0
        # Profiles that meet make one body, so n picks make n bodies at most: of the newest n,
        # keep those that start or end where the newest one does (one sketch plane, one extent).
        if n:
            last = after[key][newest[-1]][4]
            take = [s for s in newest[-int(n):] if s == newest[-1] or _shares_plane(after[key][s][4], last)]
            affected = {key: set(take)}
            touched = affected
    elif affected:
        # the history the feature changes: the one with the most solid bodies whose shape it
        # changes (a body whose presentation alone differs belongs to another history)
        # (a body that was there and whose centre moves is surely changed; a body the earlier
        # state lacks may be one a feature without a stated state made)
        rank = lambda k: (len(affected[k] & shaped.get(k, set())), len(affected[k] & moved.get(k, set())),  # noqa: E731
                          len(affected[k]))
        key = max(affected, key=lambda k: (rank(k), k))
        best = [k for k in affected if rank(k) == rank(key)]
        if len(best) > 1:
            # several histories change alike: the one of the feature's own component
            mine = [k for k in best if k in (owned or {}).get(f.get("product_definition"), ())]
            if len(mine) == 1:
                key = mine[0]
        if len(best) > 1 and key not in (owned or {}).get(f.get("product_definition"), ()):
            # several histories change alike (bodies the earlier states lack): which one this
            # feature works on is not stated, so it gets no ledger (a gap, not a guess)
            return
    elif len([k for k in centred if centred[k]]) == 1:
        key = next(k for k in centred if centred[k])  # changes no solid (a surface, a move)
    else:
        return
    bodies = centred.get(key, {})
    sp = f.setdefault("source_properties", {})
    for k in ("body_centers", "body_centers_exact", "affected_bodies", "deleted_bodies", "body_centers_incomplete"):
        sp.pop(k, None)
    if bodies:
        sp["body_centers"] = ";".join(f"{s}:" + ",".join(_fmt(x) for x in bodies[s][0]) for s in sorted(bodies))
        ex = sorted(s for s in bodies if bodies[s][1])
        if ex:
            sp["body_centers_exact"] = ",".join(map(str, ex))
    if affected.get(key):
        sp["affected_bodies"] = ",".join(map(str, sorted(affected[key])))
    deleted = {s for s in gone.get(key, set()) if solid(key, s, before or {})}
    if deleted:
        sp["deleted_bodies"] = ",".join(map(str, sorted(deleted)))
    if before is not None:
        # the bodies of its history the delta names, and those of other histories it reshapes
        touched = {k: (listed.get(k, set()) | touched.get(k, set())) if k == key else shaped.get(k, set())
                   for k in set(listed) | set(touched)}
    f["outputs"] = sorted(f"{k}#{s}" for k, v in touched.items() for s in v if f"{k}#{s}" in final_ids)


def made_by(design):
    """feature id -> how many bodies its operation makes, where its typed operation says: a new
    body from each of n profile picks (extrude, revolve) makes n."""
    out = {}
    for f in design.get("features") or []:
        op = ((f.get("definition") or {}).get("operation")) or {}
        v = op.get("value") if isinstance(op.get("value"), dict) else {}
        boolean = (((v.get("output") or {}).get("boolean")) or {}).get("kind")
        picks = (((v.get("profile") or {}).get("picks")) or {}).get("value")
        if op.get("kind") in ("extrude", "revolve") and boolean == "new_body" and isinstance(picks, list):
            out[f.get("id")] = len(picks)
        elif op.get("kind") == "stored":
            out[f.get("id")] = ALL  # a Base Feature makes every body of its own history
    return out.get


ALL = float("inf")

BODY_OPS = {"extrude", "revolve", "primitive", "stored", "sweep", "loft", "coil", "emboss"}


def last_body_features(design):
    """{document prefix: the id of its last timeline item whose typed operation makes bodies}."""
    kind = {f.get("id"): (((f.get("definition") or {}).get("operation")) or {}).get("kind")
            for f in design.get("features") or []}
    out = {}
    for c in design.get("containers") or []:
        v = c.get("value") if isinstance(c.get("value"), dict) else {}
        for m in v.get("members") or []:
            fid = m.get("value") if isinstance(m, dict) else None
            if isinstance(fid, str) and kind.get(fid) in BODY_OPS:
                out[_doc(fid)] = fid
    return out
