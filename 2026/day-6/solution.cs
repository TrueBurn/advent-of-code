if (args is ["test"])
{
    string[] example = ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"];
    Check(6, Part1(example));
    Check((12, 22), Part2(example, [(11, 20), (10, 22), (12, 20)], 7));
    return;
}

string[] lines = [.. File.ReadLines("input.txt").Where(l => l != "")];
Console.WriteLine($"Part 1: {Part1(lines)}");
var (x, y) = Part2(lines, [(47, 30), (29, 59), (56, 35)], 2026);
Console.WriteLine($"Part 2: {x},{y}");

static Dictionary<int, HashSet<int>> Parse(string[] lines)
{
    Dictionary<int, HashSet<int>> wires = [];
    foreach (string line in lines)
    {
        string[] parts = line.Split('-');
        int a = int.Parse(parts[0]);
        foreach (int b in parts[1].Split(',').Select(int.Parse))
        {
            (wires.TryGetValue(a, out var fromA) ? fromA : wires[a] = []).Add(b);
            (wires.TryGetValue(b, out var fromB) ? fromB : wires[b] = []).Add(a);
        }
    }
    return wires;
}

static Dictionary<int, int> Distances(Dictionary<int, HashSet<int>> wires, int start)
{
    Dictionary<int, int> distance = new() { [start] = 0 };
    Queue<int> queue = new([start]);
    while (queue.TryDequeue(out int light))
        foreach (int next in wires[light])
            if (distance.TryAdd(next, distance[light] + 1))
                queue.Enqueue(next);
    return distance;
}

// The corners are the only lights with two wires; the middle is the one light equally far from all four.
static int Part1(string[] lines)
{
    var wires = Parse(lines);
    var fromCorners = wires.Where(kv => kv.Value.Count == 2).Select(kv => Distances(wires, kv.Key)).ToList();
    return wires.Keys.Single(light => fromCorners.All(d => d[light] == fromCorners[0][light]));
}

// targets[i] is where the light with ID i + 1 has to end up.
static (int X, int Y) Part2(string[] lines, (int X, int Y)[] targets, int wanted)
{
    var wires = Parse(lines);
    var corners = wires.Where(kv => kv.Value.Count == 2).Select(kv => kv.Key).ToList();
    var fromA = Distances(wires, corners[0]);
    // The nearest other corner shares a side, and the distances to both ends of a side give x and y.
    int other = corners.Skip(1).MinBy(c => fromA[c]);
    int side = fromA[other];
    var fromB = Distances(wires, other);
    var grid = wires.Keys.ToDictionary(id => id, id =>
    {
        int x = (fromA[id] - fromB[id] + side) / 2;
        return (X: x, Y: fromA[id] - x);
    });

    HashSet<(int X, int Y)> answers = [];
    for (int turn = 0; turn < 8; turn++)
    {
        var first = Turn(grid[1], turn);
        (int X, int Y) shift = (targets[0].X - first.X, targets[0].Y - first.Y);
        if (targets.Index().All(t => Place(t.Index + 1) == t.Item)) answers.Add(Place(wanted));

        (int X, int Y) Place(int id) => Turn(grid[id], turn) is var p ? (p.X + shift.X, p.Y + shift.Y) : default;
    }
    return answers.Single();
}

// The 8 rotations and flips: bit 0 swaps the axes, bits 1 and 2 mirror them.
static (int X, int Y) Turn((int X, int Y) p, int turn)
{
    if ((turn & 1) != 0) p = (p.Y, p.X);
    return ((turn & 2) != 0 ? -p.X : p.X, (turn & 4) != 0 ? -p.Y : p.Y);
}

static void Check<T>(T expected, T actual)
{
    bool ok = EqualityComparer<T>.Default.Equals(expected, actual);
    Console.WriteLine(ok ? $"ok {actual}" : $"FAIL expected {expected}, got {actual}");
    if (!ok) Environment.ExitCode = 1;
}
