import { readFileSync, writeFileSync } from "node:fs";

type Point = [x: number, y: number];

export function locator(text: string): (name: string) => Point {
  const rules = new Map(text.trim().split("\n").map((line) => line.split(" is ") as [string, string]));
  const known = new Map<string, Point>();
  const solve = (rule: string): Point => {
    if (rule.startsWith("at ")) return rule.slice(3).split(",").map(Number) as Point;
    if (rule.startsWith("between ")) {
      const [a, b] = rule.slice(8).split(" and ").map(locate);
      return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    }
    const [offset, base] = rule.split(" from ");
    const [dx, dy] = offset.split(",").map(Number);
    const [x, y] = locate(base);
    return [x + dx, y + dy];
  };
  const locate = (name: string): Point => {
    if (!known.has(name)) known.set(name, solve(rules.get(name)!));
    return known.get(name)!;
  };
  return locate;
}

export function part1(text: string): string {
  return locator(text)("SHOVEL").join(",");
}

/**
 * Some locations are never given directly but still follow from the rules taken together, so treat
 * every line as a linear equation over all locations and reduce the whole system.
 */
export function deduce(text: string, target: string): Point {
  // Locations a fixed offset apart form a group, which needs only one column. The group of `origin` holds every
  // location that is given directly.
  const origin = "";
  const parent = new Map<string, [name: string, dx: number, dy: number]>();
  /** The root of the group of a name, and the offset from that root. */
  const find = (name: string): [root: string, dx: number, dy: number] => {
    const link = parent.get(name);
    if (!link) return [name, 0, 0];
    const [root, dx, dy] = find(link[0]);
    link[0] = root;
    link[1] += dx;
    link[2] += dy;
    return [root, link[1], link[2]];
  };
  const middles: string[][] = [];
  for (const line of text.trim().split("\n")) {
    const words = line.split(" ");
    if (words[2] === "between") {
      middles.push([words[0], words[3], words[5]]);
      continue;
    }
    const isGiven = words[2] === "at";
    const [x, y] = words[isGiven ? 3 : 2].split(",").map(Number);
    const [a, ax, ay] = find(words[0]);
    const [b, bx, by] = find(isGiven ? origin : words[4]);
    if (a !== b) parent.set(a, [b, bx + x - ax, by + y - ay]);
  }
  const [targetRoot, targetX, targetY] = find(target);
  const [knownRoot, knownX, knownY] = find(origin);
  if (targetRoot === knownRoot) return [targetX - knownX, targetY - knownY];

  const roots = new Set(middles.flat().map((name) => find(name)[0]));
  roots.delete(knownRoot);
  roots.delete(targetRoot);
  roots.add(targetRoot); // last, so its row ends up holding only constants if it is determined
  const column = new Map([...roots].map((root, i) => [root, i]));
  const n = roots.size;
  // Row layout: one coefficient per group, then the x and y constants.
  const rows = middles.map((names) => {
    const row = new Float64Array(n + 2);
    names.forEach((name, i) => {
      const weight = i ? -0.5 : 1;
      const [root, dx, dy] = find(name);
      if (root !== knownRoot) row[column.get(root)!] += weight;
      row[n] -= weight * (root === knownRoot ? dx - knownX : dx);
      row[n + 1] -= weight * (root === knownRoot ? dy - knownY : dy);
    });
    return row;
  });
  let done = 0;
  for (let c = 0; c < n && done < rows.length; c++) {
    let pivot = done;
    for (let r = done; r < rows.length; r++) if (Math.abs(rows[r][c]) > Math.abs(rows[pivot][c])) pivot = r;
    if (Math.abs(rows[pivot][c]) < 1e-9) continue;
    [rows[done], rows[pivot]] = [rows[pivot], rows[done]];
    const lead = rows[done++];
    if (c === n - 1) {
      const [x, y] = [n, n + 1].map((i) => Math.round((2 * lead[i]) / lead[c]) / 2);
      return [x + targetX, y + targetY];
    }
    for (let r = done; r < rows.length; r++) {
      const factor = rows[r][c] / lead[c];
      if (factor) for (let i = c; i < n + 2; i++) rows[r][i] -= factor * lead[i];
    }
  }
  throw new Error(`${target} cannot be determined`);
}

// Part 2 has no worked example in the puzzle text; the tests use the part 1 example and a made-up system.
export function part2(text: string): string {
  return deduce(text, "X").join(",");
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
