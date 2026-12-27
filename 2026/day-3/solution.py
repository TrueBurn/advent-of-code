def parse(text):
    return {(r, c) for r, row in enumerate(text.split()) for c, ch in enumerate(row) if ch == "#"}


def part1(text):
    trees = parse(text)
    rows = {}
    for r, c in sorted(trees):
        rows.setdefault(r, []).append(c)
    count = 0
    for r, cols in rows.items():
        for i, a in enumerate(cols):
            for b in cols[i + 1:]:
                count += (r + b - a, a) in trees and (r + b - a, b) in trees
    return count


def part2(text):
    trees = parse(text)
    ordered = sorted(trees)
    count = 0
    for i, (r, c) in enumerate(ordered):
        for r2, c2 in ordered[i + 1:]:
            # Going round a square, exactly one side points right and not up.
            if c2 > c and (r2 + c2 - c, c2 - r2 + r) in trees and (r + c2 - c, c - r2 + r) in trees:
                count += 1
    return count


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
