# Pause notes, 16 Dec 2026: Path B PR rebase recheck

On 16 Dec at 23:20 the user paused all sessions. Nothing is running and nothing is pushed upstream.
Each session's resume notes follow, copied from its own branch with private part names made qualitative.
The overall state is in [MANAGER.md](MANAGER.md) under "Paused 16 Dec".

## Verdicts so far (PR numbers as in PATH-B-UPSTREAM-PRS.md)

| PR | Branch (cadmpeg, local) | Verdict |
|---|---|---|
| 1 circular-pattern axis records | `pb/circular-axis-seed-member-list-main` | rebased, checks pass; no effect on f2sc output (upstream decode quality only); leaning submit |
| 2 joint-record lanes | `pb/joint-record-lane-axes-main` | rebased, checks pass; no effect on f2sc output; leaning submit |
| 3 feature-side profile lanes | `pb/feature-side-profile-lanes-main` | rebased, checks pass; conversions finished but not scored |
| 4 feature owner follows body history | `pb/feature-owner-follows-body-history-main` | submit (first assembly 18 → 20 rebuilt, no regressions) |
| 5 history gap with body-record changes only | `pb/state-walk-body-record-gaps-main` | submit after PR 4, or hold for a public Fusion save |
| 6 extrude region selections | `pb/extrude-region-selection-picks` | drop: upstream #3795/#3812 cover it |
| 7 extrude profile faces from end caps | `pb/extrude-profile-from-faces` | submit as is (film_scanner rebuilt, no regressions) |

Also: the T27 break on upstream main bisects to upstream #3795 (an issue draft exists, not filed); the #4
converter fix on `claude/pb-v11-gaps-edge-extrude` is recommended for merge into `v11`; and a hidden bug
that upstream main exposes in one second-assembly part is queued but not started.


---

## Session pb-fork-rules

### Piece R: PR 1–3 on main (paused 16 Dec, evening)

f2sc branch `claude/pb-fork-rules-baeb2f`; doc `PATH-B-UPSTREAM-PRS.md` (16 Dec section added; recommendations not yet written).

## Branches (local cadmpeg, nothing pushed; old branches kept)
- PR 1 `pb/circular-axis-seed-member-list-main` 38443b184f (worktree ~/cadmpeg-wt/pathb-r)
- PR 2 `pb/joint-record-lane-axes-main` 39e6e5e380 (pathb-r18)
- PR 3 `pb/feature-side-profile-lanes-main` d28978b697 (pathb-r3)
- base: main 36b50d0f2f, plain worktree ~/cadmpeg-wt/pathb-main
- PR 4 `pb/feature-owner-follows-body-history` 013a964a37 (pathb-rb), not part of this task

## Done
- Rebased all three. fmt, clippy, f3d tests, preflight --run-layout and the 17 goldens pass on all three (PR 1 not flagged for goldens). Target deleted.
- Overlap: main does none of the three (private two-seed counts, T10 codes 0/7, the screw socket profile).
- IR diff vs main: PR 1 = A and B only; PR 2 = T10 bench only; PR 3 = 5 screw archives + A + B.
- Conversions (f2sc 5956815 in worktree pb-regressions-3ba350, decoders ~/cadmpeg-wt/pathb-dec/bin/f3d2sc-decode.{main,r1m,r18m,r3m}), outputs in ~/f2sc/private/pb-r-1216/<name>/:
  - r1m A and B: same score as up-main-1216, identical .solidcraft.json scripts; only decode_losses differ.
  - r18m bench T10: same score, identical scripts.
  - r3m: bench (3 screw files), A and B all FINISHED but NOT yet scored. The A log ends "build: <first assembly>: FAILED: step 7 (browser.visibility) ... no feature `Configuration 1`"; check whether the baseline does the same.

## Stopped runs
None: nothing was running when I paused. A rerun uses `~/cadmpeg-wt/pathb-dec/conv.sh <r1m|r18m|r3m> a b bench:<names,...>`.

## Left
1. Score r3m:
   `python3 ~/f2sc/cmp_reports.py ~/f2sc/private/up-main-1216/{a,b}/report.json ~/f2sc/private/pb-r-1216/r3m/{a,b}/report.json`
   (one pair at a time), plus the bench per file (`up-main-1216/bench/<name>/report.json`). Diff the `*.solidcraft.json` files.
2. Write the recommendations in PATH-B-UPSTREAM-PRS.md, commit, and report to the manager. Leaning: PR 1 and PR 2 submit as is (upstream decode gains, no f2sc effect); PR 3 depends on its scoring.
3. Delete ~/cadmpeg-wt/pathb-dec/bin (440M) and ~/f2sc/private/pb-r-1216 when done.

---

## Session pb-dec-edges

### pb-v11-gaps: resume notes (paused 16 Dec, all done, nothing running)

**Done:** PR 4 and PR 5 rebased on upstream main 36b50d0f2f, checked and measured. The texts and the
recommendation are in PATH-B-UPSTREAM-PRS.md ("PR 4 and PR 5 on upstream main"). Nothing is pushed.

cadmpeg branches (in ~/cadmpeg, worktrees under ~/cadmpeg-wt/):
- `pb/feature-owner-follows-body-history-main` 759b5a189e (pb-owner-main): PR 4, 3 commits, reordered
  1, 3, 2. fmt, clippy, f3d tests 7308+2, all 17 crates' goldens pass. Recommend: submit.
- `pb/state-walk-body-record-gaps-main` 8b67e1ac70 (pb-gaps-main): PR 5, reworked for #3830 (reads
  the blob, not the native transitions). Checks pass. Recommend: submit after PR 4, or hold for a
  public save.
- `pb/owner-and-gaps-main` 5635439b46 (pb-combo-main): PR 4 + PR 5, local, for measuring only.
- Decoders: ~/f2sc/bin/f3d2sc-decode.upstream-{be7ff99fc3 (PR 4), 8b67e1ac70 (PR 5), 02d2f9b296 (PR 4+5)}.

f2sc branch `claude/pb-v11-gaps-edge-extrude` (on v11 5956815): #4 converter fix 18c50dc + bf5cc33.
Recommend: merge into v11.

Results (~/f2sc/private/pb-gaps-main, vs up-main-1216, rebuilt / imported / wrong, imports, gaps):
- A: main 18/4/4, 20, 0. +PR 4: 20/2/4, 6, 18. +PR 4+PR 5: 20/2/4, 6, 0. +PR 5 alone: unchanged, 4 checks.
  No REGRESSIONS in any of them.
- B with PR 4 + PR 5: 19/7/3, 38 imports, identical to main.
- #4 reproducers on main: surface-patch 2→1 import, fdi_mount 22→21 imports (as v10).

Stopped runs: none (all finished). **Left:** the manager's merge and the user's sign-off on the PR
texts. Optional: a public Fusion save for PR 5.

---

## Session pb-dec-profiles

### Path B decoder ports (#1 region selections = PR 6, #3 profile faces = PR 7): resume notes, 16 Dec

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
- Open cases (v10 imports them too): a first-assembly part's cut extrude (face operand with two candidate faces),
  a second-assembly part's extrude (non-planar picked faces), a second-assembly extrude naming curve identities the sketch no longer holds.
- Re-run commands if needed: `~/cadmpeg-wt/pb-port/runall.sh <decoder> <outname>` (bench + a + b into
  ~/f2sc/private/pb-ports/<outname>); checks `~/f2sc/bin/heavy ~/cadmpeg-wt/pb-port/checks.sh <worktree> <log> cargo`
  (target ~/cadmpeg-wt/pb-port/target-test, deleted: run `cargo clean` after).
