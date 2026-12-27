use std::collections::HashMap;

/// IDs from most to least common.
fn by_count(input: &str) -> Vec<u64> {
    let mut counts: HashMap<u64, usize> = HashMap::new();
    for id in input.split_whitespace() {
        *counts.entry(id.parse().unwrap()).or_default() += 1;
    }
    let mut ids: Vec<_> = counts.into_iter().collect();
    ids.sort_by_key(|&(_, n)| std::cmp::Reverse(n));
    ids.into_iter().map(|(id, _)| id).collect()
}

fn part1(input: &str) -> u64 {
    by_count(input).iter().take(3).product()
}

fn part2(input: &str) -> u64 {
    by_count(input).iter().rev().take(3).product()
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[cfg(test)]
const EXAMPLE: &str = "57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76";

#[test]
fn example1() {
    assert_eq!(part1(EXAMPLE), 186276);
}

#[test]
fn example2() {
    assert_eq!(part2(EXAMPLE), 193050);
}
