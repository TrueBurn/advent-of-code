import { readFileSync } from "node:fs";

type Graph = Map<number, Set<number>>;

function parse(text: string): Graph {
  const graph: Graph = new Map();
  const link = (a: number, b: number) => (graph.get(a) ?? graph.set(a, new Set()).get(a)!).add(b);
  for (const line of text.trim().split("\n")) {
    const [from, ...to] = line.split(/[-,]/).map(Number);
    for (const t of to) {
      link(from, t);
      link(t, from);
    }
  }
  return graph;
}

function distances(graph: Graph, start: number): Map<number, number> {
  const dist = new Map([[start, 0]]);
  // A Map iterates over entries added during the loop, so it doubles as the BFS queue.
  for (const [node, d] of dist) for (const n of graph.get(node)!) if (!dist.has(n)) dist.set(n, d + 1);
  return dist;
}

/** Lay the lights out on the grid: distances to two adjacent corners fix the row and column. */
export function layout(text: string): number[][] {
  const graph = parse(text);
  const last = Math.sqrt(graph.size) - 1;
  const corners = [...graph.keys()].filter((n) => graph.get(n)!.size === 2);
  const fromA = distances(graph, corners[0]);
  const fromB = distances(graph, corners.find((c) => fromA.get(c) === last)!);
  const grid: number[][] = Array.from({ length: last + 1 }, () => []);
  for (const [id, a] of fromA) {
    const b = fromB.get(id)!;
    grid[(a + b - last) / 2][(a - b + last) / 2] = id;
  }
  return grid;
}

export function part1(text: string): number {
  const grid = layout(text);
  const middle = (grid.length - 1) / 2;
  return grid[middle][middle];
}

/** Coordinates of light `target`, given where lights 1, 2 and 3 go. */
export function locate(text: string, anchors: number[][], target: number): string {
  const grid = layout(text);
  const position = (id: number) => {
    const r = grid.findIndex((row) => row.includes(id));
    return [r, grid[r].indexOf(id)];
  };
  const [r1, c1] = position(1);
  const [u, v, w] = [2, 3, target].map(position).map(([r, c]) => [r - r1, c - c1]);
  // Write the target as light 1 + a * (2 - 1) + b * (3 - 1); that holds in any orientation.
  const det = u[0] * v[1] - u[1] * v[0];
  if (det === 0) throw new Error("lights 1, 2 and 3 are on one line");
  const a = (w[0] * v[1] - w[1] * v[0]) / det;
  const b = (u[0] * w[1] - u[1] * w[0]) / det;
  const [p1, p2, p3] = anchors;
  return [0, 1].map((i) => Math.round(p1[i] + a * (p2[i] - p1[i]) + b * (p3[i] - p1[i]))).join(",");
}

export function part2(text: string): string {
  return locate(text, [[47, 30], [29, 59], [56, 35]], 2026);
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
