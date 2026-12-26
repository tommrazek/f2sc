# cadmpeg pull requests

## Status (25 Dec): wave-4 PRs

Template change #5102 (25 Dec): the Breaking change section stays empty unless the user must act; a better decode is not breaking. C1 and C4 texts follow it.

| PR | Branch (fork) | State | Next step |
|---|---|---|---|
| [#5036](https://github.com/cadmpeg/cadmpeg/pull/5036) (C7, re-projected ring curves) | `w4/c7-reprojected-ring-curves` (196a67d1b7 on 4275e64a14) | **Merged 25 Dec 17:48 UTC by pcurve** (`7aa6009b34`), no review comments | Done |
| [#5103](https://github.com/cadmpeg/cadmpeg/pull/5103) (C1, stale-ring regions) | `w4/c1-stale-ring-regions` (658e2f02a5 on ec9725918e) | Opened 25 Dec after the user's sign-off (text: private/w4-c1/pr-draft.md); adds corpus/f3d/extrude_join_split_piece_stale_ring.f3d (T36 v6) | Wait for CI and review |
| [#5080](https://github.com/cadmpeg/cadmpeg/pull/5080) (C4, hole positions) | `w4/c4-hole-positions` (abdfbdde73 on 465db24f19) | Opened 25 Dec; pcurve's 2 blocking comments fixed (no fallback when edge distances can't fix a point; straightness needs witness evidence), PR text updated, replies posted (user's sign-off) | Wait for re-review |

## Status (23 Dec): path B PRs opened on upstream main 7c9770badf (the user's sign-off, texts in PR-TEXTS-2026-12-23.md)

| PR | Branch (fork) | State | Next step |
|---|---|---|---|
| [#4474](https://github.com/cadmpeg/cadmpeg/pull/4474) (PR 1, circular-pattern axis records) | `pb/circular-axis-seed-member-list-main-23` (2c20fe6356) | **Merged 23 Dec 10:03 UTC by pcurve** | Done |
| [#4475](https://github.com/cadmpeg/cadmpeg/pull/4475) (PR 3, feature-side profile lanes) | `pb/feature-side-profile-lanes-main-23` (cf3ea286cb) | **Merged 23 Dec 08:50 UTC by pcurve** (`4d56da75ad`) | Done |
| [#4476](https://github.com/cadmpeg/cadmpeg/pull/4476) (PR 8, `decode_full_native`) | `pb/f3d-full-native-opt-out` (6ab621c284) | **Merged 24 Dec** (`eec9342010`) | Done |
| [#4477](https://github.com/cadmpeg/cadmpeg/pull/4477) (PR 4, feature scope follows body history) | `pb/feature-owner-follows-body-history-main-23` (ecc8915020) | **Merged 24 Dec** (`3aba752ec0`) | Done |
| [#4478](https://github.com/cadmpeg/cadmpeg/pull/4478) (PR 6, DR-781 note, docs only) | `pb/dr781-planar-note-23` (57479d3ff5) | **Merged 24 Dec** (`3a965bfe35`) | Done |
| [cadmpeg#3056 reply](https://github.com/cadmpeg/cadmpeg/issues/3056#issuecomment-7983638586) | — | Posted 23 Dec | Answer follow-ups |

All five descriptions were corrected on 23 Dec to the repo rules (AGENTS.md: text refers only to corpus files; docs/formats/README.md: no sample qualifiers; template: provenance sentence for codec and spec changes).
Dropped on 23 Dec (covered upstream): PR 2 (#4210), PR 5 (#4044), PR 7, the T27 regression issue (fixed, likely #4027).
The f2sc default decoder line is fork branch `f2sc/v11` (= #4476's original head 45ed907932 on 7c9770badf); `f2sc/v10` is retired.

## Status (30 Nov, morning)

All from the fork `tommrazek/cadmpeg` against `cadmpeg/cadmpeg` `main`. Merged: #1357–#1364,
#1377, #1378, #2440, #2441. Upstream `main` is at `9f2a3d66fd`, 78 commits past the decoder's base
`947b64ff50`. Still open or not yet opened:

| PR | Branch | State | Next step |
|---|---|---|---|
| [#2260](https://github.com/cadmpeg/cadmpeg/pull/2260) (PR 11) | `f3d/component-insert-binds-external-occurrence` (7a29747528) | Open. **7 Dec:** extended with a second moved-insert variant: a legacy attributed carrier that keeps the moved pose, for a plate dragged and then moved by a joint. A synthetic unit test (`xref/tests/legacy_moved_carrier.rs`) covers it. All §5 checks pass; the branch is 9 commits behind upstream main. Pushed as a fast-forward with the user's word-for-word sign-off, and the description is extended. | **Merged 8 Dec 03:20 by pcurve** (`29583f4f6e`). Done |
| [#2467](https://github.com/cadmpeg/cadmpeg/pull/2467) (PR 14) | `f3d/occurrence-carrier-property-block` (7f748d3084) | **Merged 8 Dec 10:57** (97cbcdaa18 on main) | Done |
| [#2468](https://github.com/cadmpeg/cadmpeg/pull/2468) (PR 15) | `f3d/cylinder-489-frame` (767c4c178f) | **Merged 1 Dec** (08:10). | Done |
| [#2479](https://github.com/cadmpeg/cadmpeg/pull/2479) (PR 16) | `f3d/joint-record-lanes` (67858f85b0) | **Merged 8 Dec 14:07** (e431c808e7 on main), with the malformed-lane fix | Done; PR 18 could now be opened, but the 7 Dec decision is no new upstream PRs unless the user asks |
| PR 18 | **`f3d/joint-record-lane-axes-v11` (29f76c4426, one commit on eabed71eff; on the fork since 1 Dec, no PR yet)**; older `f3d/joint-record-lane-axes` (a92f4a755d) and `rebase30/joint-record-lane-axes` (df87d2e2b8) are superseded | Not opened. Rebased and ported to v11 on 1 Dec; settles the lane axes with T10 and asserts them. All §5 checks and the 86 dependent goldens pass (clippy: only upstream's #2670 lint) | Open after #2479 merges: rebase on main, re-run checks, the user's sign-off (text: PR 18 below) |
| [#2744](https://github.com/cadmpeg/cadmpeg/pull/2744) (PR A) | `f3d/hidden-occurrence-nested-path` (0d727a183d, two commits on upstream main 0457f018a2 of 1 Dec) | **Opened 1 Dec** with the user's signed-off text (branch pushed to the fork); all §5 checks and all 86 goldens pass, except upstream's own #2670 clippy line. | Wait for review |
| PR B | `f3d/feature-owner-follows-body-history-t14-rebased` (d9a142370e, on upstream main 0457f018a2; five commits, the cone-apex fix included) | Local only, not pushed. **1 Dec, afternoon:** rebased on 0457f018a2 (#2721 rewrote `design/owners.rs`; the owner rule is ported to its position-keyed owners, the new `ScopeHistoryGraph` caller in `owners/inputs.rs` takes the timelines, and the manifest takes both new entries). At 6832b913aa all §5 checks and the goldens passed except clippy, which fails only on upstream's own #2670 line; the comparison then showed a second owner change, `film_scanner` WorkPlane2, which was a bug in the owner rule (a feature it moved was not counted as moved, so its mirror plane did not follow); fixed in d9a142370e with a unit test. **The checks and the comparison at d9a142370e are pending: stopped at 15 GB free disk** | Re-run checks and comparison when disk allows; then the user's sign-off on the final text below. Opened after PR D |
| PR C | dropped as a separate PR (user, 1 Dec): the cone-apex commit stays in PR B | — | — |
| [#2747](https://github.com/cadmpeg/cadmpeg/pull/2747) (PR D) | `f3d/primitive-at-origin-no-placement` (74fefe397f: merge of upstream main 98f2ce90e5) | **7 Dec:** merged upstream main 98f2ce90e5 (no conflicts) and pushed with the user's sign-off; every §5 check passes, including clippy (the #2670 failure is gone); the PR's test fails without the change. Opened 1 Dec with the user's sign-off. | Wait for review; PR B follows on top |

The 30 Nov conflicts were in the files every PR adds a line to (the corpus manifest and the
integration-test list), not in decoder code. The pre-rebase heads were 8d555959a2, 29478ba7e0,
22f633041e and a010be3fe9. Review replies of 29 Nov are in the PR threads. Branches live in the
cadmpeg clone beside this repository (`../cadmpeg`); PR work happens in worktrees under
`~/cadmpeg-wt/` (`prfix` for the four open PRs and PR 18, `hid` for PR A, `own` for PR B).

## Pipeline: f2sc work that should become a cadmpeg PR (30 Nov)

Every finding here that belongs in cadmpeg gets a row, from the time it is diagnosed until its PR
merges. The handover session keeps it current. "Upstream overlap" lists the upstream changes
since `947b64ff50` that may already do part of it. Check them before writing a branch.

Saves: T13–T22 and T24–T26 are built in Fusion (30 Nov) and wait for the user's export; T23, T27,
T28 are not built.

| Topic | From | State | Test save | Upstream overlap |
|---|---|---|---|---|
| Hidden occurrence with a nested identity path | ISSUES A16 | Branch (PR A, 0d727a183d on upstream 0457f018a2), text final, waits for sign-off | T13 (in `benchmarks/`, corpus test on the branch) | #2556 checked 1 Dec: already in the old base; hidden state still lives in `hidden_occurrences.rs` |
| Feature owner follows body history | ISSUES A17 | Branch (PR B, `-t14-rebased`, 3a1e97efe5, on upstream 5b6e150087; splits PR C and PR D); T14 passes; no DR-151 exception needed (the paste creates a body in its own component's history) | T14 (in `benchmarks/`, corpus test on the branch) | — |
| Joint lanes about x and y | DR-1081, DR-82 | Branch (PR 18, `f3d/joint-record-lane-axes-v11` 29f76c4426, on #2479's v11 head); all checks pass | T10 (= `corpus/f3d/joint_record_lane_axes.f3d`) | #2703 removed the joint arena: ported to the v11 Joint features |
| Surface Patch boundary as an edge selection | ISSUES D4 | Draft "PR 17": no commits on `f3d/patch-boundary-edge-recipes` yet. One loop resolves; two loops in one patch fail before edge resolution (CHECKLIST) | T4, T11 (in `benchmarks/`) | — |
| Which design an insert names (role GUID in its placement carrier) | ISSUES A12 (second half), B11(b) | Diagnosed in the converter (`rolled_back_occurrences`) | T18, T22 (built, export pending) | — |
| Screw occurrences, insert poses from component paths, inserts bound by display pose | ISSUES A1, A2, A9; SIMPLIFY A1 | Converter inferences | `f2sc_screws`, T22 (built, export pending) | #2260 does part of it |
| Library-screw carriers: two-element path and property block | ISSUES D11 | Diagnosed | T23 (not built) | #2467 is the neighbouring case |
| Thin-extrude wall location | ISSUES D3 | Diagnosed in part (the offset-157 field) | T2, T6, T9, T24 (built, export pending) | — |
| Profile regions with holes, stable profile ids | ISSUES B8, B15, B3; SIMPLIFY A7 | Converter rules (B8 fixed 30 Nov; B15 open) | T15, T16 (built, export pending), T27 (not built) | **#2648** reads Fusion's stored region nesting (exterior or hole per loop): may make B8's rule and B15 cadmpeg's facts |
| Extrude-selection members bound to profiles | ISSUES B3 | Guard in the converter | T16 (built, export pending) | #2658, #2560 (operands from the records) |
| Revolve regions after a sketch edit | ISSUES B14, DR-340; SIMPLIFY A6 | Open | T26 (built, export pending) | #2560 (revolve operands) |
| Join that takes in a body it touches | ISSUES B10 | Re-diagnosed 30 Nov | T28 (not built), T21 (built, export pending) | **#2513** (a Join consumes a participant body it merges) |
| Hole and pattern scopes' body data; pattern axis, count, angle | ISSUES B5, B9, C11; SIMPLIFY A5 | B5 fixed in the converter | T19, T20 (built, export pending) | **#2658** (holes and patterns state their operands) |
| Root placements: unplaced sub-assembly occurrence, poses set only by joints | ISSUES B11(a), (c) | Open | T22 (built, export pending) | #2556 |
| Other SIMPLIFY §A rows (A3, A4, A8–A15) | SIMPLIFY.md | Planned | see SIMPLIFY | — |

## The first eight (opened 15 Nov)

Eight pull requests, one per contribution, against `cadmpeg/cadmpeg` `main`, opened 15 Nov from
the fork `tommrazek/cadmpeg` with the texts below (approved, sign-off boxes ticked by you). Each is one commit on
its own branch in `~/cadmpeg`, based on upstream `main` at `29f0038579` (rebased 15 Nov, no
conflicts):

| # | PR | Branch (`~/cadmpeg`) | Title |
|---|---|---|---|
| 1 | [#1357](https://github.com/cadmpeg/cadmpeg/pull/1357) | `f3d/revolve-referenced-angle-frame` | f3d: read the 361-byte referenced-angle Revolve frame and direction kind 1 |
| 2 | [#1358](https://github.com/cadmpeg/cadmpeg/pull/1358) | `f3d/manifest-export-marker` | f3d: accept the export marker after a terminal display name |
| 3 | [#1359](https://github.com/cadmpeg/cadmpeg/pull/1359) | `f3d/wide-expression-trailer-5` | f3d: read the wide expression trailer with discriminator 5 |
| 4 | [#1360](https://github.com/cadmpeg/cadmpeg/pull/1360) | `f3d/extended-thread-scopes` | f3d: decode extended Thread scopes in record order, with hand and face count |
| 5 | [#1361](https://github.com/cadmpeg/cadmpeg/pull/1361) | `f3d/face-support-preceding-surface` | f3d: state the preceding plane or cylinder of a face support context |
| 6 | [#1362](https://github.com/cadmpeg/cadmpeg/pull/1362) | `f3d/deleted-bodies-held-by-state` | f3d: do not report a body a state still holds as deleted |
| 7 | [#1363](https://github.com/cadmpeg/cadmpeg/pull/1363) | `f3d/origin-identities-per-component` | f3d: classify identities beside every listed origin as constructed |
| 8 | [#1364](https://github.com/cadmpeg/cadmpeg/pull/1364) | `f3d/mirror-plane-entity-selection` | f3d: read a Mirror plane member as its entity selection over a later face recipe |

The eight are independent: each applies to `main` alone, and together they give the
integration branch `f3d2sc-next`. They can be opened and merged in any
order. Checks per branch are listed under "Checks run" at the end.

## Decisions taken before opening

1. **Provenance.** Confirmed by you on 15 Nov. Each description carries the template's
   sentence, CONTRIBUTING.md's verbatim sentence, and a specific statement: the CAD files were
   created and are owned exclusively by you, contain no NDA-covered material, and the format
   knowledge was derived from them with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).
   Texts approved by you on 15 Nov.
2. **DCO.** You ticked the `Signed off` box of each text yourself; the PRs carry it.
3. **Fork.** `tommrazek/cadmpeg`, remote `fork` in `~/cadmpeg`. After a change to a topic
   branch: `git -C ~/cadmpeg push --force-with-lease fork f3d/<topic>`.
4. **Private designs.** The descriptions name no design. The chaser and film scanner files
   stay out of the PRs; no CAD file is committed.
5. **DR number.** Upstream took DR-641 for another item after our branch was written, so the
   Revolve open item is now **DR-646**. If another open PR claims 646 first, preflight will
   flag it and it gets the next free number.

---

## PR 1 (#1357): f3d: read the 361-byte referenced-angle Revolve frame and direction kind 1

Branch `f3d/revolve-referenced-angle-frame`

### Summary

Referenced-angle `Revolve` scopes occur in two forms the decoder did not read:

- **The 361-byte frame.** It ends in the 88-byte fixed scope tail: the 78-byte tail with a
  second marked reference at tail offset 30, and its preceding history-state identity at tail
  offset 41, as in the 87-byte form. The scope parser now reads that identity for every
  family, so these Revolve scopes keep their preceding state. The Revolve decoder recognises
  the frame by its tail, not by the bytes after it (those hold the preceding state).
- **Direction kind 1** at prologue offset 33 (seen in fastener-library parts). What the byte
  selects is not established, so it is admitted only for a full turn, where the swept solid
  does not depend on the direction. A partial revolve with kind 1 stays unresolved. The
  full-turn tolerance is a named constant.

Specification (`f3d.md` §3.1) states the 88-byte tail and direction kinds 0 and 1; the layout
table carries the offsets and the decoder reads them from it. DR-269 lists the 361-byte length.
The new **DR-646** asks what direction kind 1 and the second tail reference select, and names
the saves that would settle it. The decoder reports `feature.revolve-layout-assumed` with the
reference's target for the 361-byte frame.

Tests (`design/decode/scopes/tests/referenced_revolve.rs`): direction kind 1 reads only for a
full turn; a 361-byte frame carries a second tail reference and reports the loss.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 2 (#1358): f3d: accept the export marker after a terminal display name

Branch `f3d/manifest-export-marker`

### Summary

A document saved offline (seen on a library part placed in an assembly) ends its top-level
manifest with terminal byte 0, a display name, and then `NA_OFFLINESAVE` where a lineage URN
usually stands. The terminal-byte-1 form already accepts `NA_EXPORT` and `NA_OFFLINESAVE`; the
terminal-byte-0 form now accepts them after the display name too. Before, such an assembly's
part did not open.

The lineage suffix follows only a lineage URN, so a marker followed by a suffix does not parse.
The top-level manifest grammar in `f3d.md` lists both markers.

Tests (`manifest/tests.rs`): both markers, the refused suffix, and an unknown marker.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 3 (#1359): f3d: read the wide expression trailer with discriminator 5

Branch `f3d/wide-expression-trailer-5`

### Summary

A wide discriminated parameter frame (discriminator `u32` at offset 26, comment at 31) with
family discriminator 5 carries the same 11-byte expression trailer as discriminators 0 and 6:
text flag, five zero bytes, driven, reserved, favorite, reserved, document.

Before this, every such frame fell through to the 9-byte trailer, failed, and was counted as an
unparsed parameter frame. A design that writes all its feature parameters this way therefore
decoded with no parameters and no parameter owners at all.

The specification and the layout table state the trailer for discriminators 0, 5 and 6.

Tests (`design/decode/parameters/tests/tail_forms.rs`): a discriminator-5 frame reads; a
discriminator-4 frame is still refused.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 4 (#1360): f3d: decode extended Thread scopes in record order, with hand and face count

Branch `f3d/extended-thread-scopes` · Refs #448

### Summary

The extended standard `Thread` form now covers the scopes of a controlled design that saves one
thread per dialog setting: cosmetic and modeled, full length and a set length, an offset, left
hand, one and two faces, and an internal thread.

- The prefix may sit behind the owner marker, with its fields four bytes later.
- The entry count is one 16-byte entry per face of a modeled thread.
- The first construction-marker byte is the full-length flag, with second byte 1 or 2. The
  pitch marker is 1 only on a modeled thread with a result.
- The trailer byte after the offset-owner reference is the right-handed flag (0 on a
  left-handed thread). `DesignThreadExtended` gains `right_handed`.
- The scope reference table is in record order, so the trailer's length and offset references
  and its counted face-group list decide which reference is which. They must name the owners
  with local ordinals 1 and 0, so a trailer that swaps them does not decode.
- A positive offset is admitted.

The specification, the layout table and its rendered page, and open items DR-142 and DR-205
record what the controlled design settles; the remaining questions stay in those items.

This overlaps the open #1140, which also reads the owner-marked prefix four bytes later. The two
readings differ in places: #1140 takes the byte at marker offset 21 as the modeled flag
independent of the entry count and leaves a marker with second byte 2 unread, while this PR
reads the entry count as one entry per modeled face and admits second byte 1 or 2 (the
full-length setting). The controlled design behind this PR has one save per thread setting;
happy to reconcile with #1140 on whichever reading the maintainers prefer.

Tests (`design/decode/scopes/tests/thread.rs`, `extended_thread.rs`, the feature dispatcher)
follow the specification: a modeled thread without a result stores result flag 0, a modeled
thread stores one prefix entry per face, the extended standard form admits a positive offset,
and swapped trailer owners are refused.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 5 (#1361): f3d: state the preceding plane or cylinder of a face support context

Branch `f3d/face-support-preceding-surface`

### Summary

`DesignHistoricalFaceSupportContext` gains `preceding_surface`: the plane (origin, normal) or
right-circular cylinder (axis origin, axis direction, radius) that the preceding state stores
exactly once for the context's surface carrier, with no row of the other kind.

A consumer of a historical face selection, such as the face a `Thread` is put on, can then place
the face without the final B-rep, which no longer has that face once the feature rewrites the
topology.

The support-context builder and its surface-geometry helper move from `history.rs`, which
exceeded the production file-size limit, into `history/face_support.rs`, with no behaviour
change; callers import from the new module. `f3d.md` states the retained surface.

Tests (`history/tests/selections/face_support.rs`): a unique plane row, a unique cylinder row,
mixed rows, a repeated row, and no row.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 6 (#1362): f3d: do not report a body a state still holds as deleted

Branch `f3d/deleted-bodies-held-by-state` · Related to #1072

### Summary

A feature's `deleted_bodies` were the solid bodies of the preceding state that are not solid
bodies of its own state. A body that the state still holds but whose shell the solid test
cannot close (the body a `Hole` drills, for example) was therefore reported as deleted by the
`Hole`, although the next state and the final B-rep still have it. A body slot present in the
feature's state is no longer counted as deleted.

`f3d.md` defines `deleted_bodies` as the solid bodies of the preceding state that the feature's
own state does not hold.

Tests (`history/tests/feature_outputs/deleted_bodies.rs`): an open body the state still holds is
not deleted; a removed body is.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 7 (#1363): f3d: classify identities beside every listed origin as constructed

Branch `f3d/origin-identities-per-component`

### Summary

A Design stream stores one origin per component. When the type table lists as many complete
origin runs as it registers component naming-space entities, every origin is listed, and a
partial run cannot hold an origin. An axis- or plane-type identity outside the complete runs
then names a constructed entity.

So a `Mirror` plane selection of a construction plane in a multi-component design reads the
WorkPlane at the identity plus one (#1232) instead of staying unclassified, and the Mirror
resolves.

`f3d.md` states the rule. Tests: a plane beside every listed origin is not an origin; a plane
stays unknown while a component origin is unlisted.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 8 (#1364): f3d: read a Mirror plane member as its entity selection over a later face recipe

Branch `f3d/mirror-plane-entity-selection`

### Summary

A `Mirror` plane member is one entity selection or one face-recipe operand, and a face-recipe
member keeps its recipe before the indexed header that follows its N+3 record. A member that
also reads as a face operand whose recipe program starts past the header that closes its
entity-selection frame is that entity selection. An origin-plane selection then binds instead
of staying unresolved.

`f3d.md` states the rule. A binder test (`history/tests/planes.rs`) builds an origin-plane
selection whose member also reads as a face operand with a later recipe, and checks that the
plane binds.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## Checks run

Run on each branch on 15 Nov, on upstream `main` at `32694147f2`, and again on all 8 combined after
the rebase on `29f0038579`:

| Check | Result |
|---|---|
| `cargo fmt --all --check` | pass on all 8 |
| `cargo clippy -p cadmpeg-codec-f3d --all-targets` (warnings denied) | pass on all 8 |
| `cargo test -p cadmpeg-codec-f3d` | pass on all 8 (about 4,975 tests each, 0 failed) |
| `python3 scripts/preflight.py --offline --run-layout` | 0 FAIL on all 8 |
| Combined | the 8 branches apply in turn without conflict and give `f3d2sc-next`; its decode of every benchmark has 0 regressions against the previous decoder (`decode_diff.py`) |

Fixed while splitting, because upstream added the rules after our branch was written:
- PR 5: `preceding_surface` now declares its absent-key spelling with
  `cadmpeg_core::named_optional_field!` (the new deny census, `check-deny-census.py`).
- PR 3 and PR 4: the rendered layout page `docs/layouts/f3d.md` regenerated so each branch
  carries only its own line.

Preflight warnings left, with the answer for the PR description if review asks:
- PR 4 and PR 5, `ir-version`: serialized types outside `cadmpeg-ir` changed
  (`DesignThreadExtended.right_handed`, `DesignHistoricalFaceSupportContext.preceding_surface`).
  These are native f3d records in `cadmpeg-codec-f3d`, not the CADIR wire, so `IR_VERSION` is
  unchanged.
- PR 6, `spec-wording`: the flagged line is an existing long line of `f3d.md`; the word it
  matches ("samples") is upstream text, not ours.

Not run: the `open-prs` check (it needs `gh`), so overlap with other open pull requests is
not checked; the workspace-wide `cargo test-fast` (only the f3d codec crate and the layout
tables were run; nothing else depends on these files, as `dependent-goldens` confirms).

---

# From the focused session (15 Nov, evening): opened as #1377 and #1378

Two more branches, each one commit on upstream `main` at `b60c4a8089`, in worktrees under
`~/cadmpeg-wt/`. `python3 scripts/preflight.py --full` reports 0 FAIL on both. They wait for your
OK (and your tick in the sign-off box) before anything is pushed. Upstream status of the first
eight: #1358, #1359, #1360 and #1363 merged; #1357, #1361, #1362, #1364 open.

## PR 9 (#1377, opened 15 Nov): f3d: read the flip byte of two-distance and distance-angle chamfer sets

Branch `f3d/chamfer-set-flip` (worktree `~/cadmpeg-wt/chamfer`)

### Summary

A two-distance or distance-angle chamfer set stores a flip byte at offset 22 (`0` or `1`).

- With `0`, the first distance of a two-distance set, or the distance of a distance-angle set,
  is the setback along the face whose coedge runs in the direction of the treated edge in the
  state before the feature. The second distance is the setback along the other face.
- With `1` the two faces exchange roles.
- For perpendicular faces, the angle lies between the chamfer face and the face that takes the
  distance.

The set parser admitted only a zero byte at offset 22, so a flipped set left its scope without
a set list. The set record now keeps the byte as `flipped`, and the projected Chamfer sets
`flip_direction` when one of its sets is flipped (with a loss note when its sets disagree).

Evidence: four controlled saves that differ only in the flip button (a 1 mm / 3 mm two-distance
chamfer on a straight box edge, and a 1 mm / 20° distance-angle chamfer on the closed circular
edge between a plane and a cylinder), and a fifth design with a distance-angle chamfer on such
an edge. In each, the result's setbacks agree with the rule above.

`f3d.md` §3.1 and the layout table state the byte. DR-341 now asks only for tangent chains and
for support faces split by earlier operations. Open #1145 states the unflipped half of this
rule for two-distance chamfers and records the two faces on the input edge; this change is
independent of it and adds the flip state.

Tests: the byte in both forms, its refusal in the equal-distance forms, and the projected flip
state for agreeing and disagreeing sets.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

---

## PR 10 (#1378, opened 15 Nov): f3d: read the current pose of a placement from a component path with a legacy target

Branch `f3d/legacy-root-component-path-pose` (worktree `~/cadmpeg-wt/pose`)

### Summary

A component-path record (`CommonData` type `3B6814F4-D87B-46BD-AD9D-0BE07880F7BB`) stores the
current world pose of a placed occurrence. In designs whose placements are attributed legacy
occurrence placements, the record names the referenced design's root component by the same
legacy target reference the placement uses (`u8 1`, u64 entity, `u8 1`, u64 source occurrence
identity, `u8 0`, LP-ASCII type GUID, `u8 0`). That element stores no link name, and the path
reader refused it, so an external occurrence at the document root kept the earlier matrix of
its placement record.

The record has exactly two path elements: the legacy target of type
`E03784ED-5E19-4E14-B9F2-3B07017018CD`, then the local occurrence-placement record. It binds to
the placement whose own legacy target has the same entity and source occurrence identity, and
then follows the existing current-pose rules (`xref.placement-current-pose`).

Evidence: an assembly with four inserted parts that later features moved (three library
fasteners placed by Screw features, one part placed by a joint). Each has such a record; its
pose equals the part's saved displayed pose (`OGS.BlobFolder/OGS/DefaultScene/world`), and for
the fasteners it is the frame of the hole each sits in. Before, they kept the pose they were
inserted with.

`f3d.md` §1.4 states the form. Test: a synthetic carrier and legacy placement; a carrier with
another source occurrence identity or another target type does not bind.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

# 25 Nov: PR 11, opened as #2260

Branch `f3d/component-insert-binds-external-occurrence` in `~/cadmpeg`, one change on upstream
`main` at `fd3cdb8c49`, pushed to the fork and opened as cadmpeg/cadmpeg#2260 on 25 Nov.

## PR 11 (#2260, opened 25 Nov): f3d: bind a Component Insert to the external occurrence a joint moved after the insertion

### Summary

A 400-byte matrix Component Insert scope names its carrier through a 58-byte relation: the
relation's first marked reference names the attributed legacy occurrence placement, its last the
scope. The decoder bound the scope only when the carrier's matrix equals the scope matrix. When a
joint (or a move) places the occurrence after the insertion, the two differ: the scope keeps the
insertion frame and the carrier the current pose. The scope then stayed unbound and supplied an
unresolved-prototype occurrence at the document root beside the external occurrence it inserts
(`feature.component-insert-membership-assumed`, DR-491).

The scope now binds to that carrier when the matrices differ, and the carrier's matrix keeps
precedence over the scope matrix (the scope transform no longer supersedes the structured
placement for such a carrier). Equal matrices bind as before; the other scope frames are
unchanged.

Evidence: a new CC0 file, `corpus/f3d/component_insert_moved_by_joint.f3z` (Assembly Design).
A linked plate is inserted, dragged 5 mm (the scope matrix), then moved by a rigid joint so a
corner sits on the origin (the carrier matrix, −1.0425 mm along x, because the plate's body
starts at x = 1.0425 in its own design). Three DIN 912 M3 × 12 screws, each from its own Screw
feature, seat on the plate's holes at (10, 10, 10), (50, 10, 10) and (30, 30, 10) only with the
plate at the carrier pose. The new test checks four occurrences (no unresolved one), the insert
bound to the plate occurrence, the plate at the carrier pose and the screws at their holes.
`f3d.md` §3.1 states the rule; DR-491 is noted as settled in part.

### Breaking change

(none)

### Checklist

- [X] Signed off: I certify this PR under the Developer Certificate of Origin. See CONTRIBUTING.md.

### Provenance declaration

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me;
none of them is or contains NDA-covered material. The format knowledge was derived from these
files with AI assistance (Claude Opus 5.5 and Claude Fable 5.2).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

---

# Opened 28 Nov: PR 12 = #2440, PR 13 = #2441; #2260 follow-up pushed and answered

Branches in `~/cadmpeg`, each rebased on upstream `main` (28 Nov). Clippy, the codec's
full test suite and `scripts/preflight.py` were run on each; results below each text.

## PR 12: f3d: read a two-sided Extrude whose distances have opposite signs as one side between its ends

Branch `f3d/two-sided-extrude-same-side`

### Summary

Fusion places a two-sided distance Extrude's ends on the profile normal at `AlongDistance` and
at the negated `AgainstDistance`, and the solid lies between them. When the two distances have
opposite signs, both ends lie on one side of the profile plane, but the decoder took their
magnitudes as a slab across the plane: an Extrude of +20 / −5 mm came out spanning −5…20 mm
instead of 5…20 mm. Such an Extrude now projects as one side from an offset profile plane at the
nearer end, travelling to the farther one.

The new CC0 save `corpus/f3d/extrude_two_sided_signs.f3d` holds all four sign pairs on one
sketch (+20/−5, −20/+5, −20/−5, +20/+5 mm, final bodies 5…20, −20…−5, −20…5 and −5…20 mm).
Nine solid two-sided Extrudes in four designs agree with the rule; none contradicts it.

Two forms stay native, because the saves do not settle them (DR-1080): a drafted Extrude with
distances of opposite sign (the save's one example reaches the profile plane, −20…0 mm,
instead of the slab), and a wall-thickness Extrude with distances of opposite sign (two in the
save follow the slab rule, but one in another design does not).

`f3d.md` §3.1 states the rule; the existing taper test's second side is made positive (it
tests the side-two taper, not the sign), and the signed-lane table drops the pair that is now
one-sided. New tests: unit tests for both sign orders and the draft refusal, and an
integration test over the corpus file.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

## PR 13: f3d: read Assemble scopes with associated tail references and a closing self-reference

Branch `f3d/assemble-tail-link-run`

### Summary

After the feature ordinal, an `Assemble` scope's tail stores eight zero bytes, a u32
associated-reference count `A`, `A` references and three zero bytes, and it closes with either
two zero bytes or a reference to the scope itself and one zero byte. The decoder read fifteen
zero bytes and two closing zero bytes, which is the `A = 0` form. A scope with `A = 2` (the
scope and its second connector's construction) and a closing self-reference was therefore no
scope at all, and its joint was lost.

Three designs saved in November 2026 have such a scope: a user-made rigid joint that moves an
inserted plate, the joint of an inserted part, and a revolute joint between two components.
The generic scope reader now accepts an unlabeled tail that carries associated or closing
references (`plain_scope_tail` already parsed them for labeled tails), and the Assemble grammar
and its span checks read them. The references are kept on the alignment as `tail_links`.

With this, every joint in those designs projects (decode diff over the benchmark designs:
exactly the five designs with joints change, 0 regressions). The motion of the version-6 joint
records these designs use is not read: the revolute joint projects with the fixed fallback the
decoder already reports (DR-1081 records where its limits are, −30° and 60° at joint-record
offset 76, and the saves that would settle the rest).

`f3d.md` §3.1 gives the tail grammar and span formula with `A` and the closing flag. New CC0 save
`corpus/f3d/joint_revolute_limits.f3d` with an integration test.

Note for review: the native `DesignAssemblyAlignment` record gains an optional `tail_links`
field (omitted when empty), so preflight's `ir-version` check warns; existing native records
serialize unchanged.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

## PR 11 (#2260, open): follow-up for the review of 25 Nov

Branch `f3d/component-insert-binds-external-occurrence`, rebased on upstream `main` (it
conflicted in `corpus/manifest.toml`; both sides' entries kept) plus one new commit. Updating the
PR needs `git push --force-with-lease fork f3d/component-insert-binds-external-occurrence`
(rebase), with your go-ahead.

Reply comment draft:

> Thanks — all points addressed in 86f44aae17 (branch rebased on main; it conflicted in `corpus/manifest.toml`).
>
> - Blocking: the 400/404 arm in `validate/parameter_scopes.rs` now also accepts `construction.carrier_moved()`, and `component_insert_moved.rs` runs native validation and requires no Error finding. Without the validator change that assertion fails with "Fusion Design parameter scope has an invalid paired frame".
> - The moved branch now requires the structural evidence you describe: the carrier must store the scope's insertion matrix ahead of its own matrix. The unit test covers a 400-byte carrier with and without that leading matrix (bound vs refused) and keeps the 404 refusal.
> - `f3d.md`'s frame description and generation map name the moved form; DR-491 folds the settled part into **Known** and its Note no longer claims an unresolved occurrence for bound scopes; the manifest uses `"unknown"`.

## PR 14 (#2467, opened 28 Nov): f3d: read external occurrence carriers whose source placement follows the gating attributes

Branch `f3d/occurrence-carrier-property-block` (local, off upstream `main`).

### Summary

An attributed legacy occurrence carrier can store a source-placement flag (and matrix) after its
ordinal. The decoder admitted that generation only after the empty attribute block. Fusion also
writes it after the three gating attributes (`GatedByParent`, `ResolutionTime`, `SelfGated`), so
every external occurrence carrier of such a save failed ("typed placement carrier ... did not
close under its generation grammar"): the three screws of the test assembly collapsed into one
occurrence at the identity. The generation now follows either attribute block; the record is
132 bytes longer with the three-property block (809 = 677 + 132 for two matrices).

Test: `corpus/f3d/occurrence_carriers_gating_attributes.f3z` (CC0), integration test
`fusion_gated_occurrence_carriers.rs`: the three screws are at (10, 10, 10), (30, 30, 10) and
(50, 10, 10) mm and no carrier is reported undecoded. The test fails without the change.

**For you to decide before opening:** like #2260's corpus file, this `.f3z` embeds the screw design that Fusion's
fastener library inserted (DIN 912 M3 x 12). The provenance statement says the files are yours alone.

Not in this PR: in another save, carriers whose occurrence path stores the same root-component
element twice (path count 2) still fail; two saves do not say what the second element means.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

## PR 15 (#2468, opened 28 Nov): f3d: read the prefixed 489-byte Cylinder primitive frame

Branch `f3d/cylinder-489-frame` (local, off upstream `main`).

### Summary

A `CylinderPrimitive` scope of 489 bytes with five ordered references matched none of the
extended forms, so the decoder fell back to the support construction alone: the cylinder was
placed at the support frame (the identity, for a cylinder on the XY plane) with no loss, and its
result operation was read from the wrong offset (`join` instead of `new_body`). This form is the
prefixed header (operation at 26, matrix at 76) with the counted construction reference at 208,
after four zero bytes, and eight zero bytes before the GUID at 231; the ordered reference count is
at 310. The support of such a cylinder is a version-16 placement construction, which the
support-only path already admitted; the construction path now admits it too, and composes the
scope-local matrix after it as for the other forms (DR-813).

Test: `corpus/f3d/cylinder_primitive_prefixed_489.f3d` (CC0), integration test
`fusion_cylinder_489.rs`: the cylinder is a new body with its base centre at (-40, -10, 0) mm,
which with its 18 mm height gives the body centre Fusion records, (-40, -10, 9). The test fails
without the change.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

## PR 16 (#2479, opened 28 Nov): f3d: read the freedoms of joint records that store them in lanes

Branch `f3d/joint-record-lanes` (local, off upstream `main`).

### Summary

Current Fusion saves store no motion record with freedom entries. Each joint record then states its
freedoms itself, one 51-byte lane per degree of freedom: u32 `1`, the marked self-reference, the two
limit flags and the rest flag at +11, the maximum, minimum and rest values at +23, and the u32
freedom code at +47. The codes are those of motion records (`2` rotation about the local z axis, `8`
translation along it), plus `6` and `7` for translation along x and y and `3`, `4`, `5` for the three
rotations of a ball. The decoder read none of this, so every such joint projected as fixed.

The decoder now reads the lanes of an `Assemble` scope's joint record when no motion record covers it,
and projects one lane of code `2` as revolute, `8` as slider, `2, 8` as cylindrical, and `3, 4, 5` as
ball. Limits are read for single-lane joints, as before. Pin-slot (`2, 6`) and planar (`2, 6, 7`) have
no paired joint kind, so they stay fixed and are reported. A limit on a later lane of a
multi-lane joint is not read: no save shows one, so such a joint also stays fixed and is reported.

Every joint record in the test saves fits this layout: the nine joints of the new corpus file, the
rigid joints of the visibility and screw saves (no lane), and the revolute with limits of #2441's save
(one code-`2` lane, limits 60°/−30°).

Test: `corpus/f3d/joint_record_freedom_lanes.f3d` (CC0), integration test
`fusion_joint_record_lanes.rs`: rigid, revolute, slider, cylindrical, pin-slot, planar, ball, and a
revolute and a slider with limits, in timeline order. It asserts the projected kinds and the two
sets of limits.

Related: once #2441 lands, its open item DR-1081 asks where a version-6 joint record stores its
motion type and limits; this answers that half.


### Update after review (28 Nov, pushed c1db6a491f)

- Ball arm requires joint-record lanes; lane size corrected (u32 `1` plus 51 bytes, zero padding between lanes); `joint_record_freedom_lane` layout record.
- Rebased on main after #2441: DR-1081 keeps only its tail question; #2441's joint-tail test asserts the revolute with limits.
- The axis extension moved to PR 18 (option 2, 28 Nov).

### Update after the review of 1 Dec (local, not pushed): v11 port and DR-82

Branch `f3d/joint-record-lanes-v11` @ eabed71eff, two commits on upstream main 0457f018a2 (squashed
from the three earlier commits; the force-push to the fork's `f3d/joint-record-lanes` needs the user's sign-off).

1. `e6b08686c8` f3d: read the freedoms of joint records that store them in lanes. Upstream #2703 deleted
   the assembly-joint arena; a joint is now a `Joint` feature of `design`, built in
   `design_v11/joint.rs` from the scope joint and the motion. The lanes now reach it: the scope joint
   gains `Cylindrical` and `Ball` forms, and the design joint states one lane of code 2 as
   `Revolute { axis: Z }`, 8 as `Slider { axis: Z }`, and on unlimited lanes `2, 8` as
   `Cylindrical { axis: Z }` and `3, 4, 5` as `Ball`, with a single lane's limits and rest. The same
   joints get the same kinds and limits as the old arena did before #2703. Other codes (pin-slot,
   planar) stay `JointMotion::Native("f3d:freedom:…")`, as cadir-v11.md §6.7 prescribes; at design depth
   upstream charges no `AssemblyJointMotionUndecoded` for them, because the joint feature states the
   native motion (below design depth the scope joint is fixed and the loss is charged). The
   pin-slot/planar error strings no longer name the joint kinds. cadir-v11.md §6.7 (Fusion row) and open
   question 34 name the two new kinds. Integration tests now assert the design joints, not the deleted
   arena.
2. `eabed71eff` f3d: keep the lane codes 3 to 7 in DR-82's Known (docs only, the reviewer's fix): f3d.md
   §3.1 states only lane codes 2 and 8 and the kinds they make, and points to DR-82; DR-82's Known
   records the lane sample's pin-slot `2, 6`, planar `2, 6, 7` and ball `3, 4, 5`, and the axis reading
   of 6 and 7 from the joint names ("no test asserts an axis"); DR-82's Question narrows to code 0 and
   the two flag bytes (the `SlideRest` part, which this PR does not touch, stays).

**The user's rule (full understanding).** The rule fits every corpus and benchmark file, counted with a
throwaway census test (not committed) that decodes all 144 `.f3d`/`.f3z` of `corpus/f3d`, `benchmarks/`
and `benchmarks/dummies/`: 26 joints have freedoms, 24 from lanes and 2 from motion records (code 1),
plus 28 rigid joints. The 24 lane joints are 15 distinct joints in three saves (T8, T10, #2441's limits
save), each save also present as a benchmark copy: `[2]` ×6 (4 limited), `[8]` ×4 (2 limited),
`[2, 8]`, `[2, 6]`, `[2, 6, 7]`, `[3, 4, 5]` ×2 each, and T10's `[0]`, `[1]`, `[6]`, `[7]`, `[0, 7, 8]`,
`[1, 6, 8]` once each. No multi-lane joint has a limited lane. Not
checked: whether any of the 28 rigid joints has lanes the reader skips (it drops a joint whose lanes do
not fit; the census sees only read motions). The cause is the format: a current save stores no motion record
with freedom entries, so the joint record holds the freedoms itself, one lane per degree of freedom
(f3d.md §3.1).

**Checks (1 Dec, eabed71eff's tree; the last change after them was one docs sentence and the commit
message):** 7197 f3d lib tests (0 failed), doctests, corpus tests (3, at `-j 2`; `-j 4` was
oom-killed at 14 GB), layout tables (20; regeneration gives no diff), rustfmt,
`check-rust-policy.py`, `check-doc-anchors.py`; preflight 0 FAIL, 2 WARN (layout regeneration, checked by
hand; dependent goldens, run by hand); the goldens of the 14 dependent crates (86 tests) pass one crate
at a time. clippy `-D warnings` is clean for this PR; it fails only on upstream main's own
`integration_tests/profile_region_selection.rs:705` (from #2670, `explicit_iter_loop`), not ours.
f2sc's decode_diff (§5 step 3) was not run: f2sc's decoder builds against `~/cadmpeg`'s
`f2sc/integration-2`, not upstream main.

### Draft reply to the review of 1 Dec (for the user's approval; not posted)

> Thanks. Fixed in eabed71eff, with the branch rebased on main (0457f018a2):
>
> - `f3d.md` §3.1 now states only lane codes `2` and `8` and the kinds they make (revolute, slider, cylindrical), and points to DR-82 for codes `3` to `7`.
> - DR-82's Known records, citing `joint_record_freedom_lanes.f3d`, the pin-slot (`2, 6`), planar (`2, 6, 7`) and ball (`3, 4, 5`) lanes and the axis reading of `6` and `7` taken from the joint names, and says that no test asserts an axis.
> - DR-82's Question now asks what code `0` names and what the two flag bytes select. I kept its `SlideRest` part, which this PR does not touch.
>
> The sample that settles the axes is the follow-up PR: a CC0 save with revolute and slider joints about and along x and y, and planar joints with x and y normals (codes `0`, `1`, `6`, `7`), with a test that asserts each axis.
>
> Also, the rebase: #2703 removed the joint arena this PR projected into. The lanes now reach the v11 `Joint` features (`Cylindrical { axis: Z }` and `Ball` on unlimited lanes; the §6.7 Fusion row in `cadir-v11.md` is updated), and the integration tests assert the design joints.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

## PR 18 (draft, not opened; after #2479 merges): f3d: project joint-record lanes about and along every local axis

Branch `f3d/joint-record-lane-axes-v11` @ 29f76c4426 (local, one commit on #2479's v11 head eabed71eff;
rebase onto main once #2479 merges). Worktree `~/cadmpeg-wt/v11axes`. Supersedes
`f3d/joint-record-lane-axes` (a92f4a755d) and `rebase30/joint-record-lane-axes` (df87d2e2b8), which
projected into the joint arena #2703 deleted.

### Summary

#2479 reads a version-6 joint record's freedom lanes, but states only codes `2` and `8` (and the
cylindrical and ball combinations); DR-82 keeps what the other codes name, inferred from joint names.
This PR adds the controlled sample that settles the axes: a CC0 save with joints about and along the
local x and y axes. Its revolutes about x and y store lane codes `0` and `1`, its sliders along x and y
`6` and `7`, and its planar joints with x and y normals `0, 7, 8` and `1, 6, 8`. So codes `0`, `1`, `2`
rotate about the local x, y, z axes and `6`, `7`, `8` translate along them, and a planar joint stores
its normal's rotation with the two other translations.

The design `Joint` now states one rotation or translation lane as `Revolute` or `Slider` about or along
that axis, and on unlimited lanes a rotation with the translation along the same axis as `Cylindrical`
about it. The scope joint turns its connector frames so that the axis is z, as it already does for a
motion record's code `1`; the design joint states the frames as stored and names the axis. A motion
record keeps to its confirmed codes `1`, `2` and `8`. Pin-slot and planar lanes stay
`JointMotion::Native` (typing them is a possible follow-up).

Docs: `f3d.md` §3.1 states lane codes `0`–`2` and `6`–`8`, the joint kinds they make, and cites the
sample; DR-82's Known keeps only the ball codes `3, 4, 5` (from the joint name), and its Question asks
whether codes `0`, `6`, `7` mean the same in a motion record, plus the flag bytes and `SlideRest`.
`cadir-v11.md` §6.7 (Fusion row, open question 34) lists the new axes.

**Full understanding (the user's rule).** Counted over all 144 corpus and benchmark files (census of
1 Dec, see PR 16): every lane joint with code `0`, `1`, `6` or `7` is in T10's save (and its benchmark
copy), one per joint, and matches the joint's Fusion type and axis; no motion record stores `0`, `6` or
`7` in the corpus or benchmarks. The cause is the format: one lane per degree of freedom, its code the
freedom's axis (f3d.md §3.1). Census on this branch (145 files, the corpus now holding T10 too): 26 lane
joints and 2 motion records (code `1`); the design states the six T10 joints as `Revolute { axis: X }`,
`Revolute { axis: Y }`, `Slider { axis: X }`, `Slider { axis: Y }`, native `0,7,8` and native `1,6,8`
in both copies, and every joint #2479 states keeps its kind and limits.

Test: `corpus/f3d/joint_record_lane_axes.f3d` (CC0, = `benchmarks/f2sc-test-joint-axes.f3d`, T10),
integration test `joint_record_lanes_name_the_joint_axis`: it asserts `Revolute { axis: X }`,
`Revolute { axis: Y }`, `Slider { axis: X }`, `Slider { axis: Y }` and the two planar joints as native
`0,7,8` and `1,6,8`, in timeline order. `lane_kinds.rs` adds a cylindrical about x (`0, 6`), a
limited one, and `0, 7` (no cylindrical).

### Checks

Run 1 Dec on 29f76c4426 (after a clean target): 7198 f3d lib tests (0 failed), doctests, corpus
tests (3, `-j 2`), layout tables (20; regeneration gives no diff), rustfmt, `check-rust-policy.py`,
`check-doc-anchors.py`; preflight 0 FAIL, 2 WARN (layout regeneration, checked by hand; dependent
goldens, run by hand); the goldens of the 14 dependent crates (86 tests) pass one crate at a time.
clippy `-D warnings` is clean for this PR; it fails only on upstream main's own
`integration_tests/profile_region_selection.rs:705` (#2670). The first run found one rustfmt line in
`design_v11/joint.rs`; the commit was amended (9b0b99dda8 → 29f76c4426, whitespace only) and fmt,
clippy and preflight re-run.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

# Drafts of 29 Nov: PR A and PR B (local branches, not pushed)

Both come from a private assembly that stays off this repository and must not be named in a PR
(ISSUES A16, A17). Each needs a CC0 Fusion save as its corpus file first (FUSION-TEST-CASES T13,
T14); then rebase on current main, run the checks (README §4, cadmpeg checks), add the corpus
entry and an integration test, and ask the user to sign off.

## PR A: f3d: a part hidden inside a linked design hides only that part

Branch `f3d/hidden-occurrence-nested-path` (local, not pushed; two commits on upstream main
0457f018a2 of 1 Dec): 9e7c1549f5 (decoder rule, unit tests, f3d.md) and 0d727a183d (corpus save and
integration test). Final text, ready for the user's sign-off. Below the PR text: the format reading,
the census, and what is inferred (for us, not part of the PR body unless the user wants it).

### Summary

A hidden-occurrence record (`2BB3BB69-…`, add-in `CommonData`) names the occurrence it hides by an
occurrence path. When a design hides a part inside one insertion of a linked design (expand the linked
occurrence in the browser, hide a component there), Fusion writes the path in the contained form that
component-path records already use (f3d.md §1.4): the linked design's root component and the part's
occurrence placement in that design, as cross-document elements of one role (or, in older saves,
legacy targets of one source occurrence identity), then this document's placement record of the linked
occurrence and its local owners. The decoder read only the local placement in that path, so it hid the
whole linked occurrence: every part of the insertion disappeared, not the one the user hid.

A record whose path has the contained form now leaves the linked occurrence displayed. The part's
placement record is kept on that occurrence's external reference (`hidden_contained`, empty and
omitted for every other reference), and the F3Z merge hides the part's occurrence inside that instance
only. The instance tree then states it like any per-instance difference: a nested override with
`visible: false` on the linked occurrence, while the part's own definition-level state and the other
insertions of the linked design stay displayed. A record that also names local owners of the linked
occurrence, or that reaches into a design the linked design places in turn, leaves its occurrences
displayed instead of hiding the wrong ones; neither appears in any save we have.

f3d.md (hidden-occurrence records) now describes the contained form and the closing level count (`u8 3`,
a u32 count and one u32 per level, before the 37-byte trailer: one level for an occurrence of this
document, two for a part inside a linked occurrence).

Test: unit tests `a_path_into_the_linked_design_hides_a_part_there_not_the_linked_occurrence`,
`a_path_with_local_owners_is_not_recorded_on_the_external_occurrence` and
`legacy_targets_of_two_source_identities_are_no_contained_path`; integration test
`a_part_hidden_inside_one_linked_insertion_hides_only_that_part` on the new CC0 corpus file
`corpus/f3d/hidden_part_in_linked_design.f3z`: a linked sub-assembly of three cubes a, b, c inserted
twice, b hidden inside the first insertion only, and a linked single part inserted twice with the
second insertion hidden whole. It checks that b is hidden inside the first sub-assembly insertion
(nested override), that neither sub-assembly insertion is hidden and the second has no override, and
that only the second single-part insertion is hidden. On main the first sub-assembly insertion decodes
as hidden whole, and the test fails there.

### Breaking change

None. The native external-reference record gains an optional `hidden_contained` list, omitted when
empty; decoded output changes only for files with a hidden record of the contained form.

### Checklist

- [x] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

### Format reading, census, and what is inferred (not part of the PR body)

**Format (stated in f3d.md, read from T13).** After the indexed header a hidden-occurrence record has
the same prefix as a component-path record: the u64 record index, an empty LP-ASCII name, `u8 1`, a
u32 element count, then each element as a reference followed by its u32 discriminator. In T13 the
record that hides b has three elements: a legacy target of the sub-assembly's root component (type
`E03784ED-…`), a legacy target of b's occurrence placement in the sub-assembly's own Design stream
(type `CE2913AA-…`, the same record that the sub-assembly file stores for b), both with one source
occurrence identity (the one the root's placement records of that linked design carry), and then the
root's local placement record of the first insertion. That is the ordered contained form that
`contained_component_path_pose` already parses for contained world poses, with legacy instead of
qualified cross-document elements. The record that hides the whole second single part has two
elements: the linked design's root component and the root's placement record of that insertion,
the form of an owned or external-occurrence path.

**Census (1 Dec), corpus `corpus/f3d` and f2sc `benchmarks/` (135 files, f3z members included),
decoded with the branch.** 8 hidden-occurrence records in 5 files (all f3z saves; no plain f3d in
either set has one):

| File | Records | Path form | Level count |
|---|---|---|---|
| T13 `f2sc-test-hidden-nested` | 2 | 1 contained (b inside the first sub-assembly insertion), 1 whole occurrence | 2, 1 |
| `f2sc-test-library-screws-1`, `-2` | 1, 2 | whole occurrence | 1 each |
| `f2sc-test-visibility-toggles` | 2 | whole occurrence | 1 each |
| `f2sc-test-visibility-two-hidden` | 1 | whole occurrence | 1 |

The contained form and a level count of two occur together in exactly one record (T13's b); the other
seven have the whole-occurrence form and a count of one. So the rule changes no other file's output.

**Inferred, not stated by the format.** (1) The u32 values after the level count: in every record
each value is the 1-based position, in record order, of that level's occurrence among its design's
occurrence placements (T13: first sub-assembly insertion 1, b 2 of a, b, c; second single part 4;
screws 1 and 2; toggles 2 and 4). The decoder does not use them. (2) The level count equals the number
of levels the path descends (8 of 8 records); not used for the rule either. (3) A contained record
with local owners, and the nested form (a part two linked designs deep), are not in any save; both
leave their occurrences displayed rather than guess. (4) `f2sc-test-visibility-two-hidden`'s record
names a placement the decoder does not read as an occurrence carrier (its level value is 2 while the
stream has one known carrier), so main and this branch both hide nothing there: unchanged, a separate
issue. (5) In all 8 records the level values sit 37 bytes before the record's end; those 37 bytes are not read.

### Checks run (1 Dec, 0d727a183d on 0457f018a2)

7199 f3d tests (3 ignored) and the 2 doctests, corpus (3) and layout-table (20) tests, rustfmt, `check-rust-policy.py`, `check-doc-anchors.py` pass; preflight 0 FAIL, 1 WARN (dependent goldens). Clippy `-D warnings` reports one error, in `integration_tests/profile_region_selection.rs:705` (`explicit_iter_loop`): that file is unchanged here and came with upstream's #2670, so upstream main fails the same way; nothing in this branch is flagged. Dependent goldens, one crate at a time: all 14 crates preflight names (alibre, catia, creo, edrawings, freecad, iges, inventor, nx, pvz, rhino, sat, sldprt, step, usd; 86 golden tests) pass (the last 12 re-run 1 Dec after the shared target was cleaned). All builds in a 10/14 GB capped scope with `-j 4` (goldens `-j 2`); the first f3d run with default test threads was killed at the cap, the re-run used `--test-threads=4`. The integration test fails on main's behaviour (first sub-assembly insertion hidden whole), checked by disabling the two new steps.

# Final PR texts for sign-off (1 Dec)

PR D opens first, PR B on top. The DCO box is left for the user to tick. Not part of the texts:
PR B's checks and the decoder comparison at its head d9a142370e are pending (disk); its counts are
from 6832b913aa and the census, and the comparison is expected to show only the one owner change
once re-run.

## PR D (final text for sign-off, 1 Dec): f3d: a primitive at the origin with no placement record has no placement

Branch `f3d/primitive-at-origin-no-placement` (4d4a14f6f6, one commit on upstream main 0457f018a2). Opened
first; PR B builds on it.

### Summary

The design reader for solid primitives (`design_v11/primitive.rs`) gives every primitive a
placement. A primitive whose stored frame is the identity and that names no placement record got a
placement with no inputs that resolves to the identity. `Primitive.placement` states that case as
`None` ("a placement the source stores as the identity with no binding is `None`"), and
`design.placement-no-inputs-no-bound-step` rejects the other spelling, so `cadmpeg check` fails on
any save with such a primitive. A cylinder drawn at the origin of the root XY plane is one: the
502-byte `CylinderPrimitive` form stores its rigid frame and no placement record, and the frame of a
cylinder on the XY plane at the origin is the identity.

Such a primitive now has no placement. A non-identity frame, or any placement record, keeps its
placement as before.

Across the f3d corpus (90 files) and 54 further Fusion saves I made for testing, 1206 features,
decoded with and without the change: 4 cylinder primitives in 4 of the test saves lose such a
placement; no other feature changes, and no corpus file has such a primitive today, which is why the
corpus check passes on `main`. The corpus save of the follow-up PR has one and fails
`cadmpeg check` on `main`.

Test: unit test `a_cylinder_at_the_origin_without_a_placement_record_has_no_placement`.

### Breaking change

None.

### Checklist

- [x] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

🤖 Generated with [Claude Code](https://claude.com/claude-code)


## PR B (final text for sign-off, 1 Dec): f3d: a feature scope belongs to the component whose body history it edits

Branch `f3d/feature-owner-follows-body-history-t14-rebased` (d9a142370e, on upstream main
0457f018a2). Opened after PR D, whose commit it carries (commit 3); if PR D merges first, rebasing
drops it.

1. `f3d: a feature scope belongs to the component whose body history it edits`
2. `f3d: a scope whose state pair fits two histories reads the one its successor continues`
3. `f3d: a primitive at the origin with no placement record has no placement` (PR D)
4. `f3d: corpus save of a component edited after a later component`
5. `f3d: an edge collapsed to a cone apex closes a historical solid`

### Summary

The decoder places a feature in the component whose naming space last precedes its scope record.
That position is only a record-order bound: when a component is edited again after a later
component was created, the new scopes come after the later component's naming space and were placed
in it. Their history states continue the earlier component's body history, so they edit that
component's body.

**Owner (commit 1).** A feature scope bound to an ASM history now takes the component of the scope
that creates that history's body (the earliest history state among the feature scopes bound to it),
when that component is resolved. Without a bound history the naming-space position still decides. A
feature this moves is moved like one whose output bodies move it: the inputs it alone consumes and
that make no body (the work plane of a Mirror, the sketch of an extrusion) move with it.

**Binding (commit 2).** The owner rule needs the scope bound to a history. When two components each
create a body and change it once, both histories hold the same state pairs (2→3, then 3→5), and
neither later scope was bound. An ASM history is one chain: each `delta_state` has one `prev_state`
and one `next_state` link (asm.md §3.2). So the scope that continues from a state comes after the
scope that produced it, in authored construction order, which is the item run of the feature
timeline (f3d.md). Record order is not that order: a feature inserted earlier in the timeline after
a rollback is recorded after the features it precedes. When a scope bound to a history continues
from a state that several unbound scopes produce, and exactly one of them precedes it in the item
run of the same timeline and has that history among its candidates, that scope reads the history.
This rule and the existing one (scopes of one pair take the remaining candidates one each) apply in
turn. A scope no timeline lists is not ordered.

**Corpus save (commit 4)**, CC0, created by me with AI assistance: a box component and a cylinder
component; the box component then gets a Hole and a Fillet, the cylinder component a Chamfer and a
pasted, moved copy of the box. On `main` the Hole is in the cylinder component; with this PR, Hole
and Fillet are in the box component and Chamfer, paste and Move in the cylinder component. The
paste creates its body in the cylinder component's own history, so DR-151 needs no exception here.

**Cone apex (commit 5).** It is included because the second integration test needs it. A drilled
Hole's conical tip ends in an edge whose start and end are one vertex at the cone apex (asm.md,
`degenerate_curve`: an edge that collapses to a point). Only the cone face uses it, so the
historical body index read the shell as open: after the Hole the box was not a solid and had no
body centre. An edge whose one vertex lies on the axis of the surface of every face that uses it is
now a point edge: a closed shell uses it once, and its extent is its vertex.

**Evidence.** Counted over the f3d corpus (90 files) and 54 further Fusion saves I made for testing,
168 designs with the members of archives counted apart:

- History chains: 201 ASM histories, 1000 transitions; no state is the previous state of two.
- Order: of the 410 scopes that continue from a state another timeline-listed scope produces in a
  fitting history, 397 have exactly one such producer before them in the timeline, 13 have two
  (left unbound), none has none. In record order 14 of them, in 11 designs, have none before them.
- The binding rule fires in 6 designs: the new corpus save (and the test save it was made from),
  `combine_cross_component`, `combine_new_component`, `copy_paste_two_bodies` and
  `copy_paste_three_bodies`, each with one producer before the consumer.
- Point edges: 13 in 7 designs, all on cone faces, each used by one coedge, each vertex on the
  cone's axis. The 2074 closed edges with a real curve (66 designs) are not point edges.
- Decoded with and without this PR (144 files, 1206 features): one owner changes, the Hole of the
  new corpus save (and of the test save it was made from); that Hole and the Chamfer gain a
  selection witness; the other changed features are PR D's cylinders.

Not covered by the data: a linked Reverse Normal scope of a multi-component item is not named in
the item run (f3d.md: the others take the positions directly after the named one); this PR does not
order such scopes. The owner rule rests on a body history belonging to one component.

Tests: unit tests `product_history_owner_follows_the_component_that_creates_the_edited_body`,
`an_input_follows_a_feature_its_body_history_moves`,
`a_state_pair_in_two_histories_takes_the_history_that_continues_from_it`,
`the_timeline_not_the_record_order_says_which_scope_left_the_state` (a rollback insert),
`scopes_no_timeline_lists_are_not_ordered`, `an_edge_collapsed_to_the_apex_of_its_face_closes_the_shell`,
`a_closed_edge_off_the_axis_of_its_face_leaves_the_shell_open`; integration tests
`features_made_on_a_component_after_a_later_one_stay_in_that_component` and
`a_body_with_a_drilled_hole_keeps_its_centre` on `corpus/f3d/component_reedit_after_later_component.f3d`.
`f3d.md` states the rules.

### Breaking change

### Checklist

- [X] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived the format knowledge in this contribution only from sources allowed by LEGAL.md.

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

---

# Working drafts (superseded by the final texts above)

## PR C: f3d: an edge collapsed to a cone apex closes a historical solid

Branch `f3d/cone-apex-point-edge` (ee75399f71, one commit on upstream main 5b6e150087). Split from
PR B on 1 Dec; PR B carries the same change plus an integration assertion on its corpus save.

### Summary

A drilled Hole's conical tip ends in an edge whose start and end are one vertex at the cone apex
(asm.md's `degenerate_curve` edge). Only the cone face uses it, so the historical body index read
every shell holding such an edge as open: the body was not solid, had no centre, and the features
after the Hole lost their `body_centers` and `affected_bodies`.

An edge whose start and end are one vertex lying on the axis of the surface of every face whose
loops use it now counts as a point edge: a closed shell uses it once, and its extent is its vertex.

Across the f3d corpus and the f2sc test saves (166 designs, 1202 features), 44 features in 8 designs
gain body centres or affected bodies for bodies with a drilled hole; no centre moves or disappears,
no deleted-body list changes. None of the 8 designs is in upstream's corpus (two are in #2260 and
#2467), so the tests are unit tests: `an_edge_collapsed_to_the_apex_of_its_face_closes_the_shell`
and `a_closed_edge_off_the_axis_of_its_face_leaves_the_shell_open`. `f3d.md` states the rule.

### Format fact, evidence, and what is inferred

**Fact.** ACIS lets an edge collapse to a point: both vertex references name one vertex and the curve
is a `degenerate_curve` or null (asm.md, `degenerate_curve`: "collapses to a point (cone apex /
sphere pole)"; also valid with no curve entity). Such an edge bounds nothing: the face that uses it
closes on itself there, so no second face uses it, and a closed shell uses it once, not twice.

**Evidence.** Counts are from a census (1 Dec) of the 166 designs of the 30 Nov measurement (`benchmarks/` and the cadmpeg `corpus/f3d`, f3z members separately), decoded with the prebuilt PR-B decoder (f2sc integration 3d0fcf7df1 plus commits 2 and 5), reading the native records and the final B-rep; 12 designs hold no scope, history or closed edge. Script: session scratchpad `census.py`, output `census.out`. In the final B-reps: 13 point edges (start = end vertex, degenerate carrier) in 8
designs. All 13 are used by exactly one coedge, all 13 lie on cone faces, and all 13 vertices lie on
the cone's axis (within 1e-6 mm). There are 2095 other closed edges (one vertex, a real circle or
closed curve) in 69 designs; the rule does not touch them, because a closed edge with a real curve is
not a point edge and its vertex is off the axis of its faces. Effect of the fix (30 Nov): 44
features in 8 designs gain body centres or affected bodies; none moves or loses one.

**Inferred, not counted.** (1) The census reads final B-reps; the fix acts on historical states. The
historical states are delta records of the same ASM history and are read by the same entity reader,
so the same edge form is expected there, but the 44 changed features are the only evidence from
historical states. (2) No sphere pole, cone-to-point fillet, or other on-axis point edge occurs in the
data; the rule accepts any face whose surface has an axis (cone, cylinder, sphere, torus) and the
vertex on it, by the ACIS definition, not by observation. (3) The rule asks for the vertex to be on
the axis of every face using the edge; a point edge used by a face without an axis (a plane, a
spline) stays an open edge. None occurs.

**Effect on current upstream (1 Dec, late).** None observable. A CLI built from PR B (which holds
this commit) and one built from plain 5b6e150087, dumping all 143 benchmark and corpus files: no
feature of the 8 designs above differs. The restored centres and affected bodies are
`source_properties` of the v10 `model.features` arena; CADIR 11 dumps do not write that arena
(#2728), and #2697 lists it for deletion. The change is real (the historical solid is closed, and
the integration assertion on PR B's corpus save reads the in-memory v10 ledger), but upstream has no
output that shows it. f2sc's integration decoder still reads the v10 ledger, which is where the 44
features gained their centres. Open it only if upstream still wants the v10 ledger, or reframe it
against an output CADIR 11 writes.

### Checks run (1 Dec, late, on 5b6e150087)

7162 f3d tests, corpus and layout-table tests, clippy `-D warnings`, rustfmt, policy and anchor
checks pass; preflight 0 FAIL 0 WARN; the goldens of the 14 dependent crates pass.

## PR D: f3d: a primitive at the origin with no placement record has no placement

Branch `f3d/primitive-at-origin-no-placement` (356f0bd979, one commit on upstream main 5b6e150087).

### Summary

The v11 primitive reader (#2669) gives every primitive a placement. A primitive whose stored frame
is the identity and that names no placement record gets one with no inputs that resolves to the
identity, which `design.placement-no-inputs-no-bound-step` rejects and `Primitive`'s contract ("a
placement the source stores as the identity with no binding is `None`") excludes. A cylinder drawn
at the origin of the root XY plane is such a primitive, so `cadmpeg check` fails on any save with
one; PR B's corpus save is one. Such a primitive now has no placement.

Test: unit test `a_cylinder_at_the_origin_without_a_placement_record_has_no_placement`; PR B's corpus
save passes `cadmpeg check` with it and fails without it. No f3d.md change: the rule is the IR's.

### Format fact, evidence, and what is inferred

**Fact.** This is an IR rule, not a format guess. The 502-byte `CylinderPrimitive` form stores a
rigid 4x4 frame and no placement record (f3d.md: the frame is the projected primitive's placement;
the named form carries its placement through a construction record). `Primitive.placement` in CADIR
is `None` for "a placement the source stores as the identity with no binding", and the validator
rejects the other spelling. A stored identity frame with no record is exactly that case.

**Evidence.** Counts are from a census (1 Dec) of the 166 designs of the 30 Nov measurement (`benchmarks/` and the cadmpeg `corpus/f3d`, f3z members separately), decoded with the prebuilt PR-B decoder (f2sc integration 3d0fcf7df1 plus commits 2 and 5), reading the native records and the final B-rep; 12 designs hold no scope, history or closed edge. Script: session scratchpad `census.py`, output `census.out`. Primitive scopes: 4 cylinders with an identity frame and no placement record, in 4
designs (T14, and the f2sc dummies `dr341-chamfer-cyl`, `dr341-chamfer-cyl-flip`, `threads`; none is in
upstream's corpus, which is why upstream's tests pass); 12 cylinders with a construction record (3
designs); 15 boxes with a stored non-identity frame and no record (9 designs). With the fix the 4
identity cylinders have no placement; nothing else changes (a non-identity frame, or any record,
keeps its placement).

**Effect, measured with the decoder (1 Dec, late).** CLIs built from PR B (which holds this commit)
and from plain 5b6e150087, dumping all 143 benchmark and corpus files: 15 cylinders in 5 designs
lose a placement that had no inputs and resolved to the identity (`dummies/threads` 11,
`f2sc-ttest-primitives` 1, `dr341-chamfer-cyl` 1, `dr341-chamfer-cyl-flip` 1, T14 1, and T14's
corpus copy); no other primitive changes. The census above counted 4: the prebuilt decoder it used
did not read the frames of the other 11; the current reader does, and they are the same case.

**Inferred, not counted.** Every box frame in the data is a rotation (Fusion's box frame turns x to
y), so no box hits this case; a box whose stored frame is the identity would get no placement by the
same rule. No sphere or torus primitive occurs in the data.

### Checks run (1 Dec, late, on 5b6e150087)

7161 f3d tests, corpus and layout-table tests, clippy `-D warnings`, rustfmt, policy and anchor
checks pass; preflight 0 FAIL 0 WARN; the goldens of the 14 dependent crates pass.

## PR B: f3d: a feature scope belongs to the component whose body history it edits

Branch `f3d/feature-owner-follows-body-history-t14-rebased` (3a1e97efe5, on upstream main
5b6e150087 of 1 Dec, late). Five commits:

1. 0cac13eb1a `f3d: a feature scope belongs to the component whose body history it edits`
2. c19dd2e7a3 `f3d: a scope whose state pair fits two histories reads the one its successor continues`
   (orders by the feature timeline since 1 Dec, late)
3. fd0757ee11 `f3d: a primitive at the origin with no placement record has no placement` (= PR D)
4. 09aa669954 `f3d: corpus save of a component edited after a later component`
5. 3a1e97efe5 `f3d: an edge collapsed to a cone apex closes a historical solid` (= PR C, plus the
   integration assertion on this PR's corpus save)

Commits 3 and 5 are independent of the owner rule and are also on their own branches (PR C, PR D),
for review apart. The corpus save needs commit 3 to pass `cadmpeg check` on current main and commit
5 for the body ledger (the second integration test). Open PR C and PR D first and PR B on top, or PR
B alone with all five; if PR C and PR D merge first, rebasing PR B drops them.

### Summary

The decoder places a feature in the component whose naming space last precedes its scope record.
That position is only a record-order bound: when a component is edited again after a later component
was created, the new scopes come after the later component's naming space and were placed in it.
Their history states continue the earlier component's body history, so they edit that component's
body.

A feature scope bound to an ASM history now takes the component of the scope that creates that
history's body (the earliest history state among the feature scopes bound to it), when that
component is resolved. Without a bound history the naming-space position still decides.

That rule needs the scope bound to a history. When two components each create a body and change it
once, both histories hold the same state pair (2→3, then 3→5), and neither later scope was bound, so
the first scope edited after the later component stayed there. A history's states form one chain:
the scope that continues from a state in a history comes after the scope that produced it. When a
scope bound to a history continues from a state that several unbound scopes produce, and exactly one
of them precedes it and has that history among its candidates, that scope reads the history; the
existing rule (scopes of one pair take the remaining candidates one each) and this one apply in turn.

The corpus file (CC0, made for this PR) is a box component and a cylinder component; the box
component then gets a Hole and a Fillet, the cylinder component a Chamfer and a pasted, moved copy of
the box. Before: the Hole was in the cylinder component. After: Hole and Fillet in the box component;
Chamfer, paste and Move in the cylinder component.

A drilled Hole's conical tip ends in an edge collapsed to the cone apex (asm.md's `degenerate_curve`
edge), which only the cone face uses. The historical body index read a shell with such an edge as
open, so the body had no centre after the Hole. An edge whose one vertex lies on the axis of the
surface of every face that uses it is now a point edge: a closed shell uses it once, and its extent
is its vertex.

Across the corpus and the f2sc test saves (166 designs, 1202 features): the owner rule and the
binding change 1 owner (the corpus file's Hole); the point edge gives 44 features in 8 designs body
centres or affected bodies they lacked, and moves or removes none. DR-151 (a copied scope whose result
body belongs to another component) needs no exception here: the paste creates its body in the
cylinder component's own history (its own state), so its scope is bound there.

Test: unit tests `product_history_owner_follows_the_component_that_creates_the_edited_body`,
`a_state_pair_in_two_histories_takes_the_history_that_continues_from_it`,
`an_edge_collapsed_to_the_apex_of_its_face_closes_the_shell`,
`a_closed_edge_off_the_axis_of_its_face_leaves_the_shell_open`,
`a_cylinder_at_the_origin_without_a_placement_record_has_no_placement`; integration tests
`features_made_on_a_component_after_a_later_one_stay_in_that_component` (fails without commit 2)
and `a_body_with_a_drilled_hole_keeps_its_centre`, on
`corpus/f3d/component_reedit_after_later_component.f3d`. `f3d.md` states the three rules.

### Format facts, evidence, and what is inferred

**Facts.** (1) An ASM history is one chain: each `delta_state` stores one `prev_state` and one
`next_state` link, from the head to the tail (asm.md §3.2), so no state is the previous of two. (2) A parameter scope stores the state it continues from
and the state it leaves. (3) The design's feature-timeline record lists the top-level feature scopes
in authored construction order (f3d.md, feature timeline: "the item run gives authored construction
order"); a feature that continues from a state comes after the feature that left it in that order.

**Evidence.** Counts are from a census (1 Dec) of the 166 designs of the 30 Nov measurement (`benchmarks/` and the cadmpeg `corpus/f3d`, f3z members separately), decoded with the prebuilt PR-B decoder (f2sc integration 3d0fcf7df1 plus commits 2 and 5), reading the native records and the final B-rep; 12 designs hold no scope, history or closed edge. Script: session scratchpad `census.py`, output `census.out`. 213 histories in 154 designs, 1248 states, 1035 transitions: no state is the
previous of two states. 634 scopes with a state pair have a timeline position (49 in 11 designs have
none). Scope pairs: 561 fit one history by a direct transition, 20 fit two (8 designs), 55 fit three
(9 designs), 45 fit a history only across several transitions, 52 fit none. Of the 424 consumers of a
state whose producer is a fitting scope in the same stream, ordered by the timeline: 404 have exactly
one fitting producer before them, 9 (3 designs) have two, and none has zero. The binding rule fires
in 6 designs (T14 and corpus `combine_cross_component`, `combine_new_component`,
`copy_paste_two_bodies`, `copy_paste_three_bodies`, `reverse_normal_two_plus_one`), in each with one
producer before the consumer; it changes an owner only in T14 (30 Nov owner comparison).

**Finding, fixed (1 Dec, late): commit 2 ordered by the wrong key.** It took "precedes" as a lower
`record_index`. Record order is creation order, not timeline order: a feature inserted earlier in the
timeline after a rollback is recorded after the features it precedes. 16 consumers in 13 designs had
no fitting producer before them in record order but one in timeline order (`f2sc-test-rolled-back`:
Fillet3, 3→4, record 2059, precedes Fillet2, 4→5, record 1485, in the timeline). Commit 2 now builds
the positions of the item runs of `design_feature_timelines` and counts a producer as preceding its
consumer only when both are items of one timeline and the producer comes first; a scope no timeline
lists is not ordered. Unit test `the_timeline_not_the_record_order_says_which_scope_left_the_state`
is a rollback insert (timeline 30, 20, 10): the scope recorded last binds where the old rule bound
the scope recorded first; `scopes_no_timeline_lists_are_not_ordered` checks the fallback.

**Firings, timeline order (census, 1 Dec, late).** The rule fires in 5 designs (T14 Fillet1 ← Hole1;
corpus `combine_cross_component`, `combine_new_component`, `copy_paste_two_bodies`,
`copy_paste_three_bodies`), each with one producer before the consumer, the same producer record
order picked. Record order also fired in `reverse_normal_two_plus_one`; the timeline rule does not,
because a linked Reverse Normal scope is not named by the item run (f3d.md: the timeline names one
linked scope of the item and the others take the positions directly after it). That firing changed
no output; reading those implicit positions is left out of this PR.

**Effect, measured with the decoder.** CLIs built from this branch and from plain 5b6e150087,
dumping all 143 benchmark and corpus files (1204 features, none fails): 1 owner changes, T14's Hole1
(in the benchmark save and the corpus copy), into the box's component. T14's Hole1 and Chamfer1 gain
a selection witness (their bound history now resolves their faces). The other 16 features that
differ are PR D's cylinders; PR C changes no CADIR output (see PR C).

**Inferred, not counted.** (1) The owner rule (commit 1) takes the component of the scope that
creates a history's body as the owner of every scope bound to that history; this rests on a body
history belonging to one component's body, which T14 and the 30 Nov comparison (1 owner change in
1202 features) support but which is not a stated format fact. (2) 9 consumers have two fitting
producers before them; the rule leaves them, and they are not resolved by anything else in this PR.
(3) DR-151: a pasted body's scope binds to its own component's history in T14 (its own state); other
paste forms are not in the data.

### Checks run (1 Dec, late, 3a1e97efe5 on 5b6e150087)

7169 f3d tests, corpus (3) and layout-table (20) tests, clippy `-D warnings`, rustfmt,
`check-rust-policy.py`, `check-doc-anchors.py` pass; preflight 0 FAIL, 1 WARN (dependent goldens);
the goldens of the 14 dependent crates (86 tests) pass, one crate at a time. All builds in a
10/14 GB capped scope with `-j 4` (the CLI of plain main needed `-j 2`: oomd killed `-j 4` at
10 GB).

### Checks run (1 Dec, `-t14-rebased` on upstream main e2c8ff3f50)

7185 f3d tests, corpus (3) and layout-table tests, clippy `-D warnings`, rustfmt,
`check-rust-policy.py`, `check-doc-anchors.py` pass; preflight 0 FAIL, 1 WARN (dependent goldens).
The goldens of the 14 crates preflight names (alibre, catia, creo, edrawings, freecad, iges,
inventor, nx, pvz, rhino, sat, sldprt, step, usd; 86 golden tests) pass, run one crate at a time:
the workspace-wide `cargo test-fast golden` exceeded the 10 GB memory cap of its scope. Before
commit 3 the corpus check failed on the corpus save (`design.placement-no-inputs-no-bound-step` on
CylinderPrimitive1); plain upstream main fails the same way on that file.

### Checks run (30 Nov, `-t14` on main bd50400798)

6954 f3d tests, corpus (3) and layout-table (20) tests, clippy `-D warnings`, rustfmt,
`check-rust-policy.py`, `check-doc-anchors.py` pass; preflight 0 FAIL, 2 WARN (81 commits behind
origin/main; dependent goldens: `cargo test-fast golden` stopped when the disk filled, re-run after
the rebase). f2sc: a decoder built from the f2sc integration commit 3d0fcf7df1 plus commits 2 and 4
gives `decode_diff.py` 0 regressions (only T14 and `f2sc-test-base-features` change, both by losing
loss notes), and `bench.py` changes only T14 (component_1 "body count differs" → match 1/1,
component_2 "script failed" → match 2/2); of 121 scripts, T14's and `fdi_mount`'s differ (a derived
body with a drilled hole is now claimed by its slot and imported as "Body 1" instead of "Derived
body 1", same final B-rep body).

### Checks run (29 Nov, both branches together on top of main bd50400798)

6948 f3d tests (+ the new unit tests), corpus and layout-table tests, clippy `-D warnings`,
rustfmt, `check-rust-policy.py`, `check-doc-anchors.py`, preflight 0 FAIL 0 WARN. Each branch alone,
re-run after the split: PR A 6948 and PR B 6947 f3d tests pass, corpus tests, clippy clean,
preflight 0 FAIL 0 WARN. Re-run after rebasing on a newer main.

### Checklist / provenance (both)

As in PR 16: the DCO box (the user ticks it) and the provenance declaration, with "The corpus file
this PR adds was created by me with AI assistance."

## Issue #3056 (posted 7 Dec with the user's permission)

https://github.com/cadmpeg/cadmpeg/issues/3056

Title: `f3d: CADIR 11 states no feature states for .f3z archives and leaves most Fusion picks native, which CADIR 10 resolved`

Body:

> We convert Fusion designs to another CAD system's feature history (f2sc → SolidCraft scripts), which needs each feature's input topology and the bodies each feature creates, changes or removes. Up to 30 Nov (257d7817d4) the decoder gave us both through the in-memory history arenas. Since #2781/#2787 removed them, two gaps stop a Fusion rebuild from upstream main (98f2ce90e5):
>
> 1. **No evaluations for `.f3z` archives.** `design.evaluations` is empty for every multi-document archive we have, and the decode charges `history.states-unread` ("the ASM histories of an archive member are not read"). Decoding each member `.f3d` alone states its evaluations correctly, and they agree with the archive's geometry once ids carry the member prefix. #2864 and #2914 address this. In our test, #2914 merged with current main still gave no archive evaluations: the member prefix is applied in `StateDecoder::fresh` but not on the patch path from #2972, so every member head's records read as differing.
> 2. **Picks left native.** Across 46 of our test designs, 355 picks are native record numbers with no `resolved` entities: Combine targets and tools, Hole start faces, Fillet/Chamfer edges, pattern, move, split and delete operands. CADIR 10 resolved these to bodies or to input faces and edges with geometry. Several open PRs resolve individual kinds (#2618, #2752, #2754, #2818, #2917, #3017); #3011 asks the same for FreeCAD.
>
> We understand the move to one design model and the aim of #209. Until these two gaps close, we will keep converting with our own build of the last CADIR 10 decoder (fork branch `f2sc/v10`) and re-measure upstream as the PRs above land. We can provide CC0 Fusion files that reproduce both gaps, if that helps.

**Response, 7 Dec 18:31 (raykholo).** This is a coordination note for anyone working on Fusion picks, not an answer about the CADIR 10 removal or `.f3z` states. It lists open upstream PRs that already resolve some pick kinds, so others avoid duplicating them:
- #2754: Move Face groups;
- #2818: bounded-face extent and start picks;
- #2917: Extrude profiles whose face recipe names one earlier feature;
- #3058: a through-all Cut's whole-body targets (draft).

xXCrusaderXx is starting on picks (#3019). Under #3019's claim rule, these PRs claim their pick kinds upstream. For us, #2917 is the reference for Phase 1 C9: port its rule to `f2sc/v10` and cite it in the v11 port note. No reply needed.

## f2sc/v10 PRs (our own cadmpeg line, from 7 Dec)

Pull requests on `tommrazek/cadmpeg` with base `f2sc/v10`, merged by the manager once their checks pass. Each description states the rule, the evidence and a v11 port note (MANAGER.md, "Decoder changes are PRs to our own line").

| PR | Rule | Merged | Upstream overlap / v11 port note |
|---|---|---|---|
| [tommrazek/cadmpeg#1](https://github.com/tommrazek/cadmpeg/pull/1) `f3d/circular-axis-seed-member-list` (18813512dd) | The earlier circular-pattern axis record stores a wrapper list, then one seed-member entry per seed (the 166/167-byte two-seed forms); the first entry's seed member is the axis selection | 8 Dec, fast-forward of `f2sc/v10` | None upstream covers the seed-member list (#2821 is the 241-byte linked frame; #2742 the payload entries); it would be a new upstream PR against the same legacy parser in `design_v11/pattern_layouts.rs` |
| [tommrazek/cadmpeg#2](https://github.com/tommrazek/cadmpeg/pull/2) `p1-c9-face-profile` (f5e96b583f) | An Extrude profile `DesignFaceOperand` whose counted `BoundedFace` recipe names one earlier feature (a negative Design reference) in every prefix reference binds through that feature's tag candidates; warning `feature.face-recipe-prior-feature-assumed` | 8 Dec, fast-forward of `f2sc/v10` | Port of upstream #2917 (v11); the port note is that PR itself |
| [tommrazek/cadmpeg#3](https://github.com/tommrazek/cadmpeg/pull/3) `p1-c9-feature-side` (a1d303e765) | A socket cut's profile recipe whose per-side lanes hold a feature reference under a token that tags no face takes its lanes from that feature's faces; each binding charges a feature-side-assumed warning | 8 Dec, fast-forward of `f2sc/v10` (stacked on #2, base retargeted) | None upstream; would be a new upstream PR on top of #2917, which needs a CC0 library-screw save |
