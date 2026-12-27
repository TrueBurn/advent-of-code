if (args is ["test"])
{
    string[] example = ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"];
    Check(6, Part1(Parse(example)));
    Check((12, 22), Part2(Parse(example), [(11, 20), (10, 22), (12, 20)], 7));
    return;
}

var wires = Parse([.. File.ReadLines("input.txt").Where(l => l != "")]);
Console.WriteLine($"Part 1: {Part1(wires)}");
var (x, y) = Part2(wires, [(47, 30), (29, 59), (56, 35)], 2026);
Console.WriteLine($"Part 2: {x},{y}");

// The lights each light has a wire to, by ID. Unused IDs have none.
static List<int>[] Parse(string[] lines)
{
    List<List<int>> wires = [];
    foreach (string line in lines)
    {
        int[] ids = [.. line.Split('-', ',').Select(int.Parse)];
        while (wires.Count <= ids.Max()) wires.Add([]);
        foreach (int b in ids.AsSpan(1))
            if (!wires[ids[0]].Contains(b))
            {
                wires[ids[0]].Add(b);
                wires[b].Add(ids[0]);
            }
    }
    return [.. wires];
}

static int[] Corners(List<int>[] wires) => [.. Enumerable.Range(0, wires.Length).Where(id => wires[id].Count == 2)];

static int[] Distances(List<int>[] wires, int start)
{
    var distance = new int[wires.Length];
    Array.Fill(distance, -1);
    distance[start] = 0;
    Queue<int> queue = new([start]);
    while (queue.TryDequeue(out int light))
        foreach (int next in wires[light])
            if (distance[next] < 0)
            {
                distance[next] = distance[light] + 1;
                queue.Enqueue(next);
            }
    return distance;
}

// The corners are the only lights with two wires; the middle is the one light equally far from all four.
static int Part1(List<int>[] wires)
{
    int[][] fromCorners = [.. Corners(wires).Select(corner => Distances(wires, corner))];
    return Enumerable.Range(0, wires.Length).Single(id => wires[id].Count > 0 && fromCorners.All(d => d[id] == fromCorners[0][id]));
}

// targets[i] is where the light with ID i + 1 has to end up.
static (int X, int Y) Part2(List<int>[] wires, (int X, int Y)[] targets, int wanted)
{
    int[] corners = Corners(wires);
    var fromA = Distances(wires, corners[0]);
    // The nearest other corner shares a side, and the distances to both ends of a side give x and y.
    int other = corners.Skip(1).MinBy(c => fromA[c]);
    int side = fromA[other];
    var fromB = Distances(wires, other);

    HashSet<(int X, int Y)> answers = [];
    for (int turn = 0; turn < 8; turn++)
    {
        var first = Turn(Grid(1), turn);
        (int X, int Y) shift = (targets[0].X - first.X, targets[0].Y - first.Y);
        if (targets.Index().All(t => Place(t.Index + 1) == t.Item)) answers.Add(Place(wanted));

        (int X, int Y) Place(int id) => Turn(Grid(id), turn) is var p ? (p.X + shift.X, p.Y + shift.Y) : default;
    }
    return answers.Single();

    (int X, int Y) Grid(int id) => (fromA[id] - fromB[id] + side) / 2 is var x ? (x, fromA[id] - x) : default;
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
