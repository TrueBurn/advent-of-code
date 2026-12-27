use std::collections::HashSet;

fn press(button: &str, value: u128) -> u128 {
    if let Some((a, b)) = button.split_once("->") {
        value.to_string().replace(a, b).parse().unwrap()
    } else if let Some(a) = button.strip_prefix('*') {
        value * a.parse::<u128>().unwrap()
    } else if let Some(a) = button.strip_prefix('/') {
        value / a.parse::<u128>().unwrap()
    } else if button == "oct" {
        format!("{value:o}").parse().unwrap()
    } else if button == "bksp" {
        value / 10
    } else {
        format!("{value}{button}").parse().unwrap()
    }
}

fn reachable(input: &str, presses: usize, limit: u128) -> HashSet<u128> {
    let buttons: Vec<&str> = input.split_whitespace().map(|b| &b[1..b.len() - 1]).collect();
    let mut seen = HashSet::from([0]);
    let mut frontier = vec![0];
    for _ in 0..presses {
        let mut next = vec![];
        for v in frontier {
            for b in &buttons {
                let n = press(b, v);
                if n <= limit && seen.insert(n) {
                    next.push(n);
                }
            }
        }
        if next.is_empty() {
            break;
        }
        frontier = next;
    }
    seen
}

fn part1(input: &str) -> u128 {
    reachable(input, 3, u128::MAX).iter().sum()
}

fn part2(input: &str) -> u128 {
    reachable(input, usize::MAX, 9999).iter().sum()
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[test]
fn buttons() {
    for (button, from, to) in [
        ("3", 0, 3), ("3", 3, 33), ("*11", 0, 0), ("*11", 123, 1353), ("/7", 118, 16), ("/7", 16, 2),
        ("1->8", 101, 808), ("0->8", 0, 8), ("oct", 123, 173), ("oct", 173, 255), ("bksp", 26, 2), ("bksp", 2, 0), ("bksp", 0, 0),
    ] {
        assert_eq!(press(button, from), to, "{button}");
    }
}

#[test]
fn example1() {
    assert_eq!(part1("[9] [*9] [/2] [1->9] [oct] [bksp]"), 4268);
}

#[test]
fn example2() {
    assert_eq!(part2("[9] [*9] [/2] [1->9] [oct] [bksp]"), 35332647);
}
