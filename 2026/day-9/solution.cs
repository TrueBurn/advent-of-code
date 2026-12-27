using System.Numerics;

if (args is ["test"])
{
    string[] small = ["...#..", "......", "F...F.", "L..7..", "......", "...#.."];
    string[] large =
    [
        "..........", ".|.F..|...", "..|....-..", "...L.F-..J", "L...#...-.",
        ".....-...|", "..7#L..|..", "|.........", "..||..-.-.", "..........",
    ];
    Check("F-7#F7 L..... F..JF. L..7.. F..... L-J#LJ", string.Join(' ', Deduce(small)));
    Check("F7F-.....7 |||F..|L.. ..||FJL-.. ...LJF-..J L..7#L..-7 F..JF-.F7| |F7#L..||| |||F...JLJ ||||..---7 LJLJL----J",
        string.Join(' ', Deduce(large)));
    Check(290521L, Part1(small));
    Check(50104L, Part1(["F-7", "|#|", "L-J"]));
    Check(1853455L, Part1(large));
    Check("F-7#F7 L7|FJ| FJLJFJ L7F7L7 FJ|L7| L-J#LJ", string.Join(' ', CloseLoop(small)));
    Check("F7F-7F7F-7 |||FJ||L7| ||||FJL-J| |LJLJF---J L--7#L---7 F--JF-7F7| |F7#L7|||| |||F7|LJLJ |||||L---7 LJLJL----J",
        string.Join(' ', CloseLoop(large)));
    Check(662985L, Part2(small));
    Check(2663193L, Part2(large));
    return;
}

string[] board = [.. File.ReadLines("input.txt").Where(l => l != "")];
Console.WriteLine($"Part 1: {Part1(board)}");
Console.WriteLine($"Part 2: {Part2(board)}");

static long Part1(string[] board) => PrintTime(Deduce(board));

static long Part2(string[] board) => PrintTime(CloseLoop(board));

static long PrintTime(string[] board) =>
    board.Index().Sum(row => row.Item.Index().Sum((Func<(int Index, char Item), long>)(tile => tile.Item switch
    {
        '|' => 2, '-' => 3, 'F' => 5, '7' => 7, 'L' => 11, 'J' => 13, _ => 0,
    } * (1 + row.Index + 1000L * tile.Index))));

static string[] Deduce(string[] board)
{
    var solver = new Solver(board);
    solver.Propagate();
    return solver.Render();
}

static string[] CloseLoop(string[] board)
{
    var solver = new Solver(board);
    return solver.Propagate() && solver.CloseLoop() ? solver.Render() : throw new InvalidOperationException("No single loop");
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}

class Solver
{
    // A shape is a bit mask of the directions it connects: 1 up, 2 right, 4 down, 8 left.
    const string Names = "|-F7LJ";
    static readonly int[] Shapes = [0b0101, 0b1010, 0b0110, 0b1100, 0b0011, 0b1001];
    // For each set of possible shapes: the directions all of them connect, and those at least one connects.
    static readonly int[] Always = [.. Enumerable.Range(0, 64).Select(set => Members(set).Aggregate(15, (all, s) => all & Shapes[s]))];
    static readonly int[] Sometimes = [.. Enumerable.Range(0, 64).Select(set => Members(set).Aggregate(0, (any, s) => any | Shapes[s]))];

    readonly int width;
    readonly int[] step;
    readonly bool[] isTrace;
    readonly int traces;
    // Per tile, the set of shapes that are still possible, on a board with a border of obstructions.
    int[] options;
    readonly Stack<int> dirty = [];

    public Solver(string[] board)
    {
        width = board[0].Length + 2;
        step = [-width, 1, width, -1];
        string border = new('#', width);
        string tiles = border + string.Concat(board.Select(row => $"#{row}#")) + border;
        isTrace = [.. tiles.Select(t => t != '#')];
        traces = isTrace.Count(t => t);
        options = [.. tiles.Select(t => t switch { '#' => 0, '.' => 63, _ => 1 << Names.IndexOf(t) })];
        for (int i = 0; i < tiles.Length; i++) if (isTrace[i]) dirty.Push(i);
    }

