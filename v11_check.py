#!/usr/bin/env python3
"""Path B harness: compare each v11-translated record with its v10 original, field by field.

    v11_check.py V10_DIR UP_DIR [--piece A|C ...] [--examples N] [--only SUBSTR] [--json OUT]

V10_DIR holds `<name>.ir.json` decodes from the v10 decoder (`wire_omitted` arenas); UP_DIR holds
decodes of the same files with the upstream decoder (`design`). Records are paired by id (the
ids agree between the two decoders). For each piece and field the harness counts matches,
mismatches, and records found on one side only; `--examples` prints the first differences.

Later pieces add themselves to PIECES: an entry names the v10 arena, the translator (v11 IR ->
v10-shaped records) and the fields the converter reads, each with an optional normaliser.
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import constraints  # noqa: E402
import copy  # noqa: E402
import ir_compat  # noqa: E402
import joints  # noqa: E402
import v11_features  # noqa: E402
import v11_joints  # noqa: E402
import v11_ops  # noqa: E402
import v11_params  # noqa: E402
import v11_picks  # noqa: E402
import v11_sketch  # noqa: E402


def _nomember(x):
    """v10 names a member's sketch without the `f3d:<member>.f3d@` prefix v11 ids carry."""
    return re.sub(r"^f3d:[^@\"]+\.f3d@", "f3d:", x) if isinstance(x, str) else x


def _set(x):
    return sorted(x or [])


#: D1: per v10 operation kind, the definition fields compared (the converter reads these)
D1_FIELDS = {
    "extrude": ("direction", "extent", "op", "profile", "solid", "start"),
    "revolve": ("construction.value.axis", "construction.value.extent", "construction.value.profile",
                "construction.value.solid", "op"),
    "unresolved": ("family",),
    "hole": ("bottom", "extent", "face", "placements", "profile", "shape"),
    "cosmetic_thread": ("designation", "diameter", "extent", "face", "modeled", "pitch", "standard"),
    "block": ("dimensions", "op", "placement"),
    "primitive": ("op", "placement", "solid"),
    "sphere": ("center", "op", "radius"),
    "datum_plane": ("frame",),
    "datum_axis": ("axis.direction", "axis.origin"),
    "datum_point": ("construction", "position"),
    "pattern": ("pattern", "seeds"),
    "combine": ("keep_tools", "op", "operands"),
    "move_body": ("bodies", "copies", "translation", "transform"),
    "delete_body": ("bodies", "mode"),
    "split_body": ("extend_tool", "targets", "tool"),
    "base_feature": ("bodies",),
    "insert_bodies": ("bodies",),
    "insert_component": ("occurrence",),
    "native": ("kind", "parameters"),
    "fillet": ("groups",),
    "component_transfer": ("component", "mode", "occurrence", "target_owner"),
    "chamfer": ("flip_direction", "groups"),
}
D2_FIELDS = {**{k: None for k in ("kind", "angle", "translation_offset", "distance", "linear_limits", "angular_limits",
                                    "frame_sense", "suppressed", "drives", "connectors")},
             **{f"c{i}.{k}": ("points" if k == "frame" else None) for i in (0, 1)
                for k in ("container", "object", "subelements", "frame", "detached", "occ")}}
_HID = re.compile(r'f3d:(?:[^"@]+@)?history-input:(edge|face|body)#[^"]*:(\d+)"')
_SID = re.compile(r'f3d:(?:[^"@]+@)?history-input:state#[^"]*"')


_SLOT = re.compile(r"[#:](\d+)$")


def _sel(x):
    """A body/face/edge selection -> what the converter resolves it to: `{"slots": [...]}` when the
    selection names B-rep slots (historical ids, resolved B-rep ids, generated local ids), else
    `{"native": id}` (the operand the converter resolves through the raw records)."""
    k, v = x.get("kind"), x.get("value")
    ids = []
    if k in ("historical", "historical_partial", "resolved") and isinstance(v, dict):
        ids = [i for key in ("bodies", "faces", "edges") for i in v.get(key) or []]
    elif k in ("generated",) and isinstance(v, dict):
        return {"slots": sorted(int(b.get("local_id")) for b in v.get("bodies") or [])} if v.get("bodies") else {"native": v.get("native")}
    elif k in ("resolved_set", "generated_set", "historical_set") and isinstance(v, dict):
        out = []
        for m in v.get("members") or []:
            b = m.get("body")
            if isinstance(b, dict):
                out.append(int(b.get("local_id")))
            elif isinstance(b, str) and _SLOT.search(b):
                out.append(int(_SLOT.search(b).group(1)))
            else:
                return {"native": [m.get("native") for m in v.get("members") or []]}
        return {"slots": sorted(out)}
    elif k == "native_set":
        return {"native": v}
    elif k == "native":
        return {"native": v}
    slots = sorted(int(_SLOT.search(i).group(1)) for i in ids if isinstance(i, str) and _SLOT.search(i))
    if slots:
        return {"slots": slots}
    return {"native": v.get("native") if isinstance(v, dict) else v}


