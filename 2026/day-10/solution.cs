if (args is ["test"])
{
    const string example = """
        ###################
        #@#...#@....#@....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

        #########################
        #@..#.#@....#@..#.#@....#
        #.###.#.#####.#.#.#####.#
        #.....#.#...#.#.#.#.#...#
        #####.#.#.###.###.#.#.###
        #....S#....S#....S#....S#
        #########################

        #########################
        #@..#...#@....#.#@......#
        #.#.#.#.#.#####.#.#.#####
        #.#...#.#.#.....#.#.....#
        #.#######.#.###.#.#####.#
        #...#...#.#...#.#.#...#.#
        #.#.#.###.###.#.#.###.#.#
        #.#....S#.....#S#...#..S#
        #########################
        """;
    Check("28 36 48", string.Join(' ', Regions(example).Select(FewestMoves)));
    Check(48384L, Part1(example));
    Check("21 16 34", string.Join(' ', Regions(example).Select(FewestBroadcasts)));
    Check(21L * 16 * 34, Part2(example));
    return;
}

string input = File.ReadAllText("input.txt");
Console.WriteLine($"Part 1: {Part1(input)}");
Console.WriteLine($"Part 2: {Part2(input)}");

static string[][] Regions(string input) =>
    [.. input.ReplaceLineEndings("\n").Trim().Split("\n\n").Select(r => r.Split('\n'))];

static long Part1(string input) => Regions(input).Aggregate(1L, (product, r) => product * FewestMoves(r));

// Robots are interchangeable, so two that block each other can swap goals at no cost.
// That leaves a plain cheapest assignment of robots to shelters.
static long FewestMoves(string[] region)
{
    var robots = Find(region, '@');
    var shelters = Find(region, 'S');
    // best[mask]: cheapest way for the robots so far to fill exactly the shelters in mask.
    Dictionary<int, long> best = new() { [0] = 0 };
    foreach (var robot in robots)
    {
        var distance = Distances(region, robot);
        Dictionary<int, long> next = [];
        foreach (var (mask, cost) in best)
            for (int s = 0; s < shelters.Count; s++)
                if ((mask & 1 << s) == 0 && distance.TryGetValue(shelters[s], out int steps))
                {
                    int filled = mask | 1 << s;
                    next[filled] = Math.Min(next.GetValueOrDefault(filled, long.MaxValue), cost + steps);
                }
        best = next;
    }
    return best.Values.Min();
}

static List<(int R, int C)> Find(string[] region, char tile) =>
    [.. from r in Enumerable.Range(0, region.Length)
        from c in Enumerable.Range(0, region[r].Length)
        where region[r][c] == tile
        select (r, c)];

static Dictionary<(int R, int C), int> Distances(string[] region, (int R, int C) start)
{
    Dictionary<(int R, int C), int> distance = new() { [start] = 0 };
    Queue<(int R, int C)> queue = new([start]);
    while (queue.TryDequeue(out var at))
        foreach (var next in Neighbors(at))
            if (region[next.R][next.C] != '#' && distance.TryAdd(next, distance[at] + 1))
                queue.Enqueue(next);
    return distance;
}

static long Part2(string input) => Regions(input).Aggregate(1L, (product, r) => product * FewestBroadcasts(r));

// Every robot has its own walled-off area with one shelter, so robots never meet and only their joint position matters.
// A* over joint positions; the lower bound is the walking distance of the robot furthest from its shelter.
static long FewestBroadcasts(string[] region)
{
    var shelters = Find(region, 'S');
    // Per area: moves[tile * 4 + direction] is the tile a robot ends up on, and toShelter its distance. Shelter is tile 0.
    List<(int[] Moves, int[] ToShelter, int Start)> areas = [];
    foreach (var robot in Find(region, '@'))
    {
        var shelter = Distances(region, robot).Keys.Where(shelters.Contains).Single();
        var toShelter = Distances(region, shelter);
        if (toShelter.Keys.Count(at => region[at.R][at.C] == '@') != 1) throw new InvalidOperationException("Robots share an area");
        var tiles = toShelter.Keys.ToList();
        var index = tiles.Index().ToDictionary(t => t.Item, t => t.Index);
        int[] moves = [.. tiles.SelectMany((t, i) => Neighbors(t).Select(n => index.GetValueOrDefault(n, i)))];
        areas.Add((moves, [.. tiles.Select(t => toShelter[t])], index[robot]));
    }

    // A joint position packs one tile index per robot into a number; all robots sheltered is 0.
    ulong[] place = new ulong[areas.Count];
    ulong size = 1, start = 0;
    for (int a = 0; a < areas.Count; a++)
    {
        place[a] = size;
        start += size * (ulong)areas[a].Start;
        size = checked(size * (ulong)areas[a].ToShelter.Length);
    }

    HashSet<ulong> done = [];
    // Least total first, and among equals the one with the most instructions already sent.
    PriorityQueue<(ulong Position, int Sent), (int Total, int Left)> queue = new();
    queue.Enqueue((start, 0), (0, 0));
    int[] at = new int[areas.Count];
    while (queue.TryDequeue(out var state, out _))
    {
        if (state.Position == 0) return state.Sent;
        if (!done.Add(state.Position)) continue;
        for (int a = 0; a < at.Length; a++)
            at[a] = (int)(state.Position / place[a] % (ulong)areas[a].ToShelter.Length);
        for (int d = 0; d < 4; d++)
        {
            ulong next = 0;
            int left = 0;
            for (int a = 0; a < at.Length; a++)
            {
                int tile = areas[a].Moves[at[a] * 4 + d];
                next += place[a] * (ulong)tile;
                left = Math.Max(left, areas[a].ToShelter[tile]);
            }
            if (!done.Contains(next)) queue.Enqueue((next, state.Sent + 1), (state.Sent + 1 + left, left));
        }
    }
    throw new InvalidOperationException("No solution");
}

static (int R, int C)[] Neighbors((int R, int C) at) =>
    [(at.R - 1, at.C), (at.R + 1, at.C), (at.R, at.C - 1), (at.R, at.C + 1)];

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
