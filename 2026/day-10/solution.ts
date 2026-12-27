import { readFileSync } from "node:fs";

/** Steps from `start` to every shelter, in a fixed shelter order. */
function shelterDistances(cells: string, width: number, start: number): number[] {
  const dist = new Map([[start, 0]]);
  // A Map iterates over entries added during the loop, so it doubles as the BFS queue.
  for (const [at, d] of dist)
    for (const next of [at - width, at + width, at - 1, at + 1])
      if (cells[next] !== "#" && !dist.has(next)) dist.set(next, d + 1);
  return [...cells.matchAll(/S/g)].map((m) => dist.get(m.index) ?? Infinity);
}

/**
 * Robots never truly block each other (two that meet can swap targets), so the
 * answer is the cheapest assignment of robots to shelters.
 */
export function fewestInstructions(region: string): number {
  const width = region.indexOf("\n");
  const cells = region.replaceAll("\n", "");
  let best = new Map([[0, 0]]); // used-shelter bit set -> cost for the robots so far
  for (const robot of cells.matchAll(/@/g)) {
    const next = new Map<number, number>();
    const distances = shelterDistances(cells, width, robot.index);
    for (const [used, cost] of best)
      distances.forEach((d, i) => {
        const set = used | (1 << i);
        if (set !== used && cost + d < (next.get(set) ?? Infinity)) next.set(set, cost + d);
      });
    best = next;
  }
  return Math.min(...best.values());
}

export function part1(text: string): bigint {
  return text.trim().split("\n\n").reduce((product, region) => product * BigInt(fewestInstructions(region)), 1n);
}

interface Chamber {
  size: number;
  moves: number[][]; // moves[direction][cell] = cell after that instruction; the robot starts in cell 0
  shelter: boolean[];
}

function chamberOf(region: string, start: number): Chamber {
  const width = region.indexOf("\n") + 1;
  const directions = [-width, width, -1, 1];
  const index = new Map([[start, 0]]);
  for (const [at] of index)
    for (const d of directions) if (region[at + d] !== "#" && !index.has(at + d)) index.set(at + d, index.size);
  const cells = [...index.keys()];
  // True for every region in the input and the examples, so robots cannot get in each other's way.
  if (cells.filter((at) => region[at] === "@").length > 1) throw new Error("robots share a chamber");
  return {
    size: cells.length,
    moves: directions.map((d) => cells.map((at, i) => index.get(at + d) ?? i)),
    shelter: cells.map((at) => region[at] === "S"),
  };
}

/** Exact broadcast distance to "all sheltered" for every joint position of a few robots (mixed-radix index). */
function distanceTable(chambers: Chamber[]): Int16Array {
  const total = chambers.reduce((n, c) => n * c.size, 1);
  const dist = new Int16Array(total).fill(-1);
  const queue = new Int32Array(total);
  let tail = 0;
  // Reversed moves as linked lists: edge 4 * state + direction is listed under the state it leads to.
  const first = new Int32Array(total).fill(-1);
  const following = new Int32Array(total * 4);
  for (let state = 0; state < total; state++) {
    let sheltered = true;
    for (let d = 0; d < 4; d++) {
      let to = 0;
      let unit = 1;
      let rest = state;
      for (const { size, moves, shelter } of chambers) {
        const at = rest % size;
        rest = (rest - at) / size;
        to += unit * moves[d][at];
        unit *= size;
        sheltered &&= shelter[at];
      }
      following[4 * state + d] = first[to];
      first[to] = 4 * state + d;
    }
    if (sheltered) {
      dist[state] = 0;
      queue[tail++] = state;
    }
  }
  for (let head = 0; head < tail; head++)
    for (let edge = first[queue[head]]; edge >= 0; edge = following[edge]) {
      const from = edge >> 2;
      if (dist[from] >= 0) continue;
      dist[from] = dist[queue[head]] + 1;
      queue[tail++] = from;
    }
  return dist;
}

const MAX_TABLE = 30_000; // larger tables guide the search better but cost more to build

/** A* over joint positions; the estimate is the exact answer for the worst group of neighboring robots. */
export function fewestBroadcasts(region: string): number {
  const chambers = [...region.matchAll(/@/g)].map((m) => chamberOf(region, m.index));
  const n = chambers.length;
  const groups = chambers.map((_, i) => {
    const members: number[] = [];
    for (let size = 1; members.length < n; ) {
      const next = (i + members.length) % n;
      size *= chambers[next].size;
      if (size > MAX_TABLE) break;
      members.push(next);
    }
    return members;
  });

  const tables = groups.map((members) => ({ members, dist: distanceTable(members.map((i) => chambers[i])) }));
  const estimate = (at: number[]): number => {
    let worst = 0;
    for (const { members, dist } of tables) {
      let state = 0;
      for (let i = members.length - 1; i >= 0; i--) state = state * chambers[members[i]].size + at[members[i]];
      if (dist[state] < 0) return Infinity;
      if (dist[state] > worst) worst = dist[state];
    }
    return worst;
  };
  const encode = (at: number[]) => String.fromCharCode(...at);
  const start: number[] = Array(n).fill(0);
  const seen = new Map([[encode(start), 0]]); // state -> fewest instructions found so far
  const buckets: { at: number[]; steps: number }[][] = [];
  (buckets[estimate(start)] ??= []).push({ at: start, steps: 0 });
  for (let bound = 0; bound < buckets.length; bound++)
    for (let state; (state = buckets[bound]?.pop()); ) {
      const { at, steps } = state;
      if (seen.get(encode(at))! < steps) continue;
      if (at.every((cell, i) => chambers[i].shelter[cell])) return steps;
      for (let d = 0; d < 4; d++) {
        const to = at.map((cell, i) => chambers[i].moves[d][cell]);
        const key = encode(to);
        if ((seen.get(key) ?? Infinity) <= steps + 1) continue;
        seen.set(key, steps + 1);
        const total = steps + 1 + estimate(to);
        if (total < Infinity) (buckets[total] ??= []).push({ at: to, steps: steps + 1 });
      }
    }
  throw new Error("no solution");
}

export function part2(text: string): bigint {
  return text.trim().split("\n\n").reduce((product, region) => product * BigInt(fewestBroadcasts(region)), 1n);
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
