import { readFileSync, writeFileSync } from "node:fs";

interface Walk {
  cells: number[]; // every cell that can be reached, nearest first
  steps: number[]; // steps to each of them
  index: Int32Array; // position of a cell in `cells`, or -1
}

const directions = (region: string): number[] => {
  const width = region.indexOf("\n") + 1;
  return [-width, width, -1, 1];
};

function explore(region: string, start: number): Walk {
  const cells = [start];
  const steps = [0];
  const index = new Int32Array(region.length).fill(-1);
  index[start] = 0;
  const around = directions(region);
  for (let i = 0; i < cells.length; i++)
    for (const d of around) {
      const next = cells[i] + d;
      if (region[next] === "#" || index[next] >= 0) continue;
      index[next] = cells.length;
      cells.push(next);
      steps.push(steps[i] + 1);
    }
  return { cells, steps, index };
}

const robots = (region: string): Walk[] => [...region.matchAll(/@/g)].map((m) => explore(region, m.index));

/**
 * Robots never truly block each other (two that meet can swap targets), so the
 * answer is the cheapest assignment of robots to shelters.
 */
export function fewestInstructions(region: string): number {
  const shelters = [...region.matchAll(/S/g)].map((m) => m.index);
  let best = new Map([[0, 0]]); // used-shelter bit set -> cost for the robots so far
  for (const { steps, index } of robots(region)) {
    const next = new Map<number, number>();
    for (const [used, cost] of best)
      shelters.forEach((shelter, i) => {
        const set = used | (1 << i);
        if (set === used || index[shelter] < 0) return;
        const total = cost + steps[index[shelter]];
        if (total < (next.get(set) ?? Infinity)) next.set(set, total);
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
  moves: Int32Array; // moves[4 * cell + direction] = cell after that instruction; robots start in cell 0
  shelter: boolean[];
}

function chamberOf(region: string, { cells, index }: Walk): Chamber {
  // True for every region in the input and the examples, so robots cannot get in each other's way.
  if (cells.some((at, i) => i && region[at] === "@")) throw new Error("robots share a chamber");
  const around = directions(region);
  const moves = new Int32Array(4 * cells.length);
  cells.forEach((at, i) => around.forEach((d, k) => (moves[4 * i + k] = index[at + d] < 0 ? i : index[at + d])));
  return { size: cells.length, moves, shelter: cells.map((at) => region[at] === "S") };
}

/** Two chambers seen as one: cell a of the first and b of the second make cell a + b * first.size. */
function combine(first: Chamber, second: Chamber): Chamber {
  const size = first.size * second.size;
  const moves = new Int32Array(4 * size);
  const shelter: boolean[] = [];
  for (let b = 0, i = 0; b < second.size; b++) {
    for (let a = 0; a < first.size; a++) shelter.push(first.shelter[a] && second.shelter[b]);
    for (let a = 0; a < 4 * first.size; a++) moves[i++] = first.moves[a] + first.size * second.moves[4 * b + (a & 3)];
  }
  return { size, moves, shelter };
}

/** Exact broadcast distance to a shelter from every cell, or -1. */
function distanceTable({ size, moves, shelter }: Chamber): Int32Array {
  const dist = new Int32Array(size).fill(-1);
  const queue = new Int32Array(size);
  let tail = 0;
  // Reversed moves as linked lists: edge 4 * cell + direction is listed under the cell it leads to.
  const first = new Int32Array(size).fill(-1);
  const following = new Int32Array(4 * size);
  for (let edge = 0; edge < 4 * size; edge++) {
    following[edge] = first[moves[edge]];
    first[moves[edge]] = edge;
  }
  for (let cell = 0; cell < size; cell++)
    if (shelter[cell]) {
      dist[cell] = 0;
      queue[tail++] = cell;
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
const MAX_ARRAY = 1 << 22; // more joint positions than this go in a map

/** A* over joint positions; the estimate is the exact answer for the worst group of neighboring robots. */
export function fewestBroadcasts(region: string): number {
  const groups: Chamber[] = [];
  for (const walk of robots(region)) {
    const chamber = chamberOf(region, walk);
    const last = groups.length - 1;
    if (groups.length && groups[last].size * chamber.size <= MAX_TABLE) groups[last] = combine(groups[last], chamber);
    else groups.push(chamber);
  }
  const n = groups.length;
  const moves = groups.map((group) => group.moves);
  const tables = groups.map(distanceTable);
  if (tables.some((dist) => dist[0] < 0)) throw new Error("no solution");

  // A joint position is one number: the first group's cell + its size * (the second group's cell + ...).
  const sizes = groups.map((group) => group.size);
  const total = sizes.reduce((product, size) => product * size, 1);
  if (total > 2 ** 52) throw new Error("too many joint positions");
  const seenArray = new Int32Array(total <= MAX_ARRAY ? total : 0); // position -> fewest instructions so far, plus 1
  const seenMap = new Map<number, number>();
  const seen = (position: number) => (total <= MAX_ARRAY ? seenArray[position] : seenMap.get(position) ?? 0);
  const buckets: number[][] = []; // by steps + estimate: positions to go on from
  buckets[Math.max(...tables.map((dist) => dist[0]))] = [0];
  const cells = new Int32Array(n);
  for (let bound = 0; bound < buckets.length; bound++)
    for (const bucket = buckets[bound] ?? []; bucket.length; ) {
      const position = bucket.pop()!;
      let left = 0;
      for (let i = 0, rest = position; i < n; i++) {
        const next = Math.floor(rest / sizes[i]);
        cells[i] = rest - next * sizes[i];
        rest = next;
        left = Math.max(left, tables[i][cells[i]]);
      }
      const steps = bound - left;
      if (steps && seen(position) <= steps) continue; // found a shorter way in the meantime
      if (!left) return steps;
      for (let d = 0; d < 4; d++) {
        let to = 0;
        let estimate = 0;
        let stuck = false;
        for (let i = n - 1; i >= 0; i--) {
          const cell = moves[i][4 * cells[i] + d];
          const dist = tables[i][cell];
          to = to * sizes[i] + cell;
          if (dist > estimate) estimate = dist;
          if (dist < 0) stuck = true;
        }
        const before = seen(to);
        if (stuck || (before && before <= steps + 2)) continue;
        if (total <= MAX_ARRAY) seenArray[to] = steps + 2;
        else seenMap.set(to, steps + 2);
        (buckets[steps + 1 + estimate] ??= []).push(to);
      }
    }
  throw new Error("no solution");
}

export function part2(text: string): bigint {
  return text.trim().split("\n\n").reduce((product, region) => product * BigInt(fewestBroadcasts(region)), 1n);
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
