if (args is ["test"])
{
    string[] example =
    [
        "acc = acc + 48 if acc < 460", "acc = 1538 - acc", "acc = 2109 - acc if acc > 1055", "acc = acc + 513",
        "acc = acc + -8 if acc > 1554", "acc = 3937 - acc", "acc = 4773 - acc if acc > 2385",
        "acc = acc + 1 if acc > 2380", "acc = 4765 - acc if acc < 2382", "acc = acc + -1 if acc < 2384",
        "acc = 4769 - acc if acc < 2385", "acc = acc + -359",
    ];
    Check(3545L, Run(Parse(example), 2026));
    Check(40, CountInputs(Parse(example), 2026));
    return;
}

var program = Parse(File.ReadAllLines("input.txt"));
Console.WriteLine($"Part 1: {Run(program, 2026)}");
Console.WriteLine($"Part 2: {CountInputs(program, 2026)}");

static Instruction[] Parse(string[] lines) =>
    [.. lines.Where(l => l != "").Select(l => l.Split(' ')).Select(w => new Instruction(
        Negate: w[2] != "acc",
        X: long.Parse(w[2] == "acc" ? w[4] : w[2]),
        Condition: w.Length > 5 ? w[7][0] : ' ',
        Y: w.Length > 5 ? long.Parse(w[8]) : 0))];

static long Run(Instruction[] program, long acc)
{
    foreach (var i in program)
        if (i.Condition == ' ' || (i.Condition == '<' ? acc < i.Y : acc > i.Y))
            acc = i.Negate ? i.X - acc : acc + i.X;
    return acc;
}

// Tracks, for every accumulator value, how many inputs lead to it. That is a step function, and one instruction
// cuts it at a single place and moves one side, so the number of steps grows slowly.
static long CountInputs(Instruction[] program, long output)
{
    // Stands in for infinity: far beyond every value the program can compare with, even after all shifts.
    // It also limits every count to the 2 * Far + 1 inputs there are, which fits in a long.
    const long Far = 1_000_000_000_000_000_000;
    List<(long Low, long High, long Count)> steps = [(-Far, Far, 1)];
    foreach (var i in program)
    {
        List<(long At, long Change)> changes = [];
        foreach (var (low, high, count) in steps)
        {
            // [from, to] is the part of this step that the instruction changes.
            long from = i.Condition == '>' ? Math.Max(low, i.Y + 1) : low;
            long to = i.Condition == '<' ? Math.Min(high, i.Y - 1) : high;
            if (from > to) { Add(low, high, count); continue; }
            Add(low, from - 1, count);
            Add(to + 1, high, count);
            if (i.Negate) Add(i.X - to, i.X - from, count);
            else Add(from + i.X, to + i.X, count);
        }

        changes.Sort((a, b) => a.At.CompareTo(b.At));
        steps = [];
        long current = 0;
        long start = 0;
        for (int c = 0; c < changes.Count;)
        {
            long at = changes[c].At, change = 0;
            for (; c < changes.Count && changes[c].At == at; c++) change += changes[c].Change;
            if (change == 0) continue;
            if (current != 0) steps.Add((start, at - 1, current));
            (start, current) = (at, current + change);
        }

        void Add(long low, long high, long count)
        {
            if (low > high) return;
            changes.Add((low, count));
            changes.Add((high + 1, -count));
        }
    }
    return steps.Where(s => s.Low <= output && output <= s.High).Select(s => s.Count).SingleOrDefault();
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}

record Instruction(bool Negate, long X, char Condition, long Y);
