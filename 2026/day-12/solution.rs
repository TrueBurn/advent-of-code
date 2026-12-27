use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};

const INF: u64 = u64::MAX;
/// Steps between a room's doors, in the order up, right, down, left.
type Doors = [[u64; 4]; 4];
type Grid = Vec<Vec<u8>>;

struct Room {
    recursive: Grid,
    mundane: Grid,
}

fn parse(input: &str) -> HashMap<u8, Room> {
    let blocks: Vec<&str> = input.split("\n\n").map(str::trim).filter(|b| !b.is_empty()).collect();
    let grid = |b: &str| b.lines().map(|l| l.as_bytes().to_vec()).collect();
    blocks.chunks(3).map(|b| (b[0].as_bytes()[6], Room { recursive: grid(b[1]), mundane: grid(b[2]) })).collect()
}

fn dijkstra(nodes: usize, from: usize, edges: impl Fn(usize, &mut Vec<(usize, u64)>)) -> Vec<u64> {
    let mut dist = vec![INF; nodes];
    dist[from] = 0;
    let mut heap = BinaryHeap::from([Reverse((0, from))]);
    let mut next = vec![];
    while let Some(Reverse((d, a))) = heap.pop() {
        if d > dist[a] {
            continue;
        }
        next.clear();
        edges(a, &mut next);
        for &(b, cost) in &next {
            if d + cost < dist[b] {
                dist[b] = d + cost;
                heap.push(Reverse((d + cost, b)));
            }
        }
    }
    dist
}

/// The tile next to `i` in direction `d` in an n by n grid.
fn step(n: usize, i: usize, d: usize) -> Option<usize> {
    let (r, c) = (i / n, i % n);
    match d {
        0 => (r > 0).then(|| i - n),
        1 => (c + 1 < n).then(|| i + 1),
        2 => (r + 1 < n).then(|| i + n),
        _ => (c > 0).then(|| i - 1),
    }
}

/// The middle tile of each of the four edges.
fn middles(n: usize) -> [usize; 4] {
    let m = n / 2;
    [m, m * n + n - 1, (n - 1) * n + m, m * n]
}

fn mundane(grid: &Grid) -> Doors {
    let n = grid.len();
    let open = |i: usize| grid[i / n][i % n] == b'.';
    let doors = middles(n);
    doors.map(|from| {
        let dist = dijkstra(n * n, from, |a, out| out.extend((0..4).filter_map(|d| step(n, a, d)).filter(|&b| open(b)).map(|b| (b, 1))));
        doors.map(|to| dist[to])
    })
}

/// Door distances of a recursive room, given those of the rooms inside it. This treats the room as
/// having one door per side, which is only right if no other way through its edge leads anywhere:
/// the assertion verifies that.
fn expand(grid: &Grid, inner: &HashMap<u8, Doors>) -> Doors {
    let n = grid.len();
    // node = tile * 4 + door
    let edges = |a: usize, out: &mut Vec<(usize, u64)>| {
        let (tile, door) = (a / 4, a % 4);
        let room = &inner[&grid[tile / n][tile % n]];
        out.extend((0..4).filter(|&d| room[door][d] < INF && d != door).map(|d| (tile * 4 + d, room[door][d])));
        out.extend(step(n, tile, door).map(|t| (t * 4 + (door + 2) % 4, 1)));
    };
    let mids = middles(n);
    let doors: [usize; 4] = std::array::from_fn(|d| mids[d] * 4 + d);
    let outer: Vec<usize> = (0..n * n * 4).filter(|a| step(n, a / 4, a % 4).is_none()).collect();
    for &a in outer.iter().filter(|a| !doors.contains(a)) {
        let dist = dijkstra(n * n * 4, a, edges);
        assert!(outer.iter().all(|&b| a == b || dist[b] == INF), "a side door leads somewhere");
    }
    doors.map(|from| {
        let dist = dijkstra(n * n * 4, from, edges);
        doors.map(|to| dist[to])
    })
}

fn fewest(input: &str, expansions: usize) -> u64 {
    let rooms = parse(input);
    let mut doors: HashMap<u8, Doors> = rooms.iter().map(|(&k, r)| (k, mundane(&r.mundane))).collect();
    for _ in 0..=expansions {
        doors = rooms.iter().map(|(&k, r)| (k, expand(&r.recursive, &doors))).collect();
    }
    doors[&b'T'][3][1]
}

fn part1(input: &str) -> u64 {
    fewest(input, 8)
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
}

#[cfg(test)]
const EXAMPLE: &str = "Room \"T\":\n\n92tt9\n2929t\nTTt2T\nttt29\n99t9t\n\n##.##\n##..#\n..#..\n#...#\n##.##\n\n
Room \"t\":\n\nt9tt9\n9t2tt\nt9t9t\ntt22t\n9tt29\n\n##.##\n##..#\n..#..\n#..##\n##.##\n\n
Room \"9\":\n\n92229\nttt9t\nt2ttt\nt9t29\n9tt9t\n\n##.##\n###.#\n..#..\n#.###\n##.##\n\n
Room \"2\":\n\n92299\n222t2\n222t2\n9t222\n29229\n\n##.##\n#..##\n..#..\n##..#\n##.##\n";

#[test]
fn example1() {
    assert_eq!(fewest(EXAMPLE, 0), 40);
    assert_eq!(part1(EXAMPLE), 19472200);
}