_SEL_KINDS = {"historical", "historical_partial", "resolved", "generated", "resolved_set", "generated_set",
              "historical_set", "native_set", "native"}


def _sels(x):
    if isinstance(x, dict):
        if isinstance(x.get("kind"), str) and x["kind"] in _SEL_KINDS and set(x) == {"kind", "value"}:
            return _sel(x)
        return {k: _sels(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_sels(v) for v in x]
    return x


def _d1_norm(x):
    """Selections reduced to what the converter resolves (`_sel`); remaining history ids ->
    `kind:slot`, state ids -> `state`."""
    if x is None:
        return None
    s = json.dumps(_norm6(_sels(x)), sort_keys=True)
    s = _HID.sub(lambda m: f'{m.group(1)}:{m.group(2)}"', s)
    s = _SID.sub('state"', s)
    return json.loads(s)


def _norm6(v):
    if isinstance(v, float):
        return round(v, 6) + 0.0
    if isinstance(v, dict):
        return {k: _norm6(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_norm6(x) for x in v]
    return v


def _d1_view(recs):
    out = []
    for r in recs:
        v = ((r.get("definition") or {}).get("value")) or {}
        k, val = v.get("kind"), v.get("value") or {}
        if k not in D1_FIELDS:
            continue
        row = {"id": r["id"], "kind": k}
        sub = row.setdefault(k, {})
        for fld in D1_FIELDS[k]:
            *head, last = fld.split(".")
            t = sub
            for h in head:
                t = t.setdefault(h, {})
            t[last] = _d1_norm(_get(val, fld))
        out.append(row)
    return out


PIECES = {
    "A": [("features", v11_features.feature_records, {
        "name": None, "source_tag": None, "product_definition": None, "suppressed": bool,
        "dependencies": _set, "ordinal": None, "ordinal_order": "order"})],
    "C": [("parameters", v11_params.parameter_records, {
        "name": None, "expression": None, "value": None, "owner": None,
        "properties.unit": None, "properties.source_kind": None, "properties.owner_record_index": None}),
          ("sketch_constraints", v11_params.constraint_records, {
              "sketch": None, "definition": "constraint"})],
    "B": [("sketches", v11_sketch.sketch_records, {
        "name": None, "placement.kind": None, "placement.frame": None, "profiles": None}),
          ("sketch_entities", v11_sketch.entity_records, {
              "sketch": None, "construction": bool, "geometry": None, "endpoint_refs": None})],
    # E: per feature, the picked slots and the source properties the converter reads (v10 side
    # derived from the definitions' historical picks and feature_input_topologies)
    "E": [("features", lambda ir: _picks_view_v11(ir), {
        "edges": None, "faces": None, "bodies": None,
        "sp.reference:0": None, "sp.references": None, "sp.hole": None, "sp.parameter": None,
        "sp.edge_midpoints": "points", "sp.extrude_to_distance": None, "sp.historical_face_sketch": _nomember,
        "sp.historical_face_profiles": None, "sp.historical_face_offset": None,
        "topo.faces": None, "topo.owners": None, "topo.edges": "points", "topo.writers": None},
           lambda ir: _picks_view_v10(ir))],
    # D1: operation definitions (v11_ops), per v10 kind and field, ids reduced to B-rep slots
    "D1": [("features", lambda ir: _d1_view(v11_ops.operation_records(ir)),
            {"kind": None, **{f"{k}.{f}": None for k, fs in D1_FIELDS.items() for f in fs}},
            lambda ir: _d1_view((ir.get("wire_omitted") or {}).get("features") or []))],
    # D2: assembly joints (v11_joints), flattened to the fields joints.py reads; c*.occ is the
    # occurrence joints.py places the connector on (external connectors bound as joints.py does)
    "D2": [("assembly_joints", lambda ir: _d2_view(v11_joints.joint_records(ir), None), D2_FIELDS,
            lambda ir: _d2_view((ir.get("wire_omitted") or {}).get("assembly_joints") or [], ir)),
           ("features", v11_joints.joint_features, {"definition": None},
            lambda ir: [f for f in (ir.get("wire_omitted") or {}).get("features") or [] if _d2_feature(f)])],
}

def _d2_feature(f):
    d = f.get("definition") or {}
    v = d.get("value") or {}
    return d.get("kind") == "operation" and (v.get("kind") == "assembly_joint" or (
        v.get("kind") == "native" and (v.get("value") or {}).get("kind") == "Assemble"))


def _d2_view(recs, v10_ir):
    """Joint records flattened; v10_ir (the v10 decode) binds external connectors as joints.py does."""
    ext = {}
    if v10_ir is not None and any(c["operand"]["container"].get("kind") == "external" for r in recs
                                  for c in ((r.get("operands") or {}).get("value") or {}).get("connectors") or []):
        m = ir_compat.upgrade(copy.deepcopy(v10_ir))["model"]
        ext = joints.external_connectors(m, {o["id"]: o for o in m.get("occurrences", [])})
    out = []
    for r in recs:
        val = (r.get("operands") or {}).get("value") or {}
        kind = val.get("kind") or {}
        cons = val.get("connectors") or []
        v = {"id": r["id"], "kind": kind.get("kind"), "frame_sense": val.get("frame_sense"),
             "suppressed": bool(r.get("suppressed")), "drives": r.get("drives"), "connectors": len(cons)}
        for k in ("angle", "translation_offset", "distance", "linear_limits", "angular_limits"):
            v[k] = kind.get(k)
        for i, c in enumerate(cons[:2]):
            ct = c["operand"]["container"]
            occ = ct.get("occurrence") if ct.get("kind") == "occurrence" else \
                ext.get((ct.get("external_document") or {}).get("document_id")) if ct.get("kind") == "external" else "root"
            v[f"c{i}"] = {"container": ct, "object": c["operand"].get("object"), "subelements": c["operand"].get("subelements"),
                          "frame": c.get("frame"), "detached": c.get("detached"), "occ": occ}
        out.append(v)
    return out


_HIST = re.compile(r'"f3d:history-input:(edge|face|body)#[^"]*:(\d+)"')
_SP_PREFIX = ("hole:", "parameter:")


def _sp_view(sp):
    out = {k: sp.get(k) for k in ("reference:0", "edge_midpoints", "extrude_to_distance", "historical_face_sketch",
                                  "historical_face_profiles", "historical_face_offset")}
    out["references"] = [sp[k] for k in sorted((k for k in sp if k.startswith("reference:")), key=lambda k: int(k[10:]))] or None
    for pre in _SP_PREFIX:
        out[pre[:-1]] = {k: v for k, v in sp.items() if k.startswith(pre)} or None
    return out


def _topo_view(t):
    if not t:
        return {"faces": None, "owners": None, "edges": None, "writers": None}
    sl = lambda x: int(x.rsplit(":", 1)[1])  # noqa: E731
    faces = {sl(g["face"]): [g["surface"].get("kind"), g["surface"].get("normal"), bool(g.get("reversed"))]
             for g in t.get("face_geometry") or []}
    edges = {sl(g["edge"]): [g.get("start"), g.get("end"), g.get("interior")] for g in t.get("edge_geometry") or []}
    owners = {sl(o["face"]): sl(o["body"]) for o in t.get("face_owners") or []}
    # the converter reads a writer only for a body that owns a picked face
    writers = {sl(b["body"]): b.get("writer") for b in t.get("body_writers") or [] if sl(b["body"]) in owners.values()}
    return {"faces": {str(k): faces[k] for k in sorted(faces)} or None, "owners": {str(k): owners[k] for k in sorted(owners)} or None,
            "edges": {str(k): edges[k] for k in sorted(edges)} or None, "writers": {str(k): writers[k] for k in sorted(writers)} or None}


def _picks_view_v10(ir):
    w = ir.get("wire_omitted") or {}
    tops = {t.get("input_of"): t for t in w.get("feature_input_topologies") or [] if t.get("face_geometry") or t.get("edge_geometry")}
    out = []
    for f in w.get("features") or []:
        got = {"edge": [], "face": [], "body": []}
        for k, n in _HIST.findall(json.dumps(f.get("definition"))):
            got[k].append(int(n))
        out.append({"id": f["id"], "edges": sorted(set(got["edge"])) or None, "faces": sorted(set(got["face"])) or None,
                    "bodies": sorted(set(got["body"])) or None, "sp": _sp_view(f.get("source_properties") or {}),
                    "topo": _topo_view(tops.get(f["id"]))})
    return out


def _picks_view_v11(ir):
    out = []
    for fid, fp in v11_picks.resolve(ir).items():
        out.append({"id": fid, "edges": sorted(set(fp.slots("edge"))) or None, "faces": sorted(set(fp.slots("face"))) or None,
                    "bodies": sorted(set(fp.slots("body"))) or None, "sp": _sp_view(fp["source_properties"]),
                    "topo": _topo_view(fp["topology"])})
    return out


def _points(v):
    """Points compared to 1e-3 mm."""
    if isinstance(v, str):
        return [[round(float(c), 3) + 0.0 for c in t.split(",")] for t in v.split(";") if t.strip()]
    return json.loads(json.dumps(v), parse_float=lambda x: round(float(x), 3) + 0.0) if v is not None else None


def _get(r, path):
    for k in path.split("."):
        if not isinstance(r, dict):
            return None
        r = r.get(k)
    return r


def _norm_value(v):
    if isinstance(v, float):
        return round(v, 9)
    if isinstance(v, dict):
        return {k: _norm_value(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_norm_value(x) for x in v]
    return v


#: constraint kinds constraints.carry maps to commands; the rest it counts as "not mapped"
READ_KINDS = {"horizontal", "vertical", "coincident", "coincident_loci", "midpoint", "symmetric", "fix", "fixed",
              *constraints.PAIRED, *constraints.DIMENSIONS}


def _unwrap(x):
    """`{kind: entity, value: id}` and a bare id are the same operand to constraints.py."""
    if isinstance(x, dict) and x.get("kind") == "entity" and set(x) == {"kind", "value"}:
        return x["value"]
    if isinstance(x, list):
        return [_unwrap(y) for y in x]
    return x


def _constraint_view(d):
    """The parts of a v10 constraint definition constraints.py reads."""
    if not isinstance(d, dict):
        return d
    if d.get("kind") not in READ_KINDS:  # a kind constraints.py skips: only "skipped" matters
        return {"kind": "(not read)"}
    if d.get("kind") == "coincident_loci":  # constraints.py reads both kinds the same way
        d = {"kind": "coincident", "entities": d.get("loci")}
    keep = ("kind", "entity", "first", "second", "entities", "loci", "point", "line", "axis", "parameter")
    return _norm_value({k: _unwrap(d[k]) for k in keep if k in d and d[k] is not None})


def compare(v10_ir: dict, up_ir: dict, pieces, stats, examples, name, limit):
    w = v10_ir.get("wire_omitted") or {}
    for p in pieces:
        for entry in PIECES[p]:
            arena, fn, fields = entry[:3]
            src = entry[3](v10_ir) if len(entry) > 3 else w.get(arena) or []
            old = {r["id"]: r for r in src if "id" in r}
            new = {r["id"]: r for r in fn(up_ir)}
            st = stats[(p, arena)]
            for i in old.keys() - new.keys():
                st["only_v10"] += 1
                _ex(examples, (p, arena, "only_v10"), limit, name, i, old[i].get("source_tag") or old[i].get("name") or (old[i].get("definition") or {}).get("kind"))
            for i in new.keys() - old.keys():
                st["only_v11"] += 1
                _ex(examples, (p, arena, "only_v11"), limit, name, i, new[i].get("source_tag") or new[i].get("name") or (new[i].get("definition") or {}).get("kind"))
            both = sorted(old.keys() & new.keys())
            st["paired"] += len(both)
            for fld, norm in fields.items():
                if norm == "order":
                    # relative order of the paired records
                    a = sorted(both, key=lambda i: (old[i].get("ordinal") if old[i].get("ordinal") is not None else 1 << 30, i))
                    b = sorted(both, key=lambda i: (new[i].get("ordinal") if new[i].get("ordinal") is not None else 1 << 30, i))
                    ok = a == b
                    st[fld + ":ok" if ok else fld + ":bad"] += 1  # per file
                    if not ok:
                        k = next(j for j in range(len(a)) if a[j] != b[j])
                        _ex(examples, (p, arena, fld), limit, name, a[k], f"v10 next {old[a[k]].get('source_tag')} / v11 next {new[b[k]].get('source_tag')}")
                    continue
                for i in both:
                    x, y = _get(old[i], fld), _get(new[i], fld)
                    if norm == "constraint":
                        x, y = _constraint_view(x), _constraint_view(y)
                    elif norm == "points":
                        x, y = _points(x), _points(y)
                    elif norm:
                        x, y = norm(x), norm(y)
                    else:
                        x, y = _norm_value(x), _norm_value(y)
                    if p in ("E", "D1", "D2") and x in (None, [], "", {}) and y in (None, [], "", {}):
                        continue  # neither side has it
                    if x == y:
                        st[fld + ":ok"] += 1
                    elif p in ("E", "D1", "D2") and x in (None, [], "", {}) and y not in (None, [], "", {}):
                        st[fld + ":v11-gain"] += 1
                        _ex(examples, (p, arena, fld + ":v11-gain"), limit, name, i, f"v11={json.dumps(y)[:200]}")
                    elif p in ("E", "D1", "D2") and y in (None, [], "", {}):
                        st[fld + ":v11-missing"] += 1
                        _ex(examples, (p, arena, fld + ":v11-missing"), limit, name, i, f"v10={json.dumps(x)[:300]}")
                    elif norm == "constraint" and x == {"kind": "(not read)"}:
                        # v10 kept it as a kind constraints.py skips; v11 types it (a gain)
                        st[fld + ":v11-gain"] += 1
                        _ex(examples, (p, arena, fld + ":v11-gain"), limit, name, i, f"v11={json.dumps(y)[:200]}")
                    else:
                        st[fld + ":bad"] += 1
                        _ex(examples, (p, arena, fld), limit, name, i, f"v10={json.dumps(x)[:300]}  v11={json.dumps(y)[:300]}")


def _ex(examples, key, limit, name, i, what):
    lst = examples[key]
    if len(lst) < limit:
        lst.append(f"{name}: {i[-60:]}: {what}")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("v10_dir")
    ap.add_argument("up_dir")
    ap.add_argument("--piece", action="append", choices=sorted(PIECES))
    ap.add_argument("--examples", type=int, default=0)
    ap.add_argument("--only")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    pieces = a.piece or sorted(PIECES)
    stats = collections.defaultdict(collections.Counter)
    examples = collections.defaultdict(list)
    per_file = {}
    for f in sorted(glob.glob(os.path.join(a.v10_dir, "*.ir.json"))):
        name = os.path.basename(f)[: -len(".ir.json")]
        if a.only and a.only not in name:
            continue
        g = os.path.join(a.up_dir, os.path.basename(f))
        if not os.path.exists(g):
            print(f"skip {name}: no upstream decode", file=sys.stderr)
            continue
        with open(f) as h:
            v10 = json.load(h)
        with open(g) as h:
            up = json.load(h)
        before = {k: collections.Counter(v) for k, v in stats.items()}
        compare(v10, up, pieces, stats, examples, name, a.examples)
        per_file[name] = {f"{k[0]}/{k[1]}": {c: n - before.get(k, {}).get(c, 0) for c, n in v.items()
                                              if n - before.get(k, {}).get(c, 0) and (":bad" in c or c.startswith("only"))}
                          for k, v in stats.items()}
    for (p, arena), st in sorted(stats.items()):
        print(f"== piece {p} {arena}: paired {st['paired']}, only v10 {st['only_v10']}, only v11 {st['only_v11']}")
        flds = sorted({k.rsplit(':', 1)[0] for k in st if k.endswith((":ok", ":bad", ":v11-gain", ":v11-missing"))})
        for fld in flds:
            gain, miss = st[fld + ":v11-gain"], st[fld + ":v11-missing"]
            print(f"   {fld:32s} ok {st[fld + ':ok']:6d}  bad {st[fld + ':bad']:6d}" + (f"  v11 gain {gain}" if gain else "")
                  + (f"  v11 missing {miss}" if miss else ""))
    for k, lst in sorted(examples.items()):
        print("--", "/".join(k))
        for e in lst:
            print("   ", e)
    if a.json:
        with open(a.json, "w") as h:
            json.dump({"totals": {f"{k[0]}/{k[1]}": dict(v) for k, v in stats.items()}, "per_file": per_file,
                       "examples": {"/".join(k): v for k, v in examples.items()}}, h, indent=1)


if __name__ == "__main__":
    main()
