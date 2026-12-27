if (args is ["test"])
{
    Check(16, Part1("obbvb"));
    Check(11, Part1("roygbv"));
    Check(30, Part1("vbgyor"));
    Check(35, Part1("vvvvvv"));
    Check(32, Part2("rybryb"));
    Check(33, Part2("vrvbvg"));
    Check(55, Part2("groovyyoyo"));
    Check(103, Part2("roygbvroygbvroygbv"));
    return;
}

string program = File.ReadAllText("input.txt").Trim();
Console.WriteLine($"Part 1: {Part1(program)}");
Console.WriteLine($"Part 2: {Part2(program)}");

static int Part1(string program)
{
    int position = 0, total = 0;
    foreach (char color in program)
    {
        int target = "roygbv".IndexOf(color);
        // 1..6: staying on the same color means a full lap.
        total += (target - position + 5) % 6 + 1;
        position = target;
    }
    return total;
}

// The furthest next color is the current one, then each color before it, going backwards around the cycle.
static int Part2(string program)
{
    var left = program.CountBy(color => color).ToDictionary();
    var rearranged = new System.Text.StringBuilder();
    for (int position = 0; rearranged.Length < program.Length; position = (position + 5) % 6)
    {
        char color = "roygbv"[position];
        rearranged.Append(color, left.GetValueOrDefault(color));
        left[color] = 0;
    }
    return Part1(rearranged.ToString());
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
