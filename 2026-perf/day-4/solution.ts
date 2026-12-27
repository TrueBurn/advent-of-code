import { readFileSync, writeFileSync } from "node:fs";

/** The shortest program that can print the barcode. Known colors in the same slot must agree. */
export function shortest(barcode: string): number {
  const known: number[] = []; // positions of the known colors
  for (let i = 0; i < barcode.length; i++) if (barcode[i] !== "?") known.push(i);
  const colors = known.map((i) => barcode.charCodeAt(i));
  const program = new Uint8Array(barcode.length + 1);
  for (let period = 1; ; period++) {
    let i = 0;
    for (; i < known.length; i++) {
      const slot = known[i] % period;
      if (program[slot] && program[slot] !== colors[i]) break;
      program[slot] = colors[i];
    }
    if (i === known.length) return period;
    program.fill(0, 0, period);
  }
}

export function part1(text: string): number {
  return text.trim().split("\n").reduce((sum, barcode) => sum + shortest(barcode), 0);
}

export function part2(text: string): number {
  return shortest(text.replaceAll("\n", ""));
}

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
