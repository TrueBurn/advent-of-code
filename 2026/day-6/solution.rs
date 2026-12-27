use std::collections::{BTreeMap, BTreeSet, HashMap, VecDeque};

type Graph = BTreeMap<u32, BTreeSet<u32>>;

fn parse(input: &str) -> Graph {
    let mut g = Graph::new();
    for line in input.lines() {
        let (a, rest) = line.split_once('-').unwrap();
        let a = a.parse().unwrap();
        for b in rest.split(',').map(|b| b.parse().unwrap()) {
            g.entry(a).or_default().insert(b);
            g.entry(b).or_default().insert(a);
        }
    }
    g
}

fn distances(g: &Graph, from: u32) -> HashMap<u32, usize> {
    let mut dist = HashMap::from([(from, 0)]);
    let mut queue = VecDeque::from([from]);
    while let Some(a) = queue.pop_front() {
        for &b in &g[&a] {
            if !dist.contains_key(&b) {
                dist.insert(b, dist[&a] + 1);
                queue.push_back(b);
            }
        }
    }
    dist
}

/// Lay the lights out: distances to two adjacent corners fix each light's row and column.
fn layout(g: &Graph) -> Vec<Vec<u32>> {
    let n = g.len().isqrt();
    let corners: Vec<u32> = g.iter().filter(|(_, adj)| adj.len() == 2).map(|(&id, _)| id).collect();
    let top_left = distances(g, corners[0]);
    let other = *corners.iter().find(|c| top_left[c] == n - 1).unwrap();
    let top_right = distances(g, other);
    let mut grid = vec![vec![0; n]; n];
    for (id, a) in &top_left {
        let b = top_right[id];
        grid[(a + b + 1 - n) / 2][(a + n - 1 - b) / 2] = *id;
    }
    grid
}

fn part1(input: &str) -> u32 {
    let grid = layout(&parse(input));
    let mid = grid.len() / 2;
    grid[mid][mid]
}

/// Coordinates of light `id` once the grid is turned and shifted so that lights 1, 2 and 3 are at `fixed`.
fn position(input: &str, fixed: [(i64, i64); 3], id: u32) -> (i64, i64) {
    let grid = layout(&parse(input));
    let mut at = HashMap::new();
    for (r, row) in grid.iter().enumerate() {
        at.extend(row.iter().enumerate().map(|(c, &id)| (id, (r as i64, c as i64))));
    }
    let mut found = vec![];
    for turn in 0..8 {
        let place = |id: u32| {
            let (mut x, mut y) = at[&id];
            if turn & 1 > 0 { (x, y) = (y, x) }
            if turn & 2 > 0 { x = -x }
            if turn & 4 > 0 { y = -y }
            (x, y)
        };
        let shifted = |id| (place(id).0 - place(1).0 + fixed[0].0, place(id).1 - place(1).1 + fixed[0].1);
        if shifted(2) == fixed[1] && shifted(3) == fixed[2] {
            found.push(shifted(id));
        }
    }
    assert!(found.len() == 1, "the fixed lights allow {} orientations", found.len());
    found[0]
}

fn part2(input: &str) -> String {
    let (x, y) = position(input, [(47, 30), (29, 59), (56, 35)], 2026);
    format!("{x},{y}")
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[cfg(test)]
const EXAMPLE: &str = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3";

#[test]
fn example1() {
    assert_eq!(part1(EXAMPLE), 6);
}

#[test]
fn example2() {
    assert_eq!(position(EXAMPLE, [(11, 20), (10, 22), (12, 20)], 7), (12, 22));
}
