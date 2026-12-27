import { readFileSync, writeFileSync } from "node:fs";

/** Per light, the lights it is connected to. */
function parse(text: string): number[][] {
  const graph: number[][] = [];
  const link = (a: number, b: number) => {
    const links = (graph[a] ??= []);
    if (!links.includes(b)) links.push(b);
  };
  let from = 0;
  let id = 0;
  for (let i = 0; i < text.length; i++) {
    const char = text[i];
    if (char >= "0" && char <= "9") id = 10 * id + Number(char);
    else {
      if (char === "-") from = id;
      else if (id) {
        link(from, id);
        link(id, from);
      }
      id = 0;
    }
  }
  return graph;
}

function distances(graph: number[][], start: number): Int32Array {
  const dist = new Int32Array(graph.length).fill(-1);
  dist[start] = 0;
  const queue = [start];
  for (let i = 0; i < queue.length; i++)
    for (const n of graph[queue[i]])
      if (dist[n] < 0) {
        dist[n] = dist[queue[i]] + 1;
        queue.push(n);
      }
  return dist;
}

/** Lay the lights out on the grid: distances to two adjacent corners fix the row and column. */
export function layout(text: string): number[][] {
  const graph = parse(text);
  const ids = Object.keys(graph).map(Number);
  const last = Math.sqrt(ids.length) - 1;
  const corners = ids.filter((id) => graph[id].length === 2);
  const fromA = distances(graph, corners[0]);
  const fromB = distances(graph, corners.find((c) => fromA[c] === last)!);
  const grid: number[][] = Array.from({ length: last + 1 }, () => Array(last + 1).fill(0));
  for (const id of ids) grid[(fromA[id] + fromB[id] - last) / 2][(fromA[id] - fromB[id] + last) / 2] = id;
  return grid;
}

export const part1 = (text: string): number => middleLight(layout(text));

function middleLight(grid: number[][]): number {
  const middle = (grid.length - 1) / 2;
  return grid[middle][middle];
}

export const locate = (text: string, anchors: number[][], target: number): string =>
  locateIn(layout(text), anchors, target);

/** Coordinates of light `target`, given where lights 1, 2 and 3 go. */
function locateIn(grid: number[][], anchors: number[][], target: number): string {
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

if (import.meta.main) {
  const grid = layout(readFileSync("input.txt", "utf8"));
  const part2 = locateIn(grid, [[47, 30], [29, 59], [56, 35]], 2026);
  writeFileSync(1, `Part 1: ${middleLight(grid)}\nPart 2: ${part2}\n`);
}
