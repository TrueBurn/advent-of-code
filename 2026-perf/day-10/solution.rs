use std::collections::{HashSet, VecDeque};

/// Largest number of positions in a lower bound table for two robots.
const TABLE_SIZE: usize = 17_000;

/// Steps from `from` to every tile (usize::MAX if unreachable); `w` is the row width.
fn distances(grid: &[u8], w: usize, from: usize) -> Vec<usize> {
    let mut dist = vec![usize::MAX; grid.len()];
    dist[from] = 0;
    let mut queue = VecDeque::from([from]);
    while let Some(p) = queue.pop_front() {
        // Regions are walled in, so neighbors never leave the grid.
        for q in [p - 1, p + 1, p - w, p + w] {
            if grid[q] != b'#' && dist[q] == usize::MAX {
                dist[q] = dist[p] + 1;
                queue.push_back(q);
            }
        }
    }
    dist
}

/// Robots are interchangeable (a blocked robot can swap jobs with its blocker), so the answer is
/// the cheapest assignment of robots to shelters.
fn fewest(region: &str) -> usize {
    let w = region.lines().next().unwrap().len();
    let grid: Vec<u8> = region.lines().flat_map(|l| l.bytes()).collect();
    let find = |t| (0..grid.len()).filter(|&i| grid[i] == t).collect::<Vec<_>>();
    let shelters = find(b'S');
    // best[mask]: cheapest way for the robots so far to fill exactly the shelters in mask
    let mut best = vec![usize::MAX; 1 << shelters.len()];
    best[0] = 0;
    for robot in find(b'@') {
        let dist = distances(&grid, w, robot);
        let mut next = vec![usize::MAX; best.len()];
        for mask in (0..best.len()).filter(|&m| best[m] != usize::MAX) {
            for (i, &s) in shelters.iter().enumerate() {
                if mask >> i & 1 == 0 && dist[s] != usize::MAX {
                    let m = mask | 1 << i;
                    next[m] = next[m].min(best[mask] + dist[s]);
                }
            }
        }
        best = next;
    }
    best.into_iter().min().unwrap()
}

fn part1(input: &str) -> usize {
    input.trim_end().split("\n\n").map(fewest).product()
}

/// One robot's own closed-off maze. Tiles are numbered, with the robot on tile 0.
#[derive(PartialEq, Eq, PartialOrd, Ord)]
struct Maze {
    /// Where a robot on this tile ends up when moving up, right, down or left.
    moves: Vec<[u16; 4]>,
    shelter: usize,
}

fn mazes(region: &str) -> Vec<Maze> {
    let w = region.lines().next().unwrap().len();
    let grid: Vec<u8> = region.lines().flat_map(|l| l.bytes()).collect();
    let robots: Vec<usize> = (0..grid.len()).filter(|&i| grid[i] == b'@').collect();
    let mut number = vec![0; grid.len()];
    let mut mazes: Vec<Maze> = robots
        .iter()
        .map(|&robot| {
            let dist = distances(&grid, w, robot);
            assert!(robots.iter().all(|&r| r == robot || dist[r] == usize::MAX), "robots could block each other");
            let mut tiles: Vec<usize> = (0..grid.len()).filter(|&i| dist[i] != usize::MAX).collect();
            tiles.sort_by_key(|&i| dist[i]);
            tiles.iter().enumerate().for_each(|(n, &i)| number[i] = n.try_into().unwrap());
            let moves = tiles.iter().map(|&i| [i - w, i + 1, i + w, i - 1].map(|j| number[if grid[j] == b'#' { i } else { j }])).collect();
            let shelters: Vec<usize> = tiles.iter().copied().filter(|&i| grid[i] == b'S').collect();
            assert!(shelters.len() == 1, "more than one shelter in a maze");
            Maze { moves, shelter: number[shelters[0]] as usize }
        })
        .collect();
    // Robots in identical mazes always move together.
    mazes.sort();
    mazes.dedup();
    mazes
}

/// Positions of several robots in one number, `bits` for each.
fn pack(tiles: impl Iterator<Item = usize>, bits: usize) -> usize {
    tiles.enumerate().fold(0, |s, (m, t)| s | t << (m * bits))
}

