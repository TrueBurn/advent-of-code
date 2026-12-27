from collections import defaultdict
from itertools import combinations, product
from math import inf, prod
from operator import itemgetter


def distances(grid, start):
    dist = {start: 0}
    queue = [start]
    for r, c in queue:
        for p in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if p not in dist and grid[p[0]][p[1]] != "#":
                dist[p] = dist[r, c] + 1
                queue.append(p)
    return dist


def fewest(region):
    # Robots are interchangeable, so blocking never matters: a blocked robot can
    # swap goals with the one in its way. That leaves a cheapest assignment.
    grid = region.split()
    cells = [(r, c, ch) for r, row in enumerate(grid) for c, ch in enumerate(row)]
    shelters = [(r, c) for r, c, ch in cells if ch == "S"]
    best = {0: 0}  # set of used shelters -> cost
    for r, c, ch in cells:
        if ch != "@":
            continue
        dist = distances(grid, (r, c))
        after = {}
        for used, cost in best.items():
            for i, s in enumerate(shelters):
                if s in dist and not used >> i & 1:
                    key = used | 1 << i
                    after[key] = min(after.get(key, inf), cost + dist[s])
        best = after
    return min(best.values())


def part1(text):
    return prod(map(fewest, text.strip().split("\n\n")))


def broadcast(region):
    """A* over the positions of all robots, each in a maze of its own."""
    grid = region.split()
    starts = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    goals, moves = [], []
    for start in starts:
        cells = distances(grid, start)
        assert [p for p in starts if p in cells] == [start]
        [goal] = [p for p in cells if grid[p[0]][p[1]] == "S"]
        goals.append(goal)
        moves.append([{(r, c): (r + dr, c + dc) if (r + dr, c + dc) in cells else (r, c) for r, c in cells}
                      for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))])

    # Lower bound: the exact number of instructions for each small group of robots.
    groups = list(combinations(range(len(starts)), min(2, len(starts) - 1)))
    tables = []
    for group in groups:
        back = [[{} for _ in range(4)] for _ in group]
        for i, robot in enumerate(group):
            for d in range(4):
                for p, q in moves[robot][d].items():
                    back[i][d].setdefault(q, []).append(p)
        goal = tuple(goals[i] for i in group)
        table = {goal: 0}
        queue = [goal]
        for state in queue:
            for d in range(4):
                for before in product(*(back[i][d].get(p, ()) for i, p in enumerate(state))):
                    if before not in table:
                        table[before] = table[state] + 1
                        queue.append(before)
        tables.append(table)
    # Tables of single robots are keyed by one-tuples; unwrap those for speed.
    if len(groups[0]) == 1:
        tables = [{state[0]: n for state, n in table.items()} for table in tables]
    pick = [itemgetter(*group) for group in groups]

    start, goal = tuple(starts), tuple(goals)
    best = {start: 0}
    total = max([table[p(start)] for table, p in zip(tables, pick)])
    waiting = defaultdict(list)  # lower bound for the whole route -> states
    waiting[total].append((0, start))
    while True:
        while not waiting[total]:
            total += 1
        done, state = waiting[total].pop()
        if state == goal:
            return done
        if done > best[state]:
            continue
        done += 1
        for d in range(4):
            after = tuple([move[d][p] for move, p in zip(moves, state)])
            if done < best.get(after, inf):
                best[after] = done
                left = max([table.get(p(after), inf) for table, p in zip(tables, pick)])
                waiting[done + left].append((done, after))


def part2(text):
    return prod(map(broadcast, text.strip().split("\n\n")))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
