using System.Numerics;

if (args is ["test"])
{
    string[] example =
    [
        "A is at 10606,13707", "B is +17,-161 from A", "C is -91,+60 from D", "E is at 10379,13888",
        "G is +0,-0 from H", "SHOVEL is between F and C", "F is at 9960,13817", "D is between E and B",
    ];
    Check("10185,13797", Locate(example, "SHOVEL"));
    // Part 2 has no example of its own. This one, made from part 1's, only works when following instructions backwards.
    Check("10623,13546", Locate(["D is at 10501,13717", "E is at 10379,13888", "D is between E and X"], "X"));
    Check("10606,13707", Locate(["B is at 10623,13546", "B is +17,-161 from X"], "X"));
    // Here X needs two equations at once: A + X = 2 * (4,6) and X - A = (2,2).
    Check("5,7", Locate(["M is at 4,6", "M is between A and X", "X is +2,+2 from A"], "X"));
    return;
}

string[] lines = [.. File.ReadLines("input.txt").Where(l => l != "")];
Console.WriteLine($"Part 1: {Locate(lines, "SHOVEL")}");
Console.WriteLine($"Part 2: {Locate(lines, "X")}");

// Each instruction is a linear equation in the unknown locations. Following them one by one is not enough for part 2,
// where some locations are only pinned down by several equations together, so this uses Gaussian elimination.
static string Locate(string[] lines, string wanted)
{
    // Each row uses its pivot to remove that location from all later rows.
    List<(string Pivot, Row Row)> pivots = [];
    foreach (string line in lines)
    {
        var row = Parse(line);
        foreach (var (name, other) in pivots)
            if (row.Weights.TryGetValue(name, out var weight))
                row = Combine(row, other.Weights[name], other, -weight);
        if (row.Weights.Count == 0)
        {
            if (row.X != 0 || row.Y != 0) throw new InvalidOperationException($"Contradiction: {line}");
            continue;
        }
        // Never use the wanted location as a pivot, so that in the end it is alone in a row.
        if (row.Weights.Keys.FirstOrDefault(name => name != wanted) is { } pivot)
        {
            pivots.Add((pivot, row));
            continue;
        }
        var factor = row.Weights[wanted];
        if (row.X % factor != 0 || row.Y % factor != 0) throw new InvalidOperationException($"{wanted} is not on the grid");
        return $"{row.X / factor},{row.Y / factor}";
    }
    throw new InvalidOperationException($"{wanted} can't be located");
}

static Row Combine(Row a, BigInteger timesA, Row b, BigInteger timesB)
{
    var weights = a.Weights.ToDictionary(kv => kv.Key, kv => kv.Value * timesA);
    foreach (var (name, weight) in b.Weights)
        weights[name] = weights.GetValueOrDefault(name) + weight * timesB;
    BigInteger x = a.X * timesA + b.X * timesB, y = a.Y * timesA + b.Y * timesB;
    // Dividing by the common factor keeps the numbers small.
    var common = weights.Values.Aggregate(BigInteger.GreatestCommonDivisor(x, y), BigInteger.GreatestCommonDivisor);
    if (common.IsZero) common = 1;
    return new(weights.Where(kv => !kv.Value.IsZero).ToDictionary(kv => kv.Key, kv => kv.Value / common), x / common, y / common);
}

static Row Parse(string line) => line.Split(' ', ',') switch
{
    [var a, _, "at", var x, var y] => new(new() { [a] = 1 }, long.Parse(x), long.Parse(y)),
    [var a, _, "between", var b, "and", var c] => new(new() { [a] = 2, [b] = -1, [c] = -1 }, 0, 0),
    [var a, _, var x, var y, "from", var b] => new(new() { [a] = 1, [b] = -1 }, long.Parse(x), long.Parse(y)),
    _ => throw new FormatException(line),
};

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}

record Row(Dictionary<string, BigInteger> Weights, BigInteger X, BigInteger Y);
