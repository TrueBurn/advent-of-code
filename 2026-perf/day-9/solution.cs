using System.Numerics;

if (args is ["test"])
{
    string[] small = ["...#..", "......", "F...F.", "L..7..", "......", "...#.."];
    string[] large =
    [
        "..........", ".|.F..|...", "..|....-..", "...L.F-..J", "L...#...-.",
        ".....-...|", "..7#L..|..", "|.........", "..||..-.-.", "..........",
    ];
    Check("F-7#F7 L..... F..JF. L..7.. F..... L-J#LJ", string.Join(' ', Deduce(new(small))));
    Check("F7F-.....7 |||F..|L.. ..||FJL-.. ...LJF-..J L..7#L..-7 F..JF-.F7| |F7#L..||| |||F...JLJ ||||..---7 LJLJL----J",
        string.Join(' ', Deduce(new(large))));
    Check(290521L, Part1(new(small)));
    Check(50104L, Part1(new(["F-7", "|#|", "L-J"])));
    Check(1853455L, Part1(new(large)));
    Check("F-7#F7 L7|FJ| FJLJFJ L7F7L7 FJ|L7| L-J#LJ", string.Join(' ', CloseLoop(new(small))));
    Check("F7F-7F7F-7 |||FJ||L7| ||||FJL-J| |LJLJF---J L--7#L---7 F--JF-7F7| |F7#L7|||| |||F7|LJLJ |||||L---7 LJLJL----J",
        string.Join(' ', CloseLoop(new(large))));
    Check(662985L, Part2(new(small)));
    Check(2663193L, Part2(new(large)));
    return;
}

string[] board = [.. File.ReadLines("input.txt").Where(l => l != "")];
var solver = new Solver(board);
Console.WriteLine($"Part 1: {Part1(solver)}");
Console.WriteLine($"Part 2: {Part2(solver)}");

static long Part1(Solver solver) => PrintTime(Deduce(solver));

static long Part2(Solver solver) => PrintTime(CloseLoop(solver));

static long PrintTime(string[] board)
{
    long total = 0;
    for (int r = 0; r < board.Length; r++)
        for (int c = 0; c < board[r].Length; c++)
            total += board[r][c] switch
            {
                '|' => 2, '-' => 3, 'F' => 5, '7' => 7, 'L' => 11, 'J' => 13, _ => 0,
            } * (1 + r + 1000L * c);
    return total;
}

static string[] Deduce(Solver solver)
{
    solver.Propagate();
    return solver.Render();
}

static string[] CloseLoop(Solver solver)
{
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
    // For each required * 16 + allowed: the set of shapes that connect all required and only allowed directions.
    static readonly int[] Fitting = [.. Enumerable.Range(0, 256).Select(i =>
        Enumerable.Range(0, 6).Where(s => (Shapes[s] & i >> 4) == i >> 4 && (Shapes[s] & ~i & 15) == 0).Sum(s => 1 << s))];

    readonly int width;
    readonly int[] step;
    readonly bool[] isTrace;
    readonly int traces;
    // Per tile, the set of shapes that are still possible, on a board with a border of obstructions.
    int[] options;
    readonly Stack<int> dirty = [];
    readonly bool[] isDirty;

    public Solver(string[] board)
    {
        width = board[0].Length + 2;
        step = [-width, 1, width, -1];
        string border = new('#', width);
        string tiles = border + string.Concat(board.Select(row => $"#{row}#")) + border;
        isTrace = [.. tiles.Select(t => t != '#')];
        traces = isTrace.Count(t => t);
        options = [.. tiles.Select(t => t switch { '#' => 0, '.' => 63, _ => 1 << Names.IndexOf(t) })];
        isDirty = new bool[tiles.Length];
        for (int i = 0; i < tiles.Length; i++) MarkDirty(i);
    }

    static IEnumerable<int> Members(int set) => Enumerable.Range(0, 6).Where(s => (set >> s & 1) != 0);

    public string[] Render() =>
        [.. options.Select((set, i) => !isTrace[i] ? '#' : BitOperations.IsPow2(set) ? Names[BitOperations.Log2((uint)set)] : '.')
            .Chunk(width).Skip(1).SkipLast(1).Select(row => new string(row[1..^1]))];

    // Drops shapes that clash with what is certain about the neighbors. False if a tile has no shape left.
    public bool Propagate()
    {
        int[] always = Always, sometimes = Sometimes;
        while (dirty.TryPop(out int tile))
        {
            isDirty[tile] = false;
            int required = 0, allowed = 0;
            for (int d = 0; d < 4; d++)
            {
                int next = tile + step[d], back = (d + 2) % 4;
                if (!isTrace[next]) continue;
                required |= (always[options[next]] >> back & 1) << d;
                allowed |= (sometimes[options[next]] >> back & 1) << d;
            }
            if (!Restrict(tile, required, allowed)) return false;
        }
        return true;
    }

    bool Restrict(int tile, int required, int allowed)
    {
        int left = options[tile] & Fitting[required * 16 + (allowed & 15)];
        if (left != options[tile]) Set(tile, left);
        return left != 0;
    }

    void ClearDirty()
    {
        while (dirty.TryPop(out int tile)) isDirty[tile] = false;
    }

    void MarkDirty(int tile)
    {
        if (!isTrace[tile] || isDirty[tile]) return;
        isDirty[tile] = true;
        dirty.Push(tile);
    }

    void Set(int tile, int set)
    {
        options[tile] = set;
        MarkDirty(tile);
        foreach (int s in step) MarkDirty(tile + s);
    }

    // Propagate, and also rule out every connection that would close a loop before all traces are on it.
    bool Reduce()
    {
        while (true)
        {
            if (!Propagate()) { ClearDirty(); return false; }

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
                        ClearDirty();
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
                for (int s = 0; s < 6; s++)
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
