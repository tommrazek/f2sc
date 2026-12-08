# Fusion session brief: build T33, T34, T32, T35 (drafted 8 Dec)

To be started by the user when work resumes, alongside the manager's A14 verification.
The user signs in to the Fusion web app in the built-in browser and gives the session access.

## Task

Build four test designs in the user's Fusion account, in Fusion's **Default Project**, exactly as
their rows in [FUSION-TEST-CASES.md](FUSION-TEST-CASES.md) describe. In this order, by what each unblocks:

| Order | Save | Unblocks |
|---|---|---|
| 1 | T33 `f2sc-test-fillet-tangent-chain` | B5/C10: the chain-expanded Fillet recipe (last Phase 1 decoder item) |
| 2 | T34 `f2sc-test-fillet-split-edge` | B5/C10: a Fillet on edges a thread split (C10) |
| 3 | T32 `f2sc-test-listed-circles-outline` | B20 (Phase 2) |
| 4 | T35 `f2sc-test-slot-on-circle` | the A14 region rule as a cadmpeg fork PR |

For each save:
1. Build it as the row says. Where the row leaves a choice open (a dimension, which side, a
   construction detail), pick something simple and write down what you picked.
2. Note anything the row asks you to observe (e.g. T32: which faces Fusion highlights and how many
   vertical edges the disc has; T35: which regions Fusion offers for the cut).
3. Save the design under the row's name.
4. Update its row in FUSION-TEST-CASES.md the way T29–T31 are done: strike the number
   (`~~T33~~`), and replace "(not built yet)" with "(built <date> in Fusion's Default Project,
   created by me with AI assistance. <what was actually built, with every dimension and choice>)".
   Put the observations in the same row.

## Rules

- **Do not export.** The user exports saves to `benchmarks/` by hand on their own schedule; leave
  the saves in Fusion. Do not ask for or plan around exports.
- Only these four designs. Don't change, rename or delete any other design in the account,
  and don't touch account settings.
- Invented geometry only. Nothing from the private assemblies (`~/f2sc/private/`): no names,
  dimensions or shapes from them in the designs or the text.
- If a row can't be built as written (Fusion refuses a step, or the row is ambiguous in a way
  that changes what it settles), stop on that save, write down what happened, and go on to the
  next one. Don't redesign the test.
- If the Fusion session expires or asks for a sign-in, stop and ask the user; never enter credentials.
- No heavy local jobs; this session only needs the browser and the repo.

## Where to commit

Work on your own f2sc branch; commit only FUSION-TEST-CASES.md (and this brief's status line
below, if useful). Don't merge to main: the manager merges.

## Report

When all four are done (or blocked), SendMessage the final report to the manager session
`local_73d055e7-689a-462c-bae1-b83bdd4bba17`: for each save, built or blocked, the exact design
name in Fusion, what was chosen where the row left room, the observations, and the branch and
commit with the updated rows. Tell the user the saves are ready to export.
