import { readFileSync, writeFileSync } from "node:fs";

// Each shape is a bit set of the directions it connects to: up 1, right 2, down 4, left 8.
const SHAPES: Record<string, number> = { "|": 5, "-": 10, F: 6, "7": 12, L: 3, J: 9 };
const COST: Record<string, number> = { "|": 2, "-": 3, F: 5, "7": 7, L: 11, J: 13 };
const ALL_SHAPES = Object.values(SHAPES);
const ALL_SIDES = 15;

const KINDS = ".|-F7LJ"; // everything else is a wall

/**
 * The sides that must and can be connected, as must | can << 4, or -1 if no shape fits.
 * The index is the kind of tile << 8 | sides known to be blocked << 4 | sides known to be connected.
 */
const OPTIONS = new Int16Array(256 * (KINDS.length + 1)).fill(-1);
for (let i = 0; i < OPTIONS.length; i++) {
  const kind = KINDS[i >> 8];
  let must = ALL_SIDES;
  let can = 0;
  for (const shape of kind === "." ? ALL_SHAPES : [SHAPES[kind] ?? 0]) {
    if ((shape & i & 15) !== (i & 15) || shape & (i >> 4)) continue;
    must &= shape;
    can |= shape;
    OPTIONS[i] = must | (can << 4);
  }
}

class Board {
  readonly cells: string; // the rows joined by newlines, with a wall above and below
  readonly width: number;
  readonly steps: number[];
  readonly traces: number[] = [];
  readonly singleLoop: boolean;
  readonly kinds: Uint8Array; // per tile, its position in KINDS, or KINDS.length
  readonly known: Uint8Array; // per tile, the sides known to be connected | those known to be blocked << 4
  readonly end: Int32Array; // for a tile at the end of a path, the tile at the other end
  links = 0;
  // Each side of a tile changes at most once and each link sets two ends, so these can't overflow.
  readonly queue: Int32Array;
  queued = 0;
  readonly trail: Int32Array; // changes to undo: a tile and its old `known`, or ~tile and its old `end`
  trailed = 0;

  constructor(text: string, singleLoop: boolean) {
    const rows = text.trim();
    this.width = rows.indexOf("\n") + 1;
    const wall = "#".repeat(this.width - 1);
    this.cells = `${wall}\n${rows}\n${wall}`;
    this.steps = [-this.width, 1, this.width, -1];
    this.singleLoop = singleLoop;
    const size = this.cells.length;
    this.kinds = new Uint8Array(size);
    this.known = new Uint8Array(size);
    this.end = new Int32Array(size);
    this.queue = new Int32Array(5 * size);
    this.trail = new Int32Array(16 * size);
    for (let i = 0; i < size; i++) {
      const kind = KINDS.indexOf(this.cells[i]);
      this.kinds[i] = kind < 0 ? KINDS.length : kind;
      if (kind >= 0) this.traces.push(i);
      this.end[i] = i;
      this.queue[this.queued++] = i;
    }
    // Follow every local consequence from the undamaged tiles.
    if (!this.settle()) throw new Error("contradiction");
  }

  /** Decide one side of a tile and follow the consequences; false if impossible. */
  private attempt(tile: number, side: number, connect: boolean): boolean {
    this.queued = 0;
    return this.decide(tile, side, connect) && this.settle();
  }

  /** Go back to when the trail had this length. */
  private undo(length: number, links: number): void {
    while (this.trailed > length) {
      const old = this.trail[--this.trailed];
      const tile = this.trail[--this.trailed];
      if (tile < 0) this.end[~tile] = old;
      else this.known[tile] = old;
    }
    this.links = links;
  }

