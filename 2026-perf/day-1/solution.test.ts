import assert from "node:assert/strict";
import { test } from "node:test";
import { part1, part2 } from "./solution.ts";

const example = "57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76".replaceAll(" ", "\n");

test("part 1", () => assert.equal(part1(example), 186276));
test("part 2", () => assert.equal(part2(example), 193050));
