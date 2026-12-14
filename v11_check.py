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
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import constraints  # noqa: E402
import v11_features  # noqa: E402
import v11_params  # noqa: E402
import v11_sketch  # noqa: E402


def _set(x):
    return sorted(x or [])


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
}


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
        for arena, fn, fields in PIECES[p]:
            old = {r["id"]: r for r in w.get(arena) or [] if "id" in r}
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
                    elif norm:
                        x, y = norm(x), norm(y)
                    else:
                        x, y = _norm_value(x), _norm_value(y)
                    if x == y:
                        st[fld + ":ok"] += 1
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
        flds = sorted({k.rsplit(':', 1)[0] for k in st if ':' in k and not k.endswith(":v11-gain")})
        for fld in flds:
            gain = st[fld + ":v11-gain"]
            print(f"   {fld:32s} ok {st[fld + ':ok']:6d}  bad {st[fld + ':bad']:6d}" + (f"  v11 gain {gain}" if gain else ""))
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
