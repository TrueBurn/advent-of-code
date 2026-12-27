use std::collections::VecDeque;

/// The neighbors of every light, by its number: up to four, and how many there are.
type Graph = Vec<([usize; 4], usize)>;

fn parse(input: &str) -> Graph {
    let mut g = Graph::new();
    for line in input.lines() {
        let (a, rest) = line.split_once('-').unwrap();
        let a: usize = a.parse().unwrap();
        for b in rest.split(',').map(|b| b.parse().unwrap()) {
            g.resize(g.len().max(a + 1).max(b + 1), ([0; 4], 0));
            for (from, to) in [(a, b), (b, a)] {
                let (near, count) = &mut g[from];
                if !near[..*count].contains(&to) {
                    near[*count] = to;
                    *count += 1;
                }
            }
        }
    }
    g
}

fn distances(g: &Graph, from: usize) -> Vec<usize> {
    let mut dist = vec![usize::MAX; g.len()];
    dist[from] = 0;
    let mut queue = VecDeque::from([from]);
    while let Some(a) = queue.pop_front() {
        let (near, count) = &g[a];
        for &b in &near[..*count] {
            if dist[b] == usize::MAX {
                dist[b] = dist[a] + 1;
                queue.push_back(b);
            }
        }
    }
    dist
}

/// Lay the lights out: distances to two adjacent corners fix each light's row and column.
fn layout(input: &str) -> Vec<Vec<usize>> {
    let g = parse(input);
    let lights = || (0..g.len()).filter(|&id| g[id].1 > 0);
    let n = lights().count().isqrt();
    let corners: Vec<usize> = lights().filter(|&id| g[id].1 == 2).collect();
    let top_left = distances(&g, corners[0]);
    let other = *corners.iter().find(|&&c| top_left[c] == n - 1).unwrap();
    let top_right = distances(&g, other);
    let mut grid = vec![vec![0; n]; n];
    for id in lights() {
        let (a, b) = (top_left[id], top_right[id]);
        grid[(a + b + 1 - n) / 2][(a + n - 1 - b) / 2] = id;
    }
    grid
}

fn part1(grid: &[Vec<usize>]) -> usize {
    let mid = grid.len() / 2;
    grid[mid][mid]
}

/// Coordinates of light `id` once the grid is turned and shifted so that lights 1, 2 and 3 are at `fixed`.
fn position(grid: &[Vec<usize>], fixed: [(i64, i64); 3], id: usize) -> (i64, i64) {
    let at = [1, 2, 3, id].map(|id| {
        let i = grid.iter().flatten().position(|&other| other == id).unwrap();
        ((i / grid.len()) as i64, (i % grid.len()) as i64)
    });
    let mut found = vec![];
    for turn in 0..8 {
        let place = at.map(|(mut x, mut y)| {
            if turn & 1 > 0 { (x, y) = (y, x) }
            if turn & 2 > 0 { x = -x }
            if turn & 4 > 0 { y = -y }
            (x, y)
        });
        let shifted = place.map(|(x, y)| (x - place[0].0 + fixed[0].0, y - place[0].1 + fixed[0].1));
        if shifted[1] == fixed[1] && shifted[2] == fixed[2] {
            found.push(shifted[3]);
        }
    }
    assert!(found.len() == 1, "the fixed lights allow {} orientations", found.len());
    found[0]
}

fn part2(grid: &[Vec<usize>]) -> String {
    let (x, y) = position(grid, [(47, 30), (29, 59), (56, 35)], 2026);
    format!("{x},{y}")
}

fn main() {
    let grid = layout(&std::fs::read_to_string("input.txt").unwrap());
    println!("Part 1: {}", part1(&grid));
    println!("Part 2: {}", part2(&grid));
}

#[cfg(test)]
const EXAMPLE: &str = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3";

#[test]
fn example1() {
    assert_eq!(part1(&layout(EXAMPLE)), 6);
}

#[test]
fn example2() {
    assert_eq!(position(&layout(EXAMPLE), [(11, 20), (10, 22), (12, 20)], 7), (12, 22));
}
