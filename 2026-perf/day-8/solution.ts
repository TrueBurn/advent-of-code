import { readFileSync, writeFileSync } from "node:fs";

/** Letter at 1-based position `at` of the extended string, found by walking back through the copies. */
function letterAt(seed: string, at: number): string {
  while (at > seed.length) {
    // Step n appends n letters after the first n(n-1)/2 appended ones.
    let n = Math.floor(Math.sqrt(2 * (at - seed.length)));
    while ((n * (n + 1)) / 2 < at - seed.length) n++;
    while ((n * (n - 1)) / 2 >= at - seed.length) n--;
    const k = at - seed.length - (n * (n - 1)) / 2;
    at = 2 * n - k; // reversed copy of positions n..2n-1
  }
  return seed[at - 1];
}

function password(text: string, shift: number): string {
  const [seed, start, length] = text.trim().split("\n").map((line) => line.split(": ")[1]);
  return Array.from({ length: Number(length) }, (_, i) => letterAt(seed, Number(start) + shift + i)).join("");
}

export const part1 = (text: string): string => password(text, 0);
export const part2 = (text: string): string => password(text, 1e14);

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
