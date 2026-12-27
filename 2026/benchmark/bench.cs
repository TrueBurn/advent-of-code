// Same four kernels in every language; the checksums must match.
using System.Diagnostics;
using System.Globalization;

foreach (var (name, kernel) in new (string, Func<long>)[] { ("squares", Squares), ("counting", Counting), ("flood", Flood), ("sorting", Sorting) })
{
    var timer = Stopwatch.StartNew();
    long result = kernel();
    Console.WriteLine(string.Create(CultureInfo.InvariantCulture, $"{name} {timer.Elapsed.TotalMilliseconds:F1} {result}"));
}

static List<long> Randoms(int n)
{
    var values = new List<long>();
    long x = 1;
    for (int i = 0; i < n; i++)
    {
        x = x * 48271 % 2147483647;
        values.Add(x);
    }
    return values;
}

static long Squares()
{
    const int n = 500;
    var g = Randoms(n * n).Select(v => v % 8 == 0).ToArray();
    long total = 0;
    for (int i = 0; i < n * n; i++)
    {
        if (!g[i]) continue;
        int end = n - Math.Max(i / n, i % n);
        for (int k = 1; k < end; k++)
            if (g[i + k] && g[i + k * n] && g[i + k * n + k]) total++;
    }
    return total;
}

static long Counting()
{
    var counts = new Dictionary<long, long>();
    foreach (long v in Randoms(2000000)) counts[v % 300007] = counts.GetValueOrDefault(v % 300007) + 1;
    return counts.Values.Sum(c => c * c);
}

static long Flood()
{
    const int n = 1500;
    var wall = Randoms(n * n).Select(v => v % 4 == 0).ToArray();
    // Solid border, so neighbours never leave the grid.
    for (int i = 0; i < n; i++) wall[i] = wall[n * n - 1 - i] = wall[i * n] = wall[i * n + n - 1] = true;
    int start = n * (n / 2) + n / 2;
    wall[start] = false;
    var dist = new long[n * n];
    Array.Fill(dist, -1);
    dist[start] = 0;
    var queue = new List<int> { start };
    for (int at = 0; at < queue.Count; at++)
    {
        int p = queue[at];
        foreach (int q in (ReadOnlySpan<int>)[p - 1, p + 1, p - n, p + n])
        {
            if (wall[q] || dist[q] >= 0) continue;
            dist[q] = dist[p] + 1;
            queue.Add(q);
        }
    }
    return queue.Count * 10000L + dist[queue[^1]];
}

static long Sorting()
{
    var r = Randoms(1000000);
    r.Sort();
    long total = 0;
    for (int i = 0; i < r.Count; i += 1000) total += r[i];
    return total;
}
