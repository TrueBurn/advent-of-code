import re
from math import isqrt


def parse(text):
    seed, start, length = re.findall(r": (\w+)", text)
    return seed, int(start), int(length)


def letter(seed, i):
    """The letter at 0-based index i, traced back through the copies to the seed."""
    while i >= len(seed):
        past = i - len(seed)
        n = (isqrt(8 * past + 1) - 1) // 2  # n steps end before this letter
        offset = past - n * (n + 1) // 2
        # Step n + 1 copied the letters n to 2n in reverse.
        i = 2 * n - offset
    return seed[i]


def password(text, extra):
    seed, start, length = parse(text)
    return "".join(letter(seed, start - 1 + extra + i) for i in range(length))


def part1(text):
    return password(text, 0)


def part2(text):
    return password(text, 100000000000000)


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
