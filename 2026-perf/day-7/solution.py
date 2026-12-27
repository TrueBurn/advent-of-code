from math import gcd


def equation(line):
    """The rule as {location: factor, "x": number, "y": number}, which adds up to 0."""
    name, rule = line.split(" is ")
    words = rule.replace(",", " ").split()
    if words[0] == "at":
        return {name: -1, "x": int(words[1]), "y": int(words[2])}
    if words[0] == "between":
        terms = {name: -2}
        for other in words[1], words[3]:
            terms[other] = terms.get(other, 0) + 1
        return terms
    return {name: -1, words[3]: 1, "x": int(words[0]), "y": int(words[1])}


def eliminate(rules, keep):
    """The rules that remain for the locations in `keep`, by Gaussian elimination."""
    rules = dict(enumerate(rules))
    uses = {}  # location -> rules that it is in
    for i, rule in rules.items():
        for name in rule:
            if name not in uses:
                uses[name] = set()
            uses[name].add(i)
    for name in ("x", "y", *keep):
        uses.pop(name, None)
    # Start with the locations in the fewest rules, as that keeps the other rules short.
    order = [[] for _ in range(len(rules) + 1)]
    for name, users in uses.items():
        order[len(users)].append(name)
    few = 1
    while few < len(order):
        if not order[few]:
            few += 1
            continue
        name = order[few].pop()
        if len(uses.get(name, ())) != few:
            continue  # the number of rules has changed since
        users = uses.pop(name)
        shortest = min(users, key=lambda i: len(rules[i]))
        users.remove(shortest)
        pivot = rules.pop(shortest)
        others = [n for n in pivot if n in uses]
        for n in others:
            uses[n].remove(shortest)
        for i in users:
            rule = rules[i]
            row = {n: factor * pivot[name] for n, factor in rule.items()}
            for n, factor in pivot.items():
                row[n] = row.get(n, 0) - factor * rule[name]
            divisor = gcd(*row.values())
            rules[i] = row = {n: factor // divisor for n, factor in row.items() if factor}
            assert not row or row.keys() - {"x", "y"}, "rules contradict each other"
            for n in others:
                if n in row:
                    uses[n].add(i)
                else:
                    uses[n].discard(i)
        for n in others:
            count = len(uses[n])
            order[count].append(n)
            if 0 < count < few:
                few = count
    return [rule for rule in rules.values() if rule]


def divide(a, b):
    if a % b:
        from fractions import Fraction  # slow to load and rarely needed
        return Fraction(a, b)
    return a // b


def locate(rules, target):
    places = {tuple(divide(rule.get(axis, 0), -rule[target]) for axis in "xy")
              for rule in eliminate(rules, [target])}
    assert len(places) == 1, "not enough rules, or they contradict each other"
    [(x, y)] = places
    return f"{x},{y}"


def parse(text):
    return [equation(line) for line in text.strip().splitlines()]


def part1(text):
    return locate(parse(text), "SHOVEL")


def part2(text):
    return locate(parse(text), "X")


if __name__ == "__main__":
    text = open("input.txt").read()
    rules = eliminate(parse(text), ["SHOVEL", "X"])  # the work that both parts share
    print(f"Part 1: {locate(rules, 'SHOVEL')}")
    print(f"Part 2: {locate(rules, 'X')}")
