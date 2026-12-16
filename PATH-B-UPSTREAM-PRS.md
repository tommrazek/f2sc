# Path B, piece R: our fork-only decoder rules re-landed on upstream main

The four decoder rules that exist only in our fork `f2sc/v10` (a1d303e765), ported to upstream main
`7442c442c9` (14 Dec 2026), one local branch each. These are drafts. Nothing is pushed, and no PR is
opened. Each PR text below needs the user's word-for-word sign-off, which the manager collects, and
the user ticks the DCO box. Upstream main has moved since then (913410af2f at the time of writing),
so rebase each branch and re-run the checks before opening its PR.

Branches live in `~/cadmpeg` and are checked out in worktrees under `~/cadmpeg-wt/`:

| Rule | Fork source | Upstream status (14 Dec) | Branch | Head | Worktree |
|---|---|---|---|---|---|
| 1. Circular-pattern axis, 166/167-byte two-seed form | fork PR #1 (18813512dd) | Not covered: `exact_legacy_circular_pattern_axis` still reads the fixed 118/129/130-byte forms only | `pb/circular-axis-seed-member-list` | 7db932f488 | `pathb-r` |
| 2. Joint lanes about and along every local axis | PR 18 (df87d2e2b8; v11 port 29f76c4426) | **Partly covered**: #2742 reads code 6 as a slide along x but charges `assembly.joint-slide-axis-assumed`. Codes 0 and 7 and the cylindrical forms off z are not read | `pb/joint-record-lane-axes` | c9671324c7 | `pathb-r18` |
| 3. Feature-side profile lanes (C9) | fork PR #3 (a1d303e765) | Not covered: #2917 (prior-feature lanes) is upstream, this follow-up is not | `pb/feature-side-profile-lanes` | ca2af360e8 | `pathb-r3` |
| 4. Feature scope follows the body history's component | PR B (0eab720ff3; v11 port 18888fe5c5 + 3b74f5d6fa) | Not covered: the rewritten `design/owners.rs` (#2697/#2721/#2729, #3315) places a scope by naming space and moves it only by its output bodies | `pb/feature-owner-follows-body-history` | 8172bc3a5b (3 commits) | `pathb-rb` |

