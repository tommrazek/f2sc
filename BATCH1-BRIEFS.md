# Batch 1 briefs (30 Nov)

Six sessions run in parallel, one task each, started from `main` in their own worktree on
Opus 5.5 at low effort. Start each with:

> Read `BATCH1-BRIEFS.md`: do task N, following the common rules.

The manager session ("Repository handover and work distribution", see [MANAGER.md](MANAGER.md))
merges every branch into `main`.

## Common rules (every task)

Context: f2sc converts Autodesk Fusion `.f3d`/`.f3z` files to SolidCraft scripts via the cadmpeg
decoder. Read [HANDOVER.md](HANDOVER.md) §2 (working rules), [MANAGER.md](MANAGER.md) (goal and
wave plan), and the ISSUES.md rows your task names. The overall goal is to convert two private
assemblies successfully.

- **Branch.** Work only in your own worktree and branch. Commit there. Never merge into `main`,
  never push, never rebase other branches. Report when done.
- **Privacy (strict).** The first private assembly is the single `.f3z` in
  `~/f2sc/private/assembly-a/` (ISSUES A1–A19). The second is the single `.f3z` in
  `~/f2sc/private/assembly-b/` (ISSUES B1–B15). Their baseline runs are in
  `~/f2sc/private/baseline-30nov/`. You may convert them locally, with outputs under
  `~/f2sc/private/<task-name>/` or your scratchpad. Never write anything from them into the repo,
  a commit or a doc: no file, design, part or feature names, no numbers, no IR dumps, no
  reproductions. Call them only "the first/second private assembly" and "a part".
- **Set-up in your worktree.** Run `ln -s /home/rocm6/f2sc/bin bin`. The decoder is git-ignored;
  it is `bin/f3d2sc-decode`, built from cadmpeg `3d0fcf7df1`. Do not commit the link. SolidCraft:
  `SC=/home/rocm6/opt/sc50/solidcraft-0.50.0-linux-x86_64/bin/solidcraft-cli`.
- **Convert one design:**
  `python3 -I f3d2sc.py <file> -o OUT --check "$SC" --report OUT/report.json`.
- **Benchmark:** `python3 bench.py OUT --sc "$SC" [--only NAME ...]`. Iterate with `--only`. Run
  the full benchmark once before your change and once after, compare `summary.md`, and `cmp` the
  `*.solidcraft.json` scripts. Six sessions share the machine, so don't run full benchmarks you
  don't need.
- **Rules must fit every file,** not only the one in front of you (HANDOVER §2). Count the cases.
- **Stay in your code area** (named in your task). Other sessions are editing the rest of
  `f3d2sc.py` at the same time. If you must touch shared code, keep the change small and say so.
- **Docs.** Update only your own ISSUES.md rows. If you find a new issue, add a row numbered from
  B16 up and say so in your report. Do not edit HANDOVER.md, MANAGER.md or this file; the manager
  does.
- **Commits** end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and state the
  benchmark result.
- **Final report:** what changed, the benchmark before and after, the private-assembly result in
  generic terms, and what is left open.
- **Report to the manager when done (required).** After your last commit, send the final report
  to the manager session with `SendMessage` (`to`: "Repository handover and work distribution",
  the name `ListAgents` shows). Include the branch and the commit hash. Do this also when you
  stop blocked or give up on part of the task. A wrap-up in your own session is not enough: the
  manager does not always see it.

## Task 1 `root-patterns`: component patterns in an assembly root

**Problem.** Root component patterns stop the root with a gap.
- `benchmarks/f2sc-test-root-placements.f3z` (T22): `bench.py --only f2sc-test-root-placements`
  stops the root at `R-Pattern1 [R-Pattern]: linear whose seeds the decoder does not give`;
  `C-Pattern1` is a gap after it. These patterns repeat component occurrences, not features.
- The second private assembly's root stops at a root circular pattern ("circular of faces"),
  and every root feature after it, joints included, is a gap.
- ISSUES B11 notes that root component patterns are untested.

**Do.**
- Find what cadmpeg's IR gives for these patterns, and how the converter routes them (grep those
  reasons in `f3d2sc.py`).
- Place the patterned occurrences, from the decoded pattern parameters or from the occurrences
  and poses cadmpeg already lists.
- If the IR lacks what's needed, make the pattern a clean, non-blocking gap ("left out;
  occurrences placed from their decoded poses") rather than stopping the root. Write down what
  cadmpeg would need to give.

**Done when.**
- T22's root converts past its patterns, with every occurrence placed.
- The second private assembly's root gets past its pattern.
- `bench.py` is the same or better.

**Code area:** root and assembly occurrence/pattern handling.

## Task 2 `base-feature-slots`: a base feature with more bodies than ledger slots

**Problem.**
- In the second private assembly, a vendor sub-assembly stops at its first Base Feature with
  "base feature: N bodies for M ledger slots" (more bodies than slots). Everything after it is a
  gap, and the sub-assembly ends with none of its bodies.
