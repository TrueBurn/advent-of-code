from math import isqrt


def parse(text):
    graph = {}
    for line in text.split():
        a, others = line.split("-")
        for b in others.split(","):
            for one, other in (a, b), (b, a):
                if one not in graph:
                    graph[one] = set()
                graph[one].add(other)
    return graph


def distances(graph, start):
    dist = {start: 0}
    queue = [start]
    for a in queue:
        after = dist[a] + 1
        for b in graph[a]:
            if b not in dist:
                dist[b] = after
                queue.append(b)
    return dist


def corner_distances(graph):
    """The last coordinate, and the distances from two corners on the same side."""
    last = isqrt(len(graph)) - 1
    corners = [n for n in graph if len(graph[n]) == 2]
    a = distances(graph, corners[0])
    return last, a, distances(graph, next(n for n in corners if a[n] == last))


def middle(last, a, b):
    # Only the middle is equally far (size - 1 steps) from both corners.
    [n] = [n for n in a if a[n] == b[n] == last]
    return int(n)


def light_position(last, a, b, anchors=((47, 30), (29, 59), (56, 35)), light=2026):
    # a = x + y and b = (last - x) + y, in some orientation
    pos = {n: ((a[str(n)] - b[str(n)] + last) // 2, (a[str(n)] + b[str(n)] - last) // 2) for n in (1, 2, 3, light)}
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


def part1(text):
    return middle(*corner_distances(parse(text)))


def part2(text, *example):
    return light_position(*corner_distances(parse(text)), *example)


if __name__ == "__main__":
    text = open("input.txt").read()
    found = corner_distances(parse(text))  # the work that both parts share
    print(f"Part 1: {middle(*found)}")
    print(f"Part 2: {light_position(*found)}")
