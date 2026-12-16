# pb-v11-gaps: resume notes (paused 16 Dec, all done, nothing running)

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
