INF = float("inf")


def parse(text):
    """Each instruction is (sign, x, comparison, y): acc = sign * acc + x."""
    program = []
    for line in text.strip().splitlines():
        # "acc = acc + x" or "acc = x - acc", and maybe "if acc < y" or "if acc > y"
        _, _, first, _, last, *condition = line.split()
        sign, x = (1, last) if first == "acc" else (-1, first)
        op, y = condition[2:] or ("", 0)
        program.append((sign, int(x), op, int(y)))
    return program


def run(program, acc):
    for sign, x, op, y in program:
        if not op or (acc < y if op == "<" else acc > y):
            acc = sign * acc + x
    return acc


def part1(text):
    return run(parse(text), 2026)


def sources(program, target):
    """How many starting values end at the target."""
    # Follow all starting values at once, as ranges (low, high, starts per value).
    # Each instruction adds at most a few range borders, so the list stays short.
    ranges = [(-INF, INF, 1)]
    for sign, x, op, y in program:
        change = {}
        for low, high, count in ranges:
            if not op:
                run, skip = (low, high), (1, 0)
            elif op == "<":
                run, skip = (low, min(high, y - 1)), (max(low, y), high)
            else:
                run, skip = (max(low, y + 1), high), (low, min(high, y))
            moved = (run[0] + x, run[1] + x) if sign == 1 else (x - run[1], x - run[0])
            for a, b in (moved, skip):
                if a <= b:
                    change[a] = change.get(a, 0) + count
                    change[b + 1] = change.get(b + 1, 0) - count
        ranges = []
        count = 0
        borders = sorted(p for p in change if change[p] or p in (-INF, INF))
        for a, b in zip(borders, borders[1:]):
            count += change[a]
            if count:
                ranges.append((a, b - 1, count))
    return sum(count for low, high, count in ranges if low <= target <= high)


def part2(text):
    return sources(parse(text), 2026)


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
