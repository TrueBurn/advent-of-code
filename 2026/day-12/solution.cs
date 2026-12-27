using System.Text.RegularExpressions;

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
    string[] parts = Regex.Split(input.ReplaceLineEndings("\n").Trim(), "\n\n+");
    var rooms = parts.Chunk(3).ToDictionary(p => p[0][6], p => (Recursive: p[1].Split('\n'), Mundane: p[2].Split('\n')));
    var distances = rooms.ToDictionary(kv => kv.Key, kv => MundaneDistances(kv.Value.Mundane));
    for (int level = 0; level <= expansions; level++)
    {
        foreach (var (name, room) in rooms)
            if (!IsolatesOtherDoors(room.Recursive, distances))
                throw new InvalidOperationException($"Room {name} at level {level} is passable outside its middle doors");
        distances = rooms.ToDictionary(kv => kv.Key, kv => RecursiveDistances(kv.Value.Recursive, distances));
    }
    return distances['T'][3, 1];
}

// Directions and doors: 0 up, 1 right, 2 down, 3 left.
static (int R, int C) Step((int R, int C) at, int d) => d switch
{
    0 => (at.R - 1, at.C), 1 => (at.R, at.C + 1), 2 => (at.R + 1, at.C), _ => (at.R, at.C - 1),
};

static (int R, int C) Middle(int size, int door) => door switch
{
    0 => (0, size / 2), 1 => (size / 2, size - 1), 2 => (size - 1, size / 2), _ => (size / 2, 0),
};

static long[,] MundaneDistances(string[] room)
{
    var result = new long[4, 4];
    for (int from = 0; from < 4; from++)
    {
        var start = Middle(room.Length, from);
        if (room[start.R][start.C] != '.') throw new InvalidOperationException("Door is not in the middle");
        Dictionary<(int R, int C), long> distance = new() { [start] = 0 };
        Queue<(int R, int C)> queue = new([start]);
        while (queue.TryDequeue(out var at))
            for (int d = 0; d < 4; d++)
            {
                var next = Step(at, d);
                if (Inside(next, room.Length) && room[next.R][next.C] == '.' && distance.TryAdd(next, distance[at] + 1))
                    queue.Enqueue(next);
            }
        for (int to = 0; to < 4; to++)
            result[from, to] = distance.GetValueOrDefault(Middle(room.Length, to), long.MaxValue);
    }
    return result;
}

static bool Inside((int R, int C) at, int size) => at.R >= 0 && at.C >= 0 && at.R < size && at.C < size;

static long[,] RecursiveDistances(string[] room, Dictionary<char, long[,]> inner)
{
    var result = new long[4, 4];
    for (int from = 0; from < 4; from++)
    {
        var distance = DoorDistances(room, inner, Middle(room.Length, from), from);
        for (int to = 0; to < 4; to++)
            result[from, to] = distance.GetValueOrDefault((Middle(room.Length, to), to), long.MaxValue);
    }
    return result;
}

// Dijkstra over the doors of all inner rooms.
static Dictionary<((int R, int C) Cell, int Door), long> DoorDistances(
    string[] room, Dictionary<char, long[,]> inner, (int R, int C) cell, int door)
{
    Dictionary<((int R, int C) Cell, int Door), long> done = [];
    PriorityQueue<((int R, int C) Cell, int Door), long> queue = new([((cell, door), 0L)]);
    while (queue.TryDequeue(out var at, out long cost))
    {
        if (!done.TryAdd(at, cost)) continue;
        var next = Step(at.Cell, at.Door);
        if (Inside(next, room.Length)) queue.Enqueue((next, (at.Door + 2) % 4), cost + 1);
        var across = inner[room[at.Cell.R][at.Cell.C]];
        for (int to = 0; to < 4; to++)
            if (across[at.Door, to] != long.MaxValue)
                queue.Enqueue((at.Cell, to), cost + across[at.Door, to]);
    }
    return done;
}

// True if no outer door except the four middle ones leads to another outer door.
static bool IsolatesOtherDoors(string[] room, Dictionary<char, long[,]> inner)
{
    int size = room.Length;
    for (int door = 0; door < 4; door++)
        for (int i = 0; i < size; i++)
        {
            (int R, int C) cell = door % 2 == 0 ? (door == 0 ? 0 : size - 1, i) : (i, door == 3 ? 0 : size - 1);
            if (cell == Middle(size, door)) continue;
            if (DoorDistances(room, inner, cell, door).Keys.Any(at => at != (cell, door) && !Inside(Step(at.Cell, at.Door), size)))
                return false;
        }
    return true;
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
