import re
from math import inf


def press(button, n):
    if button == "oct":
        return int(f"{n:o}")
    if button == "bksp":
        return n // 10
    if button[0] == "*":
        return n * int(button[1:])
    if button[0] == "/":
        return n // int(button[1:])
    if "->" in button:
        return int(str(n).replace(*button.split("->")))
    return int(f"{n}{button}")


def reachable(text, presses, limit=inf):
    buttons = re.findall(r"\[(.*?)\]", text)
    seen = frontier = {0}
    while frontier and presses > 0:
        frontier = {m for n in frontier for b in buttons if (m := press(b, n)) <= limit} - seen
        seen = seen | frontier
        presses -= 1
    return seen


def part1(text):
    return sum(reachable(text, 3))


def part2(text):
    return sum(reachable(text, inf, 9999))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
