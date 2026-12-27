if (args is ["test"])
{
    string[] example = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"];
    Check("3 2 5 4 1 1", string.Join(' ', example.Select(Cost)));
    Check(16, Part1(example));
    string[] document =
        ["rro??", "?g", "?g???", "??r?????", "??g?", "??", "yy?v?o", "???v", "b?g??", "?y??v?or", "????r?o", "??", "?????", "?r??v?r"];
    Check(16, Part2(document));
    return;
}

string[] barcodes = [.. File.ReadLines("input.txt").Where(l => l != "")];
Console.WriteLine($"Part 1: {Part1(barcodes)}");
Console.WriteLine($"Part 2: {Part2(barcodes)}");

static int Part1(string[] barcodes) => barcodes.Sum(Cost);

static int Part2(string[] lines) => Cost(string.Concat(lines));

// Smallest period for which all known colors at the same place in the period agree.
static int Cost(string barcode) => Enumerable.Range(1, barcode.Length).First(period => Repeats(barcode, period));

static bool Repeats(string barcode, int period)
{
    // Most periods already fail on two known colors that are one period apart.
    for (int i = period; i < barcode.Length; i++)
        if (barcode[i] != barcode[i - period] && barcode[i] != '?' && barcode[i - period] != '?') return false;
    var instructions = new char[period];
    for (int i = 0; i < barcode.Length; i++)
    {
        if (barcode[i] == '?') continue;
        ref char instruction = ref instructions[i % period];
        if (instruction == default) instruction = barcode[i];
        else if (instruction != barcode[i]) return false;
    }
    return true;
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
