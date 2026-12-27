from itertools import combinations
from math import inf, prod
from posix import _exit, close, fork, pipe, read, write  # like os, but that takes longer to load


def explore(grid, width, start):
    """Distance to every cell that can be reached, nearest first."""
    dist = {start: 0}
    for p in (queue := [start]):
        after = dist[p] + 1
        for q in (p + width, p - width, p + 1, p - 1):
            if grid[q] != "#" and q not in dist:
                dist[q] = after
                queue.append(q)
    return dist


def fewest(region):
    # Robots are interchangeable, so blocking never matters: a blocked robot can
    # swap goals with the one in its way. That leaves a cheapest assignment.
    width = region.index("\n") + 1
    shelters = [explore(region, width, p) for p, ch in enumerate(region) if ch == "S"]
    best = {0: 0}  # set of used shelters -> cost
    for robot in [p for p, ch in enumerate(region) if ch == "@"]:
        after = {}
        for used, cost in best.items():
            for i, dist in enumerate(shelters):
                if robot in dist and not used >> i & 1:
                    key = used | 1 << i
                    after[key] = min(after.get(key, inf), cost + dist[robot])
        best = after
    return min(best.values())


def part1(text):
    return prod(map(fewest, text.strip().split("\n\n")))


def word_bound(mazes, steps):
    """Lower bound from the shortest way to the goal of each robot, as a word of moves.

    In a maze without loops, the instructions must contain that word, with other moves in
    between. So for two robots they are at least as long as the shortest common supersequence.
    """
    depth, parent, move, leaf = {}, {}, {}, {}
    loops = sum(q != p for p in steps for q in steps[p]) > 2 * (len(steps) - len(mazes))
    for maze in mazes:
        depth |= maze
        for p in maze:
            for d, q in enumerate(steps[p]):
                if maze[q] < maze[p]:
                    # With only one kind of move, the bound is just the longest distance.
                    parent[p], move[p] = q, 0 if loops else d
        for p in reversed(maze):
            if p in parent:
                leaf[parent[p]] = leaf.setdefault(p, p)
    def column(maze, end):
        """For each cell of the maze: bits that count what its word adds to the word of `end`."""
        places = [0] * 4
        p = end
        while p in parent:
            places[move[p]] |= 1 << depth[p] - 1
            p = parent[p]
        # Longest common subsequence with one bit per letter (Hyyro).
        bits = {}
        for p in maze:
            if p in parent:
                v = bits[parent[p]]
                both = v & places[move[p]]
                bits[p] = v + both | v ^ both
            else:
                bits[p] = (1 << depth[end]) - 1
        return bits

    columns = [{} for _ in mazes]  # per maze: cell b of another maze -> column for its leaf, bits up to b
    pairs = [(i, j, columns[i]) for i, j in combinations(range(len(mazes)), 2)]

    def bound(state, _):
        most = 0
        for i, j, known in pairs:
            b = state[j]
            if b not in known:
                end = leaf.get(b, b)
                if end not in known:
                    known[end] = column(mazes[i], end), (1 << depth[end]) - 1
                known[b] = known[end][0], (1 << depth[b]) - 1
            bits, mask = known[b]
            a = state[i]
            n = depth[a] + (bits[a] & mask).bit_count()
            if n > most:
                most = n
        return most

    return bound


def pair_bound(goals, steps, width, size):
    """Lower bound from the exact number of instructions for every two robots."""
    size += -size % 8
    row = size // 8
    moves = []
    every = sum(1 << p * size for p in range(size))
    full = (1 << size * size) - 1
    for d, step in enumerate((width, -width, 1, -1)):
        can = [p for p in steps if steps[p][d] != p]
        for shift, mask in ((step, every * sum(1 << p for p in can)),
                            (step * size, sum(((1 << size) - 1) << p * size for p in can))):
            moves.append((shift, mask, full ^ mask))
    # Bit a * size + b: can robots at a and b both reach their goals within r instructions?
    near = sum(1 << a * size + b for a in goals for b in goals)
    far = []  # r -> cell a -> bits of the cells b for which they can't

    def bound(state, r):
        nonlocal near
        while len(far) <= r:
            data = (full ^ near).to_bytes(size * row, "little")
            far.append({p: int.from_bytes(data[p * row:p * row + row], "little") for p in steps})
            before = near
            for i in range(0, 8, 2):
                x = before
                for shift, can, stay in moves[i:i + 2]:
                    x = ((x >> shift if shift > 0 else x << -shift) & can) | (x & stay)
                near |= x
        places = 0
        for p in state:
            places |= 1 << p
        rows = far[r]
        for p in state:
            if rows[p] & places:
                return r + 1
        return r

    return bound


def broadcast(region):
    """A* over the positions of all robots, each in a maze of its own."""
    width = region.index("\n") + 1
    mazes = [explore(region, width, p) for p, ch in enumerate(region) if ch == "S"]
    start = []
    for maze in mazes:
        [robot] = [p for p in maze if region[p] == "@"]
        start.append(robot)
    start = tuple(start)
    goal = tuple([next(iter(maze)) for maze in mazes])
    steps = {p: [q if region[q] != "#" else p for q in (p + width, p - width, p + 1, p - 1)]
             for maze in mazes for p in maze}
    if len(start) < 4:
        bound = word_bound(mazes, steps)
    else:
        bound = pair_bound(goal, steps, width, len(region))
    seen = set()
    total = 0
    waiting = {0: [(0, start)]}  # lower bound for the whole route -> states
    while True:
        todo = waiting.pop(total, [])
        while todo:
            done, state = todo.pop()
            if state in seen:
                continue
            least = done + bound(state, total - done)
            if least > total:
                waiting.setdefault(least, []).append((done, state))
                continue
            if state == goal:
                return done
            seen.add(state)
            done += 1
            for after in zip(*[steps[p] for p in state]):
                if after not in seen:
                    todo.append((done, after))
        total += 1


def part2(text):
    # A second process takes the largest region, which is about as much work as all others together.
    *others, largest = sorted(text.strip().split("\n\n"), key=len)
    result, send = pipe()
    if not fork():
        write(send, b"%d" % broadcast(largest))
        _exit(0)
    close(send)  # so that reading ends, even if the other process fails
    return prod(map(broadcast, others)) * int(read(result, 99))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}", flush=True)
    print(f"Part 2: {part2(text)}")
