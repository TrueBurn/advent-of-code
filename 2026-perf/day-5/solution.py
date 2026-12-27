INF = float("inf")


def press_all(button, numbers, limit=INF):
    """The new numbers from one button, without those above the limit."""
    if button == "oct":
        # From this power of 8, the result has more digits than the limit.
        most = 8 ** len(str(limit)) if limit < INF else INF
        return [int(f"{n:o}") for n in numbers if n < most]
    if button == "bksp":
        return [n // 10 for n in numbers]
    if button[0] == "*":
        factor = int(button[1:])
        return [m for n in numbers if (m := n * factor) <= limit]
    if button[0] == "/":
        divisor = int(button[1:])
        return [n // divisor for n in numbers]
    if "->" in button:
        # One replace on all numbers together is much faster than one for each.
        before = " ".join(map(str, numbers))
        changed = set(before.replace(*button.split("->")).split()).difference(before.split())
        return [n for n in map(int, changed) if n <= limit]
    shift, add = 10 ** len(button), int(button)
    return [m for n in numbers if (m := n * shift + add) <= limit]


def press(button, n):
    return (press_all(button, [n]) or [n])[0]


def reachable(text, presses, limit=INF):
    buttons = [part.split("]")[0] for part in text.split("[")[1:]]
    seen = {0}
    frontier = {0}
    while frontier and presses > 0:
        after = set()
        for button in buttons:
            after.update(press_all(button, frontier, limit))
        frontier = after - seen
        seen |= frontier
        presses -= 1
    return seen


def part1(text):
    return sum(reachable(text, 3))


def part2(text):
    return sum(reachable(text, INF, 9999))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
