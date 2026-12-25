"""Path B piece D1: v10 feature definitions from v11 typed operations.

`operation_records(ir)` -> `[{"id", "definition"}]`, one per design feature whose operation this
piece translates. `definition` has the v10 raw shape (`{"kind": "operation", "value": {"kind":
<v10 kind>, "value": {...}}}`) so `ir_compat._feature` flattens it exactly as it flattens a v10
definition. Joints (`joint`, the joint families of `unresolved`) are piece D2's and are left out.

What comes from where:
- parameter values (extents, sizes, angles): `design.parameters[].value` (mm, rad), as piece C reads
  them; `{kind: negated}` flips the sign, `{kind: diameter}` halves it where v10 kept a radius;
- sketch regions: piece B's `profile_index` / `region_profile_indices`. A region B has no loop for
  (a ring cut by a crossing curve, or one v11 marks with traversal directions) falls back to v10's
  `trimmed` region form: the boundary uses with their parameter ranges (the point-in-region form the
  converter already handles);
- picked faces, edges and bodies: piece E's `resolve` (B-rep slots, design or state-matched), as v10
  `historical` selections built with `v11_picks.historical`; bodies v11 resolves to final B-rep
  records stay `resolved` with the v10 operand-group id as `native` (v11 pick natives are that
  group's members, so the group is found by its member list);
- circular pattern axes: `v11_picks.pattern_axis`.
"""
from __future__ import annotations

import math
import re

import v11_params
import v11_picks
import v11_sketch

_MEMBER = re.compile(r"^(f3d:[^@/]+\.f3d@)")
_FRAG_TOL = 1e-9


# ---------- small helpers ----------
_RECORD_ARENAS = ("design_entity_selection_operands", "design_edge_operands", "design_edge_identity_operands")


def _prefix(native_id: str) -> str:
    return native_id.split(":design-", 1)[0]


def _named(sel) -> list[dict]:
    """The named picks of a v11 selection (`{at, picks: {kind: named, value: [...]}}`)."""
    if not isinstance(sel, dict):
        return []
    p = sel.get("picks")
    if isinstance(p, dict) and p.get("kind") == "named":
        return [x for x in p.get("value") or [] if isinstance(x, dict)]
    if isinstance(p, dict) and p.get("kind") == "rule":
        return [s for t in (p.get("value") or {}).get("terms") or [] for s in t.get("seeds") or []]
    return []


def _natives(picks) -> list[int]:
    out = []
    for p in picks:
        v = ((p.get("native") or {}).get("value") or {})
        if v.get("kind") == "integers":
            out += v.get("value") or []
    return out


def _xyz(v):
    return {"x": v.get("x", 0.0), "y": v.get("y", 0.0), "z": v.get("z", 0.0)} if isinstance(v, dict) else v


