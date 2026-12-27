"""Same four kernels in every language; the checksums must match."""
from time import perf_counter


def randoms(n, x=1):
    out = []
    for _ in range(n):
        x = x * 48271 % 2147483647
        out.append(x)
    return out


def squares():
    n = 500
    r = randoms(n * n)
    g = [v % 8 == 0 for v in r]
    total = 0
    for i in range(n * n):
        if not g[i]:
            continue
        for k in range(1, n - max(i // n, i % n)):
            if g[i + k] and g[i + k * n] and g[i + k * n + k]:
                total += 1
    return total


def counting():
    counts = {}
    for v in randoms(2000000):
        k = v % 300007
        counts[k] = counts.get(k, 0) + 1
    return sum(c * c for c in counts.values())


def flood():
    n = 1500
    wall = [v % 4 == 0 for v in randoms(n * n)]
    for i in range(n):  # solid border, so neighbours never leave the grid
        wall[i] = wall[n * n - 1 - i] = wall[i * n] = wall[i * n + n - 1] = True
    start = n * (n // 2) + n // 2
    wall[start] = False
    dist = [-1] * (n * n)
    dist[start] = 0
    queue = [start]
    for p in queue:
        for q in (p - 1, p + 1, p - n, p + n):
            if not wall[q] and dist[q] < 0:
                dist[q] = dist[p] + 1
                queue.append(q)
    return len(queue) * 10000 + dist[queue[-1]]


def sorting():
    r = randoms(1000000)
    r.sort()
    return sum(r[i] for i in range(0, 1000000, 1000))


for f in (squares, counting, flood, sorting):
    t = perf_counter()
    result = f()
    print(f.__name__, round((perf_counter() - t) * 1000, 1), result)
