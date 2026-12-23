"""Path B, piece A: v10 feature records from the CADIR v11 `design.features`.

Upstream cadmpeg (v11) no longer writes the v10 `wire_omitted.features` arena. This module
rebuilds, for each v11 feature, the record fields the converter reads that v11 states
differently or not at all:

* `ordinal`: the root timeline first, then each member's timeline in the order of the member's
  first occurrence, from the native timeline records (`design_feature_timelines`), whose items
  are the record indices of the feature scopes;
* `source_tag`: the kind name of the feature's native parameter scope
  (`design_parameter_scopes[].kind`, e.g. "Extrude", "Joint", "CopyPaste", "Screw");
* `product_definition`: the component that owns the feature's native scope
  (`product_owner`), else the archive member that owns it (None for the root design);
* `suppressed`: the literal of v11's `suppressed`;
* `dependencies`: the features that the typed operation refers to (sketch owners, datum and
  pattern-seed features, owners of parameters named in its expressions) plus the history
  predecessor, the scope whose history state this one continues (as the v10 decoder did);
* `name`, `id`, `native_ref`, and v11's typed `definition` unchanged.

Entry point: `feature_records(ir)`. Not wired into the conversion yet (step F).
"""
from __future__ import annotations

import json
import re

_MEMBER = re.compile(r"^f3d:([^@/]+\.f3d)@")


def member_of(native_id: str | None) -> str:
    """The archive member prefix of a native or model id ('' for the root design)."""
    m = _MEMBER.match(native_id or "")
    return m.group(1) if m else ""


def _pd_of(member: str) -> str | None:
    return f"f3d:xref:product-definition#{member}" if member else None


def _product(scope: dict, f: dict, pds: set[str]) -> str | None:
    """The component that owns the feature's scope when it is a product definition, else the
    archive member (None: root design)."""
    o = scope.get("product_owner") or {}
    if o.get("kind") == "component" and o.get("value") in pds:
        return o["value"]
    return _pd_of(member_of(f["id"]))


def _member_order(ir: dict) -> list[str]:
    """Members in v10's order: depth first through the occurrence tree, starting at the root
    design, each container's occurrences in the order of their ids, a member at its first
    occurrence."""
    children: dict[str, list[tuple[str, str]]] = {}
    for o in (ir.get("model") or {}).get("occurrences") or []:
        p = str(o.get("prototype") or "")
        if "product-definition#" not in p:
            continue
        children.setdefault(member_of(o.get("id")), []).append((str(o.get("id")), p.rsplit("#", 1)[-1]))
    out: list[str] = []

    def visit(container: str):
        for _, m in sorted(children.get(container, [])):
            if m and m not in out:
                out.append(m)
                visit(m)

    visit("")
    for c in sorted(children):  # containers the root does not reach
        visit(c)
    return out


def _scopes(ir: dict) -> list[dict]:
    return ((ir.get("native") or {}).get("f3d") or {}).get("design_parameter_scopes") or []


def _container_timelines(ir: dict, feats: list[dict], nat: dict) -> list[dict]:
    """Timeline records for the timelines the native arena no longer lists. Upstream #4122
    (21 Dec) drops source-backed native records no neutral record links to when the decode keeps
    the source image, which leaves `design_feature_timelines` with the root's timeline only. The
    ordered `design.containers` still name every timeline (its native id, URL-encoded, without
    the member prefix, ends the container id) and its features in order; their item record
    indices are the features' scope record indices. Items that are no feature are not listed,
    so ordinals keep the order, not the v10 numbers."""
    from urllib.parse import unquote

    have = {t.get("id") for t in nat.get("design_feature_timelines") or []}
    rec = {s["id"]: s["record_index"] for s in _scopes(ir)}
    ref = {f["id"]: f.get("native_ref") for f in feats}
    out = []
    for c in (ir.get("design") or {}).get("containers") or []:
        v = c.get("value") if isinstance(c, dict) else None
        if not isinstance(v, dict) or v.get("kind") != "timeline":
            continue
        cid = str(v.get("id", ""))
        tail = unquote(re.split(r"timeline#\d+:", cid, maxsplit=1)[-1])
        m = member_of(cid)
        nid = f"f3d:{m}@{tail[4:]}" if m and tail.startswith("f3d:") else tail
        if "design-feature-timeline#" not in nid or nid in have:
            continue
        items = [rec.get(ref.get(m.get("value"))) for m in v.get("members") or [] if m.get("kind") == "feature"]
        items = [r for r in items if r is not None]
        # features v11 names by their record (a new component's timeline item) are in no
        # container: each goes just before the item whose record follows it most closely
        for f in feats:
            tail = f["id"].rsplit(":", 1)[-1]
            if member_of(f["id"]) != m or not (tail.isdigit() and f["id"].rsplit(":", 1)[0].endswith(".dat")):
                continue
            r = int(tail)
            after = [x for x in items if x > r]
            if r not in items and after:
                items.insert(items.index(min(after)), r)
        out.append({"id": nid, "byte_offset": int(nid.rsplit("#", 1)[1]), "item_record_indices": items})
    return out


