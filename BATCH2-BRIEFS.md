# Batch 2 briefs (30 Nov)

These sessions run on Opus 5.5 at low effort, one task each, every one in its own worktree from
`main`. Start each with:

> Read `BATCH2-BRIEFS.md`: do task N, following the common rules.

Tasks 1–5 run in parallel. Task 6 starts after task 1 is merged. The manager session
("Repository handover and work distribution", see [MANAGER.md](MANAGER.md)) merges every branch
into `main`.

## Common rules (every task)

All the common rules of [BATCH1-BRIEFS.md](BATCH1-BRIEFS.md) apply. Read them first: branch,
privacy, set-up, how to convert and benchmark, rules that fit every file, staying in your code
area, docs, commits, and the final report. In short, and above all:

- **Privacy.** The two private assemblies (the single `.f3z` in `~/f2sc/private/assembly-a/`
  and in `~/f2sc/private/assembly-b/`) may be converted locally. Nothing from them goes into the
  repository, a commit or a doc: no names, numbers, dumps or reproductions. Call them only "the
  first/second private assembly" and "a part".
- **Your branch only.** Never merge into `main`, never push.
- **New issues.** Add new ISSUES rows numbered from B17 up. New FUSION-TEST-CASES rows are
  numbered from T29 up; the manager asks the Fusion session to build them.
- **Report to the manager (required).** When you're done, blocked, or giving up on part of the
  task, send your final report with `SendMessage` (`to`: "Repository handover and work
  distribution"). Include your branch and commit hash, the benchmark before and after, the
  private-assembly result in generic terms, and what is left open.

Baseline (`main` `e163cc0`, decoder `3d0fcf7df1`, SolidCraft 0.50.0): 121 benchmark scripts.
The first private assembly exits 0. The second exits 2, and the things left in it are what
tasks 1–5 target.

## Task 1 `entity-ids`: ISSUES B2 and B3

**Problem.** Read ISSUES B2 and B3. The decoder percent-encodes the `@` before a sketch entity's
local id (`%40`). Several regular expressions in `f3d2sc.py` still expect `@\d+c\d+:\d+$`.
`revolve_regions_by_selection` already carries a local `key` helper (B14); the other sites don't.

**Do.**
- Add one helper (for example `entity_key(ref)`, matching `(?:@|%40)(\d+c\d+:\d+)$`) and use it
  at every site. Grep for `@\\d+c\\d+:\\d+` and for `.group()` calls on those matches. Replace the
  local helper in the revolve code with it.
- Then B3: with the ids matching, bind an extrude's `sketch_selection` member to its profile.
  `benchmarks/f2sc-test-profile-kinds.f3d` (T16) has the cases. Its Extrude4 is off-centre today
  (3 of 4 bodies match), and FUSION-TEST-CASES T16 says how each profile was picked. Keep B3's
  guard (no profile-id guess from a single id) unless T16 shows a rule that fits every case.

**Expect.**
- The six two-sided drafted extrudes (`f2sc-test-two-sided-signs/-more/-rest`) now rebuild
  instead of being imported, and match. B13 is merged, so they match with the ids fixed.
- `f2sc-test-revolve-stale` still matches.
- T16 matches 4 of 4.
- In the second private assembly, the crashing extrude (`'NoneType' … 'group'`) and the
  stale-looking region selection convert.

**Done when** `bench.py` differs only where these intend, every one of them matching, and the
second private assembly is better and nowhere worse.

**Code area:** the id regexes (`selection_picks`, `region_picks`, `arrangement_face`, the face
path, the revolve region path). Don't change the loop-nesting rule (task 4).

## Task 2 `join-touching`: ISSUES B10, with save T28

**Problem.**
- Read ISSUES B10 and FUSION-TEST-CASES T28. `benchmarks/f2sc-test-join-touching-body.f3d`
  (T28) reproduces B10:
  - Extrude A is a Join whose region touches a separate block standing on the plate. In
    Fusion's browser the block is merged in, and only one body is left.
  - The converter builds Extrude3 and Extrude4 centred at z 6.5 where Fusion has z 10, and the
    final shape matches 1 of 2 bodies.
- The second private assembly has the same case in one part: a join, then a thread. That part
  fails its per-feature checks, and that keeps the run's exit code at 2.
- Upstream cadmpeg #2513 ("a Join Extrude consumes a participant body that it merges into its
  target", DR-1079) describes this. Read it in `~/cadmpeg` (`git show 6511b32111`).

**Do.**
- When a Join's participants include a separate body, model Fusion's merge: join that body into
  the target too (SolidCraft `solid.combine` or a join with both targets), so the target's box
  and the hidden-body handling come out as Fusion's.
- Decide from the IR when this applies: the ledger, `affected_bodies`, the body the final B-rep
  keeps hidden. Count the cases across the benchmarks.

**Done when.**
- T28 matches 2 of 2 with no check problems.
- The second private assembly's part passes its checks.
- `bench.py` is otherwise the same or better.

**Code area:** join handling and the ledger/hidden-body bookkeeping for it. Avoid `feat_extrude`'s
two-sided and thin branches (tasks 1 and 3 work near there).

## Task 3 `thin-extrudes`: ISSUES D3, with save T24

**Problem.**
- Read ISSUES D3 and FUSION-TEST-CASES T2, T6, T9 and T24. Every thin extrude is imported with
  "thin extrude (Side1WallThickness[, Side2WallThickness]) is not mapped": T24's four, and others
  in `f2sc-test-two-sided-signs/-more/-rest` and `fdi_mount`.
- SolidCraft's `solid.extrude` has a `thin` option (check its schema: `solidcraft-cli` help or
  docs).

