using System.Numerics;

if (args is ["test"])
{
    Check(4268, Part1("[9] [*9] [/2] [1->9] [oct] [bksp]"));
    Check(35332647, Part2("[9] [*9] [/2] [1->9] [oct] [bksp]"));
    Check(808, Press(101, "1->8"));
    Check(8, Press(0, "0->8"));
    Check(1353, Press(123, "*11"));
    Check(16, Press(118, "/7"));
    Check(255, Press(Press(123, "oct"), "oct"));
    Check(0, Press(Press(26, "bksp"), "bksp"));
    return;
}

string input = File.ReadAllText("input.txt");
Console.WriteLine($"Part 1: {Part1(input)}");
Console.WriteLine($"Part 2: {Part2(input)}");


static BigInteger Part1(string input) => SumReachable(input, presses: 3, limit: null);

static BigInteger Part2(string input) => SumReachable(input, presses: int.MaxValue, limit: 9999);

static BigInteger SumReachable(string input, int presses, int? limit)
{
    string[] buttons = [.. input.Split((char[])['[', ']', ' ', '\n'], StringSplitOptions.RemoveEmptyEntries)];
    HashSet<BigInteger> seen = [0];
    List<BigInteger> frontier = [0];
    for (int i = 0; i < presses && frontier.Count > 0; i++)
        frontier = [.. frontier.SelectMany(n => buttons.Select(b => Press(n, b))).Where(n => !(n > limit) && seen.Add(n))];
    return seen.Aggregate(BigInteger.Zero, (sum, n) => sum + n);
}

static BigInteger Press(BigInteger n, string button)
{
    if (button == "oct") return ToOctal(n);
    if (button == "bksp") return n / 10;
    if (button[0] == '*') return n * int.Parse(button[1..]);
    if (button[0] == '/') return n / int.Parse(button[1..]);
    if (button.Split("->") is [var from, var to])
        return BigInteger.Parse(n.ToString().Replace(from, to));
    return BigInteger.Parse(n + button);
}

static BigInteger ToOctal(BigInteger n)
{
    BigInteger result = 0, place = 1;
    for (; n > 0; n /= 8, place *= 10)
        result += n % 8 * place;
    return result;
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