def _ordinals(ir: dict, feats: list[dict]) -> dict[str, int]:
    nat = (ir.get("native") or {}).get("f3d") or {}
    scope_feat = {f.get("native_ref"): f["id"] for f in feats if f.get("native_ref")}
    by_rec = {(member_of(s["id"]), s["record_index"]): scope_feat.get(s["id"]) for s in _scopes(ir)}
    tls = list(nat.get("design_feature_timelines") or []) + _container_timelines(ir, feats, nat)
    members = _member_order(ir)
    rank = {m: i for i, m in enumerate(members)}

    def key(t):
        m = member_of(t["id"])
        return (0 if not m else 1, rank.get(m, len(rank)), m, t.get("source_ordinal", 0), t.get("byte_offset", 0))

    # features v11 names by the record itself (no parameter scope), e.g. `...BulkStream.dat:260`
    for f in feats:
        tail = f["id"].rsplit(":", 1)[-1]
        if tail.isdigit() and f["id"].rsplit(":", 1)[0].endswith(".dat"):
            by_rec.setdefault((member_of(f["id"]), int(tail)), f["id"])
    # v10's ordinal is the position in the timelines, counting every item (also items that are
    # not features); an item may name the record just before the feature's scope
    # v10 also has a feature per member with user parameters (its document parameter table),
    # placed just before that member's timeline
    user_tables = {member_of(p["id"]) for p in (ir.get("design") or {}).get("parameters") or []
                   if not p.get("owner") and member_of(p["id"])}
    listed_ids = set()
    for t in tls:
        m = member_of(t["id"])
        items = set(t.get("item_record_indices") or [])
        for r in items:
            for r_ in (r, r + 1):
                if by_rec.get((m, r_)):
                    listed_ids.add(by_rec[(m, r_)])
    rec_of = {scope_feat.get(s_["id"]): s_["record_index"] for s_ in _scopes(ir)}
    unlisted: dict[str, list[str]] = {}
    for f in feats:
        if f["id"] not in listed_ids and rec_of.get(f["id"]) is not None:
            unlisted.setdefault(member_of(f["id"]), []).append(f["id"])
    for v in unlisted.values():
        v.sort(key=lambda i: rec_of[i])
    out: dict[str, int] = {}
    pos = 0
    done_tables: set[str] = set()
    for t in sorted(tls, key=key):
        m = member_of(t["id"])
        if m not in done_tables:
            done_tables.add(m)
            if m in user_tables:
                pos += 1
            # a member's features no timeline lists (a derived base feature) come first
            for fid in unlisted.get(m, []):
                out[fid] = pos
                pos += 1
        items = t.get("item_record_indices") or []
        listed = set(items)
        for r in items:
            fid = by_rec.get((m, r))
            if fid is None and (r + 1) not in listed:
                fid = by_rec.get((m, r + 1))
            if fid and fid not in out:
                out[fid] = pos
            pos += 1
    # features no timeline lists: after the timelines, in v11's order
    for f in feats:
        if f["id"] not in out:
            out[f["id"]] = pos
            pos += 1
    return out


