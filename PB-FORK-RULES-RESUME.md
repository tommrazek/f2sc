# Piece R: PR 1–3 on main (paused 16 Dec, evening)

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
