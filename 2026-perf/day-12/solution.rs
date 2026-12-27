const INF: u64 = u64::MAX / 4;
/// Steps from walking in through one door of a room to walking into the next room through another,
/// with the doors in the order up, right, down, left.
type Doors = [[u64; 4]; 4];
/// The doors of every kind of tile, by its character.
type Kinds = [Doors; 128];

struct Grid {
    /// Row width, including a border of '#' all around.
    w: usize,
    tiles: Vec<u8>,
}

struct Room {
    name: usize,
    recursive: Grid,
    mundane: Grid,
}

fn grid(block: &str) -> Grid {
    let w = block.lines().next().unwrap().len() + 2;
    let mut tiles = vec![b'#'; w];
    for line in block.lines() {
        tiles.push(b'#');
        tiles.extend(line.bytes());
        tiles.push(b'#');
    }
    tiles.resize(w * w, b'#');
    Grid { w, tiles }
}

fn parse(input: &str) -> Vec<Room> {
    let blocks: Vec<&str> = input.split("\n\n").map(str::trim).filter(|b| !b.is_empty()).collect();
    blocks.chunks(3).map(|b| Room { name: b[0].as_bytes()[6] as usize, recursive: grid(b[1]), mundane: grid(b[2]) }).collect()
}

/// Shortest walks through a grid. An entry is a tile and the door it is entered by: tile * 4 + door.
struct Walk<'a> {
    grid: &'a Grid,
    kinds: &'a Kinds,
    steps: Vec<u64>,
    /// All entries with known steps.
    reached: Vec<usize>,
}

impl Walk<'_> {
    fn new<'a>(grid: &'a Grid, kinds: &'a Kinds) -> Walk<'a> {
        Walk { grid, kinds, steps: vec![INF; grid.tiles.len() * 4], reached: vec![] }
    }

    /// The entry that follows from leaving `tile` through door `d`.
    fn leave(&self, tile: usize, d: usize) -> usize {
        let w = self.grid.w;
        [tile - w, tile + 1, tile + w, tile - 1][d] * 4 + (d + 2) % 4
    }

    fn start(&mut self, from: usize) {
        self.reached.drain(..).for_each(|e| self.steps[e] = INF);
        self.steps[from] = 0;
        self.reached.push(from);
        // Not strictly nearest first, so an entry comes up again if a shorter way to it turns up.
        let mut i = 0;
        while let Some(&at) = self.reached.get(i) {
            i += 1;
            let kind = self.grid.tiles[at / 4];
            if kind == b'#' {
                continue;
            }
            for d in 0..4 {
                let steps = self.steps[at] + self.kinds[kind as usize][at % 4][d];
                let to = self.leave(at / 4, d);
                if steps < self.steps[to] {
                    self.steps[to] = steps;
                    self.reached.push(to);
                }
            }
        }
    }
}

/// The middle tile of each of the four edges.
fn middles(w: usize) -> [usize; 4] {
    let m = w / 2;
    [w + m, m * w + w - 2, (w - 2) * w + m, m * w + 1]
}

/// The doors of a room as a whole, given those of the tiles or rooms inside it.
fn doors(grid: &Grid, kinds: &Kinds) -> Doors {
    let mut walk = Walk::new(grid, kinds);
    let mids = middles(grid.w);
    let mut out = [[INF; 4]; 4];
    for from in 0..3 {
        walk.start(mids[from] * 4 + from);
        for to in from + 1..4 {
            out[from][to] = walk.steps[walk.leave(mids[to], to)];
            out[to][from] = out[from][to];
        }
    }
    out
}

/// `doors` treats a room as having one door per side, which is only right if no other way through
/// its edge leads anywhere.
fn check_sides(grid: &Grid, kinds: &Kinds) {
    let mut walk = Walk::new(grid, kinds);
    let (w, mids) = (grid.w, middles(grid.w));
    for i in 1..w - 1 {
        for (d, tile) in [w + i, i * w + w - 2, (w - 2) * w + i, i * w + 1].into_iter().enumerate().filter(|(_, tile)| !mids.contains(tile)) {
            walk.start(tile * 4 + d);
            let outside = walk.leave(tile, d);
            assert!(walk.reached.iter().all(|&e| grid.tiles[e / 4] != b'#' || e == outside), "a side door leads somewhere");
        }
    }
}

/// Closes every tile that is on no walk from door to door, such as dead ends.
fn trim(grid: &Grid, kinds: &Kinds) -> Grid {
    let mut walk = Walk::new(grid, kinds);
    let mut entered = vec![false; grid.tiles.len() * 4];
    for (d, tile) in middles(grid.w).into_iter().enumerate() {
        walk.start(tile * 4 + d);
        walk.reached.iter().for_each(|&e| entered[e] = true);
    }
    // A walk works both ways, so its tiles are entered and left again by the same door.
    let used = |tile: usize| (0..4).any(|d| entered[tile * 4 + d] && entered[walk.leave(tile, d)]);
    let tiles = grid.tiles.iter().enumerate().map(|(i, &t)| if t != b'#' && used(i) { t } else { b'#' }).collect();
    Grid { w: grid.w, tiles }
}

fn fewest(input: &str, expansions: usize) -> u64 {
    let rooms = parse(input);
    let mut tiles = [[[INF; 4]; 4]; 128];
    tiles[b'.' as usize] = [0, 1, 2, 3].map(|from| [0, 1, 2, 3].map(|to| if from == to { INF } else { 1 }));
    let mut kinds = tiles;
    rooms.iter().for_each(|r| kinds[r.name] = doors(&r.mundane, &tiles));
    let mut last = None;
    let mut trimmed: Vec<Grid> = vec![];
    for _ in 0..=expansions {
        // Which tiles matter only depends on which doors are connected, and that rarely changes.
        let connected = Some(kinds.map(|k| k.map(|row| row.map(|steps| steps < INF))));
        if last != connected {
            rooms.iter().for_each(|r| check_sides(&r.recursive, &kinds));
            trimmed = rooms.iter().map(|r| trim(&r.recursive, &kinds)).collect();
            last = connected;
        }
        let mut next = tiles;
        rooms.iter().zip(&trimmed).for_each(|(r, grid)| next[r.name] = doors(grid, &kinds));
        kinds = next;
    }
    kinds[b'T' as usize][3][1] - 1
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
