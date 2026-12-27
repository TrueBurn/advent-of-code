import { readFileSync, writeFileSync } from "node:fs";

/**
 * Steps between the doors of a (possibly huge) room, as steps[4 * from + to], Infinity if there is no way.
 * A door is known by its side (0 up, 1 right, 2 down, 3 left), because it is always in the middle of it.
 */
type Room = Float64Array;

interface Blueprint {
  recursive: string[];
  mundane: string[];
}

export function parse(text: string): Map<string, Blueprint> {
  const rooms = new Map<string, Blueprint>();
  for (const [, name, recursive, mundane] of text.matchAll(/Room "(.)":\s+(\w[\w\n]*\w)\s+([#.][#.\n]*[#.])/g))
    rooms.set(name, { recursive: recursive.split("\n"), mundane: mundane.split("\n") });
  return rooms;
}

const FLOOR: Room = new Float64Array(16); // a single map square is a room too, with a door on every side
const WALL: Room = new Float64Array(16).fill(Infinity);
const queue: number[] = [];

/** A square of rooms, to be joined into one room. */
class Square {
  readonly n: number;
  readonly moves: number[];
  readonly cells: (Room | undefined)[]; // with an undefined border around the square
  readonly dist: Float64Array; // steps to get into cell `node >> 2` by its side `node & 3`

  constructor(rows: string[], rooms: Map<string, Room>) {
    this.n = rows.length;
    const width = this.n + 2;
    this.moves = [-width, 1, width, -1];
    this.cells = Array(width * width).fill(undefined);
    for (let r = 0; r < this.n; r++)
      for (let c = 0; c < this.n; c++) this.cells[(r + 1) * width + c + 1] = rooms.get(rows[r][c]);
    this.dist = new Float64Array(4 * width * width);
  }

  /** The node just inside the outer door at offset `at` along a side. */
  door(side: number, at: number): number {
    const width = this.n + 2;
    const across = side === 0 || side === 3 ? 1 : this.n;
    return 4 * (side % 2 ? (at + 1) * width + across : across * width + at + 1) + side;
  }

  /** Fill `dist` for a start at one door, and return the nodes outside the square that it reaches. */
  walk(start: number): number[] {
    const { cells, dist, moves } = this;
    const exits: number[] = [];
    dist.fill(Infinity);
    dist[start] = 0;
    queue[0] = start;
    // A node with a corrected distance is simply queued again.
    for (let head = 0, tail = 1; head < tail; head++) {
      const node = queue[head];
      const room = cells[node >> 2];
      if (!room) {
        exits.push(node);
        continue;
      }
      for (let side = 0; side < 4; side++) {
        const total = dist[node] + room[4 * (node & 3) + side] + 1;
        const next = 4 * ((node >> 2) + moves[side]) + (side ^ 2);
        if (side === (node & 3) || total >= dist[next]) continue;
        dist[next] = total;
        queue[tail++] = next;
      }
    }
    return exits;
  }

  /** Check that only doors in the middle of a side lead to other doors, and join the rooms into one. */
  join(check: boolean): Room {
    const middle = (this.n - 1) / 2;
    const doors = [0, 1, 2, 3].map((side) => this.door(side, middle));
    const outside = doors.map((node, side) => node + 4 * this.moves[side] - side + (side ^ 2));
    if (check)
      for (let i = 0; i < 4 * this.n; i++) {
        const start = this.door(i & 3, i >> 2);
        const allowed = doors.includes(start) ? outside : [];
        if (!this.walk(start).every((node) => allowed.includes(node))) throw new Error("door is not in the middle");
      }
    const steps = new Float64Array(16);
    for (let from = 0; from < 4; from++) {
      this.walk(doors[from]);
      for (let to = 0; to < 4; to++) steps[4 * from + to] = this.dist[outside[to]] - 1;
    }
    return steps;
  }
}

export function fewestSteps(text: string, expansions: number): number {
  const blueprints = parse(text);
  let rooms = new Map([[".", FLOOR], ["#", WALL]]);
  let open = "";
  for (let level = -1; ; level++) {
    // Which doors lead to each other depends only on the open ways through the smaller rooms.
    const nowOpen = [...rooms.values()].map((room) => room.map((steps) => +(steps < Infinity)).join("")).join();
    const larger = new Map<string, Room>();
    for (const [name, { mundane, recursive }] of blueprints)
      if (level < expansions || name === "T")
        larger.set(name, new Square(level < 0 ? mundane : recursive, rooms).join(nowOpen !== open));
    open = nowOpen;
    rooms = larger;
    if (level === expansions) return rooms.get("T")![4 * 3 + 1];
  }
}

export function part1(text: string): number {
  return fewestSteps(text, 8);
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\n`);
}
