"""Path B, piece C: v10 parameters and sketch constraints from the CADIR v11 `design`.

Parameters (`design.parameters` -> v10 `parameters`):

* `expression`: the text Fusion stored (native `design_parameters[].expression`, e.g.
  `2.50 mm`), else v11's neutral text (`10[mm]`) as Fusion writes it (`10 mm`), or the source
  tokens of a Fusion expression joined back, with references by parameter name;
* `value`: `{kind: length|angle|real, value}` from the v11 dimension (`kind.quantity`);
* `owner`: the owning feature, or the member's document parameter table
  (`<member>@model:document-parameters#0`) for a user parameter, which v11 leaves unowned;
* `properties`: `unit` (v11 `unit` symbol) and `source_kind` (the `f3d:role` setting).

Sketch constraints (`design.sketch_constraints[].relation` -> v10 `definition`), in the kinds
and operand names `constraints.py` reads (horizontal/vertical `entity`; paired `first`/`second`;
`coincident` `entities` or `coincident_loci` `loci`; `distance`, `horizontal_distance`,
`vertical_distance` with `parameter`; `diameter`/`radius`; `symmetric` `axis`; `midpoint`
`point`/`entity`; `angle`). A `frame: origin` operand names the sketch's origin point, which v11
leaves out of `sketch_entities`; it is mapped back to the v10 id of that point.

Entry points: `parameter_records(ir)`, `constraint_records(ir)`. Not wired in yet (step F).
"""
from __future__ import annotations

import re
from urllib.parse import quote

_MEMBER = re.compile(r"^f3d:([^@/]+\.f3d)@")
_ENTITY_TAIL = re.compile(r"^(.*%40\d+)[pc]\d+(?::\d+)?$")
_BRACKET = re.compile(r"\[([^\]]*)\]")


def _member(i: str | None) -> str:
    m = _MEMBER.match(i or "")
    return m.group(1) if m else ""


def neutral_text(t: str) -> str:
    """`10[mm]` -> `10 mm`, `2[mm]*3` -> `2 mm*3`."""
    return _BRACKET.sub(lambda m: (" " + m.group(1)) if m.group(1) else "", t).strip()


def _expression(p: dict, names: dict[str, str]) -> str | None:
    d = (p.get("definition") or {})
    if d.get("kind") != "expression":
        return None
    v = d.get("value") or {}
    if v.get("kind") == "neutral":
        return neutral_text((v.get("value") or {}).get("text") or "")
    if v.get("kind") == "source":
        out = []
        for t in (v.get("value") or {}).get("tokens") or []:
            if t.get("kind") == "text":
                out.append(t.get("value") or "")
            elif t.get("kind") == "reference":
                tg = (t.get("value") or {}).get("target") or {}
                ref = tg.get("value")
                out.append(names.get(ref, (t.get("value") or {}).get("text") or str(ref)))
            else:
                out.append(str(t.get("value") or ""))
        return "".join(out)
    return None


def _value(p: dict):
    v = p.get("value") or {}
    x = v.get("value")
    q = (p.get("kind") or {})
    if q.get("kind") == "quantity":
        dims = q.get("value") or {}
        if dims.get("length") == 1 and not dims.get("angle"):
            return {"kind": "length", "value": x}
        if dims.get("angle") == 1 and not dims.get("length"):
            return {"kind": "angle", "value": x}
    return {"kind": "real", "value": x}


def parameter_records(ir: dict) -> list[dict]:
    design = ir.get("design") or {}
    ps = design.get("parameters") or []
    names = {p["id"]: p.get("name") for p in ps}
    native = {q["id"]: q for q in ((ir.get("native") or {}).get("f3d") or {}).get("design_parameters") or []}
    out = []
    for p in ps:
        o = p.get("owner") or {}
        if o.get("kind") == "feature":
            owner = o.get("value")
        elif o.get("value"):
            owner = o.get("value")
        else:
            m = _member(p["id"])
            owner = f"f3d:{m}@model:document-parameters#0" if m else "f3d:model:document-parameters#0"
        props = {}
        unit = p.get("unit")
        if unit:
            props["unit"] = "".join(u.get("symbol", "") + (f"^{u['power']}" if u.get("power", 1) != 1 else "") for u in unit)
        role = ((p.get("source_settings") or {}).get("f3d:role") or {}).get("value") or {}
        if role.get("kind") == "literal":
            props["source_kind"] = role.get("value")
        out.append({
            "id": p["id"], "name": p.get("name"), "native_ref": p.get("native_ref"),
            "expression": (native.get(p.get("native_ref")) or {}).get("expression") or _expression(p, names), "value": _value(p), "owner": owner,
            "product_definition": p.get("scope"), "properties": props,
        })
    return out


# --- sketch constraints ---------------------------------------------------------------------

