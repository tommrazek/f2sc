# Batch 3 briefs (30 Nov, night)

These sessions run on Opus 5.5 at low effort, one task each, in their own worktrees. They are
started early and **wait for a go message** from the manager session ("Repository handover and
work distribution", see [MANAGER.md](MANAGER.md)), which merges every branch into `main`.

## How these sessions work

1. **When you start:** read this file, your task, and the common rules. Then reply in one line
   that you're ready, and end your turn. Don't change files and don't run conversions yet.
2. **When the manager's go message arrives,** before anything else, bring your branch up to date:
   `git merge --ff-only main`, or `git merge main` if your branch already has commits. Read
   anything the go message adds; it overrides this file where they differ. Then do the task.
3. **If a message tells you to keep waiting,** do so.

## Common rules

All the common rules of [BATCH1-BRIEFS.md](BATCH1-BRIEFS.md) and [BATCH2-BRIEFS.md](BATCH2-BRIEFS.md)
apply: privacy, your branch only, the set-up (`ln -s /home/rocm6/f2sc/bin bin`), how to convert and
benchmark, rules that fit every file, staying in your code area, docs, commits, and reporting to
the manager with `SendMessage` when you're done, blocked, or giving up on part of the task. New
ISSUES rows are numbered from B18 up; new FUSION-TEST-CASES rows from T30 up.

**Goal (the user, 30 Nov).** Convert the two private assemblies perfectly, not build a perfect converter. Work around SolidCraft refusals in the converter wherever possible, as C3, C6 and C7 were done; reports are a by-product. Task 5 is therefore reproductions **and** converter workarounds. A converter fix gets in if it causes no regressions. A cadmpeg change needs full understanding: the rule fits every corpus and benchmark file, and the cause is explained. Shortcuts belong in the converter, never in cadmpeg.

**Decoder.** Batch 3 runs after the decoder switch. By the time your go message arrives,
`bin/f3d2sc-decode` should be the decoder rebuilt on upstream cadmpeg (#2669, #2648 and later),
and the converter reads its profile-region form (BATCH2-BRIEFS task 6). The go message says which
decoder is installed. Run `bin/f3d2sc-decode --version` to check. Measure before and after your
change with the same decoder.

## Memory safety (1 Dec, after the oom kill)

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

## Task 1 `typed-picks`: ISSUES B3 via the decoder's typed picks

**Problem.**
- B3: an extrude whose profile is a `sketch_selection` member that names no curve. The converter
  keeps B3's guard (no profile-id guess from a single id), so that extrude is imported.
- The rebuilt decoder (cadmpeg #2669) states each Fusion operation's operands as typed picks in
  `design.features[].definition.operation`. For an extrude:
  `profile.picks[].target` → `sketch_region` with `outer`/`holes` entities.
  This may name exactly the region such a selection picks.

**Do.**
- Where the arena (`wire_omitted.features`) gives a `sketch_selection` profile the converter
  can't bind, read the same feature's typed picks from `design.features` (match the feature by
  `id`) and use the region they state.
- Check this on T16 (`f2sc-test-profile-kinds`) and the second private assembly's B3 extrude.
- Count, across the benchmarks, where typed picks and the arena disagree.

**Done when.**
- The B3 extrude rebuilds and matches.
- `bench.py` is the same or better.
- Every disagreement is explained in your report.

**Code area:** the profile reader for `sketch_selection` and `ir_compat.py`. Leave the region-form
mapping (task 6) as it is, except to call it.

## Task 2 `thread-after-merge`: a thread SolidCraft refuses after B10's merge

**Problem.**
- Since B10 (`join_absorbs_touching_body`), a part of the second private assembly no longer
  fails its checks, but the thread after the merging join is now refused by SolidCraft and
  imported.
- Read ISSUES B10 and the `join_absorbs_touching_body` inference, and the B9 note on thread
  resizes.

**Do.**
- Reproduce on the private part locally, and find why SolidCraft refuses that thread after the
  merge. The candidates:
  - the thread's face reference no longer exists as picked once `solid.combine` joins the bodies;
  - the bore resize (B9's named resize) targets the wrong body;
  - the `keep_tools` body sits in the way.
- Fix it in the converter.
- Then check whether `f2sc-test-join-touching-body` (T28) needs a public thread to show the case.
  If it does, write a FUSION-TEST-CASES row for it (T30+).

**Done when.**
- The thread rebuilds, and the part's checks and final shape pass.
- `bench.py` is the same or better.

**Code area:** thread face selection and the merge step of `join_absorbs_touching_body`.

## Task 3 `mirror-merge`: ISSUES B17

**Problem.**
- Read ISSUES B17. A part's feature Mirror in the second private assembly now gets past its seed
  thread, then stops at "N mirrored pieces for 1 new Fusion bodies (some copies join a body)".
- Fusion makes one new body from the mirrored copies. The converter rebuilds several pieces,
  because `extrude_boxes`' loop groups count a seed's hole loops as separate pieces.

**Do.**
- Count pieces with the profile nesting rules now in `profile_picks` (B8/B15: holes nested in a
  listed loop are holes, not pieces).
- When Fusion makes fewer new bodies than there are mirrored pieces, combine the copies that
  Fusion joins (match by the ledger's new-body centres).
- Check against the benchmark mirrors (test_asy Side Panels, `f2sc-test-*` mirrors,
  film_scanner).

**Done when.**
- That Mirror and the features after it rebuild and match, or there is a precise reason why not.
- `bench.py` is the same or better.

**Code area:** the mirror code (`mirror_features_as_bodies` and its helpers) only.

## Task 4 `per-copy-resize`: ISSUES B9 (starts after task 3 is merged; the manager sends its go then)

**Problem.**
- Read ISSUES B9. A pattern copies a thread on a bore smaller than the thread, and SolidCraft
  refuses the patterned offset of the bore ("its surface opens across its seam", the C6 kind).
- The per-copy resize (fill the old bore with a cylinder, then cut the new bore at each copy) was
  tried and not kept, because it exposed B15. B15 is now fixed.

**Do.**
- Re-implement the per-copy resize for patterns and mirrors of a thread whose bore is resized.
- Check it on `f2sc-test-thread-undersize-pattern` (T19), whose 4.0 mm set is exactly this case,
  and on the second private assembly's part.

**Done when.**
- T19 and that part rebuild their patterns instead of importing, and match.
- `bench.py` is the same or better.

**Code area:** the thread resize and its pattern/mirror handling.

## Task 5 `solidcraft-repros`: reduce the SolidCraft refusals to public reproductions

**Problem.** These still fall back to imports in the private assemblies or the benchmarks, and
are SolidCraft's to fix:
- (a) an offset of a face whose surface "opens across its seam" (the C6 kind);
- (b) the boolean `intersect::curve_class::p6` (ISSUES B12);
- (c) `solid.fillet` "no edge at …" after earlier features in the same part;
- (d) the metric tolerance class of modeled threads (ISSUES A15).

**Do.**
- For each, build a minimal public SolidCraft script in `solidcraft-issues/` that reproduces it
  from scratch, as the existing ones do. Use simple geometry; nothing taken from the private
  assemblies (no shapes, numbers or names).
- If (c) turns out to be a converter fault, not SolidCraft's, say so and stop there.
- Draft each report in SOLIDCRAFT-REPORTS.md following its rules.
- **Do not file anything:** filing posts under the user's account.

**Done when.** There is a reproduction or a clear finding for each of (a)–(d), and the report
drafts are written.

**Code area:** `solidcraft-issues/` and SOLIDCRAFT-REPORTS.md only. No converter change.
