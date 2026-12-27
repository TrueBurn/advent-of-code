use std::collections::{HashMap, VecDeque};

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
    moves: Vec<[usize; 4]>,
    shelter: usize,
}

fn mazes(region: &str) -> Vec<Maze> {
    let w = region.lines().next().unwrap().len();
    let grid: Vec<u8> = region.lines().flat_map(|l| l.bytes()).collect();
    let robots: Vec<usize> = (0..grid.len()).filter(|&i| grid[i] == b'@').collect();
    let mut mazes: Vec<Maze> = robots
        .iter()
        .map(|&robot| {
            let dist = distances(&grid, w, robot);
            assert!(robots.iter().all(|&r| r == robot || dist[r] == usize::MAX), "robots could block each other");
            let mut tiles: Vec<usize> = (0..grid.len()).filter(|&i| dist[i] != usize::MAX).collect();
            tiles.sort_by_key(|&i| dist[i]);
            let number = |i| tiles.iter().position(|&t| t == i).unwrap();
            let moves = tiles.iter().map(|&i| [i - w, i + 1, i + w, i - 1].map(|j| number(if grid[j] == b'#' { i } else { j }))).collect();
            let shelters: Vec<usize> = tiles.iter().copied().filter(|&i| grid[i] == b'S').collect();
            assert!(shelters.len() == 1, "more than one shelter in a maze");
            Maze { moves, shelter: number(shelters[0]) }
        })
        .collect();
    // Robots in identical mazes always move together.
    mazes.sort();
    mazes.dedup();
    mazes
}

/// Exact answers for a few of the robots, from every combination of their positions.
struct Table {
    /// Robot and the weight of its tile number in the index into `steps`.
    robots: Vec<(usize, usize)>,
    steps: Vec<u16>,
}

impl Table {
    fn new(mazes: &[Maze], robots: Vec<(usize, usize)>, size: usize) -> Table {
        // from[k][d][t]: tiles from which direction d takes the k-th robot to tile t
        let from: Vec<[Vec<Vec<usize>>; 4]> = robots
            .iter()
            .map(|&(m, _)| {
                std::array::from_fn(|d| {
                    let mut from = vec![vec![]; mazes[m].moves.len()];
                    mazes[m].moves.iter().enumerate().for_each(|(t, to)| from[to[d]].push(t));
                    from
                })
            })
            .collect();
        let mut steps = vec![u16::MAX; size];
        let goal = robots.iter().map(|&(m, weight)| mazes[m].shelter * weight).sum();
        steps[goal] = 0;
        let mut queue = VecDeque::from([goal]);
        while let Some(at) = queue.pop_front() {
            for d in 0..4 {
                let mut before = vec![0];
                for (k, &(m, weight)) in robots.iter().enumerate() {
                    let tiles: &Vec<usize> = &from[k][d][at / weight % mazes[m].moves.len()];
                    before = before.iter().flat_map(|b| tiles.iter().map(move |t| b + t * weight)).collect();
                }
                for b in before {
                    if steps[b] == u16::MAX {
                        steps[b] = steps[at] + 1;
                        queue.push_back(b);
                    }
                }
            }
        }
        Table { robots, steps }
    }
}

/// Fewest broadcast moves: A* over the positions of all robots together. The steps needed by any
/// few of the robots alone are a lower bound, so tables for overlapping groups guide the search.
fn broadcast(region: &str) -> usize {
    const TABLE_SIZE: usize = 100_000;
    let mazes = mazes(region);
    let n = mazes.len();
    let mut tables: Vec<Table> = vec![];
    for first in 0..n {
        let mut robots = vec![];
        let mut size = 1;
        for m in (0..n).map(|i| (first + i) % n) {
            if size * mazes[m].moves.len() > TABLE_SIZE {
                break;
            }
            robots.push((m, size));
            size *= mazes[m].moves.len();
        }
        let all = robots.len() == n;
        tables.push(Table::new(&mazes, robots, size));
        if all {
            break;
        }
    }

    let bits = mazes.iter().map(|m| m.moves.len().next_power_of_two().ilog2()).max().unwrap();
    assert!(bits as usize * n <= 64);
    let tile = |state: u64, m: usize| (state >> (m as u32 * bits)) as usize & ((1 << bits) - 1);
    let bound = |state: u64| {
        tables.iter().map(|t| t.steps[t.robots.iter().map(|&(m, weight)| tile(state, m) * weight).sum::<usize>()]).max().unwrap() as usize
    };
    let goal = (0..n).fold(0, |s, m| s | (mazes[m].shelter as u64) << (m as u32 * bits));
    let mut best = HashMap::from([(0u64, 0usize)]);
    // buckets[f]: states whose steps so far plus lower bound are f
    let mut buckets = vec![vec![]; bound(0) + 1];
    buckets[bound(0)].push((0u64, 0usize));
    let mut f = 0;
    while f < buckets.len() {
        let Some((state, steps)) = buckets[f].pop() else {
            f += 1;
            continue;
        };
        if state == goal {
            return steps;
        }
        if best[&state] < steps {
            continue;
        }
        for d in 0..4 {
            let to = (0..n).fold(0, |s, m| s | (mazes[m].moves[tile(state, m)][d] as u64) << (m as u32 * bits));
            let old = best.entry(to).or_insert(usize::MAX);
            if steps + 1 < *old {
                *old = steps + 1;
                let f = steps + 1 + bound(to);
                if f >= buckets.len() {
                    buckets.resize(f + 1, vec![]);
                }
                buckets[f].push((to, steps + 1));
            }
        }
    }
    panic!("no sequence of moves works")
}

fn part2(input: &str) -> usize {
    input.trim_end().split("\n\n").map(broadcast).product()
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