class _Ctx:
    def __init__(self, ir: dict, raw=None):
        self.ir = ir
        self.design = ir.get("design") or {}
        self.params = {p["id"]: (p.get("value") or {}).get("value") for p in self.design.get("parameters") or []}
        self.feats = {f["id"]: f for f in self.design.get("features") or []}
        self._picks = None
        self.raw = raw
        self._index = None
        self._entities = None
        nat = (ir.get("native") or {}).get("f3d") or {}
        # operand groups by (member list): v11 pick natives are the group's members
        # keyed by the record stream (a member's BulkStream) and the member list
        self.groups = {}
        self.group_rec = {}
        for g in nat.get("design_construction_operand_groups") or []:
            self.groups.setdefault((_prefix(g["id"]), tuple(g.get("members") or [])), g["id"])
            self.group_rec[g["id"]] = g
        # single records v10 named directly (an axis or edge operand): (stream, record index) -> id
        self.records = {}
        for arena in _RECORD_ARENAS:
            for r in nat.get(arena) or []:
                if r.get("record_index") is not None and r.get("id"):
                    self.records.setdefault((_prefix(r["id"]), r["record_index"]), r["id"])
        self.curve_sel = {(_prefix(r["id"]), r["record_index"]): r
                          for r in nat.get("design_profile_curve_selections") or [] if r.get("id")}
        self.cur = None
        self.exprs = None
        self.scopes = {s.get("id"): s for s in nat.get("design_parameter_scopes") or []}

    # lazy pieces
    @property
    def picks(self):
        if self._picks is None:
            self._picks = v11_picks.resolve(self.ir)
        return self._picks

    @property
    def index(self):
        if self._index is None:
            self._entities = {e["id"]: e for e in v11_sketch.entity_records(self.ir)}
            self._index = v11_sketch.profile_index(self.ir)
        return self._index

    def entity(self, eid):
        self.index  # noqa: B018 (loads entities)
        return self._entities.get(eid)

    def roles(self, fid) -> dict:
        """{f3d:role: value} of the parameters a feature owns (TaperAngle, AlongDistance, ...)."""
        if not hasattr(self, "_roles"):
            self._roles = {}
            for p in self.design.get("parameters") or []:
                o = p.get("owner") or {}
                r = (((p.get("source_settings") or {}).get("f3d:role") or {}).get("value") or {}).get("value")
                if o.get("kind") == "feature" and r:
                    self._roles.setdefault(o.get("value"), {})[r] = (p.get("value") or {}).get("value")
        return self._roles.get(fid, {})

    # values
    def val(self, x):
        """A v11 value expression -> number (mm, rad), or None."""
        if x is None:
            return None
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            return float(x)
        if not isinstance(x, dict):
            return None
        k, v = x.get("kind"), x.get("value")
        if k == "parameter":
            r = self.params.get(v)
            return float(r) if isinstance(r, (int, float)) else None
        if k == "negated":
            r = self.val(v if isinstance(v, dict) else {"kind": "parameter", "value": v})
            return -r if r is not None else None
        if k == "literal":
            return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
        if k in ("length", "angle", "real", "ratio", "integer"):
            return self.val(v)
        if k == "diameter":
            r = self.val(v)
            return r / 2 if r is not None else None
        if k == "amount":
            return self.val(v)
        return None

    def lit(self, x):
        if isinstance(x, dict) and x.get("kind") == "literal":
            return x.get("value")
        return self.val(x)

    # selections
    def group_of(self, picks, record_first=False) -> str | None:
        """The v10 native id of a pick list: the operand group whose members are the picks'
        natives, else (one pick) the operand record with that index."""
        n = _natives(picks)
        if not n:
            return None
        p = _stream_prefix(self.cur) if self.cur else None
        if record_first and len(n) == 1 and (p, n[0]) in self.records:
            return self.records[(p, n[0])]
        g = self.groups.get((p, tuple(n)))
        if g is None and len(n) == 1:
            g = self.records.get((p, n[0]))
        return g

    def slots(self, fid, role_prefix, kind):
        fp = self.picks.get(fid)
        if not fp:
            return []
        return [p["slot"] for p in fp["picks"] if p["kind"] == kind and p["slot"] is not None
                and p["role"].removeprefix("operation/").startswith(role_prefix)]

    def historical(self, fid, role_prefix, kind, picks, native=None):
        """v10 `historical` selection of the slots E resolved under `role_prefix`, with the native
        group (or `native`, the feature's scope, where v10 named that)."""
        s = self.slots(fid, role_prefix, kind)
        g = native or self.group_of(picks)
        if not s:
            return {"kind": "native", "value": g} if g else None
        h = v11_picks.historical(kind, fid, list(dict.fromkeys(s)))
        if g:
            h["value"]["native"] = g
        return h

    def resolved(self, picks, kind):
        """v10 `resolved` selection: the B-rep records v11 resolves (final ids), native group."""
        key = {"body": "bodies", "face": "faces", "edge": "edges"}[kind]
        ids = [r.get("value") for p in picks for r in p.get("resolved") or [] if r.get("kind") == kind]
        g = self.group_of(picks)
        out = {key: ids}
        if g:
            out["native"] = g
        return {"kind": "resolved", "value": out}


# ---------- profiles ----------
def _uv(p):
    return (p.get("u", p.get("x", 0.0)), p.get("v", p.get("y", 0.0))) if isinstance(p, dict) else tuple(p[:2])


def _param_at(ent, pt) -> float | None:
    """v10's parameter of a sketch point on an entity: lines 0..1 from start to end, arcs and
    circles the angle (rad) from the start angle."""
    g = (ent or {}).get("geometry") or {}
    k = g.get("kind")
    x, y = _uv(pt)
    if k == "line" and g.get("start") and g.get("end"):
        (ax, ay), (bx, by) = _uv(g["start"]), _uv(g["end"])
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        return ((x - ax) * dx + (y - ay) * dy) / L2 if L2 > 0 else None
    if k in ("arc", "circle") and g.get("center"):
        cx, cy = _uv(g["center"])
        a = math.atan2(y - cy, x - cx)
        s0 = g.get("start_angle") or 0.0
        return s0 + (a - s0) % (2 * math.pi)
    return None


def _trimmed_uses(ctx, u, hole=False):
    """v10 trimmed-boundary uses of one v11 ring use: parameter ranges on the curve (lines 0..1,
    arcs in their own angles); a whole circle is two half arcs, as v10 split it."""
    ent = ctx.entity(u["entity"])
    g = (ent or {}).get("geometry") or {}
    rev = bool(u.get("reversed", hole))
    fr = u.get("fragment")
    if fr:
        ts = [_param_at(ent, e) for e in fr.get("ends") or []]
        if len(ts) == 2 and None not in ts:
            a, b = ts
            if g.get("kind") in ("arc", "circle") and b < a:
                b += 2 * math.pi
            return [{"entity": u["entity"], "parameter_range": sorted([a, b]), "reversed": rev}]
    if g.get("kind") == "circle" or (g.get("kind") == "arc" and g.get("start_angle") is None):
        return [{"entity": u["entity"], "parameter_range": [0.0, math.pi], "reversed": rev},
                {"entity": u["entity"], "parameter_range": [math.pi, 2 * math.pi], "reversed": rev}]
    if g.get("kind") == "arc":
        s0, e0 = g.get("start_angle"), g.get("end_angle")
        if e0 is not None and e0 < s0:
            e0 += 2 * math.pi
        return [{"entity": u["entity"], "parameter_range": [s0, e0], "reversed": rev}]
    return [{"entity": u["entity"], "parameter_range": [0.0, 1.0], "reversed": rev}]


