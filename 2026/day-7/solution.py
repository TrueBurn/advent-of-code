import re
from collections import defaultdict
from fractions import Fraction


def equation(line):
    """The rule as {location: factor, "x": number, "y": number}, which adds up to 0."""
    name, rule = line.split(" is ")
    others = re.findall(r"[A-Z]+", rule)
    x, y = re.findall(r"[-+]?\d+", rule) or (0, 0)
    terms = {name: Fraction(-1), "x": int(x), "y": int(y)}
    for other in others:
        terms[other] = Fraction(1, len(others))
    return terms


def substitute(terms, solved):
    """Replace every solved location, oldest first, as its terms only hold newer ones."""
    terms = defaultdict(Fraction, terms)
    order = {name: i for i, name in enumerate(solved)}
    while names := [n for n in terms if n in solved]:
        name = min(names, key=order.get)
        factor = terms.pop(name)
        for other, f in solved[name].items():
            terms[other] += factor * f
            if not terms[other]:
                del terms[other]
    return terms


def locate(text, target):
    # Gaussian elimination: some locations only follow from several rules together.
    solved = {}
    for line in text.strip().splitlines():
        terms = substitute(equation(line), solved)
        name = next((n for n in terms if n not in "xy"), None)
        if name:
            factor = terms.pop(name)
            solved[name] = {n: -f / factor for n, f in terms.items()}
        else:
            assert not terms, "rules contradict each other"
    place = substitute({target: 1}, solved)
    assert set(place) <= {"x", "y"}, "not enough rules"
    return f"{place['x']},{place['y']}"


def part1(text):
    return locate(text, "SHOVEL")


def part2(text):
    return locate(text, "X")


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