def _walk_ids(x, out: set[str]):
    if isinstance(x, str):
        if x.startswith("f3d:"):
            out.add(x)
    elif isinstance(x, dict):
        for v in x.values():
            _walk_ids(v, out)
    elif isinstance(x, list):
        for v in x:
            _walk_ids(v, out)


def _history_predecessors(ir: dict, feats: list[dict]) -> dict[str, str]:
    """feature id -> the feature whose scope's history state this feature's scope continues
    (followed through scopes that are not features), as the v10 decoder's ScopeHistoryGraph."""
    nat = (ir.get("native") or {}).get("f3d") or {}
    scope_feat = {f.get("native_ref"): f["id"] for f in feats if f.get("native_ref")}
    spaces: dict[str, list[int]] = {}
    for s in nat.get("design_component_naming_spaces") or []:
        spaces.setdefault(_stream(s["id"]), []).append(s.get("component_record_index", 0))

    def ns(s):
        sp = spaces.get(_stream(s["id"]))
        if not sp:
            return -1
        c = [x for x in sp if x <= s["record_index"]]
        return max(c) if c else None

    by_state: dict[tuple, list[dict]] = {}
    for s in _scopes(ir):
        if s.get("history_state_id") is None:
            continue
        by_state.setdefault((_stream(s["id"]), ns(s), s["history_state_id"]), []).append(s)
    out: dict[str, str] = {}
    for s in _scopes(ir):
        fid = scope_feat.get(s["id"])
        st = s.get("previous_history_state_id")
        if fid is None or st is None:
            continue
        cur, seen = s, set()
        while True:
            c = by_state.get((_stream(s["id"]), ns(s), st))
            if not c or len(c) != 1 or c[0]["id"] == s["id"] or c[0]["id"] in seen:
                break
            cur = c[0]
            if cur["id"] in scope_feat:
                if scope_feat[cur["id"]] != fid:
                    out[fid] = scope_feat[cur["id"]]
                break
            seen.add(cur["id"])
            st = cur.get("previous_history_state_id")
            if st is None or st == cur.get("history_state_id"):
                break
    return out


def _stream(native_id: str) -> str:
    return native_id.rsplit(":", 1)[0]


def feature_records(ir: dict) -> list[dict]:
    """v10-shaped feature records (piece A fields) for every v11 feature."""
    design = ir.get("design") or {}
    feats = design.get("features") or []
    scopes = {s["id"]: s for s in _scopes(ir)}
    ords = _ordinals(ir, feats)
    ids = {f["id"] for f in feats}
    sketch_owner = {s["id"]: s.get("owner") for s in design.get("sketches") or []}
    param_owner = {}
    for p in design.get("parameters") or []:
        o = p.get("owner") or {}
        if o.get("kind") == "feature":
            param_owner[p["id"]] = o.get("value")
    pred = _history_predecessors(ir, feats)
    pds = {p["id"] for p in (ir.get("model") or {}).get("product_definitions") or []}
    out = []
    for f in feats:
        s = scopes.get(f.get("native_ref")) or {}
        sup = f.get("suppressed")
        if isinstance(sup, dict):
            sup = sup.get("value") if sup.get("kind") == "literal" else bool(sup.get("value"))
        refs: set[str] = set()
        _walk_ids(f.get("definition"), refs)
        deps = set()
        for r in refs:
            if r in ids:
                deps.add(r)
            elif r in sketch_owner and sketch_owner[r] in ids:
                deps.add(sketch_owner[r])
            elif r in param_owner and param_owner[r] in ids:
                deps.add(param_owner[r])
        if f["id"] in pred:
            deps.add(pred[f["id"]])
        deps.discard(f["id"])
        out.append({
            "id": f["id"],
            "name": f.get("name"),
            "native_ref": f.get("native_ref"),
            "ordinal": ords.get(f["id"]),
            "source_tag": s.get("kind"),
            "product_definition": _product(s, f, pds),
            "suppressed": bool(sup) if sup is not None else False,
            "dependencies": sorted(deps),
            "definition": f.get("definition"),
        })
    return out