def _regions(ctx, picks) -> dict | None:
    """v10 `sketch_regions` from v11 sketch_region picks (one sketch)."""
    sketch, regions = None, []
    for p in picks:
        t = p.get("target") or {}
        if t.get("kind") != "sketch_region":
            return None
        v = t.get("value") or {}
        sketch = sketch or v.get("sketch")
        reg = v.get("region") or {}
        rings = [reg.get("outer") or []] + list(reg.get("holes") or [])
        marked = any("fragment" in u or "reversed" in u for r in rings for u in r)
        idx = v11_sketch.region_profile_indices(ctx.index, v.get("sketch"), reg)
        if not marked and idx["outer"] is not None and None not in idx["holes"]:
            regions.append({"holes": idx["holes"], "kind": "loops", "outer": idx["outer"]})
        else:
            regions.append({"hole_boundaries": [[x for u in h for x in _trimmed_uses(ctx, u, True)] for h in reg.get("holes") or []],
                            "kind": "trimmed", "outer_boundary": [x for u in reg.get("outer") or [] for x in _trimmed_uses(ctx, u)]})
    return {"kind": "sketch_regions", "value": {"regions": regions, "sketch": sketch}}


def _profile(ctx, fid, prof) -> dict | None:
    """v10 profile (inside `planar`) from a v11 profile selection."""
    picks = _named(prof)
    if not picks:
        return None
    kinds = {(p.get("target") or {}).get("kind") for p in picks}
    if kinds == {"sketch_region"}:
        return _regions(ctx, picks)
    if kinds == {"sketch_entity"}:
        ents = [p["target"]["value"] for p in picks]
        sk = _sketch_of_entity(ctx, ents[0])
        # curves picked as a profile: the B loops made of exactly those curves
        hit = sorted(i for key, i in (ctx.index.get(sk) or {}).items() if key & set(ents))
        cover = set().union(*[key for key, i in (ctx.index.get(sk) or {}).items() if i in hit]) if hit else set()
        if hit and cover == set(ents):
            return {"kind": "sketch_profiles", "value": {"profiles": hit, "sketch": sk}}
        return {"kind": "sketch_selection", "value": {"selections": ents, "sketch": sk}}
    within = {(((p.get("target") or {}).get("value") or {}).get("within") or {}).get("value") for p in picks
              if (((p.get("target") or {}).get("value") or {}).get("within") or {}).get("kind") == "sketch"}
    if len(within) == 1:
        r = _native_profiles(ctx, within.pop(), picks)
        if r:
            return r
    # body faces
    s = ctx.slots(fid, "profile", "face")
    if s:
        h = v11_picks.historical("face", fid, s)
        g = ctx.group_of(picks)
        return {"kind": "historical_faces", "value": {"faces": h["value"]["faces"], "native": [g] if g else [],
                                                      "state": h["value"]["state"]}}
    g = ctx.group_of(picks)
    return {"kind": "native", "value": g} if g else None


_CURVE = re.compile(r"c(\d+):\d+$")


def _native_profiles(ctx, sketch, picks):
    """Profiles v11 names only by their native record inside a sketch: the operand group's
    region selection lists each region's curves; the v10 loops (piece B) made of those curves
    give `sketch_profiles`, else v10's `sketch_selection` of the group."""
    loops = [(i, {int(m.group(1)) for e in key if (m := _CURVE.search(e))}) for key, i in (ctx.index.get(sketch) or {}).items()]
    out, groups = [], []
    for p in picks:
        g = ctx.group_of([p])
        groups.append(g)
        sp = (ctx.group_rec.get(g) or {}).get("sketch_profile") or {}
        wants = [{m.get("curve_primary_id") for m in reg.get("members") or []}
                 for reg in (sp.get("region_selection") or {}).get("regions") or []]
        n = _natives([p])
        cs_rec = ctx.curve_sel.get((_stream_prefix(ctx.cur), n[0])) if n else None
        if not wants and cs_rec:
            wants = [{e.get("primary_id") for r in grp.get("region") or [] for e in r.get("entries") or []}
                     for grp in cs_rec.get("groups") or []]
        if not wants:
            out = None
            continue
        for want in wants:
            hit = [i for i, cs in loops if cs and cs <= want]
            if not hit or set().union(*[cs for i, cs in loops if i in hit]) != want:
                out = None
                break
            if out is not None:
                out += sorted(hit)
        else:
            continue
        break
    if out:
        return {"kind": "sketch_profiles", "value": {"profiles": out, "sketch": sketch}}
    if groups and None not in groups:
        return {"kind": "sketch_selection", "value": {"selections": groups, "sketch": sketch}}
    return None


def _sketch_of_entity(ctx, eid):
    e = ctx.entity(eid)
    return (e or {}).get("sketch")


# ---------- per operation ----------
def _boolean(out) -> str:
    b = (out or {}).get("boolean") or {}
    if b.get("kind") == "apply":
        return ((b.get("op") or {}).get("kind")) or "join"
    if b.get("kind") == "intersect":
        return "intersect"
    return "new_body"


def _blind(ctx, end):
    if not isinstance(end, dict):
        return None
    if end.get("kind") == "through_all":
        return {"kind": "through_all"}
    if end.get("kind") == "amount":
        return {"kind": "blind", "length": ctx.val(end.get("value"))}
    return {"kind": end.get("kind") or "unknown"}


