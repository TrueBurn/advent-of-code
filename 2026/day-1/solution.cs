if (args is ["test"])
{
    int[] example = [57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76, 43, 78, 57, 45, 57, 76, 43, 43, 76];
    Check(186276L, Part1(example));
    Check(193050L, Part2(example));
    return;
}

int[] ids = [.. File.ReadLines("input.txt").Where(l => l != "").Select(int.Parse)];
Console.WriteLine($"Part 1: {Part1(ids)}");
Console.WriteLine($"Part 2: {Part2(ids)}");

static long Part1(int[] ids) => ProductOfFirst3(ids.CountBy(id => id).OrderByDescending(kv => kv.Value));

static long Part2(int[] ids) => ProductOfFirst3(ids.CountBy(id => id).OrderBy(kv => kv.Value));

static long ProductOfFirst3(IEnumerable<KeyValuePair<int, int>> counts) =>
    counts.Take(3).Aggregate(1L, (product, kv) => product * kv.Key);

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