/// Exact number of moves for one or two of the robots, from every combination of their positions.
fn table(mazes: &[Maze], bits: usize) -> Vec<u16> {
    let goal = pack(mazes.iter().map(|m| m.shelter), bits);
    let mut steps = vec![u16::MAX; 1 << (bits * mazes.len())];
    steps[goal] = 0;
    let mut queue = VecDeque::from([goal]);
    while let Some(at) = queue.pop_front() {
        for d in 0..4 {
            // Every robot came from the tile behind it, or already was here and has a wall ahead.
            let mut before = [0; 4];
            let mut n = 1;
            for (m, maze) in mazes.iter().enumerate() {
                let t = at >> (m * bits) & ((1 << bits) - 1);
                let [behind, ahead] = [(d + 2) % 4, d].map(|d| maze.moves[t][d] as usize);
                let from = if behind != t { behind } else { t };
                for i in 0..n {
                    before[n + i] = before[i] | t << (m * bits);
                    before[i] |= from << (m * bits);
                }
                n *= (behind != t) as usize + (ahead == t) as usize;
            }
            for &b in &before[..n] {
                if steps[b] == u16::MAX {
                    steps[b] = steps[at] + 1;
                    queue.push_back(b);
                }
            }
        }
    }
    steps
}

/// Fewest broadcast moves: A* over the positions of all robots together. The steps needed by any
/// few of the robots alone are a lower bound, so tables for overlapping groups guide the search.
fn broadcast(region: &str) -> usize {
    let mazes = mazes(region);
    let largest = mazes.iter().map(|m| m.moves.len()).max().unwrap();
    let bits = largest.next_power_of_two().ilog2() as usize;
    assert!(bits * mazes.len() < 64);
    let group = if largest * largest <= TABLE_SIZE { mazes.len().min(2) } else { 1 };
    let tables: Vec<Vec<u16>> = mazes.windows(group).map(|g| table(g, bits)).collect();
    let bound = |state: usize| tables.iter().enumerate().map(|(m, t)| t[state >> (m * bits) & (t.len() - 1)]).max().unwrap() as usize;
    let goal = pack(mazes.iter().map(|m| m.shelter), bits);

    // States that were expanded: a bit for each if they are few enough, otherwise a set.
    let mut bitmap = vec![0u64; if bits * mazes.len() <= 24 { 1 << (bits * mazes.len()) >> 6 } else { 0 }];
    let mut set = HashSet::new();
    // buckets[f]: states whose steps so far plus lower bound are f
    let mut buckets = vec![vec![]; bound(0) + 1];
    buckets[bound(0)].push(0);
    let mut f = 0;
    while f < buckets.len() {
        let Some(state) = buckets[f].pop() else {
            f += 1;
            continue;
        };
        if state == goal {
            return f;
        }
        // The bound drops by at most one per move, so a state is first reached here in the fewest steps.
        let new = match bitmap.get_mut(state >> 6) {
            Some(word) => std::mem::replace(word, *word | 1 << (state & 63)) != *word,
            None => set.insert(state),
        };
        if !new {
            continue;
        }
        let steps = f - bound(state);
        let mut next = [0; 4];
        for (m, maze) in mazes.iter().enumerate() {
            let to = maze.moves[state >> (m * bits) & ((1 << bits) - 1)];
            (0..4).for_each(|d| next[d] |= (to[d] as usize) << (m * bits));
        }
        for to in next {
            if bitmap.get(to >> 6).is_some_and(|word| word >> (to & 63) & 1 == 1) {
                continue;
            }
            let f = steps + 1 + bound(to);
            if f >= buckets.len() {
                buckets.resize(f + 1, vec![]);
            }
            buckets[f].push(to);
        }
    }
    panic!("no sequence of moves works")
}

fn part2(input: &str) -> usize {
    std::thread::scope(|s| {
        let regions: Vec<_> = input.trim_end().split("\n\n").map(|region| s.spawn(|| broadcast(region))).collect();
        regions.into_iter().map(|r| r.join().unwrap()).product()
    })
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[cfg(test)]
const EXAMPLE: &str = "###################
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
";

#[test]
fn example1() {
    assert_eq!(EXAMPLE.trim_end().split("\n\n").map(fewest).collect::<Vec<_>>(), [28, 36, 48]);
    assert_eq!(part1(EXAMPLE), 48384);
}

#[test]
fn example2() {
    assert_eq!(EXAMPLE.trim_end().split("\n\n").map(broadcast).collect::<Vec<_>>(), [21, 16, 34]);
    assert_eq!(part2(EXAMPLE), 21 * 16 * 34);
}