def _extrude(ctx, f, v):
    fid = f["id"]
    d = v.get("direction") or {}
    rev = ctx.lit(d.get("reversed")) is True
    sg = -1.0 if rev else 1.0
    out = {"direction": {"kind": "reversed_profile_normal" if rev else "profile_normal"}}
    span = v.get("span") or {}
    roles = ctx.roles(fid)
    dr = v.get("draft") or {}
    draft = ctx.val(dr.get("end")) if dr else None
    draft = -draft if draft is not None else roles.get("TaperAngle")
    draft2 = roles.get("Side2TaperAngle")
    start = {"kind": "profile_plane"}
    o = v.get("origin") or {}
    if o.get("kind") == "offset":
        off = ctx.val(o.get("value"))
        # v11 measures along the (possibly reversed) direction, v10 along the profile normal
        start = {"kind": "offset_profile_plane", "offset": sg * off if off is not None else None}

    def side(term, dft):
        return {"draft": dft, "termination": term} if dft else {"termination": term}

    if span.get("kind") == "symmetric":
        # v10 kept the full width; v11 measures `full` or `half`
        amt = ctx.val(span.get("amount"))
        if amt is not None and span.get("measure") != "full":
            amt = 2 * amt
        out["extent"] = {"kind": "symmetric", "side": side({"kind": "blind", "length": abs(amt) if amt is not None else None}, draft)}
    else:
        st, en = span.get("start") or {}, span.get("end") or {}
        e = ctx.val(en.get("value")) if en.get("kind") == "amount" else None
        s_ = ctx.val(st.get("value")) if st.get("kind") == "amount" else None
        if not s_ or e is None:
            out["extent"] = {"kind": "one_sided", "side": side(_blind(ctx, en), draft)}
        elif s_ * e >= 0:
            # the span crosses the profile plane: v10's two-sided extent
            out["extent"] = {"first": side({"kind": "blind", "length": abs(e)}, draft), "kind": "two_sided",
                             "second": side({"kind": "blind", "length": abs(s_)}, draft2)}
        elif draft or draft2:
            # both ends on one side with a draft: the draft starts at the profile plane, so v10's
            # two-sided extent (the far end, then the near end's signed length cut back), each
            # side's draft from the record's own taper roles where it has them
            # (Fusion's Along/Against sides: each taper goes with the side whose distance it has)
            a_, g_ = roles.get("AlongDistance"), roles.get("AgainstDistance")
            t_a, t_g = roles.get("TaperAngle"), roles.get("Side2TaperAngle")
            near = lambda x, y: x is not None and y is not None and abs(abs(x) - abs(y)) < 1e-9
            if near(a_, e) and near(g_, s_) and not near(e, s_):
                d1, d2 = t_a, t_g
            elif near(g_, e) and near(a_, s_) and not near(e, s_):
                d1, d2 = t_g, t_a
            elif "AlongDistance" in roles or "AgainstDistance" in roles:
                out["extent"] = {"kind": "between_drafted_unpaired"}  # the converter imports it
                d1 = d2 = None
            else:
                d1 = d2 = draft
            if not out.get("extent"):
                out["extent"] = {"first": side({"kind": "blind", "length": abs(e)}, d1), "kind": "two_sided",
                                 "second": side({"kind": "blind", "length": s_ if e > 0 else -s_}, d2), "tapers_paired": True}
        else:
            # both ends on one side: v10 starts at the nearer end (offset plane) and extrudes to the other
            lo, hi = -s_, e
            near = lo if abs(lo) < abs(hi) else hi
            out["extent"] = {"kind": "one_sided", "side": side({"kind": "blind", "length": abs(hi - lo)}, draft)}
            start = {"kind": "offset_profile_plane", "offset": sg * near}
    out["op"] = _boolean(v.get("output"))
    prof = _profile(ctx, fid, v.get("profile"))
    out["profile"] = {"kind": "planar", "value": prof} if prof else None
    # v10 kept `solid` for thin extrudes too (the wall comes from the thickness parameters)
    out["solid"] = ((v.get("output") or {}).get("body") or {}).get("kind", "solid") != "surface"
    out["start"] = start
    # a thin extrude's wall inputs (upstream states them as native options only): the converter
    # reads the walls from the feature record, or imports the feature when it cannot
    walls = sorted(k.removeprefix("f3d:") for k in (v.get("native_options") or {}) if k.endswith("WallThickness"))
    if walls:
        out["thin_walls"] = walls
    return "extrude", out


def _revolve(ctx, f, v):
    fid = f["id"]
    ax = v.get("axis") or {}
    res = ax.get("resolved")
    if not res:
        return "unresolved", {"family": "revolve"}
    ref = None
    picks = [p for i in ax.get("inputs") or [] for p in _named(((i.get("reference") or {}).get("value")))]
    ents = [p["target"]["value"] for p in picks if (p.get("target") or {}).get("kind") == "sketch_entity"]
    if ents:
        ref = {"kind": "sketch_curves", "value": {"curves": ents, "sketch": _sketch_of_entity(ctx, ents[0])}}
    else:
        # v10 named the axis by its entity-selection operand record, not the group around it
        ref = {"kind": "native", "value": ctx.group_of(picks, record_first=True)}
    span = v.get("span") or {}
    ang = ctx.val((span.get("end") or {}).get("value")) if span.get("kind") == "between" else None
    if span.get("kind") == "symmetric":
        ang = ctx.val(span.get("amount"))
    prof = _profile(ctx, fid, v.get("profile"))
    cons = {"axis": {"direction": _xyz(res.get("direction")), "origin": _xyz(res.get("origin")), "reference": ref},
            "extent": {"kind": "one_sided" if span.get("kind") != "symmetric" else "symmetric",
                       "termination": {"angle": ang, "kind": "angle"}},
            "profile": prof,
            "solid": ((v.get("output") or {}).get("body") or {}).get("kind", "solid") == "solid"}
    return "revolve", {"construction": {"kind": "resolved", "value": cons}, "op": _boolean(v.get("output"))}


