# Path B, piece R: our fork-only decoder rules re-landed on upstream main

The four decoder rules that exist only in our fork `f2sc/v10` (a1d303e765), ported to upstream main
`7442c442c9` (14 Dec 2026), one local branch each. These are drafts. Nothing is pushed, and no PR is
opened. Each PR text below needs the user's word-for-word sign-off, which the manager collects, and
the user ticks the DCO box. Upstream main has moved since then (913410af2f at the time of writing),
so rebase each branch and re-run the checks before opening its PR.

**16 Dec: PR 1–3 on main `36b50d0f2f`** (f9ef36940b + 2), as new branches `<old>-main`. The old
branches are kept.

| | PR 1 | PR 2 | PR 3 |
|---|---|---|---|
| Branch | `pb/circular-axis-seed-member-list-main` 38443b184f | `pb/joint-record-lane-axes-main` 39e6e5e380 | `pb/feature-side-profile-lanes-main` d28978b697 |
| Rebase | clean | `corpus/manifest.toml` only (main's manifest plus our entry) | real conflicts, all from #3783: `RecipeReading` and `F3dLossCode` kept both new variants, and `f3d.md` took main's paragraph with our sentences re-applied after the mixed-reference sentence. Our reading runs after #3783's stale-reference reading |
| fmt, clippy `-D warnings` | pass | pass | pass |
| `cargo test -p cadmpeg-codec-f3d` | 7303 + 2, 0 failed | 7304 + 2, 0 failed | 7308 + 2, 0 failed |
| preflight `--run-layout` | 0 FAIL, WARN spec-wording (an existing sentence) | 0 FAIL, WARN dependent-goldens | 0 FAIL, 0 WARN |
| Goldens of the 17 dependent crates | not flagged | all pass | all pass |
| Does main already do it? | no: in both private assemblies, plain main still loses the count of the two-seed circular patterns (#3781 binds counts through owner records, a different form) | no: T10's lane codes 0 and 7 stay native on main (#3732 is GeometricRelationship scopes) | no: the screw socket profile stays native on main (#3783 binds stale references in start and termination recipes only) |
| IR diff vs main (54 bench, 138 corpus, 2 private) | only the two private assemblies: the two-seed patterns gain axis selection and angular run | only the T10 benchmark | 5 public screw archives and both private assemblies (every library socket-head screw member) |
| Converter result vs plain main (f2sc v11 5956815, SolidCraft 0.57, `cmp_reports.py`) | A and B: same four-way counts, identical scripts; only `decode_losses` differ | T10 bench: same counts, identical scripts | bench (the 3 screw files), A and B: same counts, identical scripts (scored 22 Dec) |

**Verdict (22 Dec, manager; piece R finished).** All three are upstream decode-quality gains that the
converter does not need today: none changes a script or a class on the bench or on either private
assembly. The first assembly's root build failure (`browser.visibility` naming `Configuration 1`) is
the same on plain main, so it does not come from PR 3.

- **PR 1: submit as is** (`pb/circular-axis-seed-member-list-main` 38443b184f).
- **PR 2: submit as is** (`pb/joint-record-lane-axes-main` 39e6e5e380). It and PR 4 both append to
  `corpus/manifest.toml`; whichever merges second needs a trivial rebase.
- **PR 3: submit as is** (`pb/feature-side-profile-lanes-main` d28978b697). It is the largest IR change
  (every library socket-head screw member) but has no converter effect (the scripts for those screws
  are byte-identical); upstream still gains the bound profile.

Before opening any of them: rebase onto the then-current upstream main, re-run the checks in the table
above, and get the user's word-for-word sign-off on each text (not done here: no rebase, no push).

**Rebased 14 Dec, evening, onto upstream main `23ffc54534` (22 commits on).** Rules 1, 3 and 4 apply
unchanged (`git range-diff`: identical patches; old heads 7db932f488, ca2af360e8, 8172bc3a5b). Rule 2
(old head c9671324c7) conflicted only in `docs/cadir-v11.md` open question 35. Upstream #3715 rewrote
the item next to our item 34; upstream's item 35 was kept and our item 34 applied. The patch differs
only in that context. The branches do not conflict with each other on main. PR 2 and PR 4 both append
to `corpus/manifest.toml`, so whichever merges second needs a rebase that keeps both entries.

**Checks on the rebased heads (15 Dec, each branch on its own, one shared target, `target/debug`
deleted between branches).**

| Check | Rule 1 (bf6a27db98) | Rule 2 (6d75dcdaac) | Rule 3 (870aa057b2) | Rule 4 (013a964a37) |
|---|---|---|---|---|
| `cargo fmt --all --check` | pass | pass | pass | pass |
| `cargo clippy -p cadmpeg-codec-f3d --all-targets -- -D warnings` | pass | pass | pass | pass |
| `cargo test -p cadmpeg-codec-f3d` | 7186 + 2, 0 failed | 7187 + 2, 0 failed | 7191 + 2, 0 failed | 7191 + 2, 0 failed |
| `scripts/preflight.py --run-layout` against origin/main | 0 FAIL, 1 WARN (spec-wording, as before) | 0 FAIL, 1 WARN (dependent-goldens) | 0 FAIL, 0 WARN | 0 FAIL, 1 WARN (dependent-goldens) |
| Goldens of freecad, iges, inventor, ironcad, nx, pvz, rhino, sat, sldprt, solidcraft, step, usd, xt (one crate at a time) | — | all 13 pass (81 tests, 0 failed) | — | all 13 pass (81 tests, 0 failed) |

With the alibre, catia, creo and edrawings goldens of the 14 Dec run (all four merged), every
dependent crate's goldens pass for rules 2 and 4. The 14 Dec results below are from the 7442c442c9
base.

Branches live in `~/cadmpeg` and are checked out in worktrees under `~/cadmpeg-wt/`:

| Rule | Fork source | Upstream status (14 Dec) | Branch | Head | Worktree |
|---|---|---|---|---|---|
| 1. Circular-pattern axis, 166/167-byte two-seed form | fork PR #1 (18813512dd) | Not covered: `exact_legacy_circular_pattern_axis` still reads the fixed 118/129/130-byte forms only | `pb/circular-axis-seed-member-list` | bf6a27db98 | `pathb-r` |
| 2. Joint lanes about and along every local axis | PR 18 (df87d2e2b8; v11 port 29f76c4426) | **Partly covered**: #2742 reads code 6 as a slide along x but charges `assembly.joint-slide-axis-assumed`. Codes 0 and 7 and the cylindrical forms off z are not read | `pb/joint-record-lane-axes` | 6d75dcdaac | `pathb-r18` |
| 3. Feature-side profile lanes (C9) | fork PR #3 (a1d303e765) | Not covered: #2917 (prior-feature lanes) is upstream, this follow-up is not | `pb/feature-side-profile-lanes` | 870aa057b2 | `pathb-r3` |
| 4. Feature scope follows the body history's component | PR B (0eab720ff3; v11 port 18888fe5c5 + 3b74f5d6fa) | Not covered: the rewritten `design/owners.rs` (#2697/#2721/#2729, #3315) places a scope by naming space and moves it only by its output bodies | `pb/feature-owner-follows-body-history` | 013a964a37 (3 commits) | `pathb-rb` |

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

Branch `pb/circular-axis-seed-member-list-main` (38443b184f, one commit on 36b50d0f2f). The older
`pb/circular-axis-seed-member-list` (bf6a27db98, on 23ffc54534) is kept.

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

Branch `pb/joint-record-lane-axes-main` (39e6e5e380, one commit on 36b50d0f2f). The older
`pb/joint-record-lane-axes` (6d75dcdaac, on 23ffc54534) is kept.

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

Branch `pb/feature-side-profile-lanes-main` (d28978b697, one commit on 36b50d0f2f). The older
`pb/feature-side-profile-lanes` (870aa057b2, on 23ffc54534) is kept.

### Summary

Follow-up to #2917. A bounded-face Extrude profile drawn on an earlier feature's face can store
prefix operands whose first reference names that feature and whose later references name the
sketch curves that bounded it. No reference tags a face under its token, so the lane is empty and
the profile binds no face. The hexagon sockets of Fusion's library socket-head screws (DIN 912,
ISO 7379) are stored this way: their cuts' profiles stay native on main. #3783 binds stale
references in start and termination recipes only, not profiles.

When an Extrude profile still binds no face after the unique, prior-feature, stale-reference (#3783)
and every-name readings, such a lane now holds every preceding face that its first Design reference tags under any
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

**16 Dec: rebased onto upstream main 36b50d0f2f as `pb/feature-owner-follows-body-history-main`
(759b5a189e, worktree `~/cadmpeg-wt/pb-owner-main`). See "PR 4 and PR 5 on upstream main" below for
the rebase, checks, the overlap with #3806 and the recommendation.** The text below is unchanged
except where that section says.

Branch `pb/feature-owner-follows-body-history` (013a964a37, three commits on 23ffc54534):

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

# Path B, v11 gaps #2 and #4 (15 Dec record, session pb-v11-gaps)

Two gaps from the v10-vs-v11 comparison: an edge treatment "on 0 bodies of the ledger", and an
extrude "from faces facing both ways". Only #2 is a decoder gap. #4 was our converter misreading data
upstream already gives.

| Gap | Cause | Fix | Where |
|---|---|---|---|
| #2 Edge treatment on 0 bodies (a part of assembly A: its Fillet1 and the later features it pulls into an import) | Upstream's state walk leaves the states after every item between two items of one ASM history unstated when the history's stored states between them do not meet. Here the one stored state between them changes only the body record. The fork placed each feature by its own history state pair, so v10 had the ledger. | Decoder: the walk keeps those states when the stored states between change only body records (PR 5 below). With it, the fillet gets v10's ledger (one body changed, same centre). That alone does not rebuild the part: the features after another component's Revolve edit its body, and plain upstream places them in the wrong component (the owner rule of **PR 4**). With PR 4 and PR 5 together, the part rebuilds with no import. | cadmpeg `pb/state-walk-body-record-gaps` (89a8dd0e70 on f7ca344cf5), worktree `~/cadmpeg-wt/pb-gaps` |
| #2, public reproducer `f2sc-test-component-reedit` Fillet1 | Not the same gap: the box carries a drilled Hole whose cone apex makes `ledger.py` give the body no centre. v10 gave it none either and failed the same way. | None (not a v11 regression) | — |
| #2, component-reedit Chamfer1 "edges not decoded" | Upstream cannot bind the Chamfer's output transition because two histories store the same state pair (the pasted body). #3447 covers Fillet members only and is already in 7442c442c9. | Already drafted as **PR 4** (`pb/feature-owner-follows-body-history`): on that save its third commit binds the pair, and Chamfer1's edges resolve. | — |
| #4 Extrude from faces facing both ways (`f2sc-test-surface-patch` Extrude2, `fdi_mount` Extrude19) | Upstream decodes the Patch as a typed `patch` operation, and the from-faces' normals, bodies and writers are all there. `v11_ops.py` had no translation for `patch`, so the converter saw `native` and found no patch sheet to measure from. | Converter, two commits: `patch` → v10's `filled_surface` (dbce99a); and `patched_face_profiles` accepts the enclosing profile among the listed ones, which v11 lists and v10 did not (0d6a748). Without the second, surface-patch Extrude2 converted but built the wrong body. Both extrudes now give v10's commands. | f2sc `claude/pb-v11-gaps-edge-extrude` |

**Checks on `pb/state-walk-body-record-gaps`** (on upstream main f7ca344cf5): `cargo fmt --check` pass;
`cargo clippy -p cadmpeg-codec-f3d --all-targets -- -D warnings` pass; `cargo test -p cadmpeg-codec-f3d`
7260 + 2 passed, 0 failed; `scripts/preflight.py --upstream origin/main --run-layout` no FAIL or WARN.
Dependent goldens were not run.

**Public evidence.** No public file reaches the changed code. Decoded with upstream 7442c442c9, none
of the 63 f2sc benchmark files (archive members included) or the 132 `corpus/f3d` files that decode
carries the `history.state-unread` loss "no timeline item joins the states", which is the only place
the rule acts. So their decodes cannot change. Upstream may ask for a save. Possible recipe for one
(a Fusion session would have to build and check it): two components, each with a body; on the first
component a feature, then a change that rewrites only the first body's record (not its shape), then
a feature of the second component, then another feature of the first one. It is not yet confirmed
that this makes Fusion store such a state.

(The 15 Dec PR 5 text is replaced by the one in "PR 4 and PR 5 on upstream main" below.)

## Measured (15 Dec, SolidCraft 0.57)

Converter `claude/pb-v11-gaps-edge-extrude` (0d6a748) with `f3d2sc-decode.upstream-89a8dd0e70`
(upstream f7ca344cf5 + PR 5). Outputs in `~/f2sc/private/pb-gaps`.

- **Bench vs v10** (`pb-switch/bench-v10`): 118 designs, rebuilt/imported/wrong 66/17/35 → 65/18/35,
  imports 52 → 57. surface-patch and fdi_mount now equal v10. Remaining differences: film_scanner
  component_1 rebuilt → imported (Extrude14's witness-less profile pick, known since pb-switch, being
  ported by pb-dec-profiles), Side_Panels 3 → 2 imports, component-reedit component_2 Chamfer1 imported
  instead of a gap (class unchanged). No design goes to wrong.
- **Bench vs v11 before** (`pb-switch/bench-v11`, older converter): 65/13/40 → 65/18/35, no regressions.
- **Controls** (upstream 7442c442c9 decoder, 5 affected benchmarks): base 9590ef9 vs dbce99a alone:
  fdi_mount 22 → 21 imports (Extrude19 converts), surface-patch match → mismatch. That regression
  is what 0d6a748 fixes.
- **Assembly A vs baseline-sc57/a**: 18/4/4 → 18/4/4, imports 14 → 28 (as v11 before), no REGRESSIONS.
  The tube part's Fillet1 now has its ledger, but the part stays imported until PR 4 lands.
- **Assembly A with PR 4 + PR 5** (local combination `pb/gaps-with-owner` on 7442c442c9, binary
  `f3d2sc-decode.combo-pr4-5cd4a51453`): 20/2/4, imports 8, no REGRESSIONS. Both copies of the tube
  part rebuild with no import. The two Base designs list 5 gaps each (Extrude7 onward, now placed in
  Base by PR 4; Extrude7 needs an extrude region selection), with no change of class.
- **Assembly B vs baseline-sc57/b** (converter dbce99a; 0d6a748 only touches face extrudes over patch
  sheets, which B has none of): 17/10/2 → 19/8/2, imports 45 → 50 (as v11 before), no REGRESSIONS.
  Against pb-switch's v11 B, the mounting-plate design goes from wrong to imported (from the base
  branch's converter fixes, not these changes).

---

# PR 4 and PR 5 on upstream main (16 Dec, session pb-v11-gaps)

Both rebased onto upstream main **36b50d0f2f** (#3830, 16 Dec). Nothing is pushed. pb-dec-profiles'
two drafts are PR 6 and PR 7.

| | PR 4: owner follows body history | PR 5: history gap with body records only |
|---|---|---|
| Branch | `pb/feature-owner-follows-body-history-main` | `pb/state-walk-body-record-gaps-main` |
| Head | 759b5a189e (3 commits, reordered: owner rule, state-pair binding, corpus save) | 8b67e1ac70 (1 commit) |
| Worktree | `~/cadmpeg-wt/pb-owner-main` | `~/cadmpeg-wt/pb-gaps-main` |
| Rebase | Commit order is now 1, 3, 2, so each commit builds and passes its own tests (checked commit by commit). On main, upstream dropped the old `timelines` argument, so the test-only call sites that commit 1 extended now get it in commit 3, along with a `bind_scope_histories` call #3806 added in `base_feature_history.rs`. Conflicts in `corpus/manifest.toml` (both sides append; both kept) and `scope_order.rs`: upstream moved `ScopeHistoryGraph` to `history/scope_graph.rs`, so commit 3's two-line `timelines` change moved there. Otherwise unchanged. | Applied cleanly, but **#3830 broke it silently**: decodes no longer keep `asm_delta_states` transitions, and `compact_histories` prunes the histories before the state walk, so the rule never fired. Reworked (below). |
| `cargo fmt --all --check` | pass | pass |
| `cargo clippy -p cadmpeg-codec-f3d --all-targets -- -D warnings` | pass | pass |
| `cargo test -p cadmpeg-codec-f3d` | 7308 + 2, 0 failed (incl. the corpus integration test) | 7305 + 2, 0 failed; PR 4 + PR 5 together (`pb/owner-and-gaps-main` 5635439b46) 7308 + 2 |
| `scripts/preflight.py --run-layout` | 0 FAIL, 1 WARN (dependent-goldens, 17 crates) | 0 FAIL, 0 WARN (after a `// discarded-value:` note) |
| Dependent goldens (on PR 4 + PR 5 together) | all 17 crates pass (alibre 3, catia 3, creo 5, edrawings 4, freecad 27, iges 4, inventor 3, ironcad 3, nx 5, pvz 2, rhino 5, sat 3, sldprt 17, solidcraft 2, step 4, usd 3, xt 3; 0 failed) | (PR 5 touches no shared code) |
| Public decodes vs plain main (bench + `corpus/f3d`, 199 files, ignoring #3830's dropped transitions) | 3 change, as before: the corpus save and its bench copy (16 → 8 notes, Hole1 to the box component, Hole1's start and Chamfer1's edges resolve) and `f2sc-test-base-features` (one more evaluation) | 0 change. No public file reaches the rule. |

**#3806 and PR 4.** #3806 (merged 16 Dec, part of #3056) binds a *Combine* scope whose state pair
lies in several histories by the blobs of its target and tool body nodes (`combine_body_node_history`
in `scope_histories.rs`). PR 4's third commit binds *any* scope whose pair lies in several histories
(the Hole and Chamfer of the corpus save have no body nodes) by the timeline order of the scope that
left the state. They meet in the same function and do not conflict. #3806 covers neither the owner
rule (commit 1) nor the non-Combine scopes of commit 3. The corpus save still needs commit 3 on main: with commits 1 and 2 alone its integration test fails
(Hole1 stays in the cylinder component), with all three it passes. PR 4's text should
mention #3806 in "Binding": "Combine scopes are bound by their body nodes since #3806; this rule
binds the other scopes".

**PR 5 rework.** The walk now finds the gaps with a first plan, reads each candidate history from
its model blob (`history::decode_unbound`: the state headers' bulletin boards, and the names of the
records each change touches from the history's record archive), and plans again with the gaps whose
changes are only body updates and attribute records (`*attrib`). It no longer reads the decoded
`asm_delta_states` transitions. Unit tests now cover the chain walk (`gap_names`) and the
classification (`shape_free`). On the private assembly the rule fires again: the tube scope goes
from 23 to 31 evaluations, as on the old base.

**Measured** (f2sc `claude/pb-v11-gaps-edge-extrude` rebased onto v11 5956815, SolidCraft 0.57;
baseline `~/f2sc/private/up-main-1216`, plain main f9ef36940b; outputs `~/f2sc/private/pb-gaps-main`):

Decoders (`~/f2sc/bin/`): `f3d2sc-decode.upstream-be7ff99fc3` (PR 4), `-8b67e1ac70` (PR 5),
`-02d2f9b296` (PR 4 + PR 5). Their non-test code equals the final heads (the later fixes touched tests
only).

| Assembly A vs `up-main-1216/a` (rebuilt / imported / wrong, imports, gaps) | Result | REGRESSIONS |
|---|---|---|
| plain main (baseline) | 18 / 4 / 4, 20 imports, 0 gaps | |
| + PR 5 alone | 18 / 4 / 4, 20 imports, 0 gaps; the tube copies get 2 check problems each | none |
| + PR 4 alone | **20 / 2 / 4, 6 imports**, 18 gaps | none |
| + PR 4 + PR 5 | **20 / 2 / 4, 6 imports, 0 gaps** | none |

With PR 4 both copies of the tube part rebuild with no import (7 imports each before). PR 4 moves the
features that edit the other component's body (Fillet1 onward) into that component's design ("Base",
which has no final bodies of its own). There Fillet1 stops on "edge treatment on 0 bodies of the
ledger" and 8 later features follow it, 9 gaps in each copy. PR 5 clears all 18. PR 5 alone gives
the tube features their centres, which shows (as 2 check problems per copy) that plain main places
them in the wrong component. That is PR 4's fix.

Assembly B: with PR 4 + PR 5, two members decode differently (one more evaluation in one, a bridged
gap in another), so B was run: 19 / 7 / 3, 38 imports, 0 gaps, identical to plain main; no REGRESSIONS.

#4 converter fix on main: f2sc `claude/pb-v11-gaps-edge-extrude` rebased onto v11 5956815 (clean;
18c50dc, bf5cc33). With plain main f9ef36940b, `f2sc-test-surface-patch` 2 → 1 import and
`fdi_mount` 22 → 21 imports, both as v10 (baseline `up-main-1216/bench`).

**Recommendation.**

- **PR 4: submit**, from `pb/feature-owner-follows-body-history-main` (759b5a189e), with the text
  changes listed below. #3806 covers neither of its rules (it binds Combine scopes only). It has a
  public save and test, all checks and goldens pass, and on the private assembly it is the change
  that makes the tube part rebuild.
- **PR 5: submit after PR 4, as a follow-up, or hold for a public save.** The rule is sound and
  now reads the blob itself, so #3830 cannot silently disable it again. But no public file reaches it,
  and alone it changes no class on our assemblies. With PR 4 it removes 18 gaps in a design with no
  final bodies. Without a public reproducer upstream may ask for one. A Fusion save that shows a
  gap whose stored state only rewrites a body's attributes would settle that (recipe in the 15 Dec
  record). Not shrinkable: it is one rule.
- **#4 converter branch: merge** into v11 (no decoder PR needed).

## PR 4 text: changes for main

- First line: `Branch pb/feature-owner-follows-body-history-main (759b5a189e, three commits on 36b50d0f2f)`,
  with the commit list in the new order (owner rule; state-pair binding; corpus save).
- Binding paragraph, add at the end: "Since #3806, a Combine scope is bound by the histories of its
  body nodes. This rule binds the other scopes whose pair lies in several histories, such as a Hole
  or a Chamfer, which have no body nodes."
- `ScopeHistoryGraph::new` is now in `history/scope_graph.rs`.
- Decode comparison: "the f3d corpus and the 63 further Fusion files of my converter's test set"
  (199 files in all), with the same two changes.

## PR 5: f3d: keep the states across a history gap that changes only body records

Branch `pb/state-walk-body-record-gaps-main` (8b67e1ac70, one commit on 36b50d0f2f).

### Summary

The walk of a scope's stored states gives up the evaluations of the items between two items of one
ASM history when the state of the earlier item is below the state the later item stores as the
state before it (`history.state-unread`, "no timeline item joins the states"). The history's state
after those items is not known, so a whole-scope state after them cannot be stated.

A history can join the two states through stored states whose bulletin boards change only body
records and attributes. No body is inserted or deleted, and no other topology or geometry record
changes. Then the history has the same shape at each of those states. The walk now keeps the
evaluations of the items between, and they take the later of those states for that history. One
`history.state-inferred` loss names the items and the two states. The rule applies only where each
state's older neighbour in the history is the next state down, from the later state to the earlier
one, and where every changed record is named in the history's record archive. A gap with any other
change is given up as before.

The walk finds such gaps with a first plan. For each one it reads the history from its model blob
(`history::decode_unbound`: the state headers and the record archive), checks the changes
(`gap_names`, `shape_free`), and plans again with the gaps that qualify. It does not use the decoded
`asm_delta_states` transitions, which a decode no longer keeps (#3830). `f3d.md` §3.1 ("States of a
document") states the rule. The DR-1071 note in `f3d-open-items.md` says what the decoder charges.

Tests (`states/tests/gaps_and_stops.rs`):
`the_items_between_two_items_whose_states_change_only_a_body_record_keep_their_evaluations` (the
plan and its loss), `a_gap_names_the_records_its_states_change_down_one_chain` (a chain that passes
below the earlier state, a missing state and an unnamed revision each refuse), and
`only_body_updates_and_attributes_leave_a_shape_as_it_is`.

No file of the f3d corpus or of my converter's test set reaches the changed code: none of them carries
the given-up gap. In designs of my own that do, the stored state between the two items updates the
body record and attributes only. There the walk now states the items between, and the bodies each of
them changes match what the stored history of that item gives.

### Breaking change

### Checklist

- [ ] Signed off: I certify this PR under the [Developer Certificate of Origin](https://developercertificate.org/). See [CONTRIBUTING.md](../CONTRIBUTING.md).

### Provenance declaration (decoder or format-spec changes only)

I derived this contribution solely by analyzing CAD files I am legally entitled to possess and from publicly available information. I did not use vendor SDKs, decompiled binaries, confidential or NDA-covered material, or any source listed as forbidden in LEGAL.md.

The CAD files analyzed for this contribution were created by me and are owned exclusively by me; none of them is or contains NDA-covered material. The format knowledge was derived from these files with AI assistance (Claude Opus 5.5).

---

# Path B, decoder ports: extrude region selections (PR 6) and extrude profiles from faces (PR 7), 15-16 Dec

Numbering: **PR 6** = extrude region selections (branch `pb/extrude-region-selection-picks`),
**PR 7** = extrude profile faces from end caps (branch `pb/extrude-profile-from-faces`). The texts
below were first drafted as "PR 5" and "PR 6"; the headings now use the new numbers.

## Recommendations (16 Dec, upstream main f9ef36940b)

| PR | Recommendation | Why |
|---|---|---|
| 6. Region selections | **Drop.** Optionally send the DR-781 note fix as a tiny docs PR. | Upstream #3795 and #3812 merged both rules (indexed loops that enclose no loop are regions; planar members with secondary identities name the curve of that pair). On plain main every public case and 5 of the 6 private extrudes that stopped on "extrude selection … not decoded" now state sketch regions. What is left on the branch (c59c6c41dc on f9ef36940b) is DR-781's stale note plus one test. #3742 (open) covers a curve the sketch has but the selection lacks, not the remaining private case (the converse, below). |
| 7. Profile faces from end caps | **Submit as is** (rebased, re-checked). | Main still leaves film_scanner component_1 Extrude14 as two bare native picks. Rebased on f9ef36940b as 8a42d6bf78; the only conflict was an append in `history/swept_selections/tests.rs` against #3795 (both kept). fmt pass, clippy pass, `cargo test -p cadmpeg-codec-f3d` 7301 + 2 passed, 0 failed. Measured with the f2sc converter (v11 5956815 + the face-extrude commit) on main + PR 7 (decoder `~/f2sc/bin/f3d2sc-decode.upstream-8a42d6bf78`) against the manager's plain-main run (`private/up-main-1216`): bench 65/18/35 → 72/17/36 rebuilt/imported/wrong over 118 → 125 designs (the 7 extra are new saves), imports 58 → 54; the one changed design is film_scanner component_1, imported → rebuilt (Extrude14, Extrude15, Mirror3, Mirror4, Combine5 no longer imported). Assemblies A and B identical to plain main. `cmp_reports.py`: REGRESSIONS none against plain main. Against the v10 baselines the only REGRESSION (one second-assembly part, imported → wrong) is already in plain main (a dropped Remove Body; fixed converter-side on 22 Dec, MANAGER.md). |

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
