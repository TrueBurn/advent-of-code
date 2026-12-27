import assert from "node:assert/strict";
import { test } from "node:test";
import { locate, part1 } from "./solution.ts";

const example = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3\n";

test("part 1", () => assert.equal(part1(example), 6));
test("part 2", () => assert.equal(locate(example, [[11, 20], [10, 22], [12, 20]], 7), "12,22"));
