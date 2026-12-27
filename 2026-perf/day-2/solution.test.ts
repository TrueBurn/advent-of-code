import assert from "node:assert/strict";
import { test } from "node:test";
import { part1, part2 } from "./solution.ts";

test("part 1", () => {
  assert.equal(part1("obbvb"), 16);
  assert.equal(part1("roygbv"), 11);
  assert.equal(part1("vbgyor"), 30);
  assert.equal(part1("vvvvvv"), 35);
});
test("part 2", () => {
  assert.equal(part2("rybryb"), 32);
  assert.equal(part2("vrvbvg"), 33);
  assert.equal(part2("groovyyoyo"), 55);
  assert.equal(part2("roygbvroygbvroygbv"), 103);
});
