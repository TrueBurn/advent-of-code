import assert from "node:assert/strict";
import { test } from "node:test";
import { deduce, part1, part2 } from "./solution.ts";

const example = `A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
`;

test("part 1", () => assert.equal(part1(example), "10185,13797"));
// Part 2 has no example, so check the elimination on part 1's example and on a small made-up system.
test("part 2 (own cases)", () => {
  assert.deepEqual(deduce(example, "SHOVEL"), [10185, 13797]);
  // Neither A nor D can be known, yet X = M + 5,-7.
  const indirect = "M is at 10,20\nM is between B and D\nB is -5,+7 from A\nE is +5,-7 from D\nX is between A and E\n";
  assert.equal(part2(indirect), "15,13");
  assert.throws(() => part2(indirect.replace("M is at 10,20\n", "")), /cannot be determined/);
});
