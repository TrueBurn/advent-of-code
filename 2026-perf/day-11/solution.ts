import { readFileSync, writeFileSync } from "node:fs";

interface Instruction {
  negate: boolean; // acc = value - acc instead of acc = acc + value
  value: number;
  op?: string;
  limit: number;
}

export function parse(text: string): Instruction[] {
  const program = text.trim().split("\n").map((line) => {
    const m = /^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$/.exec(line);
    if (!m) throw new Error(`bad instruction: ${line}`);
    return { negate: m[2] !== undefined, value: Number(m[1] ?? m[2]), op: m[3], limit: Number(m[4] ?? 0) };
  });
  // No value can get further from 0 than this sum, so plain numbers are exact.
  const reach = program.reduce((sum, { value, limit }) => sum + Math.abs(value) + Math.abs(limit), 2026);
  if (reach > Number.MAX_SAFE_INTEGER) throw new Error("numbers too large");
  return program;
}

function run(program: Instruction[], acc: number): number {
  for (const { negate, value, op, limit } of program)
    if (!op || (op === "<" ? acc < limit : acc > limit)) acc = negate ? value - acc : acc + value;
  return acc;
}

export function part1(text: string): bigint {
  return BigInt(run(parse(text), 2026));
}

/**
 * Every start value that ends at `target`: undo the program on whole ranges at once.
 * Ranges are stored as low, high, low, high, ... in ascending order.
 */
function undo(program: Instruction[], target: number): Float64Array {
  let after = Float64Array.of(target, target);
  let before = new Float64Array(0);
  let size = 2;
  let filled = 0;
  /** Add the part of a range from `min` to `max`; make it one with the previous range if they touch. */
  const add = (low: number, high: number, min: number, max: number) => {
    if (low < min) low = min;
    if (high > max) high = max;
    if (low > high) return;
    if (filled && before[filled - 1] + 1 === low) filled--;
    else before[filled++] = low;
    before[filled++] = high;
  };
  // Values that fail the condition pass through unchanged.
  const keep = (min: number, max: number) => {
    for (let i = 0; i < size; i += 2) add(after[i], after[i + 1], min, max);
  };
  for (const { negate, value, op, limit } of program.toReversed()) {
    const change = (min: number, max: number) => {
      if (negate) for (let i = size - 1; i > 0; i -= 2) add(value - after[i], value - after[i - 1], min, max);
      else for (let i = 0; i < size; i += 2) add(after[i] - value, after[i + 1] - value, min, max);
    };
    if (before.length < 2 * size) before = new Float64Array(4 * size);
    filled = 0;
    if (op === ">") keep(-Infinity, limit);
    change(op === ">" ? limit + 1 : -Infinity, op === "<" ? limit - 1 : Infinity);
    if (op === "<") keep(limit, Infinity);
    [after, before, size] = [before, after, filled];
  }
  return after.subarray(0, size);
}

export function sources(program: Instruction[], target: bigint): [low: number, high: number][] {
  const ends = undo(program, Number(target));
  return Array.from({ length: ends.length / 2 }, (_, i) => [ends[2 * i], ends[2 * i + 1]]);
}

export function part2(text: string): bigint {
  const ends = undo(parse(text), 2026);
  let count = 0;
  for (let i = 0; i < ends.length; i += 2) count += ends[i + 1] - ends[i] + 1;
  return BigInt(count);
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