**Do.**
- Map thin extrudes. Use the wall thickness and wall location the IR gives (Side1/Side2
  thickness; where the wall lies: side 1, side 2, centre) and T24's known layout to read each
  field correctly.
- Two-sided thin extrudes follow D3's DR-1080 notes.
- Where the IR is ambiguous, keep importing.

**Done when.**
- T24's four extrudes rebuild and match.
- Every other thin extrude either rebuilds and matches, or stays imported with a precise reason.
- `bench.py` is otherwise unchanged.

**Code area:** `feat_extrude`, the thin-extrude path only.

## Task 4 `loop-alone`: ISSUES B15, with save T27

**Problem.**
- Read ISSUES B15, B8 and B9, and FUSION-TEST-CASES T27.
- B15 asks whether a profile list that names one outer loop alone keeps the loops nested inside
  it. A cut in test_asy (Bottom Panels' Extrude 3) reads yes. Two joins in the second private
  assembly read no.
- `benchmarks/f2sc-test-nested-loop-alone.f3d` (T27) has a Join and a Cut, each made by clicking
  only the ring between a square and a circle. Both match today (2 of 2).

**Do.**
- Find what tells these cases apart in the IR: what each profile list names (the loop ids, which
  loops are listed, the region records) for T27's two extrudes, test_asy's cut, and the private
  assembly's two joins.
- Find the rule that fits all of them, and implement it.
- Then retry B9's per-copy bore resize (the ISSUES B9 row describes it). B15 was what blocked it.

**Done when.**
- T27 and test_asy still match.
- The second private assembly's two joins come out right. Check them with the per-feature check
  and the final shape.
- B9's part improves, or you say why not.
- `bench.py` is otherwise the same or better.

**Code area:** loop nesting in the profile code (`kept`, `interior_points`, `loop_inside`) and,
for B9, the thread resize. Don't touch the id regexes (task 1).

## Task 5 `feature-mirror`: a feature mirror whose new bodies come from a feature that isn't a single extrude

**Problem.**
- In the second private assembly, a part's Mirror is imported with "feature mirror making new
  bodies of a feature that is not a single extrude" (`f3d2sc.py`, the Gap in the mirror code).
  Every feature after it in that part is imported too.
- No public benchmark has this case.

**Do.**
- Find which kind of feature that Mirror copies, and how the converter could mirror it: mirror the
  bodies, or replay the seed features mirrored. SolidCraft has `solid.mirror` (check what it
  accepts).
- Implement it if it fits a rule that also holds for the mirrors in the benchmarks
  (`f2sc-test-*`, test_asy Side Panels, film_scanner).
- Write a FUSION-TEST-CASES row (T29) for a public save that reproduces the case. Describe it
  generically; nothing from the private part.

**Done when.**
- That part's Mirror and the features after it rebuild and match, or you report precisely why
  not.
- `bench.py` is unchanged or better.

**Code area:** the mirror feature code only.

## Task 6 `region-form` (starts after task 1 is merged): read the upstream decoder's profile regions

**Problem.**
- The installed decoder is `bin/f3d2sc-decode`, cadmpeg `3d0fcf7df1`. A build against current
  upstream cadmpeg plus our branches is at `/home/rocm6/f2sc/bin/f3d2sc-decode.impact-c35f8b89ff`.
  It decodes extrude profiles the installed one keeps native: the library-screw extrudes now
  convert.
- But cadmpeg #2648 gives profile regions a new form: an outer ring plus its holes, with the
  nesting read from Fusion's exterior/hole byte. The converter then fails about 20 times with
  "no interior point found for a region", so for now there are more imports, not fewer.
- Read `git -C ~/cadmpeg show 3cda7874e3` for the new form. Also #2687, which drops `native_ref`
  from geometry records; check that nothing the converter reads is lost.

**Do.**
- Make the converter read the new region form (`ir_compat.py` and/or the profile code), and use
  cadmpeg's stated holes where they are given, rather than the even-odd inference.
- Run with the impact decoder: `python3 -I f3d2sc.py … --decoder /home/rocm6/f2sc/bin/f3d2sc-decode.impact-c35f8b89ff`,
  or a worktree `bin/` holding it.
- The converter must keep working with the installed decoder too.

**Done when.**
- With the impact decoder, `bench.py` is as good as with the installed one or better, and every
  difference is explained.
- Both private assemblies are better or the same.
- `decode_diff.py` and the benchmark results are in your report.

The manager then decides whether to switch the installed decoder.

**Code area:** `ir_compat.py` and the region readers.

### Task 6 update (30 Nov evening): measured with the rebuilt decoder

Use the rebuilt decoder `/home/rocm6/f2sc/bin/f3d2sc-decode.impact-4a0f2ca45e` (upstream
`257d7817d4`, which includes #2669, plus our branches), not the earlier `impact-c35f8b89ff`.

**What changes.** The arena the converter reads (`wire_omitted.features[].definition`) now
states an extrude's planar profile as

    {"kind": "sketch_regions", "value": {"sketch": …, "regions": [{"kind": "loops", "outer": 0, "holes": []}]}}

where the installed decoder wrote `{"kind": "sketch_profiles", "value": {"profiles": [0], "sketch": …}}`.
`outer` and `holes` are indices into the sketch's profile loops; the holes are cadmpeg's, read
from Fusion's exterior/hole byte. The converter sends every `sketch_regions` profile down its
older region path, which fails with "no interior point found for a region": 73 times in the
benchmarks, and the same way in the private assemblies. That one error is the whole regression.

**Do.**
- Treat a region of `"kind": "loops"` as the profile `outer` with exactly the stated `holes`:
  the listed loop plus the loops cadmpeg marks as its holes, with no even-odd inference (B8,
  B15) for it.
- Keep the converter's existing path for any other region kind, and for the installed decoder's
  `sketch_profiles`.

**What the rebuilt decoder already gains**, which only shows once this works: in the
benchmarks, "extrude profile from native" (3), "unresolved revolve with N parameters" (3) and
"split by faces" (1) disappear, and the private assemblies gain the same way.

**Done when.**
- With the rebuilt decoder, `bench.py` has no "no interior point found for a region".
- Every summary row is the same as with the installed decoder or better.
- With the installed decoder, nothing changes (121 scripts byte-identical).
- Report both private assemblies under both decoders, in generic terms.
