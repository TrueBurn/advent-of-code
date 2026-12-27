import { readFileSync } from "node:fs";

export function press(button: string, value: number): number {
  const b = button.slice(1, -1);
  if (b === "oct") return Number(value.toString(8));
  if (b === "bksp") return Math.floor(value / 10);
  if (b[0] === "*") return value * Number(b.slice(1));
  if (b[0] === "/") return Math.floor(value / Number(b.slice(1)));
  const [from, to] = b.split("->");
  // Number() drops the leading zeros that appending to 0 or replacing can create.
  return Number(to === undefined ? `${value}${from}` : `${value}`.replaceAll(from, to));
}

/** Sum of all numbers reachable from 0; presses that would show more than `limit` do nothing. */
function sumReachable(text: string, maxPresses: number, limit: number): number {
  const buttons = text.trim().split(" ");
  const seen = new Set([0]);
  let frontier = [0];
  for (let presses = 0; presses < maxPresses && frontier.length; presses++) {
    const next = new Set(frontier.flatMap((v) => buttons.map((b) => press(b, v)).filter((n) => n <= limit)));
    frontier = [...next.difference(seen)];
    frontier.forEach((v) => seen.add(v));
  }
  return [...seen].reduce((a, b) => a + b);
}

export const part1 = (text: string): number => sumReachable(text, 3, Infinity);
export const part2 = (text: string): number => sumReachable(text, Infinity, 9999);

if (import.meta.main) {
  const input = readFileSync("input.txt", "utf8");
  console.log(`Part 1: ${part1(input)}`);
  console.log(`Part 2: ${part2(input)}`);
}
