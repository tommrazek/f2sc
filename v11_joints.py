"""Path B piece D2: the v10 `assembly_joints` records joints.py reads, from v11 `joint` features.

Upstream cadmpeg (#2703) no longer writes the `assembly_joints` arena; each joint is a design
feature whose operation is `joint` (CADIR v11 §6.7). `joint_records(ir)` rebuilds the v10 records
from those features, and `joint_features(ir)` the feature definitions v10 gave the joint features
(`assembly_joint` naming its record, or `native` `Assemble` for a joint v10 did not decode).
`records(ir)` returns both, the one entry point for piece F.

The mapping, per v10 field:

- id: `model:joint#<scope>N` from the feature id `model:feature#<scope><len>:<name>:N`.
- kind.kind: from the motion (`rigid` -> fixed, `revolute`, `slider`, `cylindrical`, `ball`; a
  native motion of one freedom code -> revolute about (0, 1, 2) / slider along (6, 7, 8) the
  local x, y, z; a native motion of several codes -> fixed, as v10 kept the joint's stored kind).
- kind.angle / translation_offset / distance: the motion's offset, on the kinds v10 stated them.
- kind.linear_limits / angular_limits: the motion's translation / rotation limits.
- frame_sense: the alignment. suppressed: the feature's. drives: the motion's.
- connectors[i].frame: the connector's frame (its last fixed post step, else its resolved
  value), turned so that the motion's lane is the frame's z: v10 (our fork, PR 18) turned a lane
  about or along local x to axes (y, z, x) and one about or along y to (x, -z, y). Upstream keeps
  the frame as stored and names the axis instead, so this piece turns it.
- connectors[i].operand: from the connector's pick. A native target 0000.. (the document
  root) -> `{kind: root}`; else `{kind: occurrence}` at the outermost occurrence of the pick's
  context path, with the native keys of the occurrences below it as `occurrence_path`.
  v10 named a connector inside a linked design (`kind: external`, by cloud asset id) which
  joints.py then bound to a Component Insert by order; upstream resolves the occurrence itself,
  so those connectors come out as occurrence containers (the same occurrence joints.py
  resolved them to, see v11_check piece D2's `c*.occ`).
"""
from __future__ import annotations

import re

import v11_ops

ROOT_KEY = "00000000-0000-0000-0000-000000000000"

#: v11 motion kind -> v10 joint kind
KINDS = {"rigid": "fixed", "revolute": "revolute", "slider": "slider", "cylindrical": "cylindrical",
         "ball": "ball", "planar": "planar", "pin_slot": "pin_slot"}

#: the fields v10 stated per kind (besides `kind`)
ANGLE = {"fixed", "revolute", "cylindrical", "pin_slot", "planar"}
OFFSET = {"fixed", "slider", "planar"}

_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
_FID = re.compile(r"^(?P<pre>.*model:)feature#(?P<scope>\d+:.*?)\d+:[^:]*:(?P<n>\d+)$")


def joint_id(fid: str) -> str | None:
    m = _FID.match(fid)
    return f"{m['pre']}joint#{m['scope']}{m['n']}" if m else None


def _lit(x):
    if isinstance(x, dict) and x.get("kind") == "literal":
        return x.get("value")
    return x if isinstance(x, (int, float, bool)) else None


def _op(f):
    return ((f.get("definition") or {}).get("operation") or {})


def motion_lane(motion: dict):
    """(v10 kind, lane axis 'x'|'y'|'z'|None, from_native_code) of a v11 motion."""
    k = motion.get("kind")
    if k == "native":
        codes = [int(c) for c in str(motion.get("value") or "").removeprefix("f3d:freedom:").split(",")
                 if c.strip().isdigit()]
        if len(codes) == 1 and codes[0] in (0, 1, 2):
            return "revolute", "xyz"[codes[0]], True
        if len(codes) == 1 and codes[0] in (6, 7, 8):
            return "slider", "xyz"[codes[0] - 6], True
        return "fixed", None, False
    axis = (motion.get("value") or {}).get("axis") if isinstance(motion.get("value"), dict) else None
    return KINDS.get(k, k), axis, False


