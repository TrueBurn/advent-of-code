# Directions: up, right, down, left. The opposite of d is (d + 2) % 4.
SHAPES = {"|": (0, 2), "-": (1, 3), "F": (1, 2), "7": (2, 3), "L": (0, 1), "J": (0, 3)}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def settle(text):
    """The grid as one string with a border of walls, its width, and per shape the tiles that can have it.

    Sets of tiles are numbers with one bit per tile, so that one operation handles all tiles.
    """
    rows = text.split()
    width = len(rows[0]) + 1
    grid = ("#" * width + "#".join(rows) + "#" * (width + 1)).encode()

    def tiles(chars):
        return int(grid.translate(bytes(49 if i in chars else 48 for i in range(256))), 2)

    wall = tiles(b"#")
    can = {s: tiles(b"." + s.encode()) for s in SHAPES}
    before = None
    while can != before:
        before = can.copy()
        for d, step in enumerate((-width, 1, width, -1)):
            # Can the neighbour in this direction connect to us, and can it not connect?
            link, no_link = 0, wall
            for s, shape in SHAPES.items():
                if (d + 2) % 4 in shape:
                    link |= can[s]
                else:
                    no_link |= can[s]
            if step > 0:
                link, no_link = link << step, no_link << step
            else:
                link, no_link = link >> -step, no_link >> -step
            for s, shape in SHAPES.items():
                can[s] &= link if d in shape else no_link

    some = several = 0
    for bits in can.values():
        several |= some & bits
        some |= bits
    assert some | wall == (1 << len(grid)) - 1, "contradiction"
    layers = {"#": wall, ".": several} | {s: bits & ~several for s, bits in can.items()}
    result = 0
    for ch, bits in layers.items():
        result |= int.from_bytes(f"{bits:0{len(grid)}b}".encode().translate(bytes.maketrans(b"01", bytes((0, ord(ch))))))
    return result.to_bytes(len(grid)).decode(), width, can


def unpad(grid, width):
    return [grid[i:i + width - 1] for i in range(width, len(grid) - width, width)]


def deduce(text):
    return unpad(*settle(text)[:2])


def print_time(grid):
    columns = list(zip(*grid))
    return sum(cost * (sum(r * row.count(ch) for r, row in enumerate(grid, 1))
                       + sum(1000 * c * column.count(ch) for c, column in enumerate(columns)))
               for ch, cost in COST.items())


def part1(text):
    return print_time(deduce(text))


class Loop:
    """The unsettled tiles, with edges between them that are on, off or unknown (None)."""

    def __init__(self, grid, width, can):
        steps = (-width, 1, width, -1)
        link, no_link = [], []
        for d in range(4):
            for table, wanted in (link, True), (no_link, False):
                bits = 0
                for s, shape in SHAPES.items():
                    if (d in shape) == wanted:
                        bits |= can[s]
                table.append(f"{bits:0{len(grid)}b}")
        self.fixed = {}  # tile -> neighbours that it certainly connects to
        p = grid.find(".")
        while p >= 0:
            self.fixed[p] = [p + step for step, table in zip(steps, no_link) if table[p] == "0"]
            p = grid.find(".", p + 1)
        self.edges = {p: {} for p in self.fixed}  # tile -> {neighbour: edge id}
        self.ends = []  # edge id -> its two tiles
        for p in self.fixed:
            for d in (1, 2):
                if link[d][p] == no_link[d][p] == "1":
                    q = p + steps[d]
                    self.edges[p][q] = self.edges[q][p] = len(self.ends)
                    self.ends.append((p, q))
        self.state = [None] * len(self.ends)
        self.missing = sum(2 - len(fixed) for fixed in self.fixed.values()) // 2  # edges still to turn on
        # For each end of a path: the other end.
        turn = [{s: sum(shape) - (d + 2) % 4 for s, shape in SHAPES.items()} for d in range(4)]
        self.other = {}
        for p, fixed in self.fixed.items():
            if p not in self.other:
                q = p
                if fixed:
                    q = fixed[0]
                    d = steps.index(q - p)
                    while (ch := grid[q]) != ".":
                        d = turn[d][ch]
                        q += steps[d]
                self.other[p] = q
                self.other[q] = p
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
            self.trail.append((e, a, b))
            if value:
                self.missing -= 1
                if a == v:
                    if self.missing:
                        return False
                else:
                    self.other[a], self.other[b] = b, a
                    # Joining both ends of a path would close the loop too early.
                    if self.missing > 1 and b in self.edges[a] and self.state[self.edges[a][b]] is None:
                        todo.append((self.edges[a][b], False))
            for p in (u, v):
                on = len(self.fixed[p])
                unknown = []
                for i in self.edges[p].values():
                    if self.state[i] is None:
                        unknown.append(i)
                    elif self.state[i]:
                        on += 1
                if on > 2 or on + len(unknown) < 2:
                    return False
                if on == 2:
                    todo += [(i, False) for i in unknown]
                elif on + len(unknown) == 2:
                    todo += [(i, True) for i in unknown]
        return True

    def undo(self, size):
        while len(self.trail) > size:
            e, a, b = self.trail.pop()
            u, v = self.ends[e]
            if self.state[e]:
                self.missing += 1
                if a != v:
                    self.other[a], self.other[b] = u, v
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
        if None in self.state and not self.probe():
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
    grid, width, can = settle(text)
    loop = Loop(grid, width, can)
    for e, (u, v) in enumerate(loop.ends):
        if loop.state[e] is None and loop.other[u] == v and loop.missing > 1:
            assert loop.set(e, False)
    assert loop.solve()
    names = {frozenset((-width, 1, width, -1)[d] for d in shape): s for s, shape in SHAPES.items()}
    tiles = list(grid)
    for p, around in loop.edges.items():
        on = loop.fixed[p] + [q for q, e in around.items() if loop.state[e]]
        tiles[p] = names[frozenset([q - p for q in on])]
    return unpad("".join(tiles), width)


def part2(text):
    return print_time(repair(text))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
