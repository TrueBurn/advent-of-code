import { readFileSync } from "node:fs";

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
  const lines = text.trim().split("\n").map((line) => line.split(" is "));
  const names = [...new Set(text.match(/\b[A-Z]+\b/g))].filter((name) => name !== target);
  names.push(target); // last, so its row ends up holding only constants if it is determined
  const column = new Map(names.map((name, i) => [name, i]));
  const n = names.length;
  // Row layout: one coefficient per location, then the x and y constants.
  const rows = lines.map(([name, rule]) => {
    const row = new Float64Array(n + 2);
    row[column.get(name)!] = 1;
    const others = rule.match(/\b[A-Z]+\b/g) ?? [];
    for (const other of others) row[column.get(other)!] -= 1 / others.length;
    if (!rule.startsWith("between")) row.set(rule.match(/[+-]?\d+/g)!.map(Number), n);
    return row;
  });
  let done = 0;
  for (let c = 0; c < n && done < rows.length; c++) {
    let pivot = done;
    for (let r = done; r < rows.length; r++) if (Math.abs(rows[r][c]) > Math.abs(rows[pivot][c])) pivot = r;
    if (Math.abs(rows[pivot][c]) < 1e-9) continue;
    [rows[done], rows[pivot]] = [rows[pivot], rows[done]];
    const lead = rows[done++];
    if (c === n - 1) return [n, n + 1].map((i) => Math.round((2 * lead[i]) / lead[c]) / 2) as Point;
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
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