def _hole(ctx, f, v):
    fid = f["id"]
    sh = v.get("shape") or {}
    bot = sh.get("bottom") or {}
    head = sh.get("head") or {}
    out = {}
    if bot.get("kind") == "drill_point":
        a = ctx.val((bot.get("value") or {}).get("angle"))
        out["bottom"] = {"depth_to_tip": (bot.get("value") or {}).get("depth_to") == "tip", "included_angle": a, "kind": "angled"}
    else:
        out["bottom"] = {"kind": "flat"}
    ex = v.get("extent") or {}
    out["extent"] = {"kind": "through_all"} if ex.get("kind") == "through_all" else {"kind": "blind", "length": ctx.val(ex.get("value"))}
    start = _named(v.get("start"))
    out["face"] = ctx.historical(fid, "start", "face", start, native=f.get("native_ref"))
    dirv = _xyz((v.get("direction") or {}).get("resolved"))
    pos = v.get("positions") or {}
    if pos.get("kind") == "placed":
        out["placements"] = [{"direction": dirv, "kind": "directed", "position": _xyz(p.get("resolved"))}
                             for p in pos.get("value") or []]
    else:
        pts = _named((pos.get("value") or {}).get("points"))
        ents = [p["target"]["value"] for p in pts if (p.get("target") or {}).get("kind") == "sketch_entity"]
        if ents:
            out["profile"] = {"kind": "sketch_entities", "value": {"entities": ents, "sketch": _sketch_of_entity(ctx, ents[0])}}
            if dirv:
                out["direction"] = dirv  # f3d2sc.feat_hole places the hole at each sketch point
    dia = ctx.val(sh.get("diameter"))
    if head.get("kind") == "countersink":
        hv = head.get("value") or {}
        kind = {"angle": ctx.val(hv.get("angle")), "diameter": ctx.val(hv.get("diameter")), "kind": "countersink"}
    elif head.get("kind") == "counterbore":
        hv = head.get("value") or {}
        kind = {"depth": ctx.val(hv.get("depth")), "diameter": ctx.val(hv.get("diameter")), "kind": "counterbore"}
    elif bot.get("kind") == "drill_point":
        kind = {"drill_point_angle": ctx.val((bot.get("value") or {}).get("angle")), "kind": "simple_drilled"}
    else:
        kind = {"kind": "simple"}
    out["shape"] = {"construction": {"kind": "form", "value": {"kind": kind}}, "diameter": dia}
    th = v.get("thread")
    if isinstance(th, dict):
        # the hole's own thread (Fusion's tapped hole): f3d2sc.feat_hole threads the bore
        ln = th.get("length") or {}
        out["hole_thread"] = {"designation": ((th.get("standard") or {}).get("size") or {}).get("value"),
                              "class": (th.get("standard") or {}).get("class"),
                              "modeled": bool(ctx.lit(th.get("modeled"))),
                              "minor": ctx.lit(th.get("minor_diameter")),
                              "major": ctx.lit(th.get("major_diameter")),
                              "pitch": ctx.lit(th.get("pitch")),
                              "left": th.get("hand") == "left",
                              "full": ln.get("kind") == "full",
                              "length": None if ln.get("kind") == "full" else ctx.val(ln.get("value"))}
    return "hole", out


def _nominal(spec) -> float | None:
    size = ((spec.get("standard") or {}).get("size") or {}).get("value")
    m = re.match(r"^M(\d+(?:\.\d+)?)", size or "")
    if m:
        return float(m.group(1))
    return None


def _thread(ctx, f, v):
    fid = f["id"]
    sp = v.get("spec") or {}
    ln = sp.get("length") or {}
    out = {"designation": ((sp.get("standard") or {}).get("size") or {}).get("value"),
           "diameter": _nominal(sp) or ctx.lit(sp.get("major_diameter")),
           "extent": {"kind": "through"} if ln.get("kind") == "full" else {"kind": "blind", "length": ctx.val(ln.get("value"))},
           "modeled": bool(ctx.lit(sp.get("modeled"))),
           "pitch": ctx.lit(sp.get("pitch")),
           "standard": (sp.get("standard") or {}).get("standard")}
    picks = _named(v.get("face"))
    if any(p.get("resolved") for p in picks):
        out["face"] = ctx.resolved(picks, "face")
    else:
        out["face"] = ctx.historical(fid, "face", "face", picks)
    return "cosmetic_thread", out


def _frame(r):
    return [[r["x_axis"]["x"], r["y_axis"]["x"], r["z_axis"]["x"], r["origin"]["x"]],
            [r["x_axis"]["y"], r["y_axis"]["y"], r["z_axis"]["y"], r["origin"]["y"]],
            [r["x_axis"]["z"], r["y_axis"]["z"], r["z_axis"]["z"], r["origin"]["z"]]]


