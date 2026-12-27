import { readFileSync, writeFileSync } from "node:fs";

/** Presses the button for many values; the reading of the button itself is done once. */
export function presser(button: string): (value: number) => number {
  const b = button.slice(1, -1);
  if (b === "oct") return (value) => Number(value.toString(8));
  if (b === "bksp") return (value) => Math.floor(value / 10);
  const factor = Number(b.slice(1));
  if (b[0] === "*") return (value) => value * factor;
  if (b[0] === "/") return (value) => Math.floor(value / factor);
  const [from, to] = b.split("->");
  // Number() drops the leading zeros that appending to 0 or replacing can create.
  if (to === undefined) return (value) => value * 10 ** from.length + Number(from);
  return (value) => {
    const digits = String(value);
    return digits.includes(from) ? Number(digits.replaceAll(from, to)) : value;
  };
}

export const press = (button: string, value: number): number => presser(button)(value);

/** Sum of all numbers reachable from 0; presses that would show more than `limit` do nothing. */
function sumReachable(text: string, maxPresses: number, limit: number): number {
  const buttons = text.trim().split(" ").map(presser);
  const seen = [true];
  let sum = 0;
  let frontier = [0];
  for (let presses = 0; presses < maxPresses && frontier.length; presses++) {
    const next: number[] = [];
    for (const value of frontier)
      for (const button of buttons) {
        const result = button(value);
        if (result > limit || seen[result]) continue;
        seen[result] = true;
        sum += result;
        next.push(result);
      }
    frontier = next;
  }
  return sum;
}

export const part1 = (text: string): number => sumReachable(text, 3, Infinity);
export const part2 = (text: string): number => sumReachable(text, Infinity, 9999);

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  writeFileSync(1, `Part 1: ${part1(input)}\nPart 2: ${part2(input)}\n`);
}
