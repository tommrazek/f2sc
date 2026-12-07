# Porting the converter to the CADIR v11 design model (7 Dec)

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