  private settle(): boolean {
    while (this.queued) {
      const tile = this.queue[--this.queued];
      const known = this.known[tile];
      const option = OPTIONS[(this.kinds[tile] << 8) | known];
      if (option < 0) return false;
      const connect = option & ~known & ALL_SIDES;
      const block = ~(option >> 4) & ~(known >> 4) & ALL_SIDES;
      for (let side = 0; side < 4; side++) {
        if ((connect >> side) & 1 && !this.decide(tile, side, true)) return false;
        if ((block >> side) & 1 && !this.decide(tile, side, false)) return false;
      }
    }
    return true;
  }

  private set(tile: number, bits: number): void {
    this.trail[this.trailed++] = tile;
    this.trail[this.trailed++] = this.known[tile];
    this.known[tile] |= bits;
    this.queue[this.queued++] = tile;
  }

  private setEnd(tile: number, end: number): void {
    this.trail[this.trailed++] = ~tile;
    this.trail[this.trailed++] = this.end[tile];
    this.end[tile] = end;
  }

  private decide(tile: number, side: number, connect: boolean): boolean {
    const other = tile + this.steps[side];
    const shift = connect ? 0 : 4;
    if ((this.known[tile] >> shift) & (1 << side)) return true;
    if ((this.known[tile] >> (4 - shift)) & (1 << side)) return false;
    this.set(tile, 1 << (side + shift));
    if (other >= 0 && other < this.cells.length) this.set(other, 1 << ((side ^ 2) + shift));
    if (!connect || !this.singleLoop) return true;

    this.links++;
    const [a, b] = [this.end[tile], this.end[other]];
    if (a === other) return this.links === this.traces.length; // closed a loop: it must use every trace
    this.setEnd(a, b);
    this.setEnd(b, a);
    // Joining the two ends of an unfinished path would close a loop too early.
    const closing = this.steps.indexOf(b - a);
    if (closing < 0 || this.known[a] & (1 << closing) || this.links === this.traces.length - 1) return true;
    return this.decide(a, closing, false);
  }

  private isOpen(tile: number, side: number): boolean {
    return !((this.known[tile] | (this.known[tile] >> 4)) & (1 << side));
  }

  /** Complete the board: rule out sides that lead to a contradiction, and guess only when that stalls. */
  complete(): boolean {
    for (let progress = true; progress; ) {
      progress = false;
      for (const tile of this.traces)
        for (const side of [1, 2]) {
          if (!this.isOpen(tile, side)) continue;
          const [length, links] = [this.trailed, this.links];
          const connected = this.attempt(tile, side, true);
          this.undo(length, links);
          const blocked = this.attempt(tile, side, false);
          if (blocked && !connected) progress = true;
          else this.undo(length, links);
          if (!connected && !blocked) return false;
          if (blocked || !connected) continue;
          this.attempt(tile, side, true);
          progress = true;
        }
    }
    for (const tile of this.traces)
      for (const side of [0, 1, 2, 3]) {
        if (!this.isOpen(tile, side)) continue;
        const [length, links] = [this.trailed, this.links];
        for (const connect of [true, false]) {
          if (this.attempt(tile, side, connect) && this.complete()) return true;
          this.undo(length, links);
        }
        return false;
      }
    return true;
  }

  show(): string {
    const names: string[] = [];
    for (const [name, shape] of Object.entries(SHAPES)) names[shape | ((ALL_SIDES - shape) << 4)] = name;
    const shown = Array.from(this.cells, (cell, i) => (cell === "." ? names[this.known[i]] ?? cell : cell));
    return shown.slice(this.width, 1 - this.width).join("");
  }
}

export function printTime(board: string): number {
  let total = 0;
  board.trim().split("\n").forEach((row, r) =>
    [...row].forEach((tile, c) => (total += (COST[tile] ?? 0) * (1 + r + 1000 * c))));
  return total;
}

export function repairLocally(text: string): string {
  return new Board(text, false).show();
}

export function repairFully(text: string): string {
  const board = new Board(text, true);
  if (!board.complete()) throw new Error("no single loop fits");
  return board.show();
}

export const part1 = (text: string): number => printTime(repairLocally(text));
export const part2 = (text: string): number => printTime(repairFully(text));


if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
