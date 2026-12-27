import { readFileSync, writeFileSync } from "node:fs";

/** Number of squares with a tree on every corner. */
function countSquares(text: string, allowRotated: boolean): number {
  const rows = text.trim().split("\n");
  // Empty cells around the grid, as many as the longest side: no corner to check can be further out.
  const pad = Math.max(rows.length, rows[0].length);
  const width = pad + rows[0].length + pad;
  const isTree = new Uint8Array(width * (rows.length + pad));
  const trees: number[] = [];
  rows.forEach((row, r) => {
    for (let c = row.indexOf("#"); c >= 0; c = row.indexOf("#", c + 1)) trees.push(r * width + pad + c);
  });
  for (const tree of trees) isTree[tree] = 1;
  const columns = trees.map((tree) => tree % width);
  let squares = 0;
  // Of a square's four sides, taken in turn, exactly one points right and not up: count it from there.
  for (let i = 0; i < trees.length; i++) {
    const rowEnd = trees[i] - columns[i] + width;
    for (let j = i + 1; j < trees.length; j++) {
      if (!allowRotated && trees[j] >= rowEnd) break;
      const dc = columns[j] - columns[i];
      if (dc <= 0) continue;
      // The other two corners are dc rows down and dr columns to the left of these.
      const dr = (trees[j] - trees[i] - dc) / width;
      const corner = dc * width - dr;
      if (isTree[trees[i] + corner] && isTree[trees[j] + corner]) squares++;
    }
  }
  return squares;
}

export const part1 = (text: string): number => countSquares(text, false);
export const part2 = (text: string): number => countSquares(text, true);

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
