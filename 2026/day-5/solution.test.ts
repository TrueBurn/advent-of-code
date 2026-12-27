import assert from "node:assert/strict";
import { test } from "node:test";
import { part1, part2, press } from "./solution.ts";

test("buttons", () => {
  const cases: [string, number, number][] = [
    ["[3]", 0, 3], ["[3]", 3, 33], ["[*11]", 0, 0], ["[*11]", 123, 1353], ["[/7]", 118, 16], ["[/7]", 16, 2],
    ["[1->8]", 101, 808], ["[0->8]", 0, 8], ["[oct]", 123, 173], ["[oct]", 173, 255],
    ["[bksp]", 26, 2], ["[bksp]", 2, 0], ["[bksp]", 0, 0],
  ];
  for (const [button, before, after] of cases) assert.equal(press(button, before), after, `${button} on ${before}`);
});
test("part 1", () => assert.equal(part1("[9] [*9] [/2] [1->9] [oct] [bksp]"), 4268));
test("part 2", () => assert.equal(part2("[9] [*9] [/2] [1->9] [oct] [bksp]"), 35332647));
