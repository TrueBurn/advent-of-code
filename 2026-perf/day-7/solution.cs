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
// It calculates modulo a prime (see Mod), so numbers stay small without looking for common factors.
static string Locate(string[] lines, string wanted)
{
    Dictionary<string, int> ids = new() { [wanted] = 0 };
    var waiting = lines.Select(line => Parse(line, ids)).ToList();
    // Equations with at most one location that is still open come first. They leave rows with a single location,
    // so the slow general case only sees what can't be followed one by one.
    List<((int Id, int Weight)[] Weights, long X, long Y)> equations = [];
    var known = new bool[ids.Count];
    while (waiting.RemoveAll(equation =>
    {
        if (equation.Weights.Count(w => !known[w.Id]) > 1) return false;
        foreach (var (id, _) in equation.Weights) known[id] = true;
        equations.Add(equation);
        return true;
    }) > 0) { }
    equations.AddRange(waiting);
    // A row has a weight per location, then the x and y they add up to.
    int locations = ids.Count;
    // Each earlier row uses its pivot, which has weight 1, to remove that location from all later rows.
    List<(int Pivot, (int Column, long Value)[] Row)> pivots = [];
    var row = new long[locations + 2];
    foreach (var (weights, x, y) in equations)
    {
        Array.Clear(row);
        foreach (var (id, weight) in weights) row[id] = Mod.Add(row[id], Mod.From(weight));
        (row[^2], row[^1]) = (Mod.From(x), Mod.From(y));
        foreach (var (column, other) in pivots)
            if (row[column] != 0)
            {
                long factor = Mod.P - row[column];
                foreach (var (c, value) in other) row[c] = Mod.Add(row[c], Mod.Multiply(value, factor));
            }

        // Never use the wanted location, 0, as a pivot, so that in the end it is alone in a row.
        int pivot = row.AsSpan(1).IndexOfAnyExcept(0) + 1;
        bool solved = row[0] != 0 && (pivot == 0 || pivot >= locations);
        if (!solved && pivot == 0) continue;
        if (!solved && pivot >= locations) throw new InvalidOperationException("Contradiction");
        long inverse = Mod.Inverse(row[solved ? 0 : pivot]);
        if (solved) return $"{Whole(row[^2])},{Whole(row[^1])}";
        List<(int Column, long Value)> kept = [];
        for (int c = 0, gap; (gap = row.AsSpan(c).IndexOfAnyExcept(0)) >= 0; c++)
        {
            c += gap;
            kept.Add((c, Mod.Multiply(row[c], inverse)));
        }
        pivots.Add((pivot, [.. kept]));

        // A fraction would end up as a huge number.
        long Whole(long value) => Mod.Signed(Mod.Multiply(value, inverse)) is > -1L << 40 and < 1L << 40 and var whole
            ? whole : throw new InvalidOperationException($"{wanted} is not on the grid");
    }
    throw new InvalidOperationException($"{wanted} can't be located");
}

static ((int Id, int Weight)[] Weights, long X, long Y) Parse(string line, Dictionary<string, int> ids)
{
    return line.Split(' ', ',') switch
    {
        [var a, _, "at", var x, var y] => ([(Id(a), 1)], long.Parse(x), long.Parse(y)),
        [var a, _, "between", var b, "and", var c] => ([(Id(a), 2), (Id(b), -1), (Id(c), -1)], 0, 0),
        [var a, _, var x, var y, "from", var b] => ([(Id(a), 1), (Id(b), -1)], long.Parse(x), long.Parse(y)),
        _ => throw new FormatException(line),
    };

    int Id(string name) => ids.TryGetValue(name, out int id) ? id : ids[name] = ids.Count;
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}

// Arithmetic modulo the prime 2^61 - 1. A true non-zero weight looks like zero with a chance of about 1 in 10^18.
static class Mod
{
    public const long P = (1L << 61) - 1;

    public static long From(long value) => (value % P + P) % P;

    public static long Signed(long value) => value > P / 2 ? value - P : value;

    public static long Add(long a, long b) => a + b >= P ? a + b - P : a + b;

    public static long Multiply(long a, long b)
    {
        // 2^61 is 1 modulo P, so the bits from 61 up can be added to the bits below.
        long high = Math.BigMul(a, b, out long low);
        return Add(low & P, high << 3 | low >>> 61);
    }

    // Fermat: a^(P - 2) is the inverse of a.
    public static long Inverse(long a)
    {
        long result = 1;
        for (long power = P - 2; power > 0; power >>= 1, a = Multiply(a, a))
            if ((power & 1) != 0) result = Multiply(result, a);
        return result;
    }
}
