import { readFileSync } from "node:fs";

interface Instruction {
  negate: boolean; // acc = value - acc instead of acc = acc + value
  value: bigint;
  op?: string;
  limit: bigint;
}

export function parse(text: string): Instruction[] {
  return text.trim().split("\n").map((line) => {
    const m = /^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$/.exec(line);
    if (!m) throw new Error(`bad instruction: ${line}`);
    return { negate: m[2] !== undefined, value: BigInt(m[1] ?? m[2]), op: m[3], limit: BigInt(m[4] ?? 0) };
  });
}

export function run(program: Instruction[], acc: bigint): bigint {
  for (const { negate, value, op, limit } of program)
    if (!op || (op === "<" ? acc < limit : acc > limit)) acc = negate ? value - acc : acc + value;
  return acc;
}

export function part1(text: string): bigint {
  return run(parse(text), 2026n);
}

type Range = [low: bigint, high: bigint]; // inclusive

function merge(ranges: Range[]): Range[] {
  const merged: Range[] = [];
  for (const [low, high] of ranges.sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0))) {
    const last = merged.at(-1);
    if (last && low <= last[1] + 1n) last[1] = high > last[1] ? high : last[1];
    else merged.push([low, high]);
  }
  return merged;
}

/** Every start value that ends at `target`: undo the program on whole ranges at once. */
export function sources(program: Instruction[], target: bigint): Range[] {
  let ranges: Range[] = [[target, target]];
  for (const { negate, value, op, limit } of program.toReversed()) {
    const before: Range[] = [];
    // Keep the part of [low, high] that is below (or above) a bound.
    const keep = (low: bigint, high: bigint, side: string | undefined, bound: bigint) => {
      if (side === "<" && high >= bound) high = bound - 1n;
      if (side === ">" && low <= bound) low = bound + 1n;
      if (low <= high) before.push([low, high]);
    };
    for (const [low, high] of ranges) {
      if (negate) keep(value - high, value - low, op, limit);
      else keep(low - value, high - value, op, limit);
      // Values that fail the condition pass through unchanged.
      if (op === "<") keep(low, high, ">", limit - 1n);
      if (op === ">") keep(low, high, "<", limit + 1n);
    }
    ranges = merge(before);
  }
  return ranges;
}

export function part2(text: string): bigint {
  return sources(parse(text), 2026n).reduce((sum, [low, high]) => sum + high - low + 1n, 0n);
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
