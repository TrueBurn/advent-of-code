if (args is ["test"])
{
    string[] example = ["Seed: abcde", "Password start: 60", "Password length: 8"];
    Check("dceacbed", Part1(example));
    Check("edebcaac", Part2(example));
    Check("abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc",
        Password("abcde", 1, 71));
    return;
}

string[] lines = File.ReadAllLines("input.txt");
Console.WriteLine($"Part 1: {Part1(lines)}");
Console.WriteLine($"Part 2: {Part2(lines)}");

static string Part1(string[] lines) => Solve(lines, 0);

static string Part2(string[] lines) => Solve(lines, 100_000_000_000_000);

static string Solve(string[] lines, long extraStart)
{
    string[] values = [.. lines.Where(l => l != "").Select(l => l.Split(": ")[1])];
    return Password(values[0], extraStart + long.Parse(values[1]), int.Parse(values[2]));
}

static string Password(string seed, long start, int length) =>
    string.Concat(Enumerable.Range(0, length).Select(i => Letter(seed, start + i)));

// Traces a 1-based position back to the seed instead of building the string.
static char Letter(string seed, long position)
{
    while (position > seed.Length)
    {
        // Step n appends positions seed + n(n-1)/2 + 1 .. seed + n(n+1)/2, copied from 2n-1 down to n.
        long added = position - seed.Length;
        long n = (long)Math.Sqrt(2.0 * added);
        while (n * (n - 1) / 2 >= added) n--;
        while (n * (n + 1) / 2 < added) n++;
        position = 2 * n - (added - n * (n - 1) / 2);
    }
    return seed[(int)position - 1];
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