def _turn(F, axis):
    """The frame with its lane axis turned to z, as v10 stated it."""
    if F is None or axis in (None, "z"):
        return F
    col = lambda j: [F[i][j] for i in range(3)]  # noqa: E731
    x, y, z, o = col(0), col(1), col(2), col(3)
    cols = (y, z, x) if axis == "x" else (x, [-t for t in z], y)
    return [[cols[0][i], cols[1][i], cols[2][i], o[i]] for i in range(3)]


def _frame(c):
    for s in reversed(c.get("after") or []):
        if s.get("kind") == "fixed":
            return [list(r) for r in s["value"]]
    r = c.get("resolved")
    if not r:
        return None
    ax = [r["x_axis"], r["y_axis"], r["z_axis"], r["origin"]]
    return [[ax[j][k] + 0.0 for j in range(4)] for k in "xyz"]


def _key(step):
    """The native key of one occurrence path step."""
    occ = step.get("occurrence") or {}
    if occ.get("kind") == "occurrence":
        return str(occ.get("value")).rsplit("#", 1)[-1]
    v = (occ.get("value") or {}).get("value") or {}
    return v.get("value") if isinstance(v, dict) else v


class _Tree:
    """Occurrence parents (the occurrence instancing the definition that lists one)."""

    def __init__(self, ir):
        m = ir.get("model") or {}
        inst, self.parent = {}, {}
        for o in m.get("occurrences") or []:
            pr = o.get("prototype")
            pr = pr if isinstance(pr, str) else (pr or {}).get("definition")
            inst.setdefault(pr, []).append(o["id"])
        for p in m.get("product_definitions") or []:
            up = inst.get(p.get("id")) or []
            for oid in p.get("occurrences") or []:
                if up:
                    self.parent[oid] = up[0]

    def chain(self, oid):
        out = [oid]
        while out[-1] in self.parent and len(out) < 64:
            out.append(self.parent[out[-1]])
        return out[::-1]


def _operand(c, tree):
    picks = []
    for inp in c.get("inputs") or []:
        ref = inp.get("reference") or {}
        if ref.get("kind") == "picks":
            picks += ((ref.get("value") or {}).get("picks") or {}).get("value") or []
    if not picks:
        return None
    p = picks[0]
    nat = ((p.get("native") or {}).get("value") or {}).get("value")
    tgt = (p.get("target") or {}).get("kind")
    ctx = p.get("context") or {}
    if ctx.get("kind") == "in_context":
        steps = (ctx.get("value") or {}).get("target") or []
    elif ctx.get("kind") == "occurrence":
        steps = ctx.get("value") or []
    else:
        steps = []
    if tgt == "native" and (nat == ROOT_KEY or not steps):
        return {"container": {"kind": "root"}, "object": nat, "subelements": []}
    if not steps:
        return None
    first = (steps[0].get("occurrence") or {})
    if first.get("kind") != "occurrence":
        return None
    top = tree.chain(first["value"])
    path = [t.rsplit("#", 1)[-1] for t in top[1:]] + [_key(s) for s in steps[1:]]
    if path and not _UUID.match(path[-1] or "") and nat:
        # an occurrence a linked design brings in (`xref-*`): its native key is the pick's object
        path[-1] = nat
    return {"container": {"kind": "occurrence", "occurrence": top[0], "occurrence_path": path},
            "object": nat, "subelements": []}


def _limits(lims, kind):
    for lm in lims or []:
        if lm.get("kind") != kind:
            continue
        b = lm.get("limits") or {}
        lo, hi = _lit(b.get("min")), _lit(b.get("max"))
        if lo is not None and hi is not None:
            return {"kind": "range", "maximum": hi, "minimum": lo}
        if lo is not None:
            return {"kind": "minimum", "minimum": lo}
        if hi is not None:
            return {"kind": "maximum", "maximum": hi}
    return None


