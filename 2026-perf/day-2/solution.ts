import { readFileSync, writeFileSync } from "node:fs";

const COLORS = "roygbv";

export function part1(text: string): number {
  let at = 0;
  let total = 0;
  for (const color of text.trim()) {
    const next = COLORS.indexOf(color);
    total += (next - at + 6) % 6 || 6; // same color means a full lap
    at = next;
  }
  return total;
}

export function part2(text: string): number {
  const left = [...COLORS].map((color) => text.split(color).length - 1);
  let at = 0;
  let total = 0;
  while (left.some((n) => n > 0)) {
    let distance = 6;
    while (!left[(at + distance) % 6]) distance--;
    at = (at + distance) % 6;
    left[at]--;
    total += distance;
  }
  return total;
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