    static IEnumerable<int> Members(int set) => Enumerable.Range(0, 6).Where(s => (set >> s & 1) != 0);

    public string[] Render() =>
        [.. options.Select((set, i) => !isTrace[i] ? '#' : BitOperations.IsPow2(set) ? Names[BitOperations.Log2((uint)set)] : '.')
            .Chunk(width).Skip(1).SkipLast(1).Select(row => new string(row[1..^1]))];

    // Drops shapes that clash with what is certain about the neighbors. False if a tile has no shape left.
    public bool Propagate()
    {
        while (dirty.TryPop(out int tile))
        {
            int required = 0, allowed = 0;
            for (int d = 0; d < 4; d++)
            {
                int next = tile + step[d], back = (d + 2) % 4;
                if (!isTrace[next]) continue;
                required |= (Always[options[next]] >> back & 1) << d;
                allowed |= (Sometimes[options[next]] >> back & 1) << d;
            }
            if (!Restrict(tile, required, allowed)) return false;
        }
        return true;
    }

    bool Restrict(int tile, int required, int allowed)
    {
        int left = 0;
        foreach (int s in Members(options[tile]))
            if ((Shapes[s] & required) == required && (Shapes[s] & ~allowed) == 0) left |= 1 << s;
        if (left != options[tile]) Set(tile, left);
        return left != 0;
    }

    void Set(int tile, int set)
    {
        options[tile] = set;
        dirty.Push(tile);
        foreach (int s in step) if (isTrace[tile + s]) dirty.Push(tile + s);
    }

    // Propagate, and also rule out every connection that would close a loop before all traces are on it.
    bool Reduce()
    {
        while (true)
        {
            if (!Propagate()) { dirty.Clear(); return false; }

            int[] parent = [.. Enumerable.Range(0, options.Length)];
            int[] size = [.. Enumerable.Repeat(1, options.Length)];
            // Only right and down, so that each connection is seen once.
            for (int tile = 0; tile < options.Length; tile++)
                for (int d = 1; d <= 2; d++)
                    if (isTrace[tile] && (Always[options[tile]] >> d & 1) != 0)
                    {
                        int a = Root(tile), b = Root(tile + step[d]);
                        if (a == b)
                        {
                            if (size[a] != traces) return false;
                            continue;
                        }
                        parent[a] = b;
                        size[b] += size[a];
                    }

            for (int tile = 0; tile < options.Length; tile++)
                for (int d = 1; d <= 2; d++)
                    if (isTrace[tile] && ((Sometimes[options[tile]] & ~Always[options[tile]]) >> d & 1) != 0
                        && Root(tile) == Root(tile + step[d]) && size[Root(tile)] != traces
                        && !Restrict(tile, 0, ~(1 << d)))
                    {
                        dirty.Clear();
                        return false;
                    }
            if (dirty.Count == 0) return true;

            int Root(int i)
            {
                while (parent[i] != i) i = parent[i] = parent[parent[i]];
                return i;
            }
        }
    }

    // Tries every possible shape of every open tile and drops those that lead to a contradiction.
    // Only if that leaves open tiles does it have to guess.
    public bool CloseLoop()
    {
        if (!Reduce()) return false;
        for (bool changed = true; changed;)
        {
            changed = false;
            for (int tile = 0; tile < options.Length; tile++)
                foreach (int s in Members(options[tile]).ToList())
                {
                    if (BitOperations.IsPow2(options[tile])) break;
                    if ((options[tile] >> s & 1) == 0) continue;
                    int[] saved = [.. options];
                    Set(tile, 1 << s);
                    bool possible = Reduce();
                    options = saved;
                    if (possible) continue;
                    Set(tile, options[tile] & ~(1 << s));
                    if (!Reduce()) return false;
                    changed = true;
                }
        }

        int open = Array.FindIndex(options, set => set != 0 && !BitOperations.IsPow2(set));
        if (open < 0) return true;
        foreach (int s in Members(options[open]).ToList())
        {
            int[] saved = [.. options];
            Set(open, 1 << s);
            if (CloseLoop()) return true;
            options = saved;
        }
        return false;
    }
}
