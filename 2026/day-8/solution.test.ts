import assert from "node:assert/strict";
import { test } from "node:test";
import { part1, part2 } from "./solution.ts";

test("part 1", () => assert.equal(part1("Seed: abcde\nPassword start: 60\nPassword length: 8\n"), "dceacbed"));
test("part 2", () => assert.equal(part2("Seed: abcde\nPassword start: 60\nPassword length: 8\n"), "edebcaac"));
