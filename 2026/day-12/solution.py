import re
from heapq import heappop, heappush
from math import inf

# Sides: up, right, down, left. The opposite of side s is s ^ 2.
STEPS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def parse(text):
    blocks = re.findall(r'Room "(.)":\n\n(.*?)\n\n(.*?)(?:\n\n|$)', text.strip(), re.S)
    return {name: (plan.split(), walls.split()) for name, plan, walls in blocks}


def doors(size):
    mid = size // 2
    return [(0, mid), (mid, size - 1), (size - 1, mid), (mid, 0)]


def mundane(walls):
    """Steps between each pair of doors of a single room."""
    size = len(walls)
    ends = doors(size)
    openings = [(r, c) for r in range(size) for c in range(size)
                if walls[r][c] == "." and (r in (0, size - 1) or c in (0, size - 1))]
    assert sorted(openings) == sorted(ends)
    table = []
    for start in ends:
        dist = {start: 0}
        queue = [start]
        for r, c in queue:
            for dr, dc in STEPS:
                p = r + dr, c + dc
                if p not in dist and 0 <= p[0] < size and 0 <= p[1] < size and walls[p[0]][p[1]] == ".":
                    dist[p] = dist[r, c] + 1
                    queue.append(p)
        table.append([dist.get(end, inf) for end in ends])
    return table


def cross(plan, inner, start, side):
    """Steps from entering sub-room `start` through `side` to every way out of the plan."""
    size = len(plan)
    exits = {}
    best = {(*start, side): 0}
    heap = [(0, *start, side)]
    while heap:
        d, r, c, s = heappop(heap)
        if d > best[r, c, s]:
            continue
        for out, steps in enumerate(inner[plan[r][c]][s]):
            if steps == inf or out == s:
                continue
            nr, nc = r + STEPS[out][0], c + STEPS[out][1]
            if not (0 <= nr < size and 0 <= nc < size):
                exits[r, c, out] = min(exits.get((r, c, out), inf), d + steps)
                continue
            key = nr, nc, out ^ 2
            if d + steps + 1 < best.get(key, inf):
                best[key] = d + steps + 1
                heappush(heap, (d + steps + 1, *key))
    return exits


def recursive(plan, inner):
    """Door-to-door steps of a plan whose sub-rooms have the door-to-door steps `inner`."""
    size = len(plan)
    ends = [(*p, s) for s, p in enumerate(doors(size))]
    # A plan has many openings per side. Treating it as a room with four doors is
    # only right if the other openings lead nowhere, so check that.
    for i in range(size):
        for opening in ((0, i, 0), (i, size - 1, 1), (size - 1, i, 2), (i, 0, 3)):
            if opening not in ends:
                assert not cross(plan, inner, opening[:2], opening[2]), "side opening is connected"
    table = []
    for end in ends:
        exits = cross(plan, inner, end[:2], end[2])
        table.append([exits.get(other, inf) for other in ends])
    return table


def solve(text, expansions):
    rooms = parse(text)
    inner = {name: mundane(walls) for name, (_, walls) in rooms.items()}
    for _ in range(expansions):
        inner = {name: recursive(plan, inner) for name, (plan, _) in rooms.items()}
    return recursive(rooms["T"][0], inner)[3][1]


def part1(text):
    return solve(text, 8)


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
