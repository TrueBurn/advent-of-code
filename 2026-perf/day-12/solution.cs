if (args is ["test"])
{
    const string example = """
        Room "T":

        92tt9
        2929t
        TTt2T
        ttt29
        99t9t

        ##.##
        ##..#
        ..#..
        #...#
        ##.##


        Room "t":

        t9tt9
        9t2tt
        t9t9t
        tt22t
        9tt29

        ##.##
        ##..#
        ..#..
        #..##
        ##.##


        Room "9":

        92229
        ttt9t
        t2ttt
        t9t29
        9tt9t

        ##.##
        ###.#
        ..#..
        #.###
        ##.##


        Room "2":

        92299
        222t2
        222t2
        9t222
        29229

        ##.##
        #..##
        ..#..
        ##..#
        ##.##
        """;
    Check(40L, Solve(example, 0));
    Check(19472200L, Solve(example, 8));
    return;
}

Console.WriteLine($"Part 1: {Solve(File.ReadAllText("input.txt"), 8)}");

// Every room, at any expansion level, is only passable through the middle of each wall (IsolatesOtherDoors
// verifies this). So a room is fully described by the distances between its four middle doors, and those
// distances at one level follow from the distances of the rooms one level below.
static long Solve(string input, int expansions)
{
    // A room is a name line, a square recursive map and a mundane map of the same size.
    string[] lines = input.Split((char[])['\r', '\n'], StringSplitOptions.RemoveEmptyEntries);
    List<Room> rooms = [], mundane = [];
    Dictionary<char, int> indexOf = [];
    for (int i = 0; i < lines.Length; i += 1 + 2 * lines[i + 1].Length) indexOf[lines[i][6]] = indexOf.Count;
    for (int i = 0, size; i < lines.Length; i += 1 + 2 * size)
    {
        size = lines[i + 1].Length;
        rooms.Add(new(size, [.. string.Concat(lines[(i + 1)..(i + 1 + size)]).Select(c => indexOf[c])]));
        mundane.Add(new(size, [.. string.Concat(lines[(i + 1 + size)..(i + 1 + 2 * size)]).Select(c => c == '.' ? 0 : 1)]));
        if (Enumerable.Range(0, 4).Any(d => mundane[^1].Cells[mundane[^1].Middle(d) / 4] != 0))
            throw new InvalidOperationException("Door is not in the middle");
    }

    // Seen as inner rooms, '.' costs nothing to cross and '#' can't be crossed.
    long[] distances = Distances(mundane, [.. Enumerable.Repeat(0L, 16), .. Enumerable.Repeat(Room.Blocked, 16)]);
    bool[] isolatedWith = [];
    for (int level = 0; ; level++)
    {
        // Isolation only depends on which doors are connected, and that rarely changes between levels.
        bool[] connected = [.. distances.Select(d => d != Room.Blocked)];
        if (!connected.AsSpan().SequenceEqual(isolatedWith) && !rooms.AsParallel().All(r => r.IsolatesOtherDoors(distances) && r.FindDeadEnds(distances)))
            throw new InvalidOperationException($"A room at level {level} is passable outside its middle doors");
        isolatedWith = connected;
        if (level == expansions) break;
        distances = Distances(rooms, distances);
    }
    return Distances([rooms[indexOf['T']]], distances)[3 * 4 + 1];
}

// For each room, the 4 x 4 distances between its middle doors.
static long[] Distances(List<Room> rooms, long[] inner)
{
    var result = new long[rooms.Count * 16];
    Parallel.For(0, rooms.Count * 4, n =>
    {
        var room = rooms[n / 4];
        long[] best = room.NewSearch();
        room.Walk(room.Middle(n % 4), inner, best);
        for (int to = 0; to < 4; to++) result[n * 4 + to] = best[room.Middle(to)];
    });
    return result;
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}

// Cells holds the index of the inner room in each cell. A door is cell * 4 + side: 0 up, 1 right, 2 down, 3 left.
record Room(int Size, int[] Cells)
{
    public const long Blocked = long.MaxValue;

    readonly int[] otherSide = [.. Enumerable.Range(0, Cells.Length * 4).Select(door => OtherSide(door, Size, Cells.Length))];
    // Doors that lead nowhere else, so that no shortest way between middle doors uses them.
    readonly bool[] deadEnd = new bool[Cells.Length * 4];

    public long[] NewSearch()
    {
        var best = new long[Cells.Length * 4];
        Array.Fill(best, Blocked);
        return best;
    }

    public int Middle(int side) => OuterDoor(side, Size / 2);

    int OuterDoor(int side, int i) => side + 4 * side switch
    {
        0 => i, 1 => i * Size + Size - 1, 2 => (Size - 1) * Size + i, _ => i * Size,
    };

    // The same door seen from the cell on its other side, or -1 for an outer door.
    static int OtherSide(int door, int size, int cells)
    {
        int cell = door / 4, column = cell % size;
        return (door % 4) switch
        {
            0 => cell < size ? -1 : door - 4 * size + 2,
            1 => column == size - 1 ? -1 : door + 4 + 2,
            2 => cell >= cells - size ? -1 : door + 4 * size - 2,
            _ => column == 0 ? -1 : door - 4 - 2,
        };
    }

    // Fills in the least cost of entering each cell by each door, and of reaching each outer door.
    // The mazes have few loops, so correcting a cost now and then is cheaper than a priority queue.
    public void Walk(int start, long[] inner, long[] best)
    {
        best[start] = 0;
        Queue<int> queue = new([start]);
        while (queue.TryDequeue(out int at))
            for (int to = 0; to < 4; to++)
            {
                long across = inner[Cells[at / 4] * 16 + at % 4 * 4 + to];
                if (across == Blocked) continue;
                int door = at - at % 4 + to, next = otherSide[door];
                if (deadEnd[door]) continue;
                long cost = best[at] + across + (next < 0 ? 0 : 1);
                if (next < 0) best[door] = Math.Min(best[door], cost);
                else if (cost < best[next])
                {
                    best[next] = cost;
                    queue.Enqueue(next);
                }
            }
    }

    // True if no outer door except the four middle ones leads to another outer door.
    public bool IsolatesOtherDoors(long[] inner)
    {
        // Sharing one search is fine: a door that is already reached is not isolated.
        Array.Clear(deadEnd);
        long[] best = NewSearch();
        for (int side = 0; side < 4; side++)
            for (int i = 0; i < Size; i++)
            {
                int door = OuterDoor(side, i);
                if (i == Size / 2) continue;
                if (best[door] != Blocked) return false;
                Walk(door, inner, best);
            }
        return Enumerable.Range(0, 4).All(side => best[Middle(side)] == Blocked);
    }

    public bool FindDeadEnds(long[] inner)
    {
        Stack<int> doors = new(Enumerable.Range(0, deadEnd.Length));
        while (doors.TryPop(out int door))
        {
            int cell = door - door % 4, other = otherSide[door];
            if (deadEnd[door] || other < 0) continue;
            bool leadsOn = false;
            for (int to = 0; to < 4; to++)
                leadsOn |= cell + to != door && !deadEnd[cell + to] && inner[Cells[cell / 4] * 16 + door % 4 * 4 + to] != Blocked
                    && (otherSide[cell + to] >= 0 || cell + to == Middle(to));
            if (leadsOn) continue;
            deadEnd[door] = deadEnd[other] = true;
            for (int d = 0; d < 4; d++) doors.Push(other - other % 4 + d);
        }
        return true;
    }
}
