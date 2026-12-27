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

static long Part1(string input) => SumReachable(input, presses: 3, limit: long.MaxValue);

static long Part2(string input) => SumReachable(input, presses: int.MaxValue, limit: 9999);

static long SumReachable(string input, int presses, long limit)
{
    Button[] buttons = [.. input.Split((char[])['[', ']', ' ', '\r', '\n'], StringSplitOptions.RemoveEmptyEntries).Select(b => new Button(b))];
    var seenSmall = new bool[10_000];
    HashSet<long> seenLarge = [];
    List<long> frontier = [0];
    seenSmall[0] = true;
    long sum = 0;
    for (int i = 0; i < presses && frontier.Count > 0; i++)
    {
        List<long> reached = [];
        foreach (long n in frontier)
            foreach (var button in buttons)
            {
                long next = button.Press(n);
                if (next > limit || (next < seenSmall.Length ? seenSmall[next] : !seenLarge.Add(next))) continue;
                if (next < seenSmall.Length) seenSmall[next] = true;
                reached.Add(next);
                checked { sum += next; }
            }
        frontier = reached;
    }
    return sum;
}

static long Press(long n, string button) => new Button(button).Press(n);

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}

// Works on numbers instead of strings. Numbers that don't fit in a long raise an OverflowException.
class Button
{
    readonly char kind;
    readonly string from;
    readonly long to;
    // Ten to the power of the number of digits in to.
    readonly long toScale;

    public Button(string label)
    {
        string[] parts = label.Split("->");
        kind = parts.Length == 2 ? '>' : char.IsDigit(label[0]) ? '+' : label[0];
        string value = kind is '*' or '/' ? label[1..] : kind is 'o' or 'b' ? "0" : parts[^1];
        from = parts[0];
        to = long.Parse(value);
        toScale = value.Aggregate(1L, (scale, _) => checked(scale * 10));
    }

    public long Press(long n) => checked(kind switch
    {
        'o' => ToOctal(n),
        'b' => n / 10,
        '*' => n * to,
        '/' => n / to,
        '>' => Replace(n),
        _ => n * toScale + to,
    });

    // Replaces from left to right, like string.Replace.
    long Replace(long n)
    {
        Span<char> digits = stackalloc char[20];
        n.TryFormat(digits, out int length);
        long result = 0;
        for (int i = 0; i < length;)
            if (digits[i..length].StartsWith(from))
            {
                result = checked(result * toScale + to);
                i += from.Length;
            }
            else result = checked(result * 10 + digits[i++] - '0');
        return result;
    }

    static long ToOctal(long n)
    {
        long result = 0;
        for (long place = 1; n > 0; n /= 8, place = checked(place * 10))
            result = checked(result + n % 8 * place);
        return result;
    }
}
