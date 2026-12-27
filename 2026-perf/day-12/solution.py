INF = float("inf")


def parse(text):
    rooms = {}
    for block in text.split('Room "')[1:]:
        rows = block.split()[1:]
        rooms[block[0]] = rows[:len(rows) // 2], rows[len(rows) // 2:]
    return rooms


def flatten(rows):
    """One list with a border of walls, the position change per side, and the openings per side.

    Sides: up, right, down, left. The opposite of side s is s ^ 2.
    """
    size = len(rows)
    width = size + 1
    cells = list("#" * width + "#".join(rows) + "#" * (width + 1))
    corner = width * size
    sides = [range(width, width + size), range(2 * width - 2, corner + size, width),
             range(corner, corner + size), range(width, corner + 1, width)]
    return cells, (-width, 1, width, -1), sides


def mundane(walls):
    """Steps between each pair of doors of a single room, as one list of 4 * from + to."""
    cells, moves, sides = flatten(walls)
    ends = [side[len(side) // 2] for side in sides]
    assert sorted(ends) == sorted(p for side in sides for p in side if cells[p] == ".")
    table = []
    for start in ends:
        dist = {start: 0}
        for p in (queue := [start]):
            for move in moves:
                if cells[p + move] == "." and p + move not in dist:
                    dist[p + move] = dist[p] + 1
                    queue.append(p + move)
        table += [dist.get(end, INF) if end != start else INF for end in ends]
    return table


def routes(plan, first, steps, outs):
    """The shortest route between each pair of doors of a plan, and whether there are any loops.

    A route is (4 * from + to, 4 * to + from, moves between sub-rooms, indexes in `steps`).
    """
    cells, moves, sides = flatten(plan)
    rooms = [first.get(ch) for ch in cells]
    ends = [4 * side[len(side) // 2] + s for s, side in enumerate(sides)]
    found = []
    loops = False
    settled = set()
    for start in sorted(ends) + [4 * p + s for s, side in enumerate(sides) for p in side if 4 * p + s not in ends]:
        if start in settled or not outs[rooms[start // 4] + start % 4 * 4]:
            continue
        dist = {start: 0}  # 4 * cell + side of the cell -> steps
        before = {}
        exits = set()
        for door in (queue := [start]):
            cell = door // 4
            row = rooms[cell] + door % 4 * 4
            for out in outs[row]:
                n = dist[door] + steps[row + out]
                leave = 4 * cell + out
                if leave in dist:
                    loops = True
                    if dist[leave] <= n:
                        continue
                dist[leave] = n
                before[leave] = door
                cell_after = cell + moves[out]
                if rooms[cell_after] is None:
                    exits.add(leave)
                    continue
                enter = 4 * cell_after + (out ^ 2)
                if enter in dist:
                    loops = True
                    if dist[enter] <= n + 1:
                        continue
                dist[enter] = n + 1
                before[enter] = leave
                queue.append(enter)
        # A plan has many openings per side. Treating it as a room with four doors is
        # only right if the other openings lead nowhere, so check that.
        assert not exits or start in ends and exits <= set(ends), "side opening is connected"
        # Routes work both ways, so the last of the connected doors has nothing to add.
        settled.add(max(exits, default=start))
        for door in exits:
            a, b = ends.index(start), ends.index(door)
            between, inside = 0, []
            while door != start:
                back = before[door]
                if back // 4 == door // 4:
                    inside.append(rooms[door // 4] + back % 4 * 4 + door % 4)
                else:
                    between += 1
                door = back
            found.append((4 * a + b, 4 * b + a, between, inside))
    return found, loops


def solve(text, expansions):
    rooms = parse(text)
    first = {name: 16 * i for i, name in enumerate(rooms)}  # where a room starts in `steps`
    steps = [n for _, walls in rooms.values() for n in mundane(walls)]
    connected = None
    for _ in range(expansions + 1):
        # Without loops, the routes only depend on which doors are connected.
        now = [n < INF for n in steps]
        if now != connected or loops:
            connected = now
            outs = {i: [out for out in range(4) if now[i + out]]
                    for i in range(0, len(steps), 4)}
            found = {name: routes(plan, first, steps, outs) for name, (plan, _) in rooms.items()}
            loops = any(loop for _, loop in found.values())
        after = [INF] * len(steps)
        for name, (pairs, _) in found.items():
            for there, back, between, inside in pairs:
                n = between + sum([steps[i] for i in inside])
                after[first[name] + there] = after[first[name] + back] = n
        steps = after
    return steps[first["T"] + 4 * 3 + 1]


def part1(text):
    return solve(text, 8)


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
