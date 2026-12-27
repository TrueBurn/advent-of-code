import { readFileSync } from "node:fs";

function countSquares(text: string, allowRotated: boolean): number {
  const grid = text.trim().split("\n");
  const trees = grid.flatMap((row, r) => [...row.matchAll(/#/g)].map((m) => [r, m.index]));
  const isTree = (r: number, c: number) => grid[r]?.[c] === "#";
  let squares = 0;
  for (const [r1, c1] of trees)
    for (const [r2, c2] of trees) {
      const [dr, dc] = [r2 - r1, c2 - c1];
      // Of a square's four sides, taken in turn, exactly one points right and not up: count it from there.
      if (dc <= 0 || dr < 0 || (dr > 0 && !allowRotated)) continue;
      if (isTree(r1 + dc, c1 - dr) && isTree(r2 + dc, c2 - dr)) squares++;
    }
  return squares;
}

export const part1 = (text: string): number => countSquares(text, false);
export const part2 = (text: string): number => countSquares(text, true);


if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
