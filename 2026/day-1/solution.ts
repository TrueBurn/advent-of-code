import { readFileSync } from "node:fs";

/** IDs ordered from most to least common. */
function idsByFrequency(text: string): number[] {
  const counts = new Map<number, number>();
  for (const id of text.trim().split(/\s+/).map(Number)) counts.set(id, (counts.get(id) ?? 0) + 1);
  return [...counts].sort((a, b) => b[1] - a[1]).map(([id]) => id);
}

export function part1(text: string): number {
  const [a, b, c] = idsByFrequency(text);
  return a * b * c;
}

export function part2(text: string): number {
  const [a, b, c] = idsByFrequency(text).reverse();
  return a * b * c;
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
