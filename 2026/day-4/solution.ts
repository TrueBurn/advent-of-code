import { readFileSync } from "node:fs";

/** Can a program of length `period` print the barcode? Known colors in the same slot must agree. */
function fits(barcode: string, period: number): boolean {
  const program: string[] = [];
  for (let i = 0; i < barcode.length; i++)
    if (barcode[i] !== "?" && (program[i % period] ??= barcode[i]) !== barcode[i]) return false;
  return true;
}


export function shortest(barcode: string): number {
  let period = 1;
  while (!fits(barcode, period)) period++;
  return period;
}

export function part1(text: string): number {
  return text.trim().split("\n").reduce((sum, barcode) => sum + shortest(barcode), 0);
}

export function part2(text: string): number {
  return shortest(text.replaceAll("\n", ""));
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
