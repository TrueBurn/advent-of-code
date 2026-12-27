from collections import defaultdict
from math import isqrt


def parse(text):
    graph = defaultdict(set)
    for line in text.split():
        a, others = line.split("-")
        for b in others.split(","):
            graph[int(a)].add(int(b))
            graph[int(b)].add(int(a))
    return graph


def distances(graph, start):
    dist = {start: 0}
    queue = [start]
    for a in queue:
        for b in graph[a]:
            if b not in dist:
                dist[b] = dist[a] + 1
                queue.append(b)
    return dist


def part1(text):
    graph = parse(text)
    size = isqrt(len(graph))
    corners = [distances(graph, n) for n in graph if len(graph[n]) == 2]
    # Only the middle is equally far (size - 1 steps) from all four corners.
    [middle] = [n for n in graph if all(d[n] == size - 1 for d in corners)]
    return middle


def coordinates(graph):
    """Untangled positions, in some orientation."""
    last = isqrt(len(graph)) - 1
    corners = [n for n in graph if len(graph[n]) == 2]
    a = distances(graph, corners[0])
    b = distances(graph, next(n for n in corners if a[n] == last))
    # a = x + y and b = (last - x) + y
    return {n: ((a[n] - b[n] + last) // 2, (a[n] + b[n] - last) // 2) for n in graph}


def part2(text, anchors=((47, 30), (29, 59), (56, 35)), light=2026):
    pos = coordinates(parse(text))
    found = set()
    for xx, xy, yx, yy in ((a, 0, 0, b) for a in (1, -1) for b in (1, -1)):
        for m in ((xx, xy, yx, yy), (yx, yy, xx, xy)):
            def place(n):
                x, y = pos[n][0] - pos[1][0], pos[n][1] - pos[1][1]
                return anchors[0][0] + m[0] * x + m[1] * y, anchors[0][1] + m[2] * x + m[3] * y

            if all(place(n) == p for n, p in enumerate(anchors, 1)):
                found.add(place(light))
    [(x, y)] = found
    return f"{x},{y}"


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
