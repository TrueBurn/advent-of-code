if (args is ["test"])
{
    Check(1, Part1(["#...#", ".....", ".....", ".....", "#...#"]));
    Check(1, Part1([".#..#", ".....", ".....", ".#..#", "....."]));
    Check(1, Part1([".....", ".....", ".##..", ".##..", "....."]));
    Check(1, Part1(["#.###", ".##.#", "##.##", ".#.#.", ".##.#"]));
    Check(2, Part1(["#..#", ".##.", ".##.", "#..#"]));
    Check(2, Part1(["#...#", ".....", "..#.#", ".....", "#.#.#"]));
    Check(2, Part1(["#...#..", ".......", "..#...#", ".......", "#...#..", ".......", "..#...#"]));
    Check(2, Part1([".##..", ".##.#", ".....", "#.##.", "..##."]));
    Check(5, Part1(["#.#.#", ".....", "#.#.#", ".....", "#.#.#"]));
    Check(30, Part1(["#####", "#####", "#####", "#####", "#####"]));
    Check(1, Part2(["#...#", ".....", ".....", ".....", "#...#"]));
    Check(1, Part2([".#...", "....#", ".....", "#....", "...#."]));
    Check(1, Part2(["..#..", ".....", "#...#", ".....", "..#.."]));
    Check(1, Part2(["....#..", ".......", "#......", ".......", "......#", ".......", "..#...."]));
    Check(6, Part2(["#..#..#", ".......", ".......", "#..#..#", ".......", ".......", "#..#..#"]));
    Check(6, Part2(["..#....", "....#..", ".#....#", "...#...", "#....#.", "..#....", "....#.."]));
    Check(5, Part2(["#.###", ".##.#", "##.##", ".#.#.", ".##.#"]));
    Check(196, Part2([.. Enumerable.Repeat("#######", 7)]));
    return;
}

string[] map = [.. File.ReadLines("input.txt").Where(l => l != "")];
Console.WriteLine($"Part 1: {Part1(map)}");
Console.WriteLine($"Part 2: {Part2(map)}");

static int Part1(string[] map)
{
    int count = 0;
    for (int r = 0; r < map.Length; r++)
        for (int c = 0; c < map[r].Length; c++)
            if (map[r][c] == '#')
                for (int size = 1; r + size < map.Length && c + size < map[r].Length; size++)
                    if (map[r][c + size] == '#' && map[r + size][c] == '#' && map[r + size][c + size] == '#')
                        count++;
    return count;
}

// Every square has exactly one side pointing right and not up (dc > 0, dr >= 0) with the square on its lower left.
static int Part2(string[] map)
{
    List<(int R, int C)> trees =
        [.. map.Index().SelectMany(row => row.Item.Index().Where(t => t.Item == '#').Select(t => (row.Index, t.Index)))];
    int count = 0;
    foreach (var a in trees)
        foreach (var b in trees)
        {
            int dr = b.R - a.R, dc = b.C - a.C;
            if (dc > 0 && dr >= 0 && IsTree(a.R + dc, a.C - dr) && IsTree(b.R + dc, b.C - dr))
                count++;
        }
    return count;

    bool IsTree(int r, int c) => r < map.Length && c >= 0 && map[r][c] == '#';
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
