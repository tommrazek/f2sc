# Handover: where things stand (29 Nov 2026, late evening)

Start here to pick up any open work. It says what is current, what is open and where its
evidence is, and the rules the work follows. Everything it links is in this repository unless
it says *local only*.

Read in this order: this file → [README.md](README.md) §1 (set-up), §4 (cadmpeg build), §5
(benchmark and regression checks) → the document an item below links to.

## 1. Current state

**This repository.** `main` on `github.com/tommrazek/f2sc` (public), everything committed and
pushed. Python 3.10+, standard library only. `setup.sh` sets up a machine in one step (README §1.0);
it was used on the user's Mac on 29 Nov.

**cadmpeg.** The decoder (`bin/f3d2sc-decode`, built from `decoder/`) compiles against the cadmpeg
clone beside this repository (`../cadmpeg`, the user's `~/cadmpeg`). Several builds exist:

| Build | cadmpeg commit | What it holds | Where |
|---|---|---|---|
| Benchmark baseline of 28/29 Nov | `7099c20bcf` | upstream main `947b64ff50` + open PRs #2260, #2467, #2468, #2479 + PR 18 | fork branch `f2sc/prerelease`; local branch `f2sc/integration` before 29 Nov evening |
| Without PR 18 | `9388aa7ee2` | the same minus PR 18 | fork branch `f2sc/integration` (`setup.sh` default, `--cadmpeg mine`) |
| Local decoder until 1 Dec | `3d0fcf7df1` | `7099c20bcf` + PR A + PR B (cherry-picked) | *local only*: `~/cadmpeg` branch `f2sc/integration`; kept as `bin/f3d2sc-decode.3d0fcf7df1` |
| **f2sc's cadmpeg fork (7 Dec, official)** | `a1d303e765` | fork branch `f2sc/v10` (8 Dec: + fork PR #1, circular-pattern seed-member list, on `a409318242`; + fork PRs #2 and #3, C9 Extrude profiles from an earlier feature's faces; backup `bin/f3d2sc-decode.18813512dd`) = our 30 Nov line (`4a0f2ca45e`, tag `f2sc-v10-2026-11-30`) with upstream merged up to `d82a00aaba` (#2725), tag `f2sc-v10-2026-12-07`; installed as `bin/f3d2sc-decode` (backup `bin/f3d2sc-decode.4a0f2ca45e`) | Upstream #2781/#2787 (3 Dec) removed the CADIR v10 design model the converter reads, and v11 does not yet state per-feature states for `.f3z` archives or resolved selections (issue #3056; V11-PORT.md on the v11-port branch). With the user's decision of 7 Dec, f2sc maintains this v10 line itself; decoder changes go as PRs to `f2sc/v10` (MANAGER.md). `d82a00aaba` is the newest upstream commit that works: identical to `4a0f` on decode_diff, bench and both private assemblies; the next, #2703, deletes the joint arena `joints.py` reads. `setup.sh`'s default |
| **Current local decoder (1 Dec)** | `4a0f2ca45e` | upstream `257d7817d4` (30 Nov, with #2648/#2669) + #2260, #2467, #2468, #2479, PR 18, PR A, PR B | `~/cadmpeg` branch `f2sc/integration-2`, also on the fork (1 Dec; `setup.sh`'s default since then); installed as `bin/f3d2sc-decode`. With it the converter reads the loops region form, typed picks (B3) and #2513's consumed bodies; on both private assemblies it is as good as the old one or better. A decoder on newer upstream needs `joints.py` to read the v11 joints first (#2703 deleted the old joint arena) |

So a machine set up with `setup.sh` today lacks PR A and PR B: its conversions still hide a
linked sub-assembly whose parts the root hides (ISSUES A16) and misplace features of a component
edited after a later one (A17). Pushing them to the fork needs the user's sign-off.

The benchmark (`bench.py`, all `benchmarks/`) gives byte-identical scripts and an identical
summary on every build in the table, run with SolidCraft 0.50.0 (the runs of 28–29 Nov). The
README's section 8 table is older (25–26 Nov, SolidCraft 0.40.1/0.49.1, decoder `fd3cdb8c49` + PR 11); for a current baseline run `bench.py` yourself.

**SolidCraft.** Default from 7 Dec: 0.57.0 (`~/opt/sc57/solidcraft-cli-0.57.0-linux-x86_64/solidcraft-cli`).
Also here and still usable: 0.40.1, 0.49.1, 0.50.0 (`~/opt/...`); the user's Mac ran 0.50.0.
Scripts target the version of the CLI they are checked with (`--solidcraft`, README §3).

**Scheduled (local only).** A one-off task `cadmpeg-pr-check-pr18` (29 Nov, 22:05, in the user's
Claude app) reports on the four open PRs and opens PR 18 only if #2479 has merged and every check
passes. It pushes nothing else and posts no replies.

## 2. Working rules

These come from the user and hold for any agent working here.

- **Ask first** before pushing to the cadmpeg fork, opening or updating a PR, posting a comment or
  review reply, filing a SolidCraft issue, or downloading anything. The user ticks every DCO
  sign-off. Force-push only to an existing PR's branch, and only with approval. Commits and
  pushes to this repository's `main` are fine; never rewrite its history, never change any
  repository's visibility.
- **Rules must hold for every file.** A decoding or conversion rule is only derived when it fits
  every file we have; one that fits some and not others means something is misunderstood. Check
  a new rule across the corpus and the benchmarks (count the cases, as ISSUES A12, A16, A17 do).
- **Every change is measured.** `bench.py` must give the same summary, and scripts byte-identical
  or differing only as the change intends; `decode_diff.py` must report 0 regressions after a
  decoder change (README §5). Say so in the commit message.
- **Private designs stay private.** Some designs the user tests with must never enter this
  repository, cadmpeg, PR texts, commit messages or the corpus: not the file, not anything
  derived from it (IR dumps, reproductions, part or design names, numbers). Issues found on them
  are written up in generic terms ("a private test assembly"), as ISSUES A1–A19 are. The
  `private/` folder is git-ignored and local only. `chaser_fluidic` was removed from the
  repository on 16 Nov for the same reason; its old evidence stays as a record.
- **Fusion saves.** New evidence comes from small controlled designs the user builds in Fusion
  (CC0, then exported to `benchmarks/`). Keep [FUSION-TEST-CASES.md](FUSION-TEST-CASES.md)
  current: add a row whenever a question cannot be settled from the files we have; strike it out
  when the save exists. Do no Fusion work while the user is away.
- **PR provenance.** Saves the user made themselves (e.g. `fdi_mount`) are theirs; for a save
  built with AI assistance the provenance text adds "created by me with AI assistance".
- **Commit messages** end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`; PR
  bodies end with `🤖 Generated with [Claude Code](https://claude.com/claude-code)`; no
  `Signed-off-by` trailer.

## 3. Open issues

Most pressing first. "ISSUES Xn" is a row of [ISSUES.md](ISSUES.md).

### Converter (this repository)

| Item | What | Evidence / start |
|---|---|---|
| ISSUES B2, B13, B14, B3 (next) | **B2 is blocked by B13 and B14; work in this order.** (1) B13: two-sided extrudes with opposite signs and a draft are built as two extrudes from the profile plane, but where D3 says slab the solid must stay off the plane; the taper itself may be wrong too. No save needed: the T1/T3/T6/T7/T9 saves are in `benchmarks/`. (2) B14: revolve-stale's `revolve_region_from_initial_loop` rule is wrong once ids match. Either take save T26, or keep the inference only when its volume matches the final body. (3) B3's short-term guard: done 30 Nov (a gap when the profile-id rule has only one id); with B2 applied, check that it fires only where B3 says. (4) Apply B2 (helper spelled out in ISSUES B2). `bench.py` must then differ only in `f2sc-test-two-sided-signs/-more/-rest` and `f2sc-test-revolve-stale`, all matching. To reproduce the failures, apply B2 first. | ISSUES B2, B13, B14, B3 |
| ISSUES B1–B15 | A second private assembly (29 Nov evening, local copy in `private/assembly-b/`). The Mac's `cadmpeg_model` build failures are A11 again (B1: the Mac's checkout predates `b0545a2`; `git pull`). **Fixed 29 Nov:** B4, B6, the B11 notes. **Fixed 30 Nov:** B5 (a freeze tail that missed features without ledger data), B7 (CoordinateSystem and Position make no geometry), B8 (nested loops in one profile list are holes; also fixes A18), B3 guarded. B9 partly: the bore resize is named and patterned with the thread; on the private part SolidCraft refuses the patterned offset, so it still imports, and resizing each copy exposes B15. Still open: B2 (blocked, row above), B10 (re-diagnosed: a Join that takes in a body it touches; T28 (and T21 for the trimmed boundary); may be upstream #2513), B11 (cadmpeg), B12 (SolidCraft), B15 (new: whether a loop listed alone keeps its nested loops; T27). Verification and how it was run: ISSUES, "Verification of the 30 Nov fixes". Upstream cadmpeg #2648 may state region holes itself (re-check B8 after a rebuild). | ISSUES B1–B15 |
| ISSUES A18 | **Fixed 30 Nov** by B8 (the first private assembly): the component's cut took the whole disc instead of the ring. The run exits 0. | ISSUES A18 |
| ISSUES A15 | Modeled metric threads miss Fusion's tolerance-class shift (a small volume gap on a threaded part). SolidCraft limit. | ISSUES A15; TODO "Thread tolerance class" |
| ISSUES D5, D6 | Face extrude over several bodies (0.05 % short); several new bodies named in SolidCraft's order, not Fusion's. | ISSUES D5, D6 |
| ISSUES D3 | Thin extrudes are not mapped (SolidCraft has `thin`); waits on cadmpeg decoding the wall. | ISSUES D3 |
| ISSUES F6 | Final-shape reference of threaded bodies closes into too much volume (cadmpeg's fitted thread surfaces); reported as not judged. | ISSUES F6 |
| TODO.md | Smaller and longer-term items (fidelity, assemblies, configurations, tooling). | [TODO.md](TODO.md) |
| SIMPLIFY.md | The plan to move every converter workaround of a cadmpeg gap into cadmpeg, with its status. | [SIMPLIFY.md](SIMPLIFY.md) |

### cadmpeg pull requests

Status table, texts and next steps: [CADMPEG-PRS.md](CADMPEG-PRS.md) (Status, top). In short
(30 Nov, morning): #2260, #2467, #2468 and #2479 are open, CI green, with no review since 29 Nov.
All four were rebased on upstream `9f2a3d66fd` and force-pushed with the user's sign-off on
30 Nov, after conflicts in the corpus manifest and the integration-test list; all are mergeable,
with CI to re-run. PR 18 waits for #2479. PR A and
PR B are local branches whose saves (T13, T14) are built and wait for export, then sign-off.
CADMPEG-PRS.md's **Pipeline** lists every f2sc finding that should become a cadmpeg PR, with its
save and the upstream changes that may already cover it. Upstream's 78 newer commits (#2648 profile
region nesting, #2658/#2560 feature operands, #2645 and #2621 field forms, #2513 join-consumed
bodies) have not been built or measured against the converter yet.

### cadmpeg topics without a branch yet

| Item | What | Evidence |
|---|---|---|
| ISSUES A12 (second half) | Which linked design a Component Insert or Screw feature inserts: the role GUID in its placement carrier. The converter reads it for rolled-back features; cadmpeg should bind it. | ISSUES A12 |
| ISSUES A1, A2, A9 | Screw-feature occurrences, insert poses from component paths, inserts bound by display pose: converter inferences that belong in cadmpeg. | ISSUES A1, A2, A9; SIMPLIFY.md §A |
| ISSUES D4 | Surface Patch boundary as an edge selection. | ISSUES D4 |
| ISSUES D11 | Library-screw carriers with a two-element path and a property block. | ISSUES D11 |
| ISSUES C8–C11, DR-327/338/340 | Older open format questions and the saves that would settle them. | ISSUES C8–C11; [CONTRIBUTIONS.md](CONTRIBUTIONS.md) |
| DR-151 | A copied feature scope whose body belongs to another component; PR B may need an exception. | CADMPEG-PRS.md (PR B) |

### SolidCraft (upstream reports, not filed)

Issues 1, 3, 5, 6 (README §9; reproductions in `solidcraft-issues/`) and the metric tolerance
class (ISSUES A15). Drafts and the reporting rules: [SOLIDCRAFT-REPORTS.md](SOLIDCRAFT-REPORTS.md).
Filing posts under the user's account, so it waits for their go-ahead.

### Fusion saves wanted

T13 and T14 (for PR A and PR B) and the older questions at the end of
[FUSION-TEST-CASES.md](FUSION-TEST-CASES.md).

## 4. Documents

| File | What it holds |
|---|---|
| [MANAGER.md](MANAGER.md) | The manager session: who merges into `main`, who tracks cadmpeg PRs, its task list and the gate for the next wave of agents |
| [README.md](README.md) | Set-up, usage, how it works, benchmark results, SolidCraft issues |
| [ISSUES.md](ISSUES.md) | Every issue found on the benchmark and test designs, where it lies, how it was handled |
| [CADMPEG-PRS.md](CADMPEG-PRS.md) | cadmpeg PR status, texts, and drafts not yet opened |
| [CONTRIBUTIONS.md](CONTRIBUTIONS.md) | cadmpeg branch layout and the open cadmpeg format questions with evidence |
| [FUSION-TEST-CASES.md](FUSION-TEST-CASES.md) | Fusion saves still wanted, and the ones made |
| [SIMPLIFY.md](SIMPLIFY.md) | Plan: f2sc as the last step only; where each workaround goes |
| [SOLIDCRAFT-REPORTS.md](SOLIDCRAFT-REPORTS.md) | SolidCraft issue reports, drafted, not filed |
| [TODO.md](TODO.md) | Smaller and longer-term open items |
| [CHECKLIST.md](CHECKLIST.md) | The working checklist of 28 Nov (closed record; current state is here) |
| `solidcraft-issues/` | Minimal SolidCraft reproductions |
| `private/` | *Local only*, git-ignored: benchmark snapshots, drafted replies |

## 5. Verifying a change

1. Converter change: `python3 bench.py OUT --sc CLI` before and after; compare `OUT/summary.md`
   and the scripts (`cmp` each `*.solidcraft.json`). Use the same SolidCraft version for both.
2. cadmpeg change: in the cadmpeg worktree, `cargo test -p cadmpeg-codec-f3d`,
   `cargo test -p cadmpeg --test integration corpus_`, `cargo test -p cadmpeg-layout-tables`,
   `cargo clippy -p cadmpeg-codec-f3d --all-targets -- -D warnings`, `cargo fmt --check`,
   `python3 scripts/check-rust-policy.py`, `python3 scripts/check-doc-anchors.py`,
   `python3 scripts/preflight.py --no-fetch`. Unset `CARGO_TARGET_DIR` or point it at
   `~/cadmpeg/target`; a cold build needs about 20 GB of disk.
3. Then rebuild the decoder here and run `decode_diff.py` and the benchmark (README §5).