- `benchmarks/f2sc-test-base-features.f3d` (T20) component `a`: Base Feature2 is imported
  ("base feature bodies are changed by later features").
- Background: ISSUES B6 (empty base feature, fixed), D12 (final solids that no slot claims,
  `import_preexisting`).

**Do.**
- Find why the body count and the slot count differ. Candidates: several bodies per slot, sheet
  bodies, or bodies that later features delete.
- Import the base feature's bodies so that each final body is accounted for once, as D12 does.

**Done when.**
- That sub-assembly builds and its final shape matches.
- T20 has no new failures; rebuild Base Feature2 if it can be done safely.
- `bench.py` is the same or better.

**Code area:** `feat_base`, `import_preexisting`.

## Task 3 `two-sided-drafts`: ISSUES B13

**Problem.** Read ISSUES B13 and D3. Two-sided extrudes with opposite signs and a draft are
built from the profile plane where Fusion keeps the slab, and the taper may be wrong. The saves
are in `benchmarks/`: `f2sc-test-two-sided-signs`, `-more`, `-rest`.

**Reproducing it.** Apply B2's id helper locally (ISSUES B2 describes it: `entity_key(ref)`,
which matches `(?:@|%40)(\d+c\d+:\d+)$`, at the eight sites found by grepping
`@\\d+c\\d+:\\d+$`). Without it, these extrudes are imported and the fault doesn't show. Do not
commit the helper: a later session lands B2.

**Do.**
- For opposite signs, build the slab whenever D3 says so.
- Check the taper's direction and origin against the reference STEP volumes.

**Done when.**
- With the helper applied, all six DR-1080 drafted cases pass their checks and final volumes.
- Without the helper, `bench.py` is unchanged: they are still imported.

**Code area:** `feat_extrude`, the two-sided/taper branch only.

## Task 4 `revolve-reedit`: ISSUES B14, with save T26

**Problem.**
- Read ISSUES B14, C4 and FUSION-TEST-CASES T26. `benchmarks/f2sc-test-revolve-reedit.f3d`
  (T26): Revolve1 is off-centre, and there are 7 bodies against Fusion's 3.
- T26's notes say what Fusion keeps after each sketch edit: (a) split region, revolve unchanged;
  (b) line deleted, merged region; (c) line moved, region grew.
- `f2sc-test-revolve-stale` must keep matching, and must also match with B2's id helper applied
  locally (see task 3 for the helper; do not commit it).

**Do.** Correct `revolve_region_from_initial_loop`, or replace it with a rule that fits T26
(a)–(c), `revolve-stale`, and the other revolves that use it today (count them across the
benchmarks).

**Done when.**
- T26 matches 3 of 3.
- `revolve-stale` matches with and without the helper.
- `bench.py` is otherwise unchanged.

**Code area:** the revolve region inference.

## Task 5 `nested-loops`: T15's mismatches and ISSUES B15

**Problem.**
- `benchmarks/f2sc-test-nested-loops.f3d` (T15): 5 of 7 bodies match. B8's even-odd rule (merged
  30 Nov: within one profile list, a listed loop nested in another listed loop is a hole of it)
  does not fit every case there.
- Read ISSUES B8, B15 and FUSION-TEST-CASES T15, which lists the profiles each extrude picks.

**Do.** Find which extrudes mismatch and why, and correct the nesting rule so it fits:
- all of T15;
- `f2sc-test-patch-loops` and `f2sc-test-surface-patch`, which must stay as good as now;
- test_asy Bottom Panels' Extrude 3;
- the second private assembly's tube part, which must still match.

If T15 settles B15 (a loop listed alone and its nested loops), settle it.

**Done when.**
- T15 matches 7 of 7.
- `bench.py` is the same or better everywhere else.
- The second private assembly is no worse.

**Code area:** loop nesting (`kept`, `interior_points`, `loop_inside`) in the profile code. Do not
touch the sketch-entity id regexes (B2).

## Task 6 `thread-tolerance`: ISSUES A15

**Problem.**
- Read ISSUES A15 and TODO "Thread tolerance class". Fusion models a metric thread at the middle
  of its tolerance zone (6g external, 6H internal): the whole profile is shifted, and the major
  diameter of an external thread is below nominal.
- SolidCraft's `solid.thread` has no tolerance class, so a modeled thread comes out slightly
  larger in volume. In the first private assembly, this is the only final-shape mismatch left.
- `benchmarks/f2sc-test-threads.f3d` and `f2sc-test-thread-undersize-pattern.f3d` hold modeled
  metric threads.

**Do.**
- Emulate the shift, for example by offsetting the threaded face and the thread's diameter to
  the class's mid-tolerance values from the thread record.
- Check it against Fusion's volumes (the reference STEP).
- Check whether ISSUES F6, the reference not judged on threaded bodies, hides any result.

**Done when.**
- The first private assembly's threaded part matches.
- The threaded benchmarks match or improve, with none worse.
- If it can't be done fully, report how close it gets and why.

**Code area:** thread code (`feat_thread` and its face resize). B9's named resize is already on
`main`; keep it.