def _origin_ids(ir: dict) -> dict[str, str]:
    """sketch id -> v10 id of its origin point (the sketch point v11 leaves out)."""
    design = ir.get("design") or {}
    have = {e["id"] for e in design.get("sketch_entities") or []}
    stem = {}
    for e in design.get("sketch_entities") or []:
        m_ = _ENTITY_TAIL.match(e["id"])
        if m_ and e.get("sketch"):
            stem.setdefault(e["sketch"], m_.group(1))
    pts = ((ir.get("native") or {}).get("f3d") or {}).get("sketch_points") or []
    by_owner: dict[tuple, list[dict]] = {}
    for s in pts:
        by_owner.setdefault((s["id"].rsplit(":", 1)[0], s.get("owner_reference")), []).append(s)
    out = {}
    for sk in design.get("sketches") or []:
        sid = sk["id"]
        m = _member(sid)
        tail = sid.split("model:sketch#", 1)[-1]
        stream_part, _, suffix = tail.rpartition("@")
        try:
            owner = int(suffix)
        except ValueError:
            continue
        stream = ("f3d:" + (m + "@" if m else "") + stream_part.replace("f3d%3A", "", 1)) if stream_part.startswith("f3d%3A") else None
        base = stem.get(sid) or ("f3d:" + (m + "@" if m else "") + "model:sketch-entity#100:"
                                 + quote("f3d:model:sketch#" + tail, safe="[]/"))
        base += "p"
        cands = sorted(by_owner.get((stream, owner), []), key=lambda s: s.get("persistent_id", 0))
        for s in cands:
            i = base + str(s.get("persistent_id"))
            if i not in have:
                out[sid] = i
                break
    return out


def _op(x, origin):
    """A v11 constraint operand as the v10 one (a `{kind, value}` dict or a bare id)."""
    if not isinstance(x, dict):
        return x
    if x.get("kind") == "frame" and x.get("value") == "origin" and origin:
        return {"kind": "entity", "value": origin}
    return x


_PID = re.compile(r"%40\d+[pc](\d+)")


def _point_order(x):
    i = x.get("value") if isinstance(x, dict) else x
    m = _PID.search(i or "") if isinstance(i, str) else None
    return int(m.group(1)) if m else -1


def _param(v):
    if isinstance(v, dict) and v.get("kind") == "parameter":
        return v.get("value")
    return None


def constraint_definition(rel: dict, origin: str | None) -> dict:
    k = rel.get("kind")
    v = rel.get("value") or {}
    op = lambda x: _op(x, origin)  # noqa: E731
    if k in ("horizontal", "vertical") and "a" in v and "b" not in v:
        return {"kind": k, "entity": op(v["a"])}
    if k in ("horizontal", "vertical") and "b" in v:
        return {"kind": "same_coordinate", "relation": k, "first": op(v["a"]), "second": op(v["b"])}
    if k in ("perpendicular", "parallel", "tangent", "concentric", "collinear"):
        return {"kind": k, "first": op(v.get("a")), "second": op(v.get("b"))}
    if k == "equal":
        ms = [op(x) for x in v.get("members") or []]
        return {"kind": "equal", "first": ms[0] if ms else None, "second": ms[1] if len(ms) > 1 else None}
    if k == "coincident":
        a, b = op(v.get("a")), op(v.get("b"))
        if any(isinstance(x, dict) and x.get("kind") not in (None, "entity") for x in (a, b)):
            return {"kind": "coincident_loci", "loci": [a, b]}
        return {"kind": "coincident", "entities": [a, b]}
    if k == "distance":
        along = (v.get("along") or {}).get("kind")
        a, b, prm = op(v.get("a")), op(v.get("b")), _param(v.get("value"))
        if along in ("horizontal", "vertical"):
            # v10 names the two points in the order of their sketch ids
            a, b = sorted((a, b), key=_point_order)
        if along == "horizontal":
            return {"kind": "horizontal_distance", "first": a, "second": b, "parameter": prm}
        if along == "vertical":
            return {"kind": "vertical_distance", "first": a, "second": b, "parameter": prm}
        return {"kind": "distance", "entities": [x for x in (a, b) if x is not None], "parameter": prm}
    if k == "radial":
        meas = v.get("measure")
        meas = meas.get("kind") if isinstance(meas, dict) else meas
        return {"kind": "radius" if meas == "radius" else "diameter", "entity": op(v.get("of")),
                "parameter": _param(v.get("value"))}
    if k == "symmetric":
        return {"kind": "symmetric", "first": op(v.get("a")), "second": op(v.get("b")), "axis": op(v.get("about"))}
    if k == "midpoint":
        return {"kind": "midpoint", "point": op(v.get("point")), "entity": op(v.get("of"))}
    if k == "angle":
        bt = v.get("between") or []
        if isinstance(bt, dict):
            bt = bt.get("value") or []
        bt = [op(x) for x in bt]
        return {"kind": "angle", "first": bt[0] if bt else None, "second": bt[1] if len(bt) > 1 else None,
                "parameter": _param(v.get("value"))}
    if k in ("fix", "fixed"):
        return {"kind": "fix", "entity": op(v.get("a") or v.get("entity"))}
    return {"kind": k, "v11": v}


def constraint_records(ir: dict) -> list[dict]:
    design = ir.get("design") or {}
    origins = _origin_ids(ir)
    out = []
    for c in design.get("sketch_constraints") or []:
        out.append({"id": c["id"], "sketch": c.get("sketch"), "native_ref": c.get("native_ref"),
                    "definition": constraint_definition(c.get("relation") or {}, origins.get(c.get("sketch")))})
    return out
