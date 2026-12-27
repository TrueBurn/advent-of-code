import { readFileSync } from "node:fs";

// Each shape is a bit set of the directions it connects to: up 1, right 2, down 4, left 8.
const SHAPES: Record<string, number> = { "|": 5, "-": 10, F: 6, "7": 12, L: 3, J: 9 };
const COST: Record<string, number> = { "|": 2, "-": 3, F: 5, "7": 7, L: 11, J: 13 };
const ALL_SHAPES = Object.values(SHAPES);
const ALL_SIDES = 15;

interface State {
  on: Uint8Array; // per tile, the directions known to be connected
  off: Uint8Array; // per tile, the directions known to be blocked
  end: Int32Array; // for a tile at the end of a path, the tile at the other end
  links: number;
}

class Board {
  readonly cells: string; // the rows joined by newlines, with a wall above and below
  readonly width: number;
  readonly steps: number[];
  readonly traces: number[] = [];
  readonly singleLoop: boolean;

  constructor(text: string, singleLoop: boolean) {
    const rows = text.trim();
    this.width = rows.indexOf("\n") + 1;
    const wall = "#".repeat(this.width - 1);
    this.cells = `${wall}\n${rows}\n${wall}`;
    this.steps = [-this.width, 1, this.width, -1];
    for (let i = 0; i < this.cells.length; i++) if (!"#\n".includes(this.cells[i])) this.traces.push(i);
    this.singleLoop = singleLoop;
  }

  /** Follow every local consequence from the undamaged tiles. */
  initial(): State {
    const size = this.cells.length;
    const state: State = {
      on: new Uint8Array(size),
      off: new Uint8Array(size),
      end: Int32Array.from({ length: size }, (_, i) => i),
      links: 0,
    };
    if (!this.settle(state, Array.from({ length: size }, (_, i) => i))) throw new Error("contradiction");
    return state;
  }

  /** Copy the state, decide one side of a tile and follow the consequences; undefined if impossible. */
  attempt(state: State, tile: number, side: number, connect: boolean): State | undefined {
    const copy = { on: state.on.slice(), off: state.off.slice(), end: state.end.slice(), links: state.links };
    const queue: number[] = [];
    return this.decide(copy, queue, tile, side, connect) && this.settle(copy, queue) ? copy : undefined;
  }

  private settle(state: State, queue: number[]): boolean {
    for (let tile; (tile = queue.pop()) !== undefined; ) {
      const char = this.cells[tile];
      let must = ALL_SIDES;
      let can = 0;
      let options = 0;
      for (const shape of char === "." ? ALL_SHAPES : [SHAPES[char] ?? 0]) {
        if ((shape & state.on[tile]) !== state.on[tile] || shape & state.off[tile]) continue;
        options++;
        must &= shape;
        can |= shape;
      }
      if (!options) return false;
      for (let side = 0; side < 4; side++) {
        const bit = 1 << side;
        if (must & bit && !this.decide(state, queue, tile, side, true)) return false;
        if (!(can & bit) && !this.decide(state, queue, tile, side, false)) return false;
      }
    }
    return true;
  }

  private decide(state: State, queue: number[], tile: number, side: number, connect: boolean): boolean {
    const { on, off, end } = state;
    const other = tile + this.steps[side];
    const bit = 1 << side;
    const [mine, opposite] = connect ? [on, off] : [off, on];
    if (mine[tile] & bit) return true;
    if (opposite[tile] & bit) return false;
    mine[tile] |= bit;
    mine[other] |= 1 << (side ^ 2);
    queue.push(tile);
    if (other >= 0 && other < this.cells.length) queue.push(other);
    if (!connect || !this.singleLoop) return true;

    state.links++;
    const [a, b] = [end[tile], end[other]];
    if (a === other) return state.links === this.traces.length; // closed a loop: it must use every trace
    end[a] = b;
    end[b] = a;
    // Joining the two ends of an unfinished path would close a loop too early.
    const closing = this.steps.indexOf(b - a);
    if (closing < 0 || on[a] & (1 << closing) || state.links === this.traces.length - 1) return true;
    return this.decide(state, queue, a, closing, false);
  }

  /** Complete the board: rule out sides that lead to a contradiction, and guess only when that stalls. */
  complete(state: State): State | undefined {
    for (let progress = true; progress; ) {
      progress = false;
      for (const tile of this.traces)
        for (const side of [1, 2]) {
          if ((state.on[tile] | state.off[tile]) & (1 << side)) continue;
          const connected = this.attempt(state, tile, side, true);
          const blocked = this.attempt(state, tile, side, false);
          if (connected && blocked) continue;
          const only = connected ?? blocked;
          if (!only) return undefined;
          state = only;
          progress = true;
        }
    }
    const open = this.traces.find((tile) => (state.on[tile] | state.off[tile]) !== ALL_SIDES);
    if (open === undefined) return state;
    const side = [0, 1, 2, 3].find((s) => !((state.on[open] | state.off[open]) & (1 << s)))!;
    for (const connect of [true, false]) {
      const next = this.attempt(state, open, side, connect);
      const done = next && this.complete(next);
      if (done) return done;
    }
    return undefined;
  }

  show({ on, off }: State): string {
    const name = (i: number) => Object.keys(SHAPES).find((s) => SHAPES[s] === on[i])!;
    const known = [...this.cells].map((c, i) => (c === "." && (on[i] | off[i]) === ALL_SIDES ? name(i) : c));
    return known.slice(this.width, 1 - this.width).join("");
  }
}

export function printTime(board: string): number {
  let total = 0;
  board.trim().split("\n").forEach((row, r) =>
    [...row].forEach((tile, c) => (total += (COST[tile] ?? 0) * (1 + r + 1000 * c))));
  return total;
}

export function repairLocally(text: string): string {
  const board = new Board(text, false);
  return board.show(board.initial());
}

export function repairFully(text: string): string {
  const board = new Board(text, true);
  const done = board.complete(board.initial());
  if (!done) throw new Error("no single loop fits");
  return board.show(done);
}

export const part1 = (text: string): number => printTime(repairLocally(text));
export const part2 = (text: string): number => printTime(repairFully(text));


if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
