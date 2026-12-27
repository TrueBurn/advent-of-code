def by_count(text):
    """The different numbers, most common first."""
    counts = {}
    for n in text.split():
        counts[n] = counts.get(n, 0) + 1
    return [int(n) for n in sorted(counts, key=counts.get, reverse=True)]


def part1(text):
    a, b, c = by_count(text)[:3]
    return a * b * c


def part2(text):
    a, b, c = by_count(text)[-3:]
    return a * b * c


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
