import assert from "node:assert/strict";
import { test } from "node:test";
import { part1, part2, repairFully, repairLocally } from "./solution.ts";

const boards = [
  `...#..
......
F...F.
L..7..
......
...#..
`,
  `F..#..
......
F...F.
L..7..
......
...#..
`,
  `F.7#..
......
F...F.
L..7..
......
...#..
`,
  `F-7#..
......
F...F.
L..7..
......
...#..
`,
  `F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
`,
  `F-7
|#|
L-J
`,
  `..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
`,
  `F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
`,
];
const repaired = [
  `F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
`,
  `F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
`,
  `F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
`,
];

test("part 1", () => {
  assert.equal(boards.length, 8);
  assert.equal(repairLocally(boards[0]), boards[4]);
  assert.equal(part1(boards[0]), 290521);
  assert.equal(part1(boards[5]), 50104);
  assert.equal(repairLocally(boards[6]), boards[7]);
  assert.equal(part1(boards[6]), 1853455);
});
test("part 2", () => {
  assert.equal(repairFully(boards[0]), repaired[1]);
  assert.equal(part2(boards[0]), 662985);
  assert.equal(repairFully(boards[6]), repaired[2]);
  assert.equal(part2(boards[6]), 2663193);
});
