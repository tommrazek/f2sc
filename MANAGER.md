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

## Goal

Set by the user on 30 Nov: **convert the two private assemblies successfully.** These are the
first private assembly (ISSUES A1–A19) and the second (ISSUES B1–B15). Both stay local and
git-ignored. Their baselines and results are kept outside this repository, and nothing from them
(names, numbers, derived files) is written here (HANDOVER §2).

"Successfully" means, in order:

1. Each assembly converts and builds to the end under `--check`, with exit 0. No gaps, no failed
   per-feature checks, and every final shape matches Fusion's.
2. Features are rebuilt rather than imported from the final B-rep, wherever SolidCraft and
   cadmpeg allow.

**Work around SolidCraft issues in the converter wherever possible** (the user, 30 Nov). The goal is the two files converting perfectly, not a perfect converter; upstream reports are a by-product.

**Merge rule (the user, 30 Nov):** a converter fix that makes a private part convert gets in if it causes no regressions. A fix that touches cadmpeg is allowed only with full understanding: the rule fits every corpus and benchmark file, with the cases counted and the cause explained. Shortcuts belong in the converter, never in cadmpeg.

**How results are measured (the user, 8 Dec):** each private assembly is tracked as four counts: designs, rebuilt matches (final shape matches Fusion, no imported features), matches with imports (matches only because some features are Fusion's own B-rep), and not matching. Imports, failed checks and gaps are shown beside them. "No regressions" means rebuilt matches do not drop and no design goes from either kind of match to not matching. A fix that exposes a hidden bug (an import used to cover a wrong later feature) stays on its branch until that bug is fixed. Compare with `python3 cmp_reports.py OLD NEW` (repo root; it lists violations under REGRESSIONS and exits 1). Baselines after C9 (8 Dec): first assembly 26 designs, 18 rebuilt, 4 with imports, 4 not matching, 24 imports; second 29, 17, 10, 2, 45 imports.

Every fix must also hold on the public saves. `bench.py` gives the same summary or a better one,
and scripts change only where the fix means them to.

## Baseline of the new saves (30 Nov, `main` `e10e5a1`, decoder `3d0fcf7df1`, SolidCraft 0.50.0)

The T13–T26 saves with `bench.py`:
- `nested-loops` (T15): 5 of 7 bodies match. B8's rule is not right everywhere.
- `profile-kinds` (T16): Extrude4's centre is off; 3 of 4 match (B2/B3).
- `revolve-reedit` (T26): Revolve1's centre is off, and there are 7 bodies against 3 (B14).
- `component-reedit` (T14): component 1's Fillet finds 0 ledger bodies. Component 2's script fails: a hole off any face, and a chamfer gap. This is with PR B in the local decoder.
- `root-placements` (T22): the root stops at R-Pattern1 ("linear whose seeds the decoder does not give"); root component patterns are B11.
- `thin-wall-matrix` (T24): all 4 thin extrudes are imported (D3).
- `rolled-back` (T18): a library screw imports 2 features ("no interior point", Combine `generated_set`).
- Match with nothing to fix: `hidden-nested`, `position-capture`, `trimmed-regions` (B10 needs T28), `new-body-order` (does not show D6), `base-features` (one import), `library-screws`.

## Wave plan (30 Nov)

Sessions run on Opus 5.5 at low effort, each in its own worktree from `main`, with one task each.
Each touches its own part of `f3d2sc.py` and only its own ISSUES rows. Sessions may test on the
private assemblies locally, but they report on them in generic terms only. I merge each branch and
run the benchmark on the merge.

**Batch 1 (in parallel; briefs in [BATCH1-BRIEFS.md](BATCH1-BRIEFS.md); started 30 Nov):**

| Session | Task | Code area | Public test |
|---|---|---|---|
| 1 `root-patterns` | Root component patterns (B11; the second private assembly's root stops at one) | assembly/root pattern handling | T22 |
| 2 `base-feature-slots` | A base feature with more bodies than ledger slots (the second private assembly's vendor sub-assembly; B6's follow-up) | `feat_base`, `import_preexisting` | T20 |
| 3 `two-sided-drafts` | B13 | `feat_extrude` (`if t1 or t2`) | T1, T3, T7, T9 |
| 4 `revolve-reedit` | B14 | revolve region inference | T26, `revolve-stale` |
| 5 `nested-loops` | T15's two mismatches; B15 | loop nesting | T15, the patch benchmarks |
| 6 `thread-tolerance` | A15: emulate Fusion's metric tolerance shift | thread code | `f2sc-test-threads` |

**Batch 2 (after batch 1 merges):** B2 and B3 with T16; the second private assembly's SolidCraft
refusals (reduced to public reproductions first); a feature mirror of a non-extrude; thin extrudes
(D3) with T24.

**Batch 3 (replanned 30 Nov evening, after rebuilding the decoder on upstream `257d7817d4`):**

The rebuilt decoder (upstream plus #2260, #2467, #2468, #2479, PR 18, PR A, PR B; local
`bin/f3d2sc-decode.impact-4a0f2ca45e`) shows 0 regressions in `decode_diff`. Upstream #2669 and
#2648 decode what used to stay native: library-screw extrude profiles, revolve parameters, split
faces. But the converter can't read the new profile form yet. A profile now comes as `sketch_regions`
of `"kind": "loops"` (an outer loop index plus cadmpeg's holes), and every one fails with "no
interior point found for a region" (73 in the benchmarks). Nothing else got worse. So:

1. **`region-form`** (BATCH2-BRIEFS task 6, with its 30 Nov evening update): read the `loops`
   region form. Then the decoder switch: install the rebuilt decoder here, re-run everything, and
   update the fork's `f2sc/integration`, which needs the user's sign-off.
2. **After the switch, re-measure both private assemblies** and pick the next tasks from what is
   left. Candidates now:
   - B3 (an extrude-selection member): #2669 may now state it as a typed pick in
     `design.features`.
   - A thread SolidCraft refuses after B10's merge.
   - B17: mirrored copies Fusion merges into one body.
   - B9: the per-copy bore resize, now unblocked by B15.
   - A fillet edge SolidCraft can't find.
   - A base feature that later features change.
   - SolidCraft refusals (an offset across a seam, the boolean `p6` of B12): reduce them to
     reproductions for SolidCraft reports.
   - cadmpeg gaps the rebuilt decoder still has: a revolve whose sketch isn't named once in its
     records, circular-pattern seeds. These become CADMPEG-PRS Pipeline topics.
3. **cadmpeg, higher effort:** why T14 still fails with PR B. **Done 30 Nov:** two cadmpeg fixes on `f3d/feature-owner-follows-body-history-t14` (a state pair shared by two histories; an edge collapsed to a cone apex), T14 converts fully, corpus test added. Before opening PR B: rebase on upstream main, re-run the checks and goldens with enough disk, and get the user's sign-off. The cone-apex fix could be its own PR.

**Mine:** merges; the PR A and PR B corpus tests with T13 and T14 (T14 shows PR B is not enough
yet); the upstream watch.

## Sessions I coordinate (30 Nov)

| Session | Role | State |
|---|---|---|
| f2sc repository bugs and fixes | Converter fixes B3 (guard), B5, B7, B8, B9 (part), A18; added B15 | Done: branch `claude/f2sc-bugs-fixes-4d0416` (`e2d34cf`), merged by me (see the log) |
| F2SC fusion file test requirements | Builds the FUSION-TEST-CASES saves in Fusion; commits to `main` directly | T13–T26 built and exported (committed `e10e5a1`); T27, T28 not built |
| root-patterns | Batch 1 task 1 (BATCH1-BRIEFS.md) | Done: `bf40af4` merged 30 Nov |
| base-feature-slots | Batch 1 task 2 (BATCH1-BRIEFS.md) | Done: `dda0b43` merged 30 Nov (new row B16) |
| two-sided-drafts | Batch 1 task 3 (BATCH1-BRIEFS.md) | Done: `7091a1e` merged 30 Nov (rebuilds once B2 lands) |
| revolve-reedit | Batch 1 task 4 (BATCH1-BRIEFS.md) | Done: `2a8edf5` merged 30 Nov |
| nested-loops | Batch 1 task 5 (BATCH1-BRIEFS.md) | Done: `f143460` merged 30 Nov (B15 still open: needs T27) |
| thread-tolerance | Batch 1 task 6 (BATCH1-BRIEFS.md) | Done: `82a627f` merged 30 Nov (a small residual left: SolidCraft limit) |
| entity-ids | Batch 2 task 1 (BATCH2-BRIEFS.md) | Done: `ab361b3` merged 30 Nov |
| join-touching | Batch 2 task 2 (BATCH2-BRIEFS.md) | Done: `556e325` merged 30 Nov |
| thin-extrudes | Batch 2 task 3 (BATCH2-BRIEFS.md) | Done: `9d593ae` merged 30 Nov |
| loop-alone | Batch 2 task 4 (BATCH2-BRIEFS.md) | Done: `7a3b938` merged 30 Nov (B9 per-copy resize still open) |
| feature-mirror | Batch 2 task 5 (BATCH2-BRIEFS.md) | Partial: `a6b55b2` merged 30 Nov (B17: Fusion merges the mirrored copies; open) |
| region-form | BATCH2 task 6 | Running |
| pr-b-t14 | PR B diagnosis (medium effort) | Done: cadmpeg `f3d/feature-owner-follows-body-history-t14` @ `dc3f42e04e` (local), f2sc docs `fca028b` merged 30 Nov |


## Memory safety (rule for every session) (1 Dec, after the oom kill)

**23 Dec update (the user: at most 24 GB RAM and 8 CPUs in all; check disk before each task and keep a
margin).** Every heavy command now runs through **`/home/rocm6/f2sc/bin/cap`** (git-ignored,
machine-local), which supersedes `bin/heavy`. It puts every job in one slice, `f2sc-cap.slice`, capped
at 22 GB (no swap) and 8 CPUs for all jobs together. A **cargo** job takes the machine-wide cargo
lock (`CARGO_BUILD_JOBS=2`, cap 16G: `cargo test -p cadmpeg-codec-f3d` peaks above 10G). **Anything else** (conversions, bench, decodes) takes one of 3
slots (cap 4G each; `CAP_MAX` overrides). `/tmp` is a RAM disk, so large outputs go under
`~/f2sc/private/`. Run `df -h ~` before each task; keep at least 25 GB free.

**Disk: hard rule (the user, 23 Dec, after the disk hit 0 bytes free during a #4477 golden run).**
The disk must never come close to full; **under 5 GB free must be impossible, whatever it costs
the manager's own work.** Another, much more important job shares this disk. Enforced by two
machine-local guards (git-ignored `bin/`):
- **`bin/disk-guard`**, user service `f2sc-disk-guard.service` (enabled, `Restart=always`). Every 10 s:
  under 40 GB free it logs a warning to `~/.f2sc-disk-guard.log`; under **25 GB** it stops every job in
  `f2sc-cap.slice`, deletes the cadmpeg build folders (`~/cadmpeg/target`,
  `~/cadmpeg-wt/*/target`, `~/cadmpeg-wt/.target-shared`), and shows a desktop notice. It does
  not touch other slices.
- **`bin/cap`** refuses to start a job (exit 75) under **45 GB** free for a cargo job and under 30 GB
  for any other job (`CAP_DISK_FLOOR` overrides). It warns if the guard service is down. Cargo jobs build without debug info and
  without incremental caches. Cargo jobs in `~/cadmpeg-wt` share the single build folder
  `~/cadmpeg-wt/.target-shared`, never one folder per worktree.
- **Manager duties:**
  - Before any cargo job, estimate its disk need: a full-workspace debug build with DWARF reached
    ~49 GB.
  - Delete each build folder as soon as its checks are done.
  - Never run cargo outside `cap`.
  - Check `systemctl --user is-active f2sc-disk-guard` at the start of every session.

**SolidCraft timeout: quick mode vs full check (23 Dec).** `f3d2sc.py --sc-timeout SECONDS` and
`bench.py --sc-timeout SECONDS` (or `F2SC_SC_TIMEOUT`) give up on any one `solidcraft-cli` call after
SECONDS and treat it as refused, so the usual fallbacks (gap, import) take that feature. Without the
option the output is byte-identical to before (checked: the full v10 bench, 53 files). The full
second-assembly run spends about 2 h on one modeled-thread step that SolidCraft 0.57 refuses in the
end; quick mode skips that wait.
- **Quick mode (`--sc-timeout 300`)** is the default for: session measurement runs, upstream PR effect
  runs, decoder re-measures, and merges whose code doesn't touch the check/fallback path, threads, or
  any feature SolidCraft is slow on. In those cases a timed-out step ends exactly as an untimed one
  does (refused).
- **Full check (no timeout)** for: merges into `main` that touch `check()`, the gap/import fallbacks,
  thread or edge-treatment handling; the baseline taken before a default-decoder change; and any
  result where a quick run reports `did not finish within`, on a feature the change is about.

**7 Dec update (after another oomd kill of the app).** `systemd-oomd` acts on the memory
*pressure* of the whole user service, not on any one scope's cap: several capped jobs at once,
`MemoryHigh` throttling and swapping all raise that pressure, and oomd then killed the Claude app
itself (12:16). From now on run every heavy command through **`/home/rocm6/f2sc/bin/heavy`**
(git-ignored, machine-local), e.g. `~/f2sc/bin/heavy cargo test -j 2 ...`. It picks the class from
the command: a **cargo** job takes a machine-wide exclusive lock (one at a time across all
sessions, cap 20G); **anything else** (`f3d2sc --check`, `bench.py`, `decode_diff`; ~1.5 GB peak
each) takes one of 3 slots (cap 6G). Worst case 20 + 3 x 6 GB on a 54 GB machine. No
`MemoryHigh`, no swap. cargo: `-j 2`. `HEAVY_MAX` overrides a cap. The older `systemd-run ...`
prefix below is superseded.

On 1 Dec at 00:05, `systemd-oomd` killed the whole Claude app, and every session with it. Too
many cargo builds, benchmarks and private conversions ran at once, as children of the app.
From now on:

- **Run every heavy command in its own memory-capped scope**, so oomd kills that job, not the
  app: `bench.py`, a conversion with `--check`, `cargo build`/`cargo test`, `decode_diff.py`.
  Prefix it with
  `systemd-run --user --scope --quiet -p MemoryHigh=8G -p MemoryMax=10G nice -n 10`.
  For example:
  `systemd-run --user --scope --quiet -p MemoryHigh=8G -p MemoryMax=10G nice -n 10 python3 bench.py OUT --sc "$SC"`.
- **One heavy job at a time per session.** Don't run the benchmark and the private conversions in
  parallel.
- **cargo:** add `-j 4`.
- **Keep your scratchpad small:** it lives in RAM (`/tmp` is tmpfs). Put large outputs under
  `~/f2sc/private/<task>/` (git-ignored) instead, and delete them when you're done.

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
- [x] Force-pushed them with the user's sign-off (30 Nov): all four PRs mergeable again; CI re-run to watch
- [x] Exports landed: 17 saves committed (`e10e5a1`); baselines taken; wave plan written (30 Nov)
- [x] Batch 1 started (30 Nov): six sessions, briefs in BATCH1-BRIEFS.md
- [x] Merged all six batch-1 branches (30 Nov)
- [x] T27/T28 built and committed (`e163cc0`); batch 2 started (30 Nov): tasks 1–5 of BATCH2-BRIEFS.md
- [x] Rebuilt the impact decoder on upstream `257d7817d4` (#2669) and measured it; batch 3 replanned (30 Nov evening)
- [x] Storage clean-up (30 Nov night, the user's rule): `cargo clean` in `~/cadmpeg` (64 GiB), `private/` down to the newest runs, scratchpad files over 24 h deleted; a daily clean-up job keeps it so. Before starting sessions, check for 30+ GB free (each worktree needs 5.4 GB; batch 3's five sessions failed on a full disk)
- [~] Superseded on 7 Dec by the plan below: retry of the batch-3 sessions, task 6 `region-form` (merged 1 Dec), batch-2 merges (done), PR A/B corpus tests (PR B parked with the v11 rewrite)

## Plan to finish the goal on f2sc's v10 line (7 Dec)

**Decision (the user, 7 Dec).** Upstream #2781/#2787 removed the CADIR v10 design model, and
v11 does not yet give `.f3z` archives per-feature states or resolve most Fusion picks (reported
upstream as [#3056](https://github.com/cadmpeg/cadmpeg/issues/3056)). f2sc keeps converting on its
own cadmpeg line, fork branch `f2sc/v10` (tag `f2sc-v10-2026-11-30`), on the newest upstream
commit that still works, and fixes the decoder there itself. The v11 port is parked on
`claude/v11-port-4007f5` (V11-PORT.md) for a later re-check. The merge rule is unchanged: converter
fixes need no regressions; decoder fixes on `f2sc/v10` need full understanding (fits every
corpus and benchmark file, cause explained).

Every step: run heavy jobs through `~/f2sc/bin/heavy`, check with bench.py and both private
assemblies (per-design compare), and keep private structure out of the repository.

**Decoder changes are PRs to our own line (the user, 7 Dec).** Every change to `f2sc/v10` is a
GitHub pull request on the fork (`tommrazek/cadmpeg`, base `f2sc/v10`), one rule per PR, written
like an upstream PR. I merge it myself once its checks pass (auto-approved; no sign-off needed),
and log it in the "f2sc/v10 PRs" table of CADMPEG-PRS.md. Each description holds, so the change
can be ported to v11 later:
- **Rule:** the format rule in full (record, frame size, offsets, values; when it applies and
  when not), plus the `f3d.md` wording it adds or changes;
- **Evidence:** the public or CC0 files and tests that show it (never private structure), and
  the cases counted across the corpus and benchmarks;
- **v11 port note:** where the same reading lives in upstream's v11 code (module/function),
  whether an open upstream PR or issue already covers it, and what porting would take;
- the HANDOVER §5 check results.
Converter changes stay f2sc branches merged into f2sc `main` as before.

**Phase 0: the newest working base**
- [x] Newest working base (7 Dec): upstream `d82a00aaba` (#2725), merged as `a409318242`; identical
  results; #2703 next deletes the joint arena. `f2sc/v10` moved and pushed (tag
  `f2sc-v10-2026-12-07`), decoder reinstalled
- [x] Switch to SolidCraft 0.57 (7 Dec, merged): bench byte-identical; first assembly 22/36 unchanged;
  second assembly 27 match / 60 imports (one more than 0.50). The extra import is a modelled thread
  0.57 refuses; narrowing the bore first lets 0.57 cut it, but its threads there give an unstable
  volume that misses Fusion, so that part stays imported (SOLIDCRAFT-REPORTS, report once a public
  repro exists). New baselines: first 22/36, second 27/60, exit 2

**Phase 1: rebuild instead of import (decoder fixes on `f2sc/v10`)**
- [x] C9 (8 Dec): fork PRs tommrazek/cadmpeg#2 (port of upstream #2917: a face recipe that names one earlier feature) and #3 (fill a socket cut's empty profile lanes from the feature's faces) merged, `f2sc/v10` = a1d303e765, installed. First assembly 28 → 24 imports, second 60 → 45; matches and gaps unchanged (bench unchanged per the session report, not re-run by the manager). New baselines in private/baseline-sc57. Still open: the screws' Revolve3, "unresolved revolve with 0 parameters"
- [x] A14 family: a revolve whose sketch the decoder does not name once (first assembly). 8 Dec: fixed in the converter on f2sc branch `p1-a14-revolve-sketch` (`b68b4ba`, not merged): the Revolve takes its sketch from the scope's profile group, and Extrude2 then takes its region from the stored selection when cadmpeg picks another loop (new inference `region_loop_from_stored_selection`). Session's numbers: first assembly 26/18/4/4 with 24 → 14 imports, REGRESSIONS none; second 29/17/10/2 unchanged; bench identical. Both a part copies match with 3 of 8 features imported; next gap there is Extrude5 ("extrude profile from native")
- [x] Verify A14 on the merged code (14 Dec): merged into main. The manager's re-run gives first assembly 26/18/4/4 (imports 24 → 14) and second 29/17/10/2 (45), REGRESSIONS none for both; the bench summary and all scripts are identical to main's. New baselines: `private/baseline-sc57/a`, `/b` (the old ones are kept as `a-pre-a14`, `b-pre-a14`).
- [ ] T35 `f2sc-test-slot-on-circle` (FUSION-TEST-CASES): built and exported 15 Dec (matches on v10 and v11); next, a run with the workaround off; settles the A14 region rule for a cadmpeg fork PR
- [x] A4/C11 (8 Dec): fork PR tommrazek/cadmpeg#1 reads the two-seed axis record (merged, `f2sc/v10` = 18813512dd). The converter now leaves out a feature Fusion never computed (A4), merged in f2sc main 7cca310. First assembly 36 → 28 imports; second assembly and bench unchanged. Still open: turning the axis into a position and direction (DR-327) needs the CC0 saves DR-327 lists
- [ ] B5/C10: edge treatments whose edges are not decoded (second assembly). **14 Dec: upstream #3447 likely answers it (port as a fork PR).** 8 Dec: no rule public data proves. Two tangent-chain Fillets (C10 one of them) already convert through SolidCraft's tangent-chain pick; one Fillet stays native (chain-expanded recipes). Waits for T33/T34. Upstream #2752 ported locally only (`p1-edges-fillet`, unpushed; no case uses it)

**Phase 2: rebuild instead of import (converter)**
- [ ] A base feature whose bodies later features change (second assembly, vendor part)
- [ ] A hole with several placements (second assembly)
- [ ] A pattern whose copies a Join consumes ("unknown body" from SolidCraft; WIP `3ff3436`)
- [ ] B20: fillet "no edge at" (our model, not SolidCraft)
- [ ] B18/B21: the pattern's bore offset across a seam (T31 exported 15 Dec)
- [ ] B12/C8: the p6 boolean is worked around by reordering, but its check cannot run, so the
  second assembly exits 2; make the reordered check run or judge it

**Phase 3: assembly placement and the final check**
- [ ] Placement: A2, A9, B11, C12 and the component the user saw imported at 90° (needs a
  look in SolidCraft by the user); T29–T35 all exported 15 Dec
- [ ] Final shapes "not judged" because the reference lacks procedural surfaces: confirm by
  another measure (two designs in the second assembly)
- [ ] Done when: both assemblies exit 0 under `--check`, no gaps, every final shape matches,
  and every import left is one SolidCraft or the file itself forces (listed in ISSUES)

**Upstream (low priority)**
- [x] Finish #2467 (gating-attribute admission + screw test) and the #2260 extension for the
  moved plate: both pushed 7 Dec (7a29747528, 689031d242); now no new PRs unless the user asks
- [x] #2467 and #2479 merged upstream (8 Dec). PR 18 (joint lane axes) can now be opened, but stays unopened unless the user asks (7 Dec decision)
- [x] **Done 14 Dec:** re-measure upstream with the v11-port tools. #2864 (walk the stored states of a `.f3z` root) and #2914 (project archive member histories) merged 8 Dec, and so did the pick PRs raykholo listed on #3056 (#2754, #2818, #2917, #3058). V11-PORT.md's main blocker was "0 evaluations in every multi-component `.f3z`". If upstream now states them, switching back to upstream gets every rule below without porting. Needs the user's go (one upstream build plus decodes of both assemblies and the bench). #3056 itself has no maintainer answer
  - **Result** (v11-port session, branch `claude/v11-port-4007f5` 5d63a6d; V11-PORT.md has the details; scores checked by the manager): upstream 7442c442c9 now states `.f3z` member evaluations, so the 7 Dec blocker is gone. It resolves far more fillet, chamfer, pattern, extrude and thread picks, and decodes the placements v10 left at identity or failed on (A9, B11, likely A2). The one decoder regression is fork PR #1's two-seed pattern axis, which isn't upstream. The hybrid (v10 definitions plus an upstream ledger) is not a drop-in: assembly a has no class changes but gains gaps; assembly b loses rebuilt matches (REGRESSIONS), and the bench has 1 crash and 2 match losses. All of these come from ledger.py or converter heuristics, not from decode errors. Fork-only rules upstream still lacks: PR #1 pattern axis, PR #3 feature-side lanes, PR 18 joint lanes, PR B feature scope. The user chose path B on 14 Dec; plan below.

## Upstream review (14 Dec): what landed since 8 Dec

687 upstream commits, about 200 of them f3d. They are v11 code: on our v10 line each one is a port (as fork PR #2 ported #2917), unless the re-measure above moves us back to upstream. "Candidate" means the rule plausibly covers the case. It is unchecked until a session diagnoses it against the private file.

| Open task | Upstream PRs (merged) | Fit |
|---|---|---|
| B5/C10 Fillet edges not decoded | #3447 (12 Dec): unresolved constant-radius Fillet members take the output-state blend edges in slot order when counts agree; a cylinder blend over edges split along its axis reads the one overlapping edge. Also #2752 (one-side recipe from face pair; we hold a local port) | **Strong**: C10 is "20 operands, transition deletes 36 edges (tangent chain or thread-split edges)". Port it as a fork PR; T33/T34 become confirmation, not a blocker |
| B8 tube with three nested loops | #3370 (13 Dec): a multi-loop profile selection builds regions by strict loop containment | **Strong** candidate |
| B11 occurrence with no decoded placement; A2 linked insert offset | #3124 + #3310: attributed legacy occurrence placements with leading path elements, which used to stay undecoded at identity | **Strong** for B11, candidate for A2 |
| A9 linked designs held by joints at the origin; the part imported at 90° | #2915 (As-built joints, rigid groups, linked member placements), #3662 (rigid-group member poses into Occurrence.transform), #2842 | Candidates |
| Base feature whose bodies later features change (vendor part); B16 | #2762 (Base Feature owner, interior history gap), #3574 (history-only Base Feature body bindings) | Candidates |
| Hole with several placements | #3354, #3435, #3382 (Hole start face from entry points, plane-point carrier) | Candidate; depends on what that Hole fails on |
| A part's extrude "extrude profile from native" (after A14) | #2903 (split circle intervals), #2862 (counted rings in their named curves' arrangement), #3450 (compact exterior loop to atomic regions), #2618 (start caps by prefix references) | Candidates; diagnose first |
| A14's region workaround (`region_loop_from_stored_selection`), T35 | #3450, #2862 may make cadmpeg's primary resolution succeed so the point fallback is never reached | Possible; T35 still the proof if neither fits |
| Pattern whose copies a Join consumes | #2393 (Pattern seeds and RemoveBody bodies by whole-body tails) | Weak candidate |
| DR-327 C-Pattern axis position | #2821 reads the 241-byte linked frame only; our forms are 166/167 bytes | No |
| C12 Screw-feature placements | none found | No |

New public corpus files (40): `extrude_sign_*` (9, one-sided Extrude sign controls, #3008), `thin_extrude_*` (30, #2861 thin walls: centre/inside/outside, open profiles, two-sided, symmetric, to-object), and our `joint_record_freedom_lanes.f3d`. The thin-wall files may settle the T9 question left open on 28 Nov (what the wall field at 157 means for code 2); not needed by either private assembly today.

## Merge and push log

| Date | Branch | Where / as | Checks |
|---|---|---|---|
| 1 Dec | `region-form` (`fa1b402`); then `mirror-merge` (B17), `thread-after-merge`, PR B docs, `solidcraft-repros` (workarounds off by default), `per-copy-resize` docs (B21, T31) | up to `77610e6` | full bench vs `main` each: byte-identical except `rolled-back` (region form, better); private: the thread+mirror part imports fewer features, all else unchanged; ISSUES/SOLIDCRAFT-REPORTS sanitized of private numbers |
| 30 Nov | batch 2: `entity-ids`, `thin-extrudes` (`e966e3c`), `join-touching` (`0616598`), `loop-alone` (`6a198db`), `feature-mirror` (`6c58aaf`) | merged and pushed in that order | each checked with the full benchmark vs the previous `main` and both private assemblies: only intended changes (T16 4/4, T24 rebuilt, 5 two-sided extrudes rebuilt, T28 2/2; loop-alone and feature-mirror byte-identical) |
| 30 Nov | `claude/two-sided-drafts-ac0dbf`, `claude/thread-tolerance-2c4e6b` | merges up to `4d8bfa0` | bench vs `main`: 117/119 identical; `film_scanner` (one more command) and `thread-undersize-pattern` change by A15 as intended; private assemblies: only intended changes |
| 30 Nov | `claude/revolve-reedit-995063`, `claude/base-feature-slots-a58f54`, `claude/nested-loops-33a622`, `claude/root-patterns-c4cbc5` | merges up to `281f4c0` | bench (all 119) vs `main`: 2 summary rows better (T15 7/7, T26 3/3), 118/119 scripts identical, the other T26; T22 root 0 gaps; both private assemblies: only intended changes (checked locally) |
| 30 Nov | cadmpeg `rebase30/*` → fork `f3d/*` (#2260 `dc322a7128`, #2467 `b87fbd35db`, #2468 `767c4c178f`, #2479 `1f5793ca35`) | force-push, user's sign-off | HANDOVER §5 checks, all pass |
| 30 Nov | `claude/f2sc-bugs-fixes-4d0416` (`e2d34cf`) | `e7c77ef` | bench vs `main`: 2 summary rows better (B8), 64/67 scripts identical, the third only names B9's resize |

## Path B: move back to upstream (chosen by the user 14 Dec; plan proposed, not started)

Target: the converter reads plain upstream cadmpeg (CADIR v11 `design`, no v10 arenas), and `f2sc/v10` retires.
Integration branch `v11` (off `claude/v11-port-4007f5`); every session branches from it and the manager merges
into it. `main` stays on the v10 decoder until step F passes the merge rule against the v10 baselines.
Pieces follow V11-PORT.md's step-2 split; piece letters are V11-PORT's.

| Wave | Session | Files | Done when | Effort |
|---|---|---|---|---|
| 0 | manager: verify A14 on `main`, set new baselines | — | four-way measure, no REGRESSIONS; these become the bar for the move | — |
| 1 | **L ledger** | `ledger.py`, `freeze` tolerance in the converter | hybrid (`F2SC_LEDGER_DECODER` = upstream) scores equal to the baselines on the bench and both assemblies: drop hidden/sheet bodies v10 ignored, a better earliest-state rule for Extrude/Base Feature centres, tolerate affected bodies with no v10 slot, map multi-body vendor Base Features; `body_centers_incomplete` from upstream's losses | low |
| 1 | **R fork rules upstream** | cadmpeg branches off upstream main | the four fork-only rules re-landed on upstream main as separate branches, each with its tests and decode_diff: PR #1 two-seed pattern axes, PR #3 feature-side lanes, PR 18 joint lanes, PR B feature scope (check first whether upstream's owners/assembly rewrite already covers PR B and PR 18). Nothing pushed; each upstream PR needs the user's word-for-word sign-off | medium |
| 1 | **A+C records and parameters** | `v11_features.py`, `v11_params.py` | ordinal, source_tag, suppressed, dependencies, names, parameters and constraints from `design` equal the v10 records on every benchmark (harness: decodes carrying both) | low |
| 2 | **B sketches** | `v11_sketch.py` | sketch frames, entities and the `profiles` loop lists equal v10's, in v10's order | low |
| 2 | **E picks** | `v11_picks.py` | read upstream's resolved picks; native-record fallback only where upstream leaves picks native (fillet seeds, some hole/profile picks), plus the source properties v11 dropped (`reference:N`, `hole:*`, edge midpoints, historical faces) from the raw streams via `fusion_raw.py` | low |
| 2 | **D2 joints** | `joints.py` / `v11_joints.py` | joints from v11 `joint` features match the `assembly_joints` reads on the joint benchmarks and both assemblies | low |
| 3 | **D1 operations** | `v11_ops.py` | every operation kind translated (uses B, C, E lookups); per-feature equality with v10 records | low |
| 3 | **F integration** | `ir_compat.py`, `setup.sh`, docs | default decoder = upstream; bench and both assemblies with `cmp_reports.py` against the wave-0 baselines: no REGRESSIONS. Then merge `v11` into `main`, retire `f2sc/v10` | low |

Progress: wave 1 started 14 Dec (pb-ledger, pb-fork-rules, pb-records-params); wave 0 A14 runs on branch `a14-verify`. **A+C done** 14 Dec, merged into `v11` (70e6c61): names, tags and suppression match on every file. The remaining differences come from the fork-only PR B rule (product_definition) and from v10 bindings (dependencies). For F to decide: 46 sketch constraints that v11 types as distance or diameter, where v10 kept them native.

**B done** 14 Dec, merged into `v11` (1c46a21): every sketch, entity and profile field matches v10 on all paired decodes. The profile order is ported from the fork's loop builder. For D1: regions cut by crossing curves have no v10 loop and need a point-in-region fallback.

**E done** 14 Dec, merged into `v11` (c3ffaf9): picks and source properties from upstream. Most match v10 and many are gains. The native fallback is used only on a unique geometry match; otherwise the pick stays unresolved. Upstream candidates: an Extrude whose profile upstream gives as a bare native record, and a Hole start face upstream resolves to a cylinder where v10 had a plane. Some fillet/chamfer seeds stay unresolved and become gaps. One case still needs a cause: two fillets get an extra seed edge.

**D1 done** 14 Dec, merged into `v11` (dc69c02): `v11_ops.operation_records`. Every core operation field matches v10 on all files. Remaining differences:
- E: witness-less picks stay native, and fillet slots come back duplicated.
- Upstream gaps: class-317 profile selections, CopyPaste data, hole-option threads, circle-centre work points.
- F: skip timeline items, map one inserted occurrence id, decide on CopyPaste.

**E follow-up** merged into `v11` (945bd67). Picks upstream gives nothing to match by now resolve through the native operands, but only on a unique match. Hole start planes are fixed, and picks are unique, so D1's dedupe is redundant. D1 improves on extrude profile, chamfer, fillet and hole face. For F to check: extrude_to_distance differs more often, because it uses the stored distance instead of a geometric measure; the converter reads it only for non-blind extents. The extra fillet seed edge is v10's miss: upstream is right.

**D2 done** 14 Dec, merged into `v11` (b153393): `v11_joints.records`; `joints.py` is unchanged. Every joint field matches v10, apart from upstream gains: connectors v10 misread on a visibility test file, one private connector inside a linked design, one private joint whose motion record makes it a slider where v10 had it fixed, and rigid joints v10 left native. The PR 18 joints (joint-axes) are handled converter-side, so D2 doesn't need PR 18 upstream. Untested because no decode has them: rigid groups, couplings, as-built joints and planar/pin-slot joints.

**R done** 14 Dec: PATH-B-UPSTREAM-PRS.md, cherry-picked from d1572aa. No open upstream PR covers any of the four rules; PR 18 is partly covered by #2742. Each rule is on a local cadmpeg branch off 7442c442c9 (worktrees `~/cadmpeg-wt/pathb-r`, `-r18`, `-r3`, `-rb`), and fmt, clippy, the f3d tests and preflight pass. Rule 1 removes the measured pattern-axis regression on both assemblies. Before any PR: rebase onto current upstream main, run the goldens of the 13 crates that were left unrun (for rules 2 and 4), and get the user's word-for-word sign-off on each text.

**L partly done** 14 Dec, merged into `v11` (596e348; `v11` = b90e9ce with main and A14 merged in). The session stopped at its usage limit. Supersets, the earliest-state rule, the freeze crash and Base Feature slots are fixed. The control path is byte-identical. The hybrid still has 2 regressions: one design on the bench and one in the second assembly (a match with imports becomes not matching). Those go to F.

**Corpus check (14 Dec, the user asked whether upstream files can replace the Fusion session):** no. Upstream main 23ffc54534 has 119 Fusion corpus files. Their notes and our decodes show no tangent-chain fillet (T33), no fillet after a thread (T34, and none in our benchmarks either), no slot sharing an arc with a circle (T35), and no listed-circles extrude overlapping an outline (T32). The `region_A`–`D` saves cover region selections, but not two loops sharing a curve. The 1-Wire enclosure has 5 fillets, but v11 states no tangent-chain flag, so it can't stand in for T33. T29–T31 are already built and only need the user's export; T32–T35 still need the Fusion session.

**F done** 15 Dec, merged into `v11` (f1ad887). Not merged into `main`: there are regressions. The v11 flavour runs end to end on plain upstream. The v10 path is byte-identical (121 bench scripts). The manager re-scored the results with `cmp_reports.py`:
- bench, v10 control → v11: 118/47/10/61 → 118/46/9/63, REGRESSIONS: film_scanner component_1 (rebuilt → not matching) and test_asy Side_Panels (match with imports → not matching);
- first assembly: 26/18/4/4 → 26/18/4/4, none, but imports go 14 → 28 (one part goes from rebuilt to imports in both copies; the screws go from imports to rebuilt);
- second assembly: 29/17/10/2 → 29/19/7/3, REGRESSION: one part (match with imports → not matching); imports 45 → 50.

Causes:
1. Mirror seed and delete target resolved to nothing inside a linked design.
2. Extrude profile faces with no witness and ambiguous candidates; the fork narrowed them with `changed_candidate_faces`.
3. Fillet seeds not decoded, plus an edge treatment on a ledger body.

The import growth comes from edge treatments with no upstream evaluation and from class-317 profile selections.

At most 3 sessions at once (memory rule); heavy runs through `bin/heavy`; `df` checked before each wave (30G+ free).
Wave 1's three touch separate files. Wave 2 starts as wave-1 sessions finish; D1 needs B, C and E; F needs all.
Upstream follow-ups after the move: the A14 region rule once T35 settles it, and any converter workaround that
a pick upstream still leaves native, offered upstream piece by piece.

**T32–T35 exported (15 Dec, by the user; benchmarks `12b270b`).** The manager ran each save once on main (v10) and on the pb-regressions tip (v11, upstream 7442c442c9), SolidCraft 0.57. Both converters give the same result:
- T32 listed circles: matches, 7/7 bodies rebuilt. It does not settle B20: as built, the disc touches nothing, so the fillet the row asked for was never made.
- T33 tangent-chain fillet: matches, both fillets rebuilt (chain ON and OFF). The public case converts, so B5's failure in the second assembly needs a different trigger. Compare with upstream #3447 before writing a rule.
- T34 fillet after a modelled thread: "match (some not judged)". SolidCraft refuses Fillet1 ("larger than the faces beside its edges allow"), so it is left out. Fusion's reference body is not closed, so it is not judged. This is a SolidCraft workaround or issue candidate (filing one needs the user's OK).
- T35 slot on a circle: matches. Still open: whether upstream resolves the region without our `region_loop_from_stored_selection` workaround. Turn the workaround off for one run to get the evidence an upstream PR needs.
T29–T31 were exported the same day (benchmarks: T29 B17, T30 B10, T31 B21); not yet run.

**v10 → v11 delta and port plan (15 Dec, the user).** Only real decoder fixes are ported (as upstream PRs, after the user's sign-off); no converter workarounds. Every item, by the first error it causes:
1. Extrude region selections: the operand group is not decoded (fork-only decode). Session `pb-dec-profiles`. No public reproducer yet; it may need a new Fusion save.
2. Edge treatment on 0 bodies of the ledger: `pb-dec-edges`. Reproducer: component-reedit.
3. Extrude profile from native (fork changed_candidate_faces): `pb-dec-profiles`. Reproducer: film_scanner. It causes the bench's rebuilt 66 → 65.
4. Extrude from faces facing both ways: `pb-dec-edges`. Reproducers: surface-patch, fdi_mount.
5–8. v11 adapter bugs (Remove Body naming, Base Feature placement and fillet pick frame, CoordinateSystem mapping), plus a T30 Mirror1 crash on v11: `pb-regressions`, converter only.
Each decoder fix becomes one upstream PR; 5–8 are f2sc commits only.

**Regression fixes merged into `v11` (15 Dec, the user's go):** fast-forward to 5956815 (pb-regressions). Re-scored by the manager: bench against pb-switch/bench-v10 is 118/66/17/35 on both sides (Side_Panels rebuilt; film_scanner still matches with imports, waiting on decoder item #3); the new saves T29–T35 are 7/6/0/1 (T30 is B10, the same on v10); assembly A 26/18/4/4 (imports 14 → 28); assembly B 29/19/8/2 (imports 45 → 50). REGRESSIONS none, the v10 path is byte-identical. The pb-regressions session is paused. Still open: #2/#4 from pb-dec-edges (converter branch `claude/pb-v11-gaps-edge-extrude` e9200a2, needs a rebase on v11; cadmpeg `pb/state-walk-body-record-gaps` 89a8dd0e70 is PR 5 and rebuilds assembly A's tube only together with PR 4, which needs a real rebase on upstream main), and #1/#3 (pb-dec-profiles, running).

**Paused 16 Dec, 23:20 (the user).** All sessions were told to stop their runs and write resume notes on their own branches.
- `pb-fork-rules` (PR 1–3, rebased on main as `*-main`): PR 1 changes nothing in the converter's output on B (upstream decode quality only); PR 3's runs were stopped.
- `pb-dec-edges` (PR 4–5 on main): everything was done except B with PR 4+5.
- `pb-dec-profiles` (PR 6–7 and the T27 break on main): stopped mid-run.
- Queued, not started: the hidden bug in one second-assembly part that upstream main exposes.
- The manager's plain-main baseline is private/up-main-1216: bench 65 rebuilt, A 18/4/4 with 20 imports, B 19/7/3 with 38 imports, one part matched → wrong.
- Decoder: bin/f3d2sc-decode.upstream-main-f9ef36940b. No PR has been pushed; all seven texts wait for the rebase verdicts and then the user's sign-off.

**Resumed 22 Dec (the user: finish PR 1–3 and the paused work; no upstream PRs, no rebase onto newer cadmpeg).**
One manager session, no other sessions; every heavy run in one scope capped at 8 CPUs and 16 GB (another
job shared the machine). Integration branch `claude/mgr-v11-finish`, merged into `v11` and then `main`.
- **Edge/extrude fix merged:** `claude/pb-v11-gaps-edge-extrude` (18c50dc, bf5cc33) and
  `claude/pb-decoder-ports` (224fb22, the PR 6/7 texts, the T27 issue draft) into `v11`; their resume notes
  (`PB-V11-GAPS-NOTES.md`, `PB-DECODER-PORTS-NOTES.md`, `PB-FORK-RULES-RESUME.md`) come along as the record.
- **PR 3 scored, piece R finished:** against plain main f9ef36940b, PR 3 leaves bench, A and B at the same
  four-way counts with byte-identical scripts, like PR 1 and PR 2. The first assembly's root build failure
  (`browser.visibility`, `Configuration 1`) is the same on plain main. Verdict in PATH-B-UPSTREAM-PRS.md:
  PR 1, 2 and 3 submit as is.
- **Hidden bug in one second-assembly part, fixed (converter only):** upstream main files a Remove Body
  under another local component than the one whose split piece it removes. The removed body is no final
  body, so `reassign_owners` could not move it; the Remove was dropped and the part kept both split pieces
  (body count differs). 1f59354 moves a Remove Body to the component whose B-rep document holds the
  bodies it removes. Upstream candidate: an owner rule for Remove Body like PR 4's (needs a public save).
- **v10 path regression found and fixed:** the v10 control showed one changed script on B (the same part,
  imported → wrong). Bisected to 0507d1c (15 Dec, v11 Remove Body by final B-rep id), which also fired on
  v10 decodes and removed the kept piece. 1c7bfb0 gates it to the upstream flavour (`_from_upstream`).
- **Regression check (SolidCraft 0.57, `cmp_reports.py`; bench totals summed over the per-file reports):**

| Run | Bench (designs/rebuilt/imported/wrong, imports, gaps) | A | B |
|---|---|---|---|
| `main` a5cc50f, v10 decoder | 125/47/10/68, 20, 4 | 26/18/4/4, 14 imports | 29/17/10/2, 45 imports |
| merged, v10 decoder | identical scripts (53 files) | identical scripts | identical scripts, 29/17/10/2, 45 imports (rerun with 1c7bfb0) |
| plain-main baseline up-main-1216 (v11 5956815) | 118/47/10/61, 23, 0 (T29–T35 not in it) | 26/18/4/4, 20 imports | 29/19/7/3, 38 imports |
| merged, upstream f9ef36940b | 125/47/10/68, 23, 0 | 26/18/4/4, 20 imports | 29/20/7/2, 38 imports |

  Upstream flavour vs the 16 Dec baseline: REGRESSIONS none; the hidden-bug part goes wrong → rebuilt.
  Upstream flavour vs v10 `main`: A and B none (B gains 3 rebuilt); bench one, already known: film_scanner
  drops a rebuilt match (decoder item #3, fixed by PR 7, which waits on upstream). `main`'s default decoder
  stays v10 (`setup.sh --cadmpeg mine`), so merging `v11` changes nothing for a default run.

**Upstream PRs to submit later (none opened here; each needs a rebase onto the then-current upstream main,
the checks re-run and the user's word-for-word sign-off):** PR 1, PR 2, PR 3 and PR 7 as is; PR 4 with the
text changes in PATH-B-UPSTREAM-PRS.md; PR 5 after PR 4 (or hold for a public save); PR 6 dropped
(superseded by #3795/#3812; at most a docs-only DR-781 fix). Issues to file on the user's word: the #3795
regression (T27, draft in PATH-B-UPSTREAM-PRS.md) and, once a public save shows it, the Remove Body owner
above. Stale local cadmpeg branches to delete: `pb/ports-combined`, `bak-pb-regsel`, `bak-pb-facepro`.

**Follow-up (converter, not done):** `check()` runs `solidcraft-cli eval` with no time limit. On the
second assembly one part's modeled-thread step spins about 2 hours in SolidCraft 0.57 before it is refused
(every v10 run of B, 22 Dec; reproduced alone). A timeout of a few minutes, treated as "failed to run",
would give the same result and cut a B run from ~3 h to ~1 h. Changing it changes no script, but check
that on the bench before merging.

The follow-up above is done (23 Dec): `--sc-timeout`, see "SolidCraft timeout" under Memory safety.

**23 Dec: latest cadmpeg (upstream main 7c9770badf, 506 commits after f9ef36940b).** The user asked for: a
SolidCraft timeout option; the move to the latest cadmpeg with PRs revised or dropped (Low sessions
allowed); a reply to cadmpeg#3056; all PR texts to read. Sessions: pb23-r123 (PR 1–3), pb23-r45 (PR 4–5),
pb23-r67 (PR 6–7, T27), port (converter). Results files in `~/cadmpeg-wt/pb-1223/`.
- **Converter on 7c9770badf.** Plain 7c9770badf lost much (bench 39 rebuilt, A 13, B 8 with 69 gaps):
  upstream #4122 drops every source-backed native arena no neutral record links to when the source image is
  kept (operand groups, selections, member timelines). Fix: cadmpeg branch `pb/f3d-full-native-opt-out`
  (45ed907932, `F3dCodec::decode_full_native`, default decode unchanged) and the port (merged `c0f1a29`:
  timeline order from `design.containers`, Combine fallback, holes on sketch points, decoder calls
  `decode_full_native` in the upstream build). Decoder `bin/f3d2sc-decode.upstream-7c9770badf-fullnative`.
  Quick mode, against 16 Dec upstream (`mgr-1222/mgr-up`) and v10 main: bench 54/3/68, 12 imports, 0 gaps
  (16 Dec 47/10/68, 23; v10 47/10/68, 20); A 18/4/4, 20 imports, 4 checks (v10 18/4/4, 14); B 19/8/2, 35
  imports (16 Dec 20/7/2, 38; v10 17/10/2, 45). B's one rebuilt → imports is an upstream change: one Extrude
  profile is now a single untyped native pick. v10 path byte-identical (53 bench files). New baseline:
  `private/pb23-port/m2`. `main`'s default decoder is still v10.
  **Full untimed check (23 Dec, `private/full-fn`, f2sc main `c0f1a29`):** identical to quick mode; against v10
  main no REGRESSIONS on the bench, A or B. So step F (default decoder = upstream + the full-native patch)
  passes the merge rule; A's 4 new check problems (one part) are the only thing to look at first.
- **PRs** (all texts and verdicts: `PR-TEXTS-2026-12-23.md`): submit PR 1, PR 3 and the new PR 8
  (full-native opt-out) and PR 4 (re-measured on the ported converter: first assembly 18/4/4, 20 imports → 20/2/4, 6
  imports, no REGRESSIONS; it does not need PR 8); optional docs-only PR 6;
  drop PR 2 (#4210), PR 5 (#4044), PR 7 (upstream already resolves it) and the T27 issue (fixed, likely #4027).
- **cadmpeg#3056:** reply drafted in `ISSUE-3056-REPLY.md`: point 1 solved in all our archives (15 roots, 49
  referenced members identical; scope naming only), point 2 down from 125 to 78 unresolved picks over 61
  public designs, and the converter status (moving off the fork, pending the full-native opt-out).

**23 Dec, morning (the user): texts approved and posted, default switched, v10 retired.**
- Opened on cadmpeg (DCO boxes ticked by the user in PR-TEXTS): #4474 (PR 1), #4475 (PR 3), #4476 (PR 8,
  `decode_full_native`), #4477 (PR 4), #4478 (PR 6, docs only). Reply posted on #3056 (only change: "opened
  #4476"). PR 8's provenance section uses the required verbatim sentence (the template requires it for
  `crates/cadmpeg-codec-*`); the approved text had "Not a format change". Tracker: CADMPEG-PRS.md, top.
- #4476 and #4477 conflicted with upstream main d81fda5130 right away; both rebased locally (worktrees
  `~/cadmpeg-wt/rb-*`), checks run; the force-push waits for the user's OK (memory rule).
- **Default decoder = fork branch `f2sc/v11`** (45ed907932: 7c9770badf + `decode_full_native`), built with
  default features (now none). `setup.sh --cadmpeg mine` builds it; `upstream` works once #4476 merges;
  **`v10` is retired** (`--cadmpeg v10`, `--features wire-omitted`, kept only to reproduce old results).
  Full untimed check before the switch: `private/full-fn`, no REGRESSIONS against v10 main.
- Usage guard cron stopped (the user). Worker sessions archived.

**24 Dec: all five PRs merged; re-measure on upstream main 30189cb42b.** #4474–#4478 are merged upstream, so plain
upstream main now carries `decode_full_native` and the owner rule (decoder
`bin/f3d2sc-decode.upstream-30189cb42b`, 310 commits after 7c9770badf, 157 in the f3d codec). Quick mode against
`private/full-fn`, run in `private/rm1224`:
- Bench: identical totals; one design that was already wrong changes its status text.
- First assembly: 26/20/2/4, 12 imports, 0 checks, 0 gaps (was 18/4/4, 20 imports, 4 checks). No REGRESSIONS.
- Second assembly: 29/21/5/3, 33 imports (was 19/8/2, 35). One REGRESSION, matches with imports → wrong.
  - Cause: one Extrude whose profile upstream used to refuse now resolves to fewer regions. It builds, with one
    body too many.
- Profile picks across both assemblies: 136 in all; unresolved native picks fall from 33 to 31.
  - Several profiles now resolve (this is where the rebuilt gains come from).
  - Two profiles that 7c9770badf resolved to a sketch region are now a single unresolved native member record. One
    in each assembly, and each forces an import with every later feature of its part.
  - Three profiles change their region count.
  - No public save shows the resolved → native change yet (the bench is unchanged).
- **The default stays `f2sc/v11`** until the regression is handled. The merge rule blocks a switch to upstream main.

**Waves (24 Dec, the user's go for wave 1).** At most 3 sessions at once, and at most one of them uses cargo.
Baseline: `private/rm1224`, decoder `bin/f3d2sc-decode.upstream-30189cb42b`. Each session compares with
`cmp_reports.py` (A, B) and `bin/cmp_bench.py` (bench).
- Before wave 1, about 21 GB was freed (69 GB free): the old cadmpeg worktrees (branches kept), the build
  folders, and superseded `private/` runs.
- **Wave 1 (started 24 Dec):**
  - S1 [w1-s1-profile-picks]: bisect the upstream profile-pick regression, then a converter fix; the only
    cargo user.
  - S2 [w1-s2-plate-extrude6]: the regressed part's extra body.
  - S3 [w1-s3-base-thread]: one part's refused thread, its undecodable final body and its hidden body.
- **S3 merged 24 Dec** (`707a4be`, ISSUES A20). A modeled internal thread's bore is now resized to the
  record's minor diameter in both directions, so the refused thread builds.
  - That part's "no final bodies" is true: its bodies were moved to other components. Its cadmpeg loss
    "BREP blob could not be decoded" only means the blob holds history-only bodies.
  - A, B and the bench show the same totals as `rm1224`, with no REGRESSIONS.
  - Open: the thread-profile residual (A15).
- **S2 merged 24 Dec** (`7fa5040`, ISSUES B22, B23). This removes the regression.
  - B22: the body ledger keeps a body that upstream cannot bound in its component.
  - B23: v11 hole threads (`hole.thread`) are rebuilt as `solid.thread`, and patterns copy them.
  - The part matches again. Its Fillet3 stays imported: SolidCraft refuses two blends meeting on a shared
    face, which is a candidate for a SolidCraft report.
  - Combined check of S2 + S3 on main (`private/w1-merge`): bench unchanged; A 26/20/2/4, 12 imports; B
    29/21/6/2, 33 imports; 0 checks, 0 gaps, no REGRESSIONS against `rm1224`.
- **S1 merged 24 Dec** (`03368af`, `188531d`, FUSION-TEST-CASES T36).
  - The bisect names upstream #4321 (`a466d9f2ff`). It now compares a stored Extrude transition's regions
    with the stored profile rings, and keeps the profile native when they disagree.
  - The converter reads such a native pick's one stored region as the largest profile loop it lists
    (`region_loop_from_stored_selection`). It keeps the import when the sketch holds a curve drawn after the
    pick (stale rings).
  - The first assembly's case builds again. The second assembly's case has stale rings and stays imported,
    as in the 23 Dec baseline. Fixing it needs cadmpeg to state the transition regions; T36 is the public
    save that would let us report it.
- **Wave 1 done (24 Dec), check on main `188531d` (`private/w1-final`, quick mode):**
  - Bench: unchanged.
  - A: 26/20/2/4, 6 imports, 0 checks, 0 gaps.
  - B: 29/21/6/2, 33 imports, 0 checks, 0 gaps.
  - No REGRESSIONS against `rm1224` or against the 23 Dec default (`full-fn`: A 18/4/4, 20 imports;
    B 19/8/2, 35).
  - The only designs still "not matching" are the assembly designs themselves (no bodies to compare).
- **Default decoder switched (24 Dec) to upstream main pinned at 30189cb42b.**
  - `setup.sh --cadmpeg mine` now fetches that commit from origin; the fork branch `f2sc/v11` is no longer
    needed.
  - `bin/f3d2sc-decode` is that build; the old one is kept as `bin/f3d2sc-decode.f2sc-v11-45ed907932`.
  - `~/cadmpeg` is checked out at 30189cb42b.
  - `--cadmpeg upstream` is today's main, unmeasured.
- **Wave 4 (the user, 24 Dec): the cadmpeg changes the waves turn up.** Sessions never make them; each
  session reports what a change would need, and it is listed here. Each change needs full understanding
  (merge rule) and, upstream, a public save, since the repo rules allow references to corpus files only.
  Push, PR text and replies each need the user's sign-off.
  - **Wave 4 started 24 Dec (the user's go): one cadmpeg session at a time, in the order C1, C4, C5.**
    - S10 [w4-c1-stale-rings] works on C1: a local cadmpeg branch `w4/c1-stale-ring-regions` on
      30189cb42b, measured with a decoder built from it against `private/w3-final`.
    - No push and no PR without the user's sign-off.
  - **C1 (wave 1, S1).** State an Extrude's stored-transition regions when the stored profile rings are stale
    (a curve drawn after the pick), for example with an assumed loss, instead of only a native pick.
    - Since upstream #4321 (`a466d9f2ff`) such a profile is a native pick that no arena resolves.
    - Effect: one part of the second assembly keeps an import of that Extrude and every later feature.
    - Public save: FUSION-TEST-CASES T36 (the user's Fusion export pending).
    - The same root cause also affects a second part (wave 2, S5: two joins after a pattern, ISSUES B21).
      The wish: state the profile Fusion re-derives as regions, rather than the stale stored rings. FUSION-TEST-CASES
      T31 should show which faces Fusion fills for a stale region selection.
    - **Done locally (24 Dec, S10):** cadmpeg `w4/c1-stale-ring-regions` = `2afbdd2f6a` on 30189cb42b, not
      pushed.
      - The cause was not the stale ring. A stored region inside material (a Join, so the transition does not
        show it) has a ring with a drawn line on a projected edge. #4321 reads rings with
        `Coincident::Refused`, so that ring does not close, and the comparison refuses.
      - Fix: such a ring is read again with `Coincident::Assumed`, which `main` already uses for the
        rings-alone reading. It joins the comparison only when another ring closes in neither reading.
      - Checks: fmt, clippy, 9343 tests, preflight (0 FAIL) and the dependent goldens pass.
      - Corpus effect over 345 designs (227 corpus .f3d, 13 .f3z designs, 71 bench, 34 private): no profile
        changes except that part.
      - f2sc with a decoder built from it (`private/w4-c1/dec`): A unchanged; B 29/23/4/2, imports
        19 → 10; bench unchanged; no REGRESSIONS. That part goes from 11 imports to 2 (Chamfer5 and 6,
        SolidCraft B26). No converter change was needed.
      - PR draft: `private/w4-c1/pr-draft.md`. It needs the public save T36 (rewritten 24 Dec to S10's
        spec; the user's Fusion export), a rebase onto the latest main, and the user's sign-off.
    - **Default switched (24 Dec, the user's go):** the branch is pushed to the fork (`w4/c1-stale-ring-regions`,
      2afbdd2f6a; a new branch, not a force-push, nothing upstream).
      - `setup.sh --cadmpeg mine` now fetches that commit from the fork.
      - `bin/f3d2sc-decode` is that build (also kept as `bin/f3d2sc-decode.c1-2afbdd2f6a`; the previous one is
        `bin/f3d2sc-decode.upstream-30189cb42b`), and `~/cadmpeg` is checked out at it.
      - Check (`private/w4-c1-final`, against `w3-final`): A 26/22/0/4, 0 imports; B 29/23/4/2, 10 imports;
        bench unchanged; no REGRESSIONS.
      - The upstream PR still waits for the T36 export, a rebase onto the latest main and the user's sign-off.
  - **C7 (wave 4, S10; ISSUES B21).** This is not C1 and not a #4321 regression: both Extrudes were native on
    7c9770badf too. The first Extrude's rings name curves the sketch no longer holds (tab curves projected
    again after the pattern), so the comparison refuses on its outline checks.
    - Wish: read such a ring through the tracked or absent curves.
    - Also needed: which faces Fusion fills (T31).
    - Effect: 2 imports on one part.
    - **C7 done locally (25 Dec, S13):** cadmpeg `w4/c7-reprojected-ring-curves` = `ec63bcd03b` on the C1 commit;
      not pushed.
      - Fusion fills exactly the stored rings with the re-projected curves in place. S13 proved it from the
        states before and after the Extrude; B21's old readings are superseded.
      - The cause: the tracked-results table names the replacements, but two competing replacement lists made
        the reading refuse. The fix drops a list whose curve another stored ring names (that curve coexisted
        with the absent one, so it did not replace it), and reads the rest with
        `feature.profile-region-identities-stale`.
      - Checks: fmt, clippy, 9344 tests and the goldens pass. Preflight's FAIL is only the conflict with today's
        main.
      - Corpus effect over 353 designs: only that Extrude.
      - f2sc against `w4-c5-final`: B 29/25/2/2, 6 imports (that part rebuilt); A and the bench unchanged; no
        REGRESSIONS.
      - PR draft `private/w4-c7/pr-draft.md`; public save T38.
  - **Overnight result (25 Dec): C1 + C4 + C7 stacked locally** (cadmpeg `w4/c1-c4-c7-local` = `16992b683f`,
    decoder `private/w4-c147/dec`, run `private/w4-c147/run`, against `w4-c5-final`):
    - A: 26/22/0/4, 0 imports.
    - **B: 29/26/1/2, 2 imports**, only Chamfer5 and 6 on one part (SolidCraft refuses a chamfer whose chain
      ends on a fillet blend, ISSUES B26).
    - Bench: 61 rebuilt, 41 imports, unchanged.
    - No REGRESSIONS.
    - The only "not matching" designs are those with no bodies to compare (the assembly designs, and the part
      whose bodies Fusion moved).
    - **Pushed and switched (25 Dec, the user's go):**
      - f2sc main pushed (the block was a private part name in two commit messages and one MANAGER line;
        scrubbed before the push). TODO.md's private-assembly items reworded in generic terms.
      - Fork branches `w4/c4-hole-positions` (`024c7551d2`), `w4/c7-reprojected-ring-curves` (`ec63bcd03b`)
        and `w4/c1-c4-c7-local` (`16992b683f`) pushed.
      - **Default decoder = fork `16992b683f`** (`setup.sh mine`, README, `decoder/Cargo.toml`).
        `bin/f3d2sc-decode` is that build (also `bin/f3d2sc-decode.c147-16992b683f`; the previous one stays as
        `.c1-2afbdd2f6a`). Its IR is byte-identical to `private/w4-c147/dec` on the second assembly's 21
        designs and the bench's 40 files, so the overnight measurement stands as the new baseline
        (`private/w4-c147/run`).
    - **Waiting for the user:** upstream PRs for C1, C4 and C7: public saves T36, T37, T38; a rebase onto
      today's main; sign-off.
  - **Public saves and rebase (25 Dec, afternoon):**
    - The first exports of T36, T37 and T38 did not show their changes (identical decode on main and on each
      branch). The sessions that wrote C1, C4 and C7 found why, and the Fusion agent built revised versions
      (T36 v3/v4: a crossing line whose end is later dragged onto the boundary; T37 v3/v4: a centre-snapped
      hole whose face then moves; T38: new design `f2sc-test-reprojected-crossing-ring`, a clean double
      crossing instead of a solved tangency, and an edge-only re-projection). They wait for the user's export.
    - Each change was cherry-picked alone onto upstream main 267914c647 (215 commits newer than the base):
      local branches `pr/c1-rebase`, `pr/c4-rebase`, `pr/c7-rebase`, stack `pr/c147-rebase`.
    - Quick runs with decoders from 267914c647 (`private/rm1225-main`) and 267914c647 + C1 + C4 + C7
      (`private/rm1225-c147`), against `w4-c147/run`:
      - The three changes are still needed: without them the second assembly goes back to 23 imports.
      - With them: 12 imports. C1 and C7 still work; one part falls back because SolidCraft refuses a
        C-Pattern that names an unknown body (an upstream change meeting the pattern rebuild, not C4).
      - Upstream regressions for f2sc, with or without the changes: one part of the first assembly (both
        configurations) loses a C-Pattern that upstream now decodes as "not computed" (body count differs);
        the second assembly gains a component with no solid bodies, which the build cannot link.
      - So the default stays at fork 16992b683f until a converter wave handles these three.
    - cadmpeg checks: upstream moved 25 more commits (C1 and C4 conflict again); C1's own test fails on the
      new base; my C7 conflict resolution broke a test file. The sessions S10, S11, S13 finish their rebases.
    - `bin/cap`: one cargo target folder per worktree (`~/cadmpeg-wt/.target-<wt>`). The shared folder served
      one worktree's test binary to another (cargo hashes path crates relative to the workspace).
  - **Second saves, C7 opened (25 Dec, evening):**
    - C7: corpus file `extrude_reprojected_side_touching_slivers.f3d` (the T38 touching save) plus an
      integration test; only that file changes over the corpus. User signed off; opened as
      [cadmpeg#5036](https://github.com/cadmpeg/cadmpeg/pull/5036) from fork `w4/c7-reprojected-ring-curves`
      (196a67d1b7 on 4275e64a14).
    - C4: T39 (`f2sc-test-hole-face-centre-resized`, the public screws plate grown 60 → 80 mm) shows Fusion
      places an edge-dimensioned face hole by its edge offsets, not by the face-centre record: C4 put it at the
      new centre (wrong), main leaves it unread. S11 changes the rule (offsets first) and adds T39 to the corpus.
      The f2sc default decoder (16992b683f) has the old C4; both private assemblies still rebuild with it.
    - C1: T36 v5 (start stub removed) still decodes identically on main and C1. S10 diagnoses whether Fusion web
      can show C1 at all.
    - C4 opened as [cadmpeg#5080](https://github.com/cadmpeg/cadmpeg/pull/5080) (bc48d1bd20, T39 in the corpus).
    - C1: T36 v6 (one line splitting the picked piece) shows the effect: main native, C1 reads the halves plus the
      strip. S10 adds it to the corpus and finishes the PR.
    - **Plan (the user, 25 Dec evening):** after C1 is opened, start Wave 5 (converter fixes for the three
      upstream regressions, then default decoder = new main + C1/C4/C7, full re-measure). The two chamfer imports
      on B (B26) become a SolidCraft contribution if it is their flaw, after a dedicated Opus high-effort
      investigation: later, on the user's word.
    - C7 merged (#5036, 7aa6009b34). C4: pcurve's 2 blocking comments fixed in abdfbdde73, replies posted.
      C1 opened as [cadmpeg#5103](https://github.com/cadmpeg/cadmpeg/pull/5103) (T36 v6 in the corpus).
    - Wave 5 base decoder: `~/cadmpeg-wt/r5` = upstream 6afebdb5d5 + C1 (2239acbfd0) + C4 (aa2bc7277d), local
      branch `w5/base`; f2sc worktree at main. Rebased to upstream ec9725918e (+ C1 654fcf3ec5, C4 09954bccaf):
      upstream main after 21:57 does not compile (#4973 meets the native-crate move; fix #5104 open).
    - **Wave 5 base measured** (`private/w5-base`, decoder `private/w5-base/dec`, against `w4-c147/run`):
      - A: 26/20/0/6, 0 imports. REGRESSION: one part in both of its configurations rebuilt -> wrong (body count;
        C-Pattern2 "not computed"). -> S14.
      - B: 30/25/2/3, 12 imports, root 105 gaps. REGRESSION: one ring part imported again (C-Pattern2 "unknown
        body", 10 imports) -> S15; a new body-less purchased component counted wrong, and the root gaps -> S16.
      - Bench: 92 designs (the new test saves), 65 rebuilt, 41 imports, no REGRESSIONS; `f2sc-test-root-placements`
        root 2 gaps (-> S16). New test saves still wrong in the converter: the resized hole plate (C4 placement)
        and the first coincident-ring save: a later item.
      - S14, S15, S16 proposed as cards (the app starts sessions only on the user's turn).
    - **W5-3 (S16) merged** (e4aa0b5): upstream renamed a pattern of component occurrences to `component_pattern`
      (root gaps 105 -> 0 on B, 2 -> 0 on the bench root file); an empty Base Feature no longer makes a component
      a design (B 30 -> 29 designs). No decoder fault.
    - **W5-2 (S15) merged** (fece959): the new evaluations no longer state the bodies kept only between two features
      (a mirror copy and its pattern copies that a later pattern drops); the seed-body pattern rebuild now also runs
      when the pattern makes no new body and changes one body. B: 10 -> 0 imports on that part. Possible cadmpeg
      item (a real loss): evaluation deltas drop bodies made and deleted between two stated states.
    - **W5-1 (S14) merged** (2190a94): the new decoder states a native pick of sketch curves as one trimmed region;
      when it runs exactly along a stored-selection loop's curves, the converter now picks that loop (A21).
    - **Combined re-measure** (`private/w5-final`, main 2190a94, decoder `private/w5-base/dec`): A 26/22/0/4, 0
      imports; B 29/26/1/2, 2 imports; bench 92 designs (84 old + 8 new test saves), 65 rebuilt, 41 imports, 0 gaps.
      REGRESSIONS none against `w4-c147/run` (old default) and `w5-base`: parity with the old default.
    - **Default decoder switched (26 Dec, the user's "Yes, switch").** `w5/base` (09954bccaf = upstream
      ec9725918e + C1 + C4) pushed to the fork; setup.sh `mine`, README, decoder/Cargo.toml + Cargo.lock (new
      crate `cadmpeg-f3d-native`) point at it; `bin/f3d2sc-decode` is this build (byte-identical to the measured
      `private/w5-base/dec`; also kept as `.w5-09954bccaf`; the old default stays as `.c147-16992b683f`).
      Baseline run for the next waves: `private/w5-final`. Move the base forward once upstream #5104 fixes main;
      move to plain upstream once #5103 and #5080 land.
  - **C2 (wave 1, S2, ISSUES B22).** State a centre (bounds) for a body that has fitted or modeled thread
    surfaces. Upstream gives none, and the converter now works around it.
  - **C3 (wave 1, S3, ISSUES A20).** Word or split the loss "Design-referenced BREP blob(s) could not be
    decoded" when the blob holds only history-only bodies (`decode.rs`: `model_breps.len() -
    decoded_brep_count`). Only the wording is affected.
  - **C4 (wave 2, S4, ISSUES B20).** State a Hole's sketch-point positions: the points or their sketch
    entities, plus the hole axis. Today they come out as `positions: {kind: points, picks: {kind: unread}}`.
    That is the only reason one part of the second assembly still imports from a Hole on.
    - **S11 [w4-c4-hole-positions] started 24 Dec (the user's go):** local cadmpeg branch `w4/c4-hole-positions` on
      the C1 commit 2afbdd2f6a, measured against `private/w4-c1-final`. The commit is kept separable from C1.
    - **C4 done locally (25 Dec, S11):** cadmpeg `w4/c4-hole-positions` = `024c7551d2` on the C1 commit; not pushed.
      - The cause: a face-point Hole whose point record (refType 6, on a plane face) lies away from the carrier
        position. It is now placed at the record's point when the face is a plane that holds the point, with a
        normal parallel to the carrier direction.
      - Checks: fmt, clippy, 9345 tests and the dependent goldens pass. Preflight's only FAIL is a conflict
        with today's main in one `f3d.md` hunk.
      - Corpus effect over 353 designs: only that Hole changes.
      - f2sc (`private/w4-c4`): A and the bench unchanged; B 29/23/3/3, imports 10 → 6.
      - **Exposes a hidden bug.** That part goes from match-with-imports to wrong (9 bodies against 4).
        - The state before the Hole was already wrong: the wave-2 feature-pattern rebuild keeps body copies
          that Fusion drops at the last pattern, and a mirrored copy's material belongs in the main body.
        - The Hole import had covered this; the per-feature checks compare centres only.
        - **By the merge rule C4 stays on its branch** until a converter fix makes that part match with the
          Hole built.
        - Notes: S11's `W4-C4-hole-positions.md`. PR draft: `private/w4-c4/pr-draft.md`.
        - Public save: T37 (FUSION-TEST-CASES).
      - **Follow-up done (25 Dec; the user started the session):** merged into local main as `938b48f`
        (f2sc `cbe2a1d`).
        - The mirror's copy of the consumed body is now joined and kept, like the pattern's copies.
        - Kept copies are removed at the feature whose ledger drops them.
        - With the C4 decoder: that part is rebuilt; B 29/24/3/2, 6 imports; A and the bench unchanged.
        - With the default decoder: identical to `w4-c1-final`.
        - No REGRESSIONS on either decoder. **C4 is unblocked.** Making it the default needs a fork push and
          the user's word.
        - **Not pushed:** the auto-mode classifier blocked `git push origin main` twice ("Sensitive
          Information Leakage"). The diff (code plus a qualitative ISSUES B20 note) was scanned, with no
          private names. The push waits for the user.
    - **Overnight plan (the user, 25 Dec, going to bed):** the user gave permission to start C5 and then C7
      after C4.
      - Their sessions are created and on hold: S12 [w4-c5-base-feature], S13 [w4-c7-reprojected-rings].
      - The manager sends each its brief (`private/w4-briefs/C5.md`, `C7.md`, with BASE and BASELINE filled
        in) when the previous cadmpeg session has finished and been checked, one cadmpeg session at a time.
      - BASE is the previous session's local cadmpeg commit when it succeeded, else the C1 commit. C5 builds on the
        C1 commit (C4 is held back), against `private/w4-c1-final`.
      - No push, no PR, and no default switch without the user's word.
  - **C5 (wave 2, S6, ISSUES B25).** State a Base Feature's own B-rep: which blob it is (the archive's
    history-free `.smb` beside the active `.smbh` is admitted but never decoded), and which of its bodies is
    which of the feature's bodies or ledger slots, as geometry the STEP writer can write. With that, an
    Extrude after the Base Feature could be rebuilt on an imported base state.
    - **Done (25 Dec, S12), no cadmpeg change needed.**
      - The base state is the evaluation after the Base Feature's scope, which cadmpeg already states. The
        `.smb` is the feature's parameter snapshot, not its result.
      - Converter `91fb3e3`, merged locally as `217dbb4`: decoder mode `--state-split`; `feat_base` imports the
        bodies from that state and rebuilds the later features.
      - S12's measurement (against `w4-c1-final`): B imports 10 → 8 (that part fully rebuilt); bench 45 → 41
        imports (T20 rebuilt); A unchanged; no REGRESSIONS.
      - The default decoder is rebuilt with the mode (same cadmpeg 2afbdd2f6a).
      - **Combined check on local main** (the pattern-rebuild fix (B20) plus C5, default decoder rebuilt;
        `private/w4-c5-final`, against `w4-c1-final`): A 26/22/0/4, 0 imports; B 29/24/3/2, 8 imports; bench
        61 rebuilt, 41 imports; no REGRESSIONS.
      - C7 is briefed next, on BASE 2afbdd2f6a with BASELINE `w4-c5-final`.
  - **C6 (wave 3, S7; optional).** Resolve a `bounded_face` profile operand to the face it picks, either
    as a stated face slot or by marking which recipe reference is the face itself. Today the operand lists
    the face together with its neighbours; the converter now picks the planar face the feature consumes.
  - **SolidCraft reports (not cadmpeg):**
    - two fillet blends meeting on a shared face ("not supported yet", wave 1 S2; worked around in wave 3 S9,
      B27, exact shape, so an optional report);
    - a chamfer whose chain ends on a fillet blend is refused at every size (wave 3 S8, ISSUES B26; no
      minimal reproduction yet; it keeps 2 imports on the part blocked by C1);
    - a full-length modeled thread in a blind bore runs on to a coaxial thread (R11, wave 2 S6; worked around
      in the converter, public reproduction `solidcraft-issues/12-…`, not filed);
    - the internal thread profile, which is not Fusion's deeper one with a run-out band (A15/A20).
- **Wave 2 (started 24 Dec, the user's go; baseline `private/w1-final`, default decoder):**
  - S4 [w2-s4-ring1-fillet]: a Fillet whose edge is not found.
  - S5 [w2-s5-ring2-pattern]: a pattern offset refused at a seam (B18/B21).
  - S6 [w2-s6-thread-basefeat]: a thread that makes SolidCraft spin, and a Base Feature changed later.
  - Each session reports any cadmpeg change it would need, for the wave-4 list above.
- **Wave 2 done (24 Dec), merged:**
  - S5 (`4fd3bec`, B18): `pattern_bore_by_cylinders` is on by default.
  - S4 (`ad6cb55`, B20): `edge_picks_on_any_body` and `pattern_features_as_bodies`.
  - S6 (`d64bc84`, B24, R11): a coaxial full-length thread gets its face's length.
  - Final check on main (`private/w2-final`, quick mode, against `w1-final`): no REGRESSIONS.
    - Bench: unchanged.
    - A: 26/20/2/4, 6 imports.
    - B: 29/22/5/2, 24 imports (was 21/6/2, 33).
    - 0 checks and 0 gaps in both.
  - What remains is mostly the wave-4 cadmpeg items (C1 stale rings, C4 hole positions, C5 base-feature
    B-rep) and SolidCraft limits (two fillet blends on a shared face; the thread profile).
- **Wave 3 (started 24 Dec, the user's go; baseline `private/w2-final`):**
  - S7 [w3-s7-sleeve-extrude5]: the first assembly's last import, an Extrude whose profile is "from native".
  - S8 [w3-s8-arm-features]: the later features of the part blocked by C1, worked on with the 23 Dec
    decoder (which still resolves its Extrude) so the fixes are ready when C1 lands.
  - S9 [w3-s9-plate-fillet3]: a converter workaround for the fillet SolidCraft refuses (two blends on a
    shared face).
  - After wave 3: the full check without the timeout, then hand over the wave-4 list.
- **Wave 3 done (24 Dec), merged:**
  - S7 (`128f3d3`): a profile face operand with several candidates resolves to the face the feature consumes.
  - S8 (`90175f6`, B26, `join_into_own_body`): ready for C1; on the 23 Dec decoder that part goes from 7
    imports to 2.
  - S9 (`5e38fbe`, B27, `fillet_full_round_by_join`).
  - Check on main (`private/w3-final`, quick mode, against `w2-final`): no REGRESSIONS.
    - Bench: unchanged.
    - **A: 26/22/0/4, 0 imports.** The 4 "not matching" are the two assembly designs and the two
      configurations of the part whose bodies Fusion moved away (no final bodies to compare).
    - **B: 29/23/4/2, 19 imports.**
    - 0 checks and 0 gaps in both.
  - B's 19 imports, by what blocks them:
    - C1 (stale rings): 11 + 2.
    - C4 (hole positions): 4.
    - C5 (base-feature B-rep, legitimate as an import): 2.
  - **Full check without the timeout (24 Dec, `private/w3-full`):** identical to quick mode on A, B and the
    bench. Both assemblies build to the end. B now takes about 12 min untimed (2 h on 23 Dec, before the
    thread fix).
- **Wave 2 plan as proposed:**
  - a Fillet whose edge is not found;
  - a pattern offset refused at a seam (B18/B21);
  - a thread that makes SolidCraft spin, together with a Base Feature changed later.
- **Wave 3:** the remaining imports of the part whose profile S1 fixes; then my full check without the
  timeout and the default switch to upstream main.

## Decisions waiting for the user

- None. (#4476 and #4477 were force-pushed on 23 Dec after the PR texts were corrected to the repo rules.)

