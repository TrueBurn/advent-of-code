def fits(code, period):
    return all(len(set(code[i::period]) - {"?"}) <= 1 for i in range(period))


def shortest(code):
    return next(p for p in range(1, len(code) + 1) if fits(code, p))


def part1(text):
    return sum(map(shortest, text.split()))


def part2(text):
    return shortest("".join(text.split()))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
