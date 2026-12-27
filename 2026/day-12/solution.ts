import { readFileSync } from "node:fs";

// Doors on the edge of a (possibly huge) room, and the steps between each pair of them.
interface Door {
  side: number; // 0 up, 1 right, 2 down, 3 left
  at: number; // offset along that side
}
interface Room {
  doors: Door[];
  steps: number[][];
}
interface Blueprint {
  recursive: string[];
  mundane: string[];
}
type Edges = [to: number, cost: number][][];

export function parse(text: string): Map<string, Blueprint> {
  const rooms = new Map<string, Blueprint>();
  for (const [, name, recursive, mundane] of text.matchAll(/Room "(.)":\s+(\w[\w\n]*\w)\s+([#.][#.\n]*[#.])/g))
    rooms.set(name, { recursive: recursive.split("\n"), mundane: mundane.split("\n") });
  return rooms;
}

function dijkstra(edges: Edges, start: number): number[] {
  const dist: number[] = Array(edges.length).fill(Infinity);
  dist[start] = 0;
  const heap: [cost: number, node: number][] = [[0, start]];
  while (heap.length) {
    const [cost, node] = heap[0];
    const tail = heap.pop()!;
    if (heap.length) {
      let i = 0;
      for (;;) {
        let child = 2 * i + 1;
        if (child + 1 < heap.length && heap[child + 1][0] < heap[child][0]) child++;
        if (child >= heap.length || heap[child][0] >= tail[0]) break;
        heap[i] = heap[child];
        i = child;
      }
      heap[i] = tail;
    }
    if (cost > dist[node]) continue;
    for (const [to, step] of edges[node]) {
      const total = cost + step;
      if (total >= dist[to]) continue;
      dist[to] = total;
      let i = heap.length;
      while (i && heap[(i - 1) >> 1][0] > total) {
        heap[i] = heap[(i - 1) >> 1];
        i = (i - 1) >> 1;
      }
      heap[i] = [total, to];
    }
  }
  return dist;
}

/**
 * Join a square of rooms, each `size` wide, into one room. Doors that lead to no other door
 * are dropped: no shortest path uses them, and that keeps the door count tiny at any scale.
 */
function join(cells: Room[][], size: number): Room {
  const n = cells.length;
  const offsets: number[][] = [];
  let count = 0;
  for (const row of cells) offsets.push(row.map((room) => (count += room.doors.length) - room.doors.length));
  const edges: Edges = Array.from({ length: count }, () => []);
  const outer: { node: number; door: Door }[] = [];
  cells.forEach((row, r) =>
    row.forEach((room, c) =>
      room.doors.forEach(({ side, at }, i) => {
        const node = offsets[r][c] + i;
        room.steps[i].forEach((s, j) => {
          if (i !== j && s < Infinity) edges[node].push([offsets[r][c] + j, s]);
        });
        const [nr, nc] = [r + [-1, 0, 1, 0][side], c + [0, 1, 0, -1][side]];
        if (nr < 0 || nc < 0 || nr === n || nc === n) {
          outer.push({ node, door: { side, at: (side % 2 ? r : c) * size + at } });
          return;
        }
        const opposite = cells[nr][nc].doors.findIndex((d) => d.side === (side + 2) % 4 && d.at === at);
        if (opposite >= 0) edges[node].push([offsets[nr][nc] + opposite, 1]);
      }),
    ),
  );
  const steps = outer.map(({ node }) => {
    const dist = dijkstra(edges, node);
    return outer.map((o) => dist[o.node]);
  });
  const useful = outer.flatMap((_, i) => (steps[i].some((s, j) => i !== j && s < Infinity) ? [i] : []));
  return { doors: useful.map((i) => outer[i].door), steps: useful.map((i) => useful.map((j) => steps[i][j])) };
}

// A single map square is a room of size 1: open floor has a door on every side.
const FLOOR: Room = {
  doors: [0, 1, 2, 3].map((side) => ({ side, at: 0 })),
  steps: Array.from({ length: 4 }, () => [0, 0, 0, 0]),
};
const WALL: Room = { doors: [], steps: [] };

export function fewestSteps(text: string, expansions: number): number {
  const blueprints = parse(text);
  let size = blueprints.get("T")!.mundane.length;
  let rooms = new Map([...blueprints].map(([name, { mundane }]) =>
    [name, join(mundane.map((row) => [...row].map((ch) => (ch === "#" ? WALL : FLOOR))), 1)]));
  for (let level = 0; level <= expansions; level++) {
    const smaller = rooms;
    rooms = new Map([...blueprints].map(([name, { recursive }]) =>
      [name, join(recursive.map((row) => [...row].map((ch) => smaller.get(ch)!)), size)]));
    size *= blueprints.get("T")!.recursive.length;
  }
  const { doors, steps } = rooms.get("T")!;
  let best = Infinity;
  doors.forEach((from, i) => doors.forEach((to, j) => {
    if (from.side === 3 && to.side === 1) best = Math.min(best, steps[i][j]);
  }));
  return best;
}

export function part1(text: string): number {
  return fewestSteps(text, 8);
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
}
