from collections import Counter
from math import prod


def part1(text):
    return prod(n for n, _ in Counter(map(int, text.split())).most_common(3))


def part2(text):
    return prod(n for n, _ in Counter(map(int, text.split())).most_common()[-3:])


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
