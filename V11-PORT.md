# Porting the converter to the CADIR v11 design model (7 Dec)

> **Parked (7 Dec, the user's decision):** f2sc keeps its own cadmpeg v10 line (fork `f2sc/v10`)
> and stops the v11 port. This file, `ledger.py`, the decoder's member-evaluation graft and the
> hybrid check (`F2SC_LEDGER_DECODER`) stay for a later re-check. Not done: the hybrid bench
> run and the hybrid conversion of the private assemblies (stopped when the plan changed).

Upstream cadmpeg #2781 ("Keep Fusion designs in one model") and #2787 ("Delete the version 10
design model from CADIR") removed the v10 arenas the converter reads through the decoder's
`wire_omitted` section. `r.ir().model.omitted_arenas_value()` is gone, so `decoder/src/main.rs`
no longer builds against upstream `main` (`98f2ce90e5`). This file maps what the converter
reads to its v11 source and records what v11 no longer carries.

Measured on all 46 files in `benchmarks/`, decoded with `f3d2sc-decode.impact-4a0f2ca45e`
(v10 arenas in `wire_omitted`) and with a build of upstream `98f2ce90e5` without them.

## Map: v10 (`wire_omitted`) → v11

| Read by | v10 field | v11 source | State |
|---|---|---|---|
| everything | `features[]` (575) | `design.features[]` (586) | Present, different shape: `definition.operation {kind, value}` typed operations (`extrude` has `span`, `output.boolean`, `profile.picks`, ...), `suppressed {kind: literal, value}`. The ids match (21 features only in v11, 10 only in v10). Needs a per-operation translation, as `ir_compat` already does for picks. |
| order (`ordinal`, 62 reads) | `ordinal` | none | v11 has no ordinal; the order of `design.features` differs from the ordinal order in 35 of 46 files. The timeline order would have to come from the native timeline records. |
| kind of native features (`source_tag`, 14 reads) | `source_tag` ("Extrude", "Joint", "CopyPaste", "Derived Base Feature", "Screw", ...) | `operation.value.kind` is the native class GUID (`f3d:428956BD-...`) | Lost as a name; a GUID → tag table would be needed. |
| body ledger (`_plan_bodies`) | `source_properties.body_centers`, `affected_bodies`, `deleted_bodies`, `body_centers_exact`, `body_centers_incomplete` (320 features) | `design.evaluations[]` (137): per-feature state deltas (`removed`, replacement `records`) chained back from the current B-rep | **Only for designs without components.** 0 evaluations in every multi-component `.f3z` (test_asy: 58 ledger features, 0 evaluations; rolled-back, library-screws, visibility-*, hidden-nested, root-placements likewise), and partial in a `.f3d` with components (joint-axes: 1 of 8). Upstream's decode losses say why: "the state after feature … is not stated: its scope tail is not read". |
| | (centres computed) | rebuilt from the evaluation's state with `final_body_boxes` | Exact on simple parts (profile-kinds 4/4, nested-loops 6/6, two-sided-signs 6/6). Differs where a state has surface bodies (v10 centred solid bodies only) or several B-rep histories (body ids then name their blob, `…smbh/brep:entity#N`): fdi_mount 0/30, film_scanner 4/32 in the first try. |
| `feature_input_topologies` (profile on a historical face, line 1830/1867) | 327 | none | The input state of a feature would have to be rebuilt from evaluations (same limits as above). |
| `feature_result_topologies`, `history_bodies` | 29, 3 | none (#2703 deleted the history body arena) | |
| `outputs`, `dependencies` | per feature | none as such; `evaluations` give the bodies a feature adds | `dependencies` would have to come from the references inside the typed operation. |
| `source_properties.edge_midpoints`, `historical_face_*`, `extrude_to_distance`, `transition_geometry`, `derived_base_scopes` | 6–12 features each | none | Upstream deleted the code that measured them (`history/output_measure.rs`, `output_properties.rs`, `thread_face.rs`; −34k lines in `history/`). |
| `source_properties.reference:N`, `parameter:*`, `hole:*` (raw scope values; `reference:0` places a joint) | 1496 / 291 / 249 | not in `design`; the raw records are in the streams the decoder already extracts (`.streams/`) | Readable by `fusion_raw.py` from the streams. |
| `assembly_joints` (joints.py) | 42 | `design.features[]` with operation `joint` (42) | Present, typed. |
| `sketches` | 114 | `design.sketches` (114) | Present: `plane.resolved` frame instead of `placement.frame`; no `profiles` list (regions come from the picks). |
| `sketch_entities` | 2549 | `design.sketch_entities` (2435) | Present, `definition {kind: free, value: {kind: line, ...}}`; v11 has one entity fewer per sketch (114 in all; the ids that exist agree). |
| `sketch_constraints` | 942 | `design.sketch_constraints` (939) | Present. |
| `parameters` | 1310 | `design.parameters` (1306) | Present. |
| topology, geometry, occurrences, product definitions | `geometry.*`, `model.*` | unchanged | `ir_compat` already reads them. |

## What needs cadmpeg

The converter's body ledger is the base of every rebuilt feature (which body a feature makes or
changes, and the matching of slots to final bodies). v11 states it only through
`design.evaluations`, and upstream `98f2ce90e5` writes no evaluation for the features of a
component in a multi-component design. Every `.f3z` assembly in `benchmarks/` has none, so on
v11 the converter could rebuild nothing there and would import every body. Getting it back
needs cadmpeg to state evaluations (or equivalent per-feature body states) for component
scopes. That is a cadmpeg change, so the port stops here until it is decided (MANAGER.md: cadmpeg
changes need full understanding and the user's sign-off).

Options:

1. **Wait for / propose upstream evaluations for component scopes.** The losses show upstream
   knows the gap ("scope tail is not read").
2. **Hybrid decoder:** run the 4a0f decoder for the ledger arenas and the upstream decoder for
   `design`/`geometry`. Ids agree between the two, but it keeps the frozen fork in the loop and
   only gains upstream fixes outside the ledger.
3. **Rebuild the ledger from evaluations where they exist** (single-part `.f3d`): feasible
   (exact on simple parts), but it does not reach the assemblies, which are the goal.

## Measured with the open upstream PRs (7 Dec)

Builds: main `98f2ce90e5`; main + #2864 + #2852; main + #2914 + #2852 (#2864 and #2914 conflict
in 8 files, so they can't be combined); #2914 alone. Counted as ledger features whose state an
evaluation states, and whose body set and centres it reproduces exactly.

- **Archives (`.f3z`) stay at 0 evaluations on every build.** #2864 walks only the archive root,
  which holds no bodies in an assembly. #2914 walks the member scopes but refuses every member
  history ("the records of its head differ from the current geometry"). The cause: main's
  stored-state patch path (#2972, `StateDecoder::records` → `patched`) returns records without
  #2914's member id prefix, which only `fresh` applies. The head therefore reads `f3d:brep:entity#1`
  where the archive has `f3d:<member>.f3d@brep:entity#1`, with the same records otherwise.
  Skipping the patch path for prefixed histories (a local one-line experiment, not a fix) gives
  test_asy 56 of 58 stated and exact, rolled-back 10 stated (7 exact), visibility-hidden 9 of 10.
- **Decoding each archive member alone with plain upstream main gives the same numbers.** The
  archive's geometry equals each member's own geometry apart from the `<member>.f3d@` prefix.
  So the decoder can graft each member's evaluations into the archive document without any
  cadmpeg change.
- `.f3d` with components: #2914 states them (joint-axes 8 of 8, joint-motions 11 of 11, hidden-sub
  5 of 6, all exact); main and #2864 state 1.
- The last ledger feature of each history has no evaluation by design (it is the current state).
- Left after that: features whose scope tail isn't read (`history.state-tail-assumed`,
  `history.rollback-unread`), bodies only the history holds (film_scanner, the library screw in
  rolled-back: `design.history-only-body-omitted`, `feature.body-history-owner-unresolved`; #2852
  covers only hidden bodies with a known owner), and on the converter side extra sheet/hidden
  bodies in states (fdi_mount) and box precision on curved faces.

## Step 1 (7 Dec): member evaluations and the ledger

- **Decoder** (`decoder/src/main.rs`, built against upstream main without the `wire-omitted`
  cargo feature): for a `.f3z`, each member `.f3d` is decoded alone and its evaluations are added
  under the archive's member prefix (`f3d:<member>@`), unless the archive states them already. A
  decode loss `f2sc/member-evaluations` names each member taken. Loss records now carry `code`.
- **Ledger** (`ledger.py`, called from `ir_compat.upgrade`): each evaluation chain is walked back
  from the current geometry; for every stated item it writes `body_centers`,
  `body_centers_exact`, `affected_bodies`, `deleted_bodies` and `outputs` as cadmpeg v10 did.
  Box centres take circle and ellipse arcs exactly; a body is exact when its faces are planes and
  cylinders and its edges lines, circles and ellipses (v10 marked cones inexact too); a body with a
  collapsed edge gets no centre, as in v10. A document with no evaluations takes the current state
  as the state after its last body-making item. The earliest stated state has no stated
  predecessor: its item is taken to make its newest bodies (as many as its new-body profile picks).
- **Hybrid check:** `F2SC_LEDGER_DECODER=<upstream decoder>` keeps the definitions of the
  default decoder and rebuilds the ledger from the second decoder's geometry and evaluations.
  `F2SC_LEDGER_FROM_EVALUATIONS=1` does the same from the default decoder's own evaluations.

Field by field against the v10 ledger of 4a0f (all 46 benchmarks, upstream decoder with the
graft): 230 of 320 ledger features identical, 48 differ, 42 missing. Causes, public files:

| Cause | Where |
|---|---|
| Bodies only the history holds are missing from v11 states (gap 4) | film_scanner (25), rolled-back's library screw (3) |
| Items whose state upstream doesn't state (gap 3: component Base Features, a Derived Base Feature, items whose tail isn't read) | joint-axes, joint-motions, root-placements, hidden-nested, library-screws, visibility-*, test_asy (31 missing) |
| v10 kept several component bodies in one root history, v11 gives each its blob | hidden-sub, hidden-nested, root-placements (centre of another blob's box) |
| v10 left a body out (incomplete bounds), or marked a body inexact by evidence v11 doesn't carry | component-reedit, steel_test_articles, test_asy (exact flags) |
| The earliest stated state (predecessor unknown) | fdi_mount Extrude1 |

## Step 2: proposed split (not started)

Each piece is a module of its own, so pieces don't touch the same files; `ir_compat.py` only gets
one call per piece. The harness for every piece is the same: the 4a0f decodes carry both the v10
arenas and the typed `design`, so each translated record can be compared with its v10 original.

| # | Piece | Files | Depends on | Size |
|---|---|---|---|---|
| A | Feature records: `ordinal` (root timeline first, then each member's in occurrence order), `source_tag` (native class GUID and typed kind → v10 tag), `product_definition`, `suppressed`, `dependencies` (references inside the typed operation), `name` | `v11_features.py` | none | 1 session |
| B | Sketches: name (owner feature), placement frame (`plane.resolved`), entities (`definition` → `geometry`, construction, endpoint refs), and the `profiles` loop lists, built from the entities (closed planar loops in v10's order), which every region index points into | `v11_sketch.py` | none | 1–2 sessions (the loop order is the risk) |
| C | Parameters and sketch constraints: values, expressions (`10[mm]` → `10 mm`), owners, units; constraint relations → v10 constraint kinds | `v11_params.py` (+ `constraints.py` reads unchanged) | none | 1 session |
| D | Operations: extrude/revolve (span → extent with parameter values, direction, start, op, profile → region indices into B's profiles), hole, primitives, datums, patterns, threads, combine/move/delete/split shells, place/insert, joints (`assembly_joints`), base features | `v11_ops.py` | B and C (interfaces: a parameter-value lookup and a region → profile-index lookup; can start in parallel against stubs) | 2–3 sessions |
| E | **Pick resolver:** native record picks → bodies (via the raw design records the converter already reads in `fusion_raw.py`: body maps), faces and edges (Hole start faces, Fillet/Chamfer edges, pattern faces) by matching the pick's witness geometry against the evaluation state before the feature (`ledger.State`); also `feature_input_topologies` (that state's faces and edges with geometry) | `v11_picks.py`, read-only use of `ledger.py` and `fusion_raw.py` | none to write; D consumes it | 2–3 sessions, high risk |
| F | Integration: wire A–E into `ir_compat`, `setup.sh` flavour, bench and private comparison against 4a0f, switch the default decoder | `ir_compat.py`, `setup.sh`, docs | A–E | 1 session |

Parallel: A, B, C and E touch separate files and can run at the same time; D can start once B's
and C's lookups exist (or against stubs); F last. Total about 8–11 sessions (the 5–8 estimate plus
D's breadth and E's risk).

**Pick resolver (E): risk, and workaround or cadmpeg PR.** 355 picks in the benchmarks are bare
native record numbers. Bodies are the safer half: the converter already reads raw design records.
Faces and edges depend on the witness geometry being present and unique in the state before the
feature; a wrong match changes which edge gets filleted without any error. A cadmpeg PR that resolves picks to
topology would collide with open upstream work on exactly this (cadmpeg #2752 Fillet/Chamfer
edges from face pairs, #2818 extent and start face picks, #2917 and #2618 Extrude profiles and
start caps, #2754 Move Face groups, #3017 pattern axes, all active on 6–7 Dec). Upstream is
closing the gap itself; a converter workaround now, retired piece by piece as those PRs land, is
the lower-risk path.

**Hybrid alternative (no step 2).** Keep the 4a0f decoder for the definitions, sketches,
parameters and picks (everything step 2 would translate), and take from upstream only what
step 1 already uses: the geometry and evaluations for the ledger. That's the `F2SC_LEDGER_DECODER`
path built in step 1. Two decodes per conversion. Upstream fixes reach us only through the ledger
(states, bodies) and not through feature decoding, and the 4a0f fork stays frozen. It costs no
further sessions now and can be dropped piece by piece if step 2 is done later.

## v10 line: how far it can move up (7 Dec)

The v10 line (`f2sc/v10` = upstream 257d7817d4 plus our branches) was merged with upstream's
first-parent commits in turn and measured against 4a0f: decode_diff, bench (SC 0.50) and the
private check runs.

- **Newest safe base: d82a00aaba** (#2725, 10th of the 49 commits up to a3d7b38602^). It merges into
  `f2sc/v10` without conflicts (local merge a409318242, branch `f2sc/v10-bump`). Every measure is the
  same as 4a0f: decode_diff has 0 regressions and every file is unchanged, all bench scripts and
  JSONs are byte-identical, and the private runs are unchanged. Commits #1–#10 are mostly
  Inventor, SolidWorks, STEP, API and CI work, so no f3d gains.
- **First bad commit: 339081e61b** (#2703, "Delete the old spreadsheet, history body and joint
  arenas"). It removes the `assembly_joints` arena that `joints.py` reads. joint-axes goes from 6
  joints to 0 and revolute-limits from 1 to 0. decode_diff doesn't count that arena.
- Later commits also rewrite `design/owners.rs` (#2697/#2721/#2729) and `design/assembly.rs`
  (#2703's JointForm) over our PR B fix (0eab720ff3) and #2479 joint work. Moving past #10 needs a
  joints port off `assembly_joints` and both fixes re-landed.
- Moving `f2sc/v10` is the manager's decision, not this branch's.

## Re-measure 14 Dec: upstream main 7442c442c9 against the v10 line (a1d303e765)

Built upstream main with `--no-default-features` (decoder from this branch; `F2SC_NO_GRAFT=1`
skips the member graft so upstream is measured alone). Every benchmark and both private
assemblies decode on both lines.

- **Archive evaluations: gap 1 is closed upstream.** Since #2864/#2914, plain upstream states
  member evaluations for `.f3z` archives (on 7 Dec it stated none). The graft from Step 1 changes
  nothing any more, byte for byte. Gaps 3 (member-component tail states) and 4 (history-only
  bodies absent from states) remain, with the same loss codes as experiment D.
- **Ledger, field by field** (ledger.py over upstream evaluations vs the v10 ledger): most
  centres, affected bodies and outputs are identical. Differences come from gap 4 (consumed or
  history-only bodies the evaluations don't name), features with no evaluation (gap 3),
  ledger.py's earliest-state pick on some Extrude/Base Feature centres, and supersets where
  upstream's delta also names hidden or sheet bodies that v10 left out. `body_centers_incomplete`
  is v10-only; ledger.py never writes it.
- **Feature decoding:** upstream resolves far more picks than the v10 arenas give the converter
  (extrude, fillet, chamfer, pattern, thread, hole, split profiles and edges), and archive member
  placements now decode (rigid groups, legacy placements). Many fillet seeds and some hole and
  profile picks stay native. **One regression:** circular patterns whose axis uses the
  166/167-byte two-seed form (fork PR #1) read their axis as unread and lose their count upstream.
- **Hybrid (definitions v10, ledger from upstream):** on the bench, component-reedit crashes in
  `freeze` (upstream states an affected body on a Move that v10 left without one); fdi_mount and
  test_asy Side_Panels go from match to body count differs (an Extrude/Mirror delta also names a
  neighbouring body); rolled-back and split stay matches with fewer commands. On the private
  assemblies one stays the same apart from gap-3 features, the other loses several matches, mostly
  through multi-body vendor Base Features and one Extrude whose ledger slots change. All of these
  are ledger.py or converter heuristics, not decode errors. So the hybrid is not yet a drop-in
  replacement.
- **Step 2 now:** piece A (graft) is gone; piece E (pick resolver) mostly moves to reading
  upstream's resolved picks; joints (piece D) must read v11 joint features. ledger.py needs
  superset filtering (drop hidden/sheet bodies v10 ignored) and a better earliest-state rule.
  Fork-only decoder rules upstream still lacks: fork PR #1 (166/167-byte pattern axes), fork PR #3
  (feature-side lanes), PR 18 (joint lanes along every local axis), PR B (feature scope follows
  the body history's component).

## Path B piece D1: operations (`v11_ops.py`, 14 Dec)

`v11_ops.operation_records(ir, raw=None)` returns `[{id, definition}]` with v10's raw definition
shape (`{kind: operation, value: {kind: <v10 kind>, value}}`), so `ir_compat._feature` flattens it
unchanged. It covers extrude, revolve, hole, thread, primitives (box, cylinder, sphere), datums
(plane, axis, point), patterns and mirror, combine, move, delete, split, base features (`stored`,
`extract`), place, native features (screw, coordinate system, position, joint origin) and
fillet/chamfer. Joints (`joint`, `unresolved` joint family) are left to D2; timeline-only items
(`design:timeline-item#...`: new-component markers and position snapshots) are skipped because v10
had no feature for them. Not wired into `ir_compat` (piece F).

Rules worth knowing:
- **Extents.** v11 spans are measured along the (possibly reversed) direction. A span whose two
  ends lie on the same side of the profile plane becomes v10's one-sided extent from an offset
  start plane (offset = nearer end, in the profile-normal frame); a span across the plane becomes
  v10's two-sided extent. Symmetric extents keep the full width. Drafts come from the feature's
  `TaperAngle` / `Side2TaperAngle` parameters.
- **Profiles.** Regions B finds a loop for become `loops`; rings v11 marks with fragments or
  traversal directions become v10's `trimmed` boundaries (fragment end points projected onto the
  curve: lines 0..1, arcs in their own angle, whole circles as two half arcs). Curves picked as a
  profile become `sketch_profiles` when they make up whole B loops; profiles v11 names only by a
  native record inside a sketch are matched through the raw profile curve selection (or the
  operand group's region selection) to B's loops.
- **Native ids.** v11 pick natives are the members of v10's operand groups, so the v10 group id is
  found by (record stream, member list); a revolve axis keeps v10's entity-selection operand.
  Hole start faces carry the feature's own scope as v10 did.

Harness: `v11_check.py --piece D1` compares per v10 kind and field, with selections reduced to
what the converter resolves (B-rep slots, else the native operand id). On all 56 paired decodes
every compared field of block, primitive, sphere, datums, revolve axis/extent, hole
bottom/extent/shape, thread specs, move, split, base features and native parameters matches.
Remaining differences, by cause:
- **Pick resolution (piece E):** picks v11 gives without a witness or resolved record (some
  profile faces, combine tools, fillet/chamfer edge sets, a delete target) stay native operand
  ids where v10 had slots; a few hole start faces and fillet edge chains resolve to different or
  extra slots than v10.
- **Upstream decoding:** one raw profile-selection record class the fork decoded is not decoded
  upstream, so those extrude profiles stay `sketch_selection` of the operand group instead of
  `sketch_profiles`; copy/paste features carry no data in v11 (component, occurrence, target
  owner missing); threads made by a hole's thread option are part of the hole in v11, not
  features of their own; two-point "circle centre" work points lose their edge.
- **Form only (converter has both paths):** v10 sometimes wrote `trimmed` regions for rings B
  closes as loops, and `sketch_selection` of the operand group for revolve regions v11 gives as
  fragments; v10 left some circular patterns and mirrors unresolved that v11 resolves (gains), and
  read some two-sided extrudes only as native features (gains).
- **Occurrence ids:** an inserted component's occurrence is named by its xref in v11 and by the
  insert feature in v10 (F's occurrence mapping).

## Path B piece F: the v11 decoder flavour (14 Dec)

`ir_compat.upgrade` now takes a plain upstream decode (CADIR v11 `design`, no `wire_omitted`):
`ir_compat.flavour(ir)` detects it (`F2SC_DECODER_FLAVOUR=v10|v11` forces one) and
`ir_compat.from_upstream` builds the v10 arenas the converter reads from the path-B pieces:
features (A, with D1/D2 definitions and B's sketch operations), parameters and sketch constraints
(C), sketches and entities (B), picks, source properties and `feature_input_topologies` (E),
`assembly_joints` (D2). The ledger (L) is rebuilt from upstream's evaluations for every feature.
`load_ir` hands D1 a `fusion_raw.Raw` for the circular-pattern axes upstream leaves unread.
A decode from the fork (v10 arenas present) takes the old path unchanged: the bench writes the
same 121 scripts byte for byte. `./setup.sh --cadmpeg upstream` builds the decoder
`--no-default-features`.

Decisions on F's open items:
- **Timeline-only items** (`design:timeline-item#`) are skipped: v10 had no feature for them.
  Ordinals keep piece A's numbering (gaps where they were); the converter only compares them.
- **Inserted occurrence id** (xref vs insert feature): no mapping. The converter reads
  `insert_component` only as a feature with no geometry, and occurrences come from the model,
  so the v11 id is consistent everywhere it is read.
- **CopyPaste** stays a native feature with its tag (and `component_transfer` with empty fields
  where D1 makes one): the converter already decides it from the ledger and the occurrences
  (`occurrence_copy`), never from its data.
- **Typed constraints:** mapped back. A `doubled` aligned distance becomes v10's `native`, an
  aligned distance between two points `distance_loci`; constraints.py carries neither, as with
  v10. Carried as typed they moved library-screw sketches so that SolidCraft refused the revolve.
  The only typed gain left is one repeated diameter.
- **`extrude_to_distance`:** every difference against v10 is on an Extrude whose extent is blind,
  where the converter ignores the property; no non-blind extent changes.

Also needed on the full path: `reference:N` / `parameter:<name>` source properties only on the
kinds v10 gave them (a feature with any source property is not a "mirror of faces with no body
data"); pattern seeds upstream leaves unresolved go back to their native operand, and seeds it
resolves to final bodies become the history slot of the same number; the face-extrude sketch is
looked for only among sketches earlier in the timeline; the converter reads a v11
`sketch_selection` naming sketch curves, and a scope without the fork's `extrude_profile`.

Remaining differences (v11 against v10 control on the bench, against the baselines on the
assemblies), by cause:
- **Seeds of a separately decoded linked design** (test_asy Side_Panels): upstream resolves a
  mirror seed and a delete target to nothing and D1 finds no native operand, so they import.
- **Ambiguous face-operand picks** (film_scanner Extrude14): a witness-less profile face pick
  whose operand lists many candidate faces; the fork narrowed them with its
  `changed_candidate_faces`, which upstream does not write.
- **Edge treatments with no upstream evaluation**: no state, so no ledger and no seed edges; the
  feature and the ones after it on that body import.
- **Profile selection groups** not decoded upstream (the class-317 selection D1 noted).
- **Fork-only source properties** E does not recover: `chamfer`, `profile`, `split_plane`,
  `transition_geometry`, `derived_base_scopes`.