def lane_joints(ir) -> list[dict]:
    """The joints whose v10 frames our fork turned (PR 18: a lane about or along local x or y),
    with whether upstream types the lane or leaves it a native freedom code."""
    out = []
    for f in (ir.get("design") or {}).get("features") or []:
        op = _op(f)
        if op.get("kind") != "joint":
            continue
        k = (op.get("value") or {}).get("kind") or {}
        if k.get("kind") != "motion":
            continue
        kind, axis, native = motion_lane((k.get("value") or {}).get("motion") or {})
        if axis in ("x", "y"):
            out.append({"id": joint_id(f["id"]), "feature": f["id"], "kind": kind, "axis": axis,
                        "upstream": "native freedom code" if native else "typed axis"})
    return out


def joint_records(ir: dict) -> list[dict]:
    """The v10 `assembly_joints` records, one per v11 `joint` feature of a motion joint."""
    tree = _Tree(ir)
    out = []
    for f in (ir.get("design") or {}).get("features") or []:
        op = _op(f)
        if op.get("kind") != "joint" or not isinstance(op.get("value"), dict):
            continue
        v = op["value"]
        jk = v.get("kind") or {}
        if jk.get("kind") != "motion":
            continue  # couplings, rigid groups: v10 kept no pair record joints.py reads
        mv = jk.get("value") or {}
        kind, axis, _ = motion_lane(mv.get("motion") or {})
        off = mv.get("offset") or {}
        rec = {"kind": kind}
        if kind in ANGLE:
            rec["angle"] = _lit(off.get("angle")) or 0.0
        if kind in OFFSET:
            rec["translation_offset"] = [_lit(off.get(a)) or 0.0 for a in "xyz"]
        if kind == "cylindrical":
            rec["distance"] = _lit(off.get("z")) or 0.0
        if kind != "fixed":
            lin, ang = _limits(mv.get("limits"), "translation"), _limits(mv.get("limits"), "rotation")
            if lin and kind in ("slider", "cylindrical", "pin_slot", "planar"):
                rec["linear_limits"] = lin
            if ang and kind in ("revolute", "cylindrical", "pin_slot", "planar"):
                rec["angular_limits"] = ang
        cons = []
        for c in v.get("connectors") or []:
            opd = _operand(c, tree)
            if opd is None:
                break
            cons.append({"detached": False, "frame": _turn(_frame(c), axis), "operand": opd})
        sup = f.get("suppressed")
        out.append({
            "id": joint_id(f["id"]) or f["id"], "native_ref": f.get("native_ref"),
            "drives": mv.get("drives") or [], "suppressed": bool(_lit(sup)) if sup is not None else False,
            "operands": {"kind": "pair", "value": {"connectors": cons,
                                                   "frame_sense": (v.get("alignment") or {}).get("kind"),
                                                   "kind": rec}},
        })
    return out


def joint_features(ir: dict) -> list[dict]:
    """[{id, definition}] for the joint features piece D1 leaves out: `assembly_joint` naming the
    record `joint_records` makes, `native` `Assemble` (its parameters' expressions) for a joint
    family upstream leaves unresolved."""
    ctx = None
    out = []
    for f in (ir.get("design") or {}).get("features") or []:
        op = _op(f)
        v = op.get("value") if isinstance(op.get("value"), dict) else {}
        if op.get("kind") == "joint" and (v.get("kind") or {}).get("kind") == "motion":
            d = {"kind": "assembly_joint", "value": {"joint": joint_id(f["id"]) or f["id"]}}
        elif (op.get("kind") == "joint") or (op.get("kind") == "unresolved" and v.get("family") == "joint"):
            if ctx is None:
                ctx = v11_ops._Ctx(ir, None)
            d = {"kind": "native", "value": {"kind": "Assemble", "parameters": {
                k: v11_ops._fmt_param(ctx, x) for k, x in v11_ops._native_params(ctx, v).items()}}}
        else:
            continue
        out.append({"id": f["id"], "definition": {"kind": "operation", "value": d}})
    return out


def records(ir: dict) -> dict:
    """Piece F's entry point: {"assembly_joints": [...], "features": [{id, definition}]}."""
    return {"assembly_joints": joint_records(ir), "features": joint_features(ir)}