No open upstream PR covers any of the four. All 51 open PRs were listed and searched (read-only)
for joint lanes, circular-pattern axes, feature owners and profile faces. The closest are SolidWorks
pattern PRs (#3436, #3467), which are a different codec.

Rule 4 carries the state-pair binding rule (3b74f5d6fa) as well. It was never in `f2sc/v10`, but
without it the corpus save's Hole binds no history, so the owner rule cannot see it and the
integration test fails. The cone-apex commit (d9a142370e) is left out: it is not a fork rule, and
its effect (v10 body centres) does not exist upstream. PR D (#2747) merged upstream on 8 Dec.

## Checks (each branch on its own, 14 Dec)

| Check | Rule 1 | Rule 2 | Rule 3 | Rule 4 |
|---|---|---|---|---|
| `cargo fmt --all --check` | pass | pass | pass | pass |
| `cargo clippy -p cadmpeg-codec-f3d --all-targets -- -D warnings` | pass | pass | pass | pass |
| `cargo test -p cadmpeg-codec-f3d` (lib + corpus tests) | 7153 + 2, 0 failed | 7154 + 2, 0 failed | 7158 + 2, 0 failed | 7154 + 2, 0 failed |
| `scripts/preflight.py --upstream 7442c442c9` (with `--run-layout` before the fmt amend; again without it on the final heads) | 0 FAIL; WARN spec-wording on an existing open-items sentence ("does not yet resolve") that the edited line carries | 0 FAIL; WARN dependent-goldens | 0 FAIL | 0 FAIL; WARN dependent-goldens |

**Dependent goldens** (all four merged in `~/cadmpeg-wt/pathb-all`, local, since removed). The f3d
suite passes (7167 + 2, 0 failed). The goldens of alibre, catia, creo and edrawings pass. The other
13 crates (freecad to xt) were not run: the debug target pushed free disk below the 30G floor, so
the run was stopped and the target deleted. **Run `cargo test-fast golden` per crate before
opening PR 2 or PR 4**, the two branches preflight flags.

**Decode comparison.** The f2sc decoder (v11 branch, `--no-default-features`, `F2SC_NO_GRAFT=1`) was
built against upstream `7442c442c9` and against each branch. The whole IR JSON was compared on 193
designs: every f2sc benchmark (`.f3d` and `.f3z`) and every upstream `corpus/f3d` file, plus the two
new corpus saves. Script: `~/cadmpeg-wt/pathb-dec/irdiff.py`.

- Rule 1: 0 of 193 change. No public file stores the two-seed form; fork PR #1 changed no public
  benchmark either. The public circular patterns (`f2sc-test-cpattern`, `-thread-undersize-pattern`,
  `-base-features`, `film_scanner`) decode the same axis and count as v10. On the two private
  assemblies (local only), every circular pattern now has v10's axis pick and count, where plain
  upstream lost the count of the two-seed patterns. **The measured regression is gone.**
- Rule 2: 2 change, the lane-axes save and its benchmark copy. The x revolute and y slider go from
  native `f3d:freedom:0` and `f3d:freedom:7` to `Revolute { axis: X }` and `Slider { axis: Y }`.
  The one `assembly.joint-slide-axis-assumed` note goes, and nothing else changes.
- Rule 3: 5 change. These are the five archives holding the library DIN 912 M3 screw (corpus
  `component_insert_moved_by_joint.f3z`, `occurrence_carriers_gating_attributes.f3z`, f2sc
  `f2sc_screws`, `visibility-hidden`, `visibility-two-hidden`). In each, the socket Extrude's profile
  now resolves to one face, with one `feature.face-recipe-feature-side-assumed` warning. Nothing
  else changes.
- Rule 4: 3 change. In the re-edit save and its benchmark copy, Hole1 moves to the box component.
  Hole1's start and Chamfer1's edge picks resolve, and 8 notes go (unbound state chains, an
  incomplete body history, inferred states). In `f2sc-test-base-features`, one Base Feature state
  pair that two histories share now binds, so one more evaluation is stated and a
  `history.state-unread` note goes. No owner changes there.

---

## PR 1: f3d: read the earlier circular-pattern axis record as wrapper and seed-member lists

Branch `pb/circular-axis-seed-member-list` (7db932f488, one commit on 7442c442c9).

### Summary

The earlier circular-pattern axis record is read as three fixed forms (129 and 130 bytes with two
wrappers, 118 bytes compact). These are cases of one layout: a u32 count and that many marked
wrapper references, a u32 count of seed-member entries, and the marked scope reference. Each
seed-member entry is a marked seed-member reference, a u32 count and that many marked wrapper
references. A circular pattern with two seed members stores two leading wrappers and two entries,
166 bytes, or 167 with the separator byte. Its axis record matched none of the fixed forms, so the
pattern lost its axis selection, and with it its count.

The record is now read as these lists, with the seed-member count and each entry's wrapper count
positive and at most 64. The first entry's seed member is the axis selection, and every wrapper of
one record must carry one persistent identity, as before. The separator byte is admitted where the
record has a leading wrapper. The three existing forms read as before.

`f3d.md` states the list layout. The open item for the 130-byte separator notes that the 167-byte
form stores the same byte.

Test: `pattern/tests/legacy_axis_seed_members.rs` builds the 166- and 167-byte records and checks
the axis selection, the four wrappers and the separator offset. It also checks that a second seed
member outside the scope's references, or a wrapper with another identity, is refused.

Decoded with and without this PR, the f3d corpus and the 54 further Fusion files of my converter's test set show no
change. The form occurs in designs I cannot share; there, the two-seed patterns now state their
axis selection and count.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

---

## PR 2: f3d: project joint-record lanes about and along every local axis

Branch `pb/joint-record-lane-axes` (c9671324c7, one commit on 7442c442c9).

### Summary

Joint-record lanes state one freedom code per degree of freedom. The decoder reads codes 2 and 8,
the cylindrical `2, 8` and the ball `3, 4, 5`. Since #2742 it also reads code 6 as a slide along
x, charged `assembly.joint-slide-axis-assumed` because nothing settled x over y. This PR adds the
controlled sample that settles the axes: `corpus/f3d/joint_record_lane_axes.f3d` (CC0), a save with
a revolute about x, a revolute about y, a slider along x, a slider along y, and planar joints with x
and y normals. Their lanes store `[0]`, `[1]`, `[6]`, `[7]`, `[0, 7, 8]` and `[1, 6, 8]`. So codes
0, 1 and 2 rotate about the local x, y and z axes, codes 6, 7 and 8 translate along them, and a
planar joint stores its normal's rotation with the other two translations.

- One lane of code 0 is now `Revolute { axis: X }` and one of code 7 `Slider { axis: Y }`. On
  unlimited lanes, a rotation with the translation along its axis (`0, 6`, `1, 7`, `2, 8`) is
  `Cylindrical` about that axis. The scope joint turns its connector frames so that the axis is z,
  as it does for codes 1 and 6. The design joint states the frames as stored.
- A lane of code 6 no longer charges `assembly.joint-slide-axis-assumed`. A motion record's code 6
  still does, since no motion-record sample settles it, and codes 0 and 7 in a motion record stay
  undecoded.
- A y slider with a translation offset, and a cylindrical joint off z with any offset, are not read
  (the offset is stored in the unturned frame). The x slider keeps #2742's reading.
- Pin-slot and planar lanes stay `JointMotion::Native`.

Docs: `f3d.md` (Assembly operands) states lane codes 0–2 and 6–8 and the joint kinds they make,
citing the sample. DR-82 now asks whether codes 0, 6 and 7 mean the same in a motion record.
`cadir-v11.md` (§6.7 Fusion row, open question 34) lists the new axes.

Tests: integration test `joint_record_lanes_name_the_joint_axis` on the new save. It asserts the six
motions in timeline order and that no slide axis is assumed. In `lane_kinds.rs`,
`lane_codes_name_every_local_axis` checks each code's turn and that a motion record refuses codes 0
and 7. The cylindrical cases about x and y, a limited one, and `0, 7` (no cylindrical) are also
covered.

Decoded with and without this PR, the f3d corpus and the 54 further Fusion files of my converter's test set show one
change. The new save (and the test save it was made from) gains the x revolute and the y slider, and
loses the slide-axis note.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

---

## PR 3: f3d: bind untagged Extrude profile lanes to the faces of their feature

Branch `pb/feature-side-profile-lanes` (ca2af360e8, one commit on 7442c442c9).

### Summary

Follow-up to #2917. A bounded-face Extrude profile drawn on an earlier feature's face can store
prefix operands whose first reference names that feature and whose later references name the
sketch curves that bounded it. No reference tags a face under its token, so the lane is empty and
the profile binds no face. The hexagon socket of the library DIN 912 screw is stored this way: its
cut's profile stayed native.

When an Extrude profile still binds no face after the unique, prior-feature and every-name
readings, such a lane now holds every preceding face that its first Design reference tags under any
token. At least one lane must bind by token. Several lanes can then hold the same faces, so a node
can match several boundary edges. The counted nodes therefore need one node-to-edge assignment over
the complete boundary, using the budgeted assignment the Shell loop program already uses, and
exactly one candidate face may admit it. The reading charges the new warning
`feature.face-recipe-feature-side-assumed`. If the assignment exhausts
`MAX_FACE_RECIPE_MATCH_WORK`, the operand charges `feature.face-recipe-work-exceeded` and keeps its
source recipe.

`f3d.md` states the rule after the prior-feature reading.

Tests: `face_recipe/tests/feature_side.rs` covers lanes filled from the feature's faces, the need
for one tagged lane, refusal on a negative reference or a missing node, and a tagged lane left as it
is. One test checks the warning.

Decoded with and without this PR: the corpus archives `component_insert_moved_by_joint.f3z` and
`occurrence_carriers_gating_attributes.f3z`, and three files of that test set with the same library
screw, change. Each screw's socket cut now states its profile face, with one
`feature.face-recipe-feature-side-assumed`. Nothing else in the f3d corpus or those 54 files
changes.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

---

## PR 4: f3d: a feature scope belongs to the component whose body history it edits

Branch `pb/feature-owner-follows-body-history` (8172bc3a5b, three commits on 7442c442c9):

1. `f3d: a feature scope belongs to the component whose body history it edits`
2. `f3d: corpus save of a component edited after a later component`
3. `f3d: a scope whose state pair fits two histories reads the one its successor continues`

### Summary

The decoder places a feature in the component whose naming space last precedes its scope record.
That position is only a record-order bound. When a component is edited again after a later
component was created, the new scopes come after the later component's naming space and were placed
in it. Their history states continue the earlier component's body history, so they edit that
component's body.

**Owner.** A feature scope bound to an ASM history now takes the component of the scope that
creates that history's body (the earliest history state among the feature scopes bound to it), when
that component is resolved. Without a bound history, the naming-space position still decides. A
feature this moves is moved like one whose output bodies move it: the inputs it alone consumes and
that make no body (the work plane of a Mirror, the sketch of an extrusion) move with it.

**Binding.** The owner rule needs the scope bound to a history. When two components each create a
body and change it once, both histories hold the same state pairs (2→3, then 3→5), and neither later
scope was bound. An ASM history is one chain: each `delta_state` has one previous and one next link
(asm.md §3.2). So the scope that continues from a state comes after the scope that produced it in
authored construction order, which is the item run of the feature timeline. Record order is not
that order: a feature inserted earlier in the timeline after a rollback is recorded after the
features it precedes. Consider a scope bound to a history that continues from a state several
unbound scopes produce. When exactly one of those scopes precedes it in the item run of the same
timeline, and has that history among its candidates, that scope reads the history. This rule and
the existing one (scopes of one pair take the remaining candidates one each) apply in turn.
`bind_scope_histories` and `ScopeHistoryGraph::new` take the timelines for it.

**Corpus save** `corpus/f3d/component_reedit_after_later_component.f3d`, CC0, created by me with AI
assistance. A box component and a cylinder component are created first. The box component then gets
a Hole and a Fillet, and the cylinder component a Chamfer and a pasted, moved copy of the box. On
`main` the Hole is in the cylinder component. With this PR, the Hole and the Fillet are in the box
component, and the Chamfer, the paste and the Move in the cylinder component. The paste creates its
body in the cylinder component's own history.

Tests: unit tests `product_history_owner_follows_the_component_that_creates_the_edited_body` and
`an_input_follows_a_feature_its_body_history_moves` (owners);
`a_state_pair_in_two_histories_takes_the_history_that_continues_from_it`,
`the_timeline_not_the_record_order_says_which_scope_left_the_state` (a rollback insert) and
`scopes_no_timeline_lists_are_not_ordered` (`history/tests/state_pairs/consumed_states.rs`). The integration test
`features_made_on_a_component_after_a_later_one_stay_in_that_component` runs on the corpus save.
`f3d.md` states both rules.

Decoded with and without this PR, the f3d corpus and the 54 further Fusion files of my converter's test set show two
changes:

- The new save (and the test save it was made from): Hole1 moves to the box component, Hole1's
  start and Chamfer1's edges resolve, and 8 notes about unbound state chains and inferred states
  go.
- In one test save with two Base Features, a shared state pair binds, so one more evaluation is
  stated and one `history.state-unread` note goes.

No other owner changes.

Not covered by the data: a linked Reverse Normal scope of a multi-component item is not named in
the item run, and this PR does not order such scopes. The owner rule rests on a body history
belonging to one component.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The corpus file this PR adds was created by me with AI assistance. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

---

## Order and overlap

The four branches touch separate code. PR 2 and PR 4 both append a corpus manifest entry, so
whichever merges second needs a trivial rebase. All four merged together pass the f3d suite. Open PR 4 last: it changes the most shared code (`scope_histories.rs`,
seven call sites).

---

# Path B, decoder ports: extrude region selections (PR 6) and extrude profiles from faces (PR 7), 15-16 Dec

Numbering: **PR 6** = extrude region selections (branch `pb/extrude-region-selection-picks`),
**PR 7** = extrude profile faces from end caps (branch `pb/extrude-profile-from-faces`). The texts
below were first drafted as "PR 5" and "PR 6"; the headings now use the new numbers.

## Recommendations (16 Dec, upstream main f9ef36940b)

| PR | Recommendation | Why |
|---|---|---|
| 6. Region selections | **Drop.** Optionally send the DR-781 note fix as a tiny docs PR. | Upstream #3795 and #3812 merged both rules (indexed loops that enclose no loop are regions; planar members with secondary identities name the curve of that pair). On plain main every public case and 5 of the 6 private extrudes that stopped on "extrude selection … not decoded" now state sketch regions. What is left on the branch (c59c6c41dc on f9ef36940b) is DR-781's stale note plus one test. #3742 (open) covers a curve the sketch has but the selection lacks, not the remaining private case (the converse, below). |
| 7. Profile faces from end caps | **Submit as is** (rebased, re-checked). | Main still leaves film_scanner component_1 Extrude14 as two bare native picks. Rebased on f9ef36940b as 8a42d6bf78; the only conflict was an append in `history/swept_selections/tests.rs` against #3795 (both kept). fmt pass, clippy pass, `cargo test -p cadmpeg-codec-f3d` 7301 + 2 passed, 0 failed. Measured with the f2sc converter (v11 5956815 + the face-extrude commit) on main + PR 7 (decoder `~/f2sc/bin/f3d2sc-decode.upstream-8a42d6bf78`) against the manager's plain-main run (`private/up-main-1216`): bench 65/18/35 → 72/17/36 rebuilt/imported/wrong over 118 → 125 designs (the 7 extra are new saves), imports 58 → 54; the one changed design is film_scanner component_1, imported → rebuilt (Extrude14, Extrude15, Mirror3, Mirror4, Combine5 no longer imported). Assemblies A and B identical to plain main. `cmp_reports.py`: REGRESSIONS none against plain main. Against the v10 baselines the only REGRESSION ((one second-assembly part, imported → wrong)) is already in plain main. |

**Remaining private region-selection case** (not covered by main or #3742): an extrude whose stored
region selection names curve identities the sketch no longer holds. A Fusion test save would need: a
sketch with one closed profile, an Extrude of that region, then the sketch edited after the Extrude so
that the region's bounding curves are deleted and redrawn in the same place (new curve identities),
with Fusion recomputing the extrude from the new curves.

## Upstream regression in #3795 (T27, `f2sc-test-nested-loop-alone`, Extrude2): issue draft, not filed

**Title.** f3d: a counted hole ring of two coincident whole circles no longer resolves (regression in #3795)

**Body.** An Extrude's stored region selection names one region: an outer ring of four lines and a
hole ring with two members, each a whole circle with counts 1 of 1. The two circles are coincident
(same centre and radius): one is projected into the sketch, the other drawn. Before #3795
(b5c9ecf414^) the profile resolves to one `sketch_region` with the outer square and the circle as its
hole. From b5c9ecf414 (still on f9ef36940b) it stays a native pick within the sketch with
`feature.profile-region-unresolved` ("its boundary rings match no unique region of the curve
arrangement"). Bisected with builds at b5c9ecf414^ and b5c9ecf414. The change is in the counted
coincident path #3795 added (`counted_incidence::ring_holds`, coincident-interval coverage); a pair of
coincident full circles in one ring looks like the case it no longer admits. Reproducer: a CC0 save
can be made from scratch (a square with a projected circle and a drawn circle on top of it, Extrude
the square minus the circle); ours is the f2sc test save `f2sc-test-nested-loop-alone.f3d`.

This is not a format change: the converter reads the region on 7442/f7ca344cf5 decodes; on main it
has nothing to read. No converter change is proposed.

| PR | Branch | Head | Worktree | Fork source |
|---|---|---|---|---|
| 6. Indexed profile loops that enclose no loop are regions; planar region-selection members with secondary identities (DR-781) | `pb/extrude-region-selection-picks` | 264347825c (2 commits) | `~/cadmpeg-wt/pb-regsel` | none: the fork exposed the selection records and f2sc's converter read the regions itself |
| 7. Member faces of an Extrude profile group from its end caps | `pb/extrude-profile-from-faces` | 0b1acc3f3f | `~/cadmpeg-wt/pb-facepro` | the fork's `changed_candidate_faces` / v10 `historical_faces` arena (same faces) |

Both merged: `pb/ports-combined` 83c9a60d93 (`~/cadmpeg-wt/pb-combined`; one test-file append
conflict, both sides kept). Decoder: `~/f2sc/bin/f3d2sc-decode.upstream-83c9a60d93` (the earlier `-ff3d09c722` lacks the DR-781 commit) (f2sc v11
decoder, `--no-default-features`). Baseline: `~/f2sc/bin/f3d2sc-decode.upstream-f7ca344cf5`.
The four pb/* rule branches (PR 1-4) are not in it: they were not needed for these two.

**Checks (combined branch).** `cargo fmt --all --check` pass; `cargo clippy -p cadmpeg-codec-f3d
--all-targets -- -D warnings` pass; `cargo test -p cadmpeg-codec-f3d` 7261 + 2 passed, 0 failed
(3 ignored). Each branch alone (before the DR-781 commit): fmt pass, clippy pass, f3d tests 7260 + 2 passed, 0 failed. Preflight and dependent goldens not run.

**Decode comparison** (`f7ca344cf5` vs the combined branch before the DR-781 commit, whole IR JSON, 198 designs: every f2sc
benchmark and every upstream `corpus/f3d` file): 4 change.

- `f2sc-test-two-sided-more`: Extrude1-3 (two-sided thin extrudes of one closed loop each, the loop
  among other loops that enclose none) go from four sketch-entity picks to one `sketch_region` pick;
  three `feature.profile-region-unresolved` go.
- `test_asy` (Bottom Panels Extrude4): the same, one `sketch_region`, one loss goes.
- `film_scanner` (component_1 Extrude14): its two profile picks gain `resolved` faces (the faces
  8041 and 8044 the end-cap rule already inferred); one `design-operand-native` and one
  `design-operand-omitted` go.
- corpus `1WireRGBWController.f3d`: only the reworded loss message of a selection that still stays
  native (a selected loop encloses another loop).
- The DR-781 commit adds one public change: `film_scanner` Extrude2's profile goes from a native pick
  within its sketch to one `sketch_region`.

---

## PR 6 (recommend: drop; superseded by upstream #3795 and #3812): f3d: state Extrude profile regions that loop indices or secondary-identity members name

Branch `pb/extrude-region-selection-picks` (264347825c, two commits on f7ca344cf5):

1. `f3d: state indexed profile loops that enclose no other loop as sketch regions`
2. `f3d: read planar region-selection members by their secondary identity (DR-781)`

### Summary

An Extrude profile that the selection members name as profile loops by index, with no exterior
flags, stays a native pick within its Sketch unless the Sketch has exactly one profile loop
(`feature.profile-region-unresolved`, "no loop is stated as a hole"). The index does not say which
loops are holes only when a selected loop encloses another loop. A loop that encloses no other
profile loop bounds exactly one region, which has no holes, whatever loops the selection names with
it.

Such a selection now states its regions: each selected loop is the outer ring of one region with no
holes, when every non-construction curve of the Sketch lies on a profile loop, no two profile loops
meet, and no selected loop encloses another loop (the nesting that `profile_nesting` already
computes for the one-loop case). The Extrude's swept selection carries the regions, so the typed
profile is `SketchRegion` picks. A selection with a loop that encloses another stays native with the
same loss, whose message now says so.

`f3d.md` (the region-selection paragraph and "Profile loop selection", with its list of
`feature.profile-region-unresolved` causes) states the rule. It matches cadir-v11 §6.1: the exact
curves decide the holes.

**Secondary identities (DR-781).** A planar Sketch frame whose nested region selection has a member
with a nonzero secondary identity was read as a frame without a nested selection (#1451 kept planar
results unchanged), so its Extrude stayed a native pick within the Sketch. Such a member names the
curve of the Sketch with that primary and secondary identity pair, as in a spatial frame and as
`f3d.md` already states for the member. Curves that one sketch command makes together, such as an
offset, carry these pairs. The planar resolvers now read the selection; the member-to-curve match
already requires the exact pair, so a member whose pair no curve holds still leaves it unresolved.
In the test save below every such member's pair is a curve record of its Sketch, and the regions
rebuild the stored body. DR-781's note now states this reading.

Tests: `members_with_secondary_identities_name_the_curves_of_that_pair`
(`integration_tests/profile_region_selection.rs`: the clipped-polygon selection resolves the same
with matching pairs, and not with a mismatched pair), `indexed_loops_that_enclose_no_loop_are_regions_without_holes`
(`history/swept_selections/tests.rs`: apart circles, a circle inside another beside a third,
crossing circles) and the updated `an_extrude_profile_of_several_unflagged_loops_states_why_it_stays_native`
(the inner of two concentric circles is now a region; the outer stays native).

Decoded with and without this PR, the f3d corpus and the 60 further Fusion files of my converter's
test set show four changes: three two-sided thin extrudes in one test save, and one extrude in one
test assembly, now state one sketch region each and lose their `feature.profile-region-unresolved`,
and in another test save an extrude whose region selection names six curves with secondary identities now states its
region.
In one corpus file only the reworded message of a selection that stays native changes. In designs
I cannot share, an extrude of several separate circles of a sketch now states its regions.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

---

## PR 7 (recommend: submit as is): f3d: state the member faces of an Extrude profile group that its end caps give

Branch `pb/extrude-profile-from-faces` (8a42d6bf78, one commit on f9ef36940b; written on f7ca344cf5 as 0b1acc3f3f).

### Summary

When a one-sided blind Extrude's profile is a native face group whose members resolve no face of
their own, the end-cap rule (and the deleted-face rule) infers the group's faces and gives them to
the members in member order: resolved members keep their faces, the others take the rest in
face-slot order (`feature.extrude-profile-face-order-assumed`). The profile becomes
`HistoricalFaces`, but the group's selection kept only the members' own faces as `member_slots`. So
the v11 projection read the faces as selected by the members together, one pick per face with its
input-state witness. Two coplanar faces have the same witness (a face witness is its surface), the
member list then states a member twice, and the profile fell back to bare native picks with no face.

The group's selection now holds, as each member's slot, the face the rule assigned it, where the
member resolves none of its own and the assigned faces are the group's faces. Each member pick then
resolves to its face in the input state, inferred like the rule. Extrusions carry the assignment
(`Extrusion::member_faces`) from the rule to the selection.

`f3d-open-items.md` (the face-set item) states that the root's selection carries each member's face.

Test: `faces_a_profile_rule_assigns_by_position_are_the_member_slots`
(`history/swept_selections/tests.rs`): unresolved members take the assigned faces, a member's own
face stays and must agree, and no assignment or one for other faces changes nothing.

Decoded with and without this PR, the f3d corpus and the 60 further Fusion files of my converter's
test set show one change. In one test save, an Extrude from two coplanar faces of one body now
states both faces (the faces its end caps already inferred) on its two profile picks, and its
`feature.design-operand-native` and `feature.design-operand-omitted` notes go.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

## Still open after PR 7 (not v11 regressions: v10 imports these too)

- Assembly A, one part's extrude: a one-sided Cut from a face whose single bounded-face operand keeps two
  candidate faces; no upstream rule picks one (the end-cap rule covers blind Join/New Body sets, the
  deleted-face rule needs a resolved member). The v11 converter still reports "extrude profile from native".
- Assembly B, one part's extrude: the decoder states its faces, but they are not planar, so
  the converter's new face-extrude branch stops ("extrude from body faces that are not planar faces of a body").
