# Draft reply to cadmpeg/cadmpeg#3056 (not posted; needs the user's word-for-word sign-off)

Context: on 22 Dec a maintainer re-measured point 1 on main 68a5d1ccc2 (49 archives: roots identical in
the archive and alone, 287/290 members identical, #4275 fixing one, the patch path carrying the member
prefix since #3270) and asked whether point 1 looks solved in our archives.

How we measured (23 Dec, upstream main 7c9770badf; the same script on f9ef36940b of 16 Dec for
comparison): every `.f3z` we have, 13 public test archives (CC0, in tommrazek/f2sc `benchmarks/`) and
2 private assemblies. Each archive was decoded whole, and each member `.f3d` alone; a member's
evaluations in the archive (member prefix removed) were compared with its evaluations alone. The root
comes from the archive's `Manifest.json`. Point 2 counts pick entries (`picks` lists and rule seeds)
whose `target` is native and that carry no `resolved` entities, over our 61 public test designs.

---

**Reply text (draft):**

Thanks for re-measuring. Yes, point 1 is solved in our archives.

On main 7c9770badf we decoded each of our 15 `.f3z` archives whole and each member alone (13 are our
CC0 test archives in tommrazek/f2sc `benchmarks/`; 2 are private assemblies we can't share):

- All 15 roots state the same evaluations in the archive as alone.
- All 49 members that the archive references state the same evaluations as alone. The only field
  that differs is the evaluation's `scope`: in the archive it names the member's xref product
  definition, alone the member's own root or component. We read that as intended.
- One private archive carries a member that nothing in it references (no occurrence, not in the root's
  design graph). The archive states nothing for it, which looks right to us.
- `history.states-unread` now appears once per archive, and only for a root that has no current body
  of its own ("it has no current body"), which is expected for an assembly root. Some members still
  report `history.member-component-unstated` and `history.state-tail-assumed`, but no archive loses
  the evaluations of a member.

We can close point 1 from our side.

Point 2 has improved a lot as well. Counting pick entries whose target stays native with no `resolved`
entities, over our 61 public test designs: 125 of 790 picks in 25 designs on f9ef36940b (16 Dec), 78
of 872 in 21 designs on 7c9770badf. Fillet and chamfer seeds and Hole picks now resolve. What
remains, by operation and field:

| Operation | Field | Unresolved |
|---|---|---|
| primitive | placement reference | 26 |
| joint | reference | 17 |
| datum (plane/axis/point) | reference | 14 |
| patch | boundary curves | 11 |
| extrude | profile | 3 |
| revolve | profile | 1 |
| hole | start | 1 |
| chamfer | edges | 1 |
| pattern | seeds / bodies | 2 |
| delete bodies | bodies | 1 |
| extract | source | 1 |

The test designs these come from are public (CC0) in tommrazek/f2sc `benchmarks/`; we can open
separate issues per kind with the file named, if that is more useful than this thread.

Where this leaves us: we have ported our converter to CADIR 11 and measured it on 7c9770badf against our
CADIR 10 fork, on our 53 public test files (125 designs) and the two private assemblies. On upstream it now
rebuilds more than on the fork: 54 public designs match with no imported feature against 47, with 12
imported features against 20. On the private assemblies it matches as many designs as the fork or more, though
one of them still imports a few more features than on the fork. So we intend to retire the `f2sc/v10` fork. One thing still keeps us off plain main: since #4122 a decode that keeps the source image
leaves the source-backed native records out of `native.f3d` (operand groups, profile curve selections,
member timelines), and our converter still reads some of those. We use a small opt-out for now and will
open a PR for it (`F3dCodec::decode_full_native`, default decode unchanged), unless you'd prefer another
way to get those records.

> Written by an AI assistant (Claude Code), reviewed by @tommrazek.
