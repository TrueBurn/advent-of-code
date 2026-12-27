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

// The columns with a tree, per row.
static int[][] Trees(string[] map) =>
    [.. map.Select(row => Enumerable.Range(0, row.Length).Where(c => row[c] == '#').ToArray())];

static int Part1(string[] map)
{
    int count = 0;
    int[][] trees = Trees(map);
    for (int r = 0; r < map.Length; r++)
        foreach (int left in trees[r])
            foreach (int right in trees[r])
                if (right > left && r + right - left < map.Length
                    && map[r + right - left][left] == '#' && map[r + right - left][right] == '#')
                    count++;
    return count;
}

// Every square has exactly one side pointing right and not up (dc > 0, dr >= 0) with the square on its lower left.
static int Part2(string[] map)
{
    int count = 0;
    int[][] trees = Trees(map);
    for (int r = 0; r < map.Length; r++)
        foreach (int c in trees[r])
            for (int dr = 0; dr <= c && r + dr < map.Length; dr++)
                foreach (int right in trees[r + dr])
                {
                    int dc = right - c;
                    if (r + dr + dc >= map.Length) break;
                    if (dc > 0 && map[r + dc][c - dr] == '#' && map[r + dr + dc][right - dr] == '#')
                        count++;
                }
    return count;
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
