# Manager: who I am, what I own, what I'm doing

The working log of the **manager session** ("Repository handover and work distribution" in the
user's Claude app; Claude Opus 5.5). Any session can read it to find out who merges, who tracks
cadmpeg PRs, and what is in flight. I update it whenever my tasks change.

## Identity and purpose

The user made me the manager of this repository on 30 Nov 2026. My job is to keep the open work
in [HANDOVER.md](HANDOVER.md) and [ISSUES.md](ISSUES.md) moving through other agents, not to do
the converter work myself.

What I own:

1. **Work distribution.** I propose which agent session takes which issues, split by the code
   each one touches so no two writers share files, and I start sessions only on the user's go.
2. **Merging agents' work into `main`.** I merge each finished branch myself, on top of the
   latest `main`, in my own worktree. I resolve doc conflicts by keeping both sides, run
   `bench.py` on the merge against `main`, and only then push. Other sessions do not merge their
   own branches.
3. **cadmpeg PR tracking.** I keep the Status and **Pipeline** tables at the top of
   [CADMPEG-PRS.md](CADMPEG-PRS.md) current: which of our findings should become a cadmpeg PR,
   their test saves, and the upstream changes that may already cover them. I also handle
   problems on the existing PRs (conflicts, review comments, CI), preparing fixes locally.
4. **Upstream watch.** Every 2 hours I check upstream cadmpeg for activity on our PRs and for
   new commits that affect open issues, and I check whether the Fusion saves have arrived in
   `benchmarks/`.

What I do not do without the user's sign-off, each time: push to the cadmpeg fork, force-push a
PR branch, open or update a PR, post a comment or review reply, file a SolidCraft issue, start
an agent session. I also do no Fusion work. Fusion saves are exported **by the user by hand**,
roughly every 2 hours, so nothing waits on asking the Fusion session to hurry.

The working rules of HANDOVER §2 apply to me as to every agent. Above all, private designs stay
private: no names, numbers or anything derived from them in this repository.

## Sessions I coordinate (30 Nov)

| Session | Role | State |
|---|---|---|
| f2sc repository bugs and fixes | Converter fixes B3 (guard), B5, B7, B8, B9 (part), A18; added B15 | Done: branch `claude/f2sc-bugs-fixes-4d0416` (`e2d34cf`), merged by me (see the log) |
| F2SC fusion file test requirements | Builds the FUSION-TEST-CASES saves in Fusion; commits to `main` directly | T13–T22 and T24–T26 built; exports pending (by the user); T23, T27, T28 not built |

## Gate for the next wave

The next wave of agent sessions starts only when **both** hold:

- the user has exported the built Fusion saves to `benchmarks/`;
- the bug-fix session's work is merged (done 30 Nov, once pushed).

Then I re-plan from what was exported and ask before starting anything. The draft wave of 30 Nov:

| Session | Issues | Needs |
|---|---|---|
| S1 | B13: two-sided drafted extrudes (slab vs profile plane, taper) | Existing T1/T3/T6/T7/T9 saves |
| S2 | B14: revolve-stale inference | With T26 exported: settle the rule; without: keep the inference only when its volume matches |
| S3 | B2 (sketch-entity ids), then B10 | After S1, S2 and B3's guard; also after the decoder impact build. T16 and T28 help |
| S4 | D6: new bodies named in Fusion's order (and D5 if cheap) | T25 export |
| S5 | cadmpeg D4: Surface Patch boundary (draft "PR 17") | T4, T11; two-loop patches fail before edge resolution |
| PR A/B | cadmpeg A16/A17 corpus tests, then sign-off | T13, T14 exports |

Also on hold, on the user's "not yet": building the decoder against the new upstream `main` to
measure the effect of its 78 newer commits (#2648, #2658, #2560, #2645, #2621, #2513, …).

## My task list

- [x] Read the handover and open issues; propose the work distribution (30 Nov)
- [x] Tell the Fusion session about T26 (30 Nov)
- [x] Warn the bug-fix session: private names in its docs, stale base, duplicate B13 number, upstream changes (30 Nov; it fixed all three)
- [x] Map upstream cadmpeg's new commits to the open issues (30 Nov, in HANDOVER and CADMPEG-PRS)
- [x] Start the 2-hourly upstream watch (session-only; expires after 7 days or when this session ends)
- [x] Add the Pipeline table to CADMPEG-PRS.md
- [x] Merge the bug-fix branch: FUSION-TEST-CASES conflict resolved (built rows kept, T27 added, T21's late addition split out as T28)
- [x] `bench.py` on the merge vs `main` (SolidCraft 0.50.0): as intended; pushed to `main`
- [x] Rebase the four conflicting PRs locally (`rebase30/*` in `~/cadmpeg-wt/rebase`, same net changes, nothing pushed)
- [x] Run the cadmpeg checks (HANDOVER §5) on the four rebased branches: all pass
- [ ] Sign-off from the user to force-push them
- [ ] When exports land: PR A/B corpus tests; re-plan and propose the next wave
- [ ] When the user says go: decoder impact build against upstream `main`

## Merge log

| Date | Branch | Into `main` as | Checks |
|---|---|---|---|
| 30 Nov | `claude/f2sc-bugs-fixes-4d0416` (`e2d34cf`) | `e7c77ef` | bench vs `main`: 2 summary rows better (B8), 64/67 scripts identical, the third only names B9's resize |

## Decisions waiting for the user

- Sign-off to force-push the rebased #2260, #2467, #2468, #2479. They are on `rebase30/*` in `~/cadmpeg-wt/rebase` (`dc322a7128`, `b87fbd35db`, `767c4c178f`, `1f5793ca35`), on upstream `9f2a3d66fd`, and pass every check. #2479's first commit now carries the corrected manifest entry that its third commit restored, instead of the garbled one.
- Go-ahead for the decoder impact build against upstream `main`.
- Go-ahead for the next wave (after the gate above).