_IDENT = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]


def _op_override(v):
    """Primitives whose boolean v11 leaves at new_body carry the native op in source_settings."""
    s = ((v.get("source_settings") or {}).get("f3d:operation") or {}).get("value") or {}
    return s.get("value") if s.get("kind") == "literal" else None


def _primitive(ctx, f, v):
    sh = v.get("shape") or {}
    sv = sh.get("value") or {}
    res = (v.get("placement") or {}).get("resolved")
    place = _frame(res) if res else _IDENT
    op = _op_override(v) or _boolean(v.get("output"))
    k = sh.get("kind")
    if k == "box":
        return "block", {"dimensions": [ctx.val(x) for x in sv.get("size") or []], "op": op, "placement": place}
    if k == "sphere":
        return "sphere", {"center": res["origin"] if res else {"x": 0.0, "y": 0.0, "z": 0.0}, "op": op,
                          "radius": ctx.val(sv.get("radius"))}
    if k == "cylinder":
        return "primitive", {"op": op, "placement": place,
                             "solid": {"angle": 2 * math.pi, "height": ctx.val(sv.get("height")), "kind": "cylinder",
                                       "radius": ctx.val(sv.get("radius"))}}
    return "primitive", {"op": op, "placement": place, "solid": {"kind": k}}


def _datum(ctx, f, v):
    el = v.get("element") or {}
    k, ev = el.get("kind"), el.get("value")
    if k == "plane":
        r = (ev or {}).get("resolved") or {}
        return "datum_plane", {"frame": {"normal": r.get("normal"), "origin": r.get("origin"), "u_axis": r.get("x_axis")}}
    if k == "axis":
        r = (ev or {}).get("resolved") or {}
        return "datum_axis", {"axis": {"direction": r.get("direction"), "inputs": [
            {"reference": i.get("reference")} for i in ev.get("inputs") or []], "native_options": v.get("native_options") or {},
            "origin": r.get("origin"), "source_settings": v.get("source_settings") or {}}}
    if k == "points":
        p = (ev or [{}])[0]
        out = {"position": p.get("resolved")}
        for i in p.get("inputs") or []:
            if ((i.get("role") or {}).get("relation") or {}).get("kind") == "at_parameter":
                picks = _named((i.get("reference") or {}).get("value"))
                out = {"construction": {"edge": ctx.historical(f["id"], "element", "edge", picks),
                                        "fraction": ctx.val(i.get("value")), "kind": "distance_on_edge"}, **out}
        return "datum_point", out
    return None


def _pattern(ctx, f, v):
    fid = f["id"]
    lay = v.get("layout") or {}
    lk, lv = lay.get("kind"), lay.get("value") or {}
    if lk == "mirror":
        r = (lv.get("plane") or {}).get("resolved") or _plane_from_inputs(ctx, lv.get("plane") or {})
        pat = {"kind": "mirror", "plane_normal": r.get("normal"), "plane_origin": r.get("origin")} if r else \
            {"form": "mirror", "kind": "unresolved"}
    elif lk == "circular":
        ang = lv.get("angular") or {}
        sp = (ang.get("spacing") or {}).get("value") or {}
        axis, _note = v11_picks.pattern_axis(ctx.ir, fid, ctx.raw)
        if axis:
            axis = {"direction": dict(zip("xyz", axis["dir"])), "origin": dict(zip("xyz", axis["origin"]))}
        cnt = ctx.val(sp.get("count"))
        span = ctx.val(sp.get("span"))
        if axis and cnt is not None:
            pat = {"angle": span, "axis_dir": axis.get("direction"), "axis_origin": axis.get("origin"),
                   "count": int(round(cnt)), "kind": "circular"}
        else:
            pat = {"form": "circular", "kind": "unresolved"}
    elif lk == "linear":
        first = lv.get("first") or {}
        sp = ((first.get("run") or {}).get("spacing") or {})
        cnt = ctx.val((sp.get("value") or {}).get("count"))
        span = ctx.val((sp.get("value") or {}).get("span"))
        dirv = (first.get("direction") or {}).get("resolved")
        if sp.get("kind") == "span" and cnt and cnt > 1 and span is not None:
            spacing = span / (cnt - 1)
        else:
            spacing = span
        pat = {"count": int(round(cnt)) if cnt is not None else None, "direction": dirv, "kind": "linear",
               "omitted_instances": [], "spacing": spacing,
               "symmetric": ((first.get("run") or {}).get("sides") or {}).get("kind") == "symmetric"}
    else:
        pat = {"form": lk, "kind": "unresolved"}
    sd = v.get("seeds") or {}
    seeds = []
    if sd.get("kind") == "features":
        for p in _named(sd.get("features")):
            t = p.get("target") or {}
            if t.get("kind") == "feature_result":
                seeds.append({"kind": "feature", "value": t.get("value")})
    elif sd.get("kind") == "bodies":
        picks = _named(sd.get("bodies"))
        seeds.append({"kind": "bodies", "value": ctx.resolved(picks, "body")})
    elif sd.get("kind") == "faces":
        g = ctx.group_of(_named(sd))
        seeds.append({"kind": "faces", "value": {"kind": "native", "value": g}})
    return "pattern", {"pattern": pat, "seeds": seeds}


