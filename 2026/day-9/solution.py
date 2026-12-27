# Directions: up, right, down, left. The opposite of d is (d + 2) % 4.
STEPS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
SHAPES = {"#": (), "|": (0, 2), "-": (1, 3), "F": (1, 2), "7": (2, 3), "L": (0, 1), "J": (0, 3)}
COST = {"#": 0, ".": 0, "|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def deduce(text):
    grid = text.split()
    options = {(r, c): "|-F7LJ" if ch == "." else ch for r, row in enumerate(grid) for c, ch in enumerate(row)}
    queue = list(options)
    while queue:
        r, c = queue.pop()
        around = [(r + dr, c + dc) for dr, dc in STEPS]
        # For each direction: can the neighbour connect to us, and can it not connect?
        links = [{(d + 2) % 4 in SHAPES[s] for s in options.get(p, "#")} for d, p in enumerate(around)]
        left = "".join(s for s in options[r, c] if all((d in SHAPES[s]) in links[d] for d in range(4)))
        if left != options[r, c]:
            assert left, "contradiction"
            options[r, c] = left
            queue += [p for p in around if p in options]
    return ["".join(options[r, c] if len(options[r, c]) == 1 else "." for c in range(len(row)))
            for r, row in enumerate(grid)]


def print_time(grid):
    return sum(COST[ch] * (1 + r + 1000 * c) for r, row in enumerate(grid) for c, ch in enumerate(row))


def part1(text):
    return print_time(deduce(text))


class Loop:
    """Edges between neighbouring tiles, each on, off or unknown (None)."""

    def __init__(self, grid):
        self.tiles = {(r, c): ch for r, row in enumerate(grid) for c, ch in enumerate(row) if ch != "#"}
        self.edges = {p: {} for p in self.tiles}  # tile -> {neighbour: edge id}
        self.ends = []  # edge id -> its two tiles
        for r, c in self.tiles:
            for q in ((r, c + 1), (r + 1, c)):
                if q in self.tiles:
                    self.edges[r, c][q] = self.edges[q][r, c] = len(self.ends)
                    self.ends.append(((r, c), q))
        self.state = [None] * len(self.ends)
        # For each end of a path: the other end, and the number of tiles in the path.
        self.other = {p: p for p in self.tiles}
        self.length = dict.fromkeys(self.tiles, 1)
        self.trail = []

    def set(self, edge, value):
        """Set an edge and everything that follows from it. False on a contradiction."""
        todo = [(edge, value)]
        while todo:
            e, value = todo.pop()
            if self.state[e] is not None:
                if self.state[e] != value:
                    return False
                continue
            self.state[e] = value
            u, v = self.ends[e]
            a, b = self.other[u], self.other[v]
            self.trail.append((e, a, b, self.length[a], self.length[b]))
            if value:
                length = self.length[a] + self.length[b]
                if a == v:
                    if self.length[a] != len(self.tiles):
                        return False
                else:
                    self.other[a], self.other[b] = b, a
                    self.length[a] = self.length[b] = length
                    # Joining both ends of a path would close the loop too early.
                    if length < len(self.tiles) and b in self.edges[a] and self.edges[a][b] != e:
                        if self.state[self.edges[a][b]] is None:
                            todo.append((self.edges[a][b], False))
            for p in (u, v):
                around = self.edges[p].values()
                on = sum(self.state[i] is True for i in around)
                unknown = [i for i in around if self.state[i] is None]
                if on > 2 or on + len(unknown) < 2:
                    return False
                if on == 2:
                    todo += [(i, False) for i in unknown]
                elif on + len(unknown) == 2:
                    todo += [(i, True) for i in unknown]
        return True

    def undo(self, size):
        while len(self.trail) > size:
            e, a, b, length_a, length_b = self.trail.pop()
            u, v = self.ends[e]
            if self.state[e] and a != v:
                self.other[a], self.other[b] = u, v
                self.length[a], self.length[b] = length_a, length_b
            self.state[e] = None

    def probe(self):
        """Rule out values that lead to a contradiction, until nothing changes."""
        changed = True
        while changed:
            changed = False
            for e in range(len(self.state)):
                for value in (True, False):
                    if self.state[e] is None:
                        size = len(self.trail)
                        ok = self.set(e, value)
                        self.undo(size)
                        if not ok:
                            changed = True
                            if not self.set(e, not value):
                                return False
        return True

    def solve(self):
        if not self.probe():
            return False
        if None not in self.state:
            return True
        guess = self.state.index(None)
        size = len(self.trail)
        for value in (True, False):
            if self.set(guess, value) and self.solve():
                return True
            self.undo(size)
        return False


def repair(text):
    grid = text.split()
    loop = Loop(grid)
    for (r, c), ch in loop.tiles.items():
        for d, (dr, dc) in enumerate(STEPS):
            edge = loop.edges[r, c].get((r + dr, c + dc))
            if edge is not None and ch != ".":
                assert loop.set(edge, d in SHAPES[ch])
    # Tiles with only two neighbours are settled without any given shape nearby.
    for around in loop.edges.values():
        if len(around) == 2:
            assert all(loop.set(e, True) for e in around.values())
    assert loop.solve()
    names = {shape: ch for ch, shape in SHAPES.items()}

    def shape(r, c):
        edges = loop.edges.get((r, c), {})
        return names[tuple(d for d, (dr, dc) in enumerate(STEPS)
                           if (r + dr, c + dc) in edges and loop.state[edges[r + dr, c + dc]])]

    return ["".join(shape(r, c) for c in range(len(row))) for r, row in enumerate(grid)]


def part2(text):
    return print_time(repair(text))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
