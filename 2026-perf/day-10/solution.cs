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

static string[] Regions(string input) => input.ReplaceLineEndings("\n").Trim().Split("\n\n");

static long Part1(string input) => Regions(input).Aggregate(1L, (product, r) => product * FewestMoves(r));

// Robots are interchangeable, so two that block each other can swap goals at no cost.
// That leaves a plain cheapest assignment of robots to shelters.
static long FewestMoves(string region)
{
    int[] shelters = Find(region, 'S');
    int[][] steps = [.. Find(region, '@').Select(robot => Explore(region, robot).Steps)];
    // best[mask]: cheapest way for the first robots, one per shelter in mask, to fill exactly those shelters.
    var best = new long[1 << shelters.Length];
    Array.Fill(best, long.MaxValue);
    best[0] = 0;
    long fewest = long.MaxValue;
    for (int mask = 0; mask < best.Length; mask++)
    {
        if (best[mask] == long.MaxValue) continue;
        int robot = int.PopCount(mask);
        if (robot == steps.Length) { fewest = Math.Min(fewest, best[mask]); continue; }
        for (int s = 0; s < shelters.Length; s++)
            if ((mask & 1 << s) == 0 && steps[robot][shelters[s]] >= 0)
                best[mask | 1 << s] = Math.Min(best[mask | 1 << s], best[mask] + steps[robot][shelters[s]]);
    }
    return fewest;
}

static int[] Find(string region, char tile) => [.. Enumerable.Range(0, region.Length).Where(i => region[i] == tile)];

// The four neighbors of a tile, as indexes into the region with its line breaks.
static int[] Directions(string region) => region.IndexOf('\n') + 1 is var width ? [-width, width, -1, 1] : [];

// The number of steps to each tile, -1 if out of reach, and the tiles within reach, nearest first.
static (int[] Steps, List<int> Tiles) Explore(string region, int start)
{
    int[] directions = Directions(region);
    var steps = new int[region.Length];
    Array.Fill(steps, -1);
    steps[start] = 0;
    List<int> tiles = [start];
    for (int i = 0; i < tiles.Count; i++)
        foreach (int d in directions)
            if (region[tiles[i] + d] != '#' && steps[tiles[i] + d] < 0)
            {
                steps[tiles[i] + d] = steps[tiles[i]] + 1;
                tiles.Add(tiles[i] + d);
            }
    return (steps, tiles);
}

static long Part2(string input) => Regions(input).AsParallel().Select(FewestBroadcasts).Aggregate(1L, (product, moves) => product * moves);

// Every robot has its own walled-off area with one shelter, so robots never meet and only their joint position matters.
// A* over joint positions; the lower bound is the walking distance of the robot furthest from its shelter.
static long FewestBroadcasts(string region)
{
    int[] robots = Find(region, '@'), shelters = Find(region, 'S'), directions = Directions(region);
    // Per area: moves[tile * 4 + direction] is the tile a robot ends up on, and toShelter its distance. Shelter is tile 0.
    int[][] moves = new int[robots.Length][], toShelter = new int[robots.Length][];
    // A joint position packs one tile index per robot into a number; all robots sheltered is 0.
    ulong[] place = new ulong[robots.Length];
    ulong size = 1, start = 0;
    var startTiles = new ushort[robots.Length];
    for (int a = 0; a < robots.Length; a++)
    {
        int[] fromRobot = Explore(region, robots[a]).Steps;
        var (steps, tiles) = Explore(region, shelters.Single(s => fromRobot[s] >= 0));
        if (robots.Count(r => steps[r] >= 0) != 1) throw new InvalidOperationException("Robots share an area");
        var index = new int[region.Length];
        for (int i = 0; i < tiles.Count; i++) index[tiles[i]] = i;
        moves[a] = [.. tiles.SelectMany(t => directions.Select(d => index[steps[t + d] < 0 ? t : t + d]))];
        toShelter[a] = [.. tiles.Select(t => steps[t])];
        startTiles[a] = checked((ushort)index[robots[a]]);
        place[a] = size;
        start += size * startTiles[a];
        size = checked(size * (ulong)tiles.Count);
    }

    // A better lower bound: what each pair of robots needs together. Only for pairs with few joint positions.
    List<(int A, int B, int[] Left)> pairs = [];
    for (int b = 1; b < robots.Length; b++)
        for (int a = 0; a < b; a++)
            if ((long)moves[a].Length * moves[b].Length <= 1 << 20) pairs.Add((a, b, PairDistances(moves[a], moves[b])));

    // One bit per joint position if that takes at most 8 MB, otherwise a set.
    var doneBits = size <= 1 << 26 ? new System.Collections.BitArray((int)size) : null;
    HashSet<ulong> doneSet = [];
    // Tiles is where the tile index of its first robot is in the shared list, which saves dividing the position again.
    List<ushort> allTiles = [.. startTiles];
    // Waiting positions by total: instructions sent plus the lower bound.
    List<Stack<(ulong Position, int Sent, int Tiles)>> waiting = [new()];
    waiting[0].Push((start, 0, 0));
    var moved = new ushort[robots.Length];
    for (int total = 0; total < waiting.Count; total++)
        while (waiting[total].TryPop(out var state))
        {
            if (state.Position == 0) return state.Sent;
            if (doneBits == null ? !doneSet.Add(state.Position) : doneBits[(int)state.Position]) continue;
            if (doneBits != null) doneBits[(int)state.Position] = true;
            for (int d = 0; d < 4; d++)
            {
                ulong next = 0;
                int left = 0;
                for (int a = 0; a < moved.Length; a++)
                {
                    int tile = moves[a][allTiles[state.Tiles + a] * 4 + d];
                    moved[a] = (ushort)tile;
                    next += place[a] * (ulong)tile;
                    left = Math.Max(left, toShelter[a][tile]);
                }
                if (doneBits == null ? doneSet.Contains(next) : doneBits[(int)next]) continue;
                foreach (var (a, b, pairLeft) in pairs)
                    left = Math.Max(left, pairLeft[moved[a] + moves[a].Length / 4 * moved[b]]);
                if (left == int.MaxValue) continue;
                // The start waits under total 0, below its real one.
                int nextTotal = Math.Max(total, state.Sent + 1 + left);
                while (waiting.Count <= nextTotal) waiting.Add(new());
                waiting[nextTotal].Push((next, state.Sent + 1, allTiles.Count));
                allTiles.AddRange(moved.AsSpan());
            }
        }
    throw new InvalidOperationException("No solution");
}

// The fewest instructions that shelter two robots, for each joint position, going backwards from both shelters.
static int[] PairDistances(int[] movesA, int[] movesB)
{
    int sizeA = movesA.Length / 4, size = sizeA * (movesB.Length / 4);
    // Linked lists of the positions, each times 4 plus the direction, that lead to a position.
    int[] first = new int[size], other = new int[size * 4], distance = new int[size];
    Array.Fill(first, -1);
    Array.Fill(distance, int.MaxValue);
    for (int i = 0; i < other.Length; i++)
    {
        int next = movesA[i / 4 % sizeA * 4 + i % 4] + sizeA * movesB[i / 4 / sizeA * 4 + i % 4];
        (other[i], first[next]) = (first[next], i);
    }
    distance[0] = 0;
    Queue<int> queue = new([0]);
    while (queue.TryDequeue(out int at))
        for (int i = first[at]; i >= 0; i = other[i])
            if (distance[i / 4] == int.MaxValue)
            {
                distance[i / 4] = distance[at] + 1;
                queue.Enqueue(i / 4);
            }
    return distance;
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