_PRINCIPAL = {"xy_plane": {"x": 0.0, "y": 0.0, "z": 1.0}, "yz_plane": {"x": 1.0, "y": 0.0, "z": 0.0},
              "xz_plane": {"x": 0.0, "y": 1.0, "z": 0.0}}


def _plane_from_inputs(ctx, plane):
    """A plane v11 leaves unresolved, from its one input: a principal plane, or a datum plane
    feature's resolved frame."""
    picks = [p for i in plane.get("inputs") or [] for p in _named((i.get("reference") or {}).get("value"))]
    if len(picks) != 1:
        return None
    t = picks[0].get("target") or {}
    if t.get("kind") == "principal" and (t.get("value") or {}).get("entity") in _PRINCIPAL:
        return {"normal": _PRINCIPAL[t["value"]["entity"]], "origin": {"x": 0.0, "y": 0.0, "z": 0.0}}
    if t.get("kind") == "datum":
        d = ctx.feats.get((t.get("value") or {}).get("feature")) or {}
        el = ((((d.get("definition") or {}).get("operation") or {}).get("value") or {}).get("element")) or {}
        if el.get("kind") == "plane":
            return (el.get("value") or {}).get("resolved")
    return None


def _unresolved_pattern(ctx, f, v):
    return "pattern", {"pattern": {"form": "circular", "kind": "unresolved"}, "seeds": []}


def _combine(ctx, f, v):
    tgt = _named(v.get("target"))
    tools = _named(v.get("tools"))
    members = []
    for p in tools:
        n = _natives([p])
        res = [r.get("value") for r in p.get("resolved") or [] if r.get("kind") == "body"]
        members.append({"body": res[0] if res else None, "native": _record_id(ctx, f, n[0]) if n else None})
    return "combine", {"destination": "target_component", "keep_tools": v.get("tools_after") == "kept",
                       "op": (v.get("op") or {}).get("kind"),
                       "operands": {"target": {"kind": "resolved", "value": {
                           "bodies": [r.get("value") for p in tgt for r in p.get("resolved") or [] if r.get("kind") == "body"],
                           "native": _record_id(ctx, f, (_natives(tgt) or [None])[0])}},
                           "tools": {"kind": "resolved_set", "value": {"members": members}}}}


def _stream_prefix(f):
    """`f3d:<member>@...BulkStream.dat` prefix of the feature's native records."""
    nr = f.get("native_ref") or ""
    return nr.split(":design-", 1)[0] if ":design-" in nr else None


def _record_id(ctx, f, n):
    if n is None:
        return None
    p = _stream_prefix(f)
    return f"{p}:design-record#{n}" if p else None


def _transform(ctx, f, v):
    picks = _named(v.get("bodies"))
    t = (v.get("transformation") or {}).get("resolved") or _IDENT
    out = {"bodies": ctx.resolved(picks, "body"), "copies": 1 if (v.get("mode") or {}).get("kind") == "copy" else 0}
    rot = [r[:3] for r in t]
    if rot == [r[:3] for r in _IDENT]:
        out["translation"] = {"x": t[0][3], "y": t[1][3], "z": t[2][3]}
    else:
        out["transform"] = t
    return "move_body", out


def _delete(ctx, f, v):
    return "delete_body", {"bodies": ctx.resolved(_named(v.get("bodies")), "body"), "mode": v.get("retain")}


def _split(ctx, f, v):
    fid = f["id"]
    m = v.get("mode") or {}
    tgt = _named(m.get("targets"))
    out = {"extend_tool": bool(ctx.lit((((v.get("source_settings") or {}).get("f3d:extend_splitting_tool") or {}).get("value")))),
           "targets": ctx.historical(fid, "mode/targets", "body", tgt)}
    tools = m.get("tools") or {}
    picks = [p for i in tools.get("inputs") or [] for p in _named((i.get("reference") or {}).get("value"))]
    dat = [(p.get("target") or {}).get("value", {}).get("feature") for p in picks if (p.get("target") or {}).get("kind") == "datum"]
    if dat:
        out["tool"] = {"kind": "plane", "value": {"plane": dat[0]}}
    else:
        out["tool"] = {"kind": "faces", "value": {"kind": "native", "value": ctx.group_of(picks)}}
    return "split_body", out


def _stored(ctx, f, v):
    nr = f.get("native_ref")
    return "base_feature", {"bodies": {"kind": "resolved", "value": {"bodies": list(v.get("bodies") or []), "native": nr}}}


def _extract(ctx, f, v):
    return "insert_bodies", {"bodies": {"kind": "resolved", "value": {"native": f.get("native_ref")}}}


def _place(ctx, f, v):
    return "insert_component", {"occurrence": v.get("occurrence")}


def _native_params(ctx, v):
    out = {}
    for k, x in (v.get("native_options") or {}).items():
        if not k.startswith("f3d:d"):
            continue
        out[k[4:]] = x
    return out


def _native(ctx, f, v):
    kind = (v.get("kind") or "").removeprefix("f3d:")
    return "native", {"kind": kind, "parameters": {k: _fmt_param(ctx, x) for k, x in _native_params(ctx, v).items()}}


