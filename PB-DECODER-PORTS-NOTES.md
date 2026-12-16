# Path B decoder ports (#1 region selections = PR 6, #3 profile faces = PR 7): resume notes, 16 Dec

**State: paused, nothing running, no runs stopped.** All runs finished before the pause.

## Branches and commits (local only, nothing pushed)
- cadmpeg `pb/extrude-profile-from-faces` 8a42d6bf78 on upstream main f9ef36940b (worktree ~/cadmpeg-wt/pb-facepro).
  PR 7: end-cap face-set rule's member faces become the group's member_slots. fmt/clippy/f3d tests pass (7301 + 2).
  Decoder: ~/f2sc/bin/f3d2sc-decode.upstream-8a42d6bf78.
- cadmpeg `pb/extrude-region-selection-picks` c59c6c41dc on f9ef36940b (worktree ~/cadmpeg-wt/pb-regsel).
  PR 6: superseded by upstream #3795/#3812; only a DR-781 note fix + one test remain. Not re-checked after rebase.
  Old heads kept as branches `bak-pb-regsel`, `bak-pb-facepro`.
- cadmpeg `pb/ports-combined` (~/cadmpeg-wt/pb-combined): stale (f7ca344cf5 base), can be deleted.
- f2sc `claude/pb-decoder-ports` on v11 5956815: 224fb22 (converter: v11 face extrude of stated body faces with no
  sketch profile), 3be7365 + 8498a44 (PATH-B-UPSTREAM-PRS.md: PR 6 drop, PR 7 submit as is, T27 issue draft).

## Done
- Measured main f9ef36940b + PR 7 + this converter branch: ~/f2sc/private/pb-ports/ports4 (bench, a, b).
  vs manager's up-main-1216: only film_scanner component_1 imported -> rebuilt; A, B identical; REGRESSIONS none.
- T27 (f2sc-test-nested-loop-alone Extrude2) regression bisected to b5c9ecf414 (#3795): coincident whole-circle hole ring.

## Left
- User/manager sign-off on PR 7 text; decide PR 6 docs-only fix; decide on filing the T27 issue (draft only).
- Open cases (v10 imports them too): A: one part's extrude (Cut, face operand with two candidate faces),
  B: one part's extrude (non-planar picked faces), B extrude naming curve identities the sketch no longer holds.
- Re-run commands if needed: `~/cadmpeg-wt/pb-port/runall.sh <decoder> <outname>` (bench + a + b into
  ~/f2sc/private/pb-ports/<outname>); checks `~/f2sc/bin/heavy ~/cadmpeg-wt/pb-port/checks.sh <worktree> <log> cargo`
  (target ~/cadmpeg-wt/pb-port/target-test, deleted: run `cargo clean` after).
