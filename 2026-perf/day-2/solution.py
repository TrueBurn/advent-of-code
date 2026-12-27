COLORS = "roygbv"


def part1(text):
    pos = total = 0
    for color in text.strip():
        step = (COLORS.index(color) - pos - 1) % 6 + 1
        pos += step
        total += step
    return total


def part2(text):
    left = {color: text.count(color) for color in COLORS}
    pos = total = 0
    for _ in text.strip():
        step = next(s for s in range(6, 0, -1) if left[COLORS[(pos + s) % 6]])
        pos += step
        left[COLORS[pos % 6]] -= 1
        total += step
    return total


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