def _fmt_param(ctx, x):
    """The text v10 kept for a native feature's parameter (`0.00 mm`): the parameter's native
    expression, as piece C reads it."""
    if ctx.exprs is None:
        ctx.exprs = {p["id"]: p.get("expression") for p in v11_params.parameter_records(ctx.ir)}
    pid = ((x or {}).get("value") or {}).get("value")
    return ctx.exprs.get(pid)


def _unresolved(ctx, f, v):
    fam = v.get("family")
    if fam == "joint":
        return None  # D2
    if fam == "pattern":
        return _unresolved_pattern(ctx, f, v)
    if fam == "datum":
        return "native", {"kind": "JointOrigin", "parameters": {k: _fmt_param(ctx, x) for k, x in _native_params(ctx, v).items()}}
    return "unresolved", {"family": fam}


def _edge_set(ctx, fid, s, i):
    picks = _named(s.get("edges"))
    return ctx.historical(fid, f"sets", "edge", picks)


def _fillet(ctx, f, v):
    fid = f["id"]
    groups = []
    for i, s in enumerate(v.get("sets") or []):
        sec = s.get("section") or {}
        size = sec.get("size") or {}
        groups.append({"edges": _edge_set(ctx, fid, s, i),
                       "radius": {"kind": "constant", "radius": ctx.val(size.get("value"))},
                       "tangency_weight": ctx.val(sec.get("weight"))})
    return "fillet", {"groups": groups}


def _chamfer(ctx, f, v):
    fid = f["id"]
    groups = []
    flip = False
    for i, s in enumerate(v.get("sets") or []):
        sz = s.get("size") or {}
        sv = sz.get("value") or {}
        if sz.get("kind") == "distances":
            spec = {"first": ctx.val(sv.get("first")), "kind": "two_distances", "second": ctx.val(sv.get("second"))}
        elif sz.get("kind") == "distance_angle":
            spec = {"angle": ctx.val(sv.get("angle")), "distance": ctx.val(sv.get("distance")), "kind": "distance_angle"}
        else:
            spec = {"distance": ctx.val(sz.get("value")), "kind": "distance"}
        flip = flip or bool(ctx.lit(s.get("flip")))
        groups.append({"edges": _edge_set(ctx, fid, s, i), "spec": spec})
    return "chamfer", {"flip_direction": flip, "groups": groups}


#: v11 patch boundary conditions as v10 named a filled surface's continuity
_CONTINUITY = {"free": "contact"}


def _patch(ctx, f, v):
    """A Fusion Patch: upstream's `patch` operation, which v10 called `filled_surface`. Its
    boundary is the operand group of the outer loop's picks, as v10 named it."""
    bounds = v.get("bounds") or {}
    outer = bounds.get("outer") or []
    picks = [p for o in outer for p in _named((o or {}).get("curve"))]
    g = ctx.group_of(picks)
    cont = [{"kind": _CONTINUITY.get(k, k)} for k in
            (((o or {}).get("condition") or {}).get("kind") for o in outer) if k]
    rev = ctx.lit((v.get("native_options") or {}).get("f3d:patch_reverse_normal"))
    return "filled_surface", {
        "boundary": {"kind": "path", "value": {"kind": "native", "value": g}} if g else None,
        "continuity": cont, "interior_constraints": [], "merge_result": False,
        "reverse_normal": bool(rev), "support_faces": {"kind": "faces", "value": []}}


_OPS = {
    "extrude": _extrude, "revolve": _revolve, "hole": _hole, "thread": _thread, "primitive": _primitive,
    "datum": _datum, "pattern": _pattern, "combine": _combine, "transform_bodies": _transform,
    "delete_bodies": _delete, "split": _split, "stored": _stored, "extract": _extract, "place": _place,
    "native": _native, "unresolved": _unresolved, "fillet": _fillet, "chamfer": _chamfer,
    "patch": _patch,
    # upstream (after 30189cb42b) states a pattern of component occurrences as its own kind;
    # earlier decoders called it "pattern" (ISSUES B11: the assembly places the copies)
    "component_pattern": _pattern,
}

#: v11 operation kinds this piece leaves to others (joints: D2; sketches: B)
SKIPPED = {"joint", "sketch"}


def operation_records(ir: dict, raw=None, picks=None) -> list[dict]:
    """[{id, definition}] for every design feature whose v11 operation this piece translates.
    `raw` (a `fusion_raw.Raw`, optional) lets circular patterns use the raw axis upstream leaves
    unread (see `v11_picks.pattern_axis`). `picks`: piece E's `v11_picks.resolve(ir)`, when the
    caller has it already."""
    ctx = _Ctx(ir, raw)
    if picks is not None:
        ctx._picks = picks
    out = []
    for f in ctx.design.get("features") or []:
        if ":design:timeline-item#" in f["id"] or "@design:timeline-item#" in f["id"]:
            continue  # timeline-only items (new component, position snapshots): v10 had no feature for them
        op = (f.get("definition") or {}).get("operation") or {}
        fn = _OPS.get(op.get("kind"))
        if fn is None or not isinstance(op.get("value"), dict):
            continue
        ctx.cur = f
        r = fn(ctx, f, op["value"])
        if r is None:
            continue
        kind, val = r
        out.append({"id": f["id"], "definition": {"kind": "operation", "value": {"kind": kind, "value": val}}})
    return out
