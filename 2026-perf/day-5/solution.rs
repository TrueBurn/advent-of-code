use std::collections::HashSet;

/// A number and ten to the power of its number of digits.
type Digits = (u64, u64);

enum Button<'a> {
    Append(Digits),
    Times(u64),
    Over(u64),
    /// Replace one digit.
    Swap(u64, Digits),
    Replace(&'a str, &'a str),
    Octal,
    Backspace,
}
use Button::*;

fn button(label: &str) -> Button<'_> {
    let digits = |s: &str| (s.parse().unwrap(), 10u64.pow(s.len() as u32));
    if let Some((a, b)) = label.split_once("->") {
        if a.len() == 1 && b != "" { Swap(digits(a).0, digits(b)) } else { Replace(a, b) }
    } else if let Some(a) = label.strip_prefix('*') {
        Times(a.parse().unwrap())
    } else if let Some(a) = label.strip_prefix('/') {
        Over(a.parse().unwrap())
    } else if label == "oct" {
        Octal
    } else if label == "bksp" {
        Backspace
    } else {
        Append(digits(label))
    }
}

fn press(button: &Button, value: u64) -> u64 {
    let append = |value: u64, (number, power): Digits| value.checked_mul(power).unwrap() + number;
    match *button {
        Append(digits) => append(value, digits),
        Times(a) => value.checked_mul(a).unwrap(),
        Over(a) => value / a,
        Swap(a, b) => {
            let last = if value % 10 == a { b } else { (value % 10, 10) };
            if value < 10 { last.0 } else { append(press(button, value / 10), last) }
        }
        Replace(a, b) => value.to_string().replace(a, b).parse().unwrap(),
        Octal => if value < 8 { value } else { append(press(button, value / 8), (value % 8, 10)) },
        Backspace => value / 10,
    }
}

fn parse(input: &str) -> Vec<Button<'_>> {
    input.split_whitespace().map(|b| button(&b[1..b.len() - 1])).collect()
}

fn part1(input: &str) -> u64 {
    let buttons = parse(input);
    let mut seen = HashSet::from([0]);
    for _ in 0..3 {
        let next: Vec<u64> = seen.iter().flat_map(|&v| buttons.iter().map(move |b| press(b, v))).collect();
        seen.extend(next);
    }
    seen.iter().sum()
}

fn part2(input: &str) -> usize {
    let buttons = parse(input);
    let mut seen = [false; 10_000];
    seen[0] = true;
    let mut todo = vec![0];
    while let Some(v) = todo.pop() {
        for b in &buttons {
            let n = press(b, v as u64) as usize;
            if n < seen.len() && !seen[n] {
                seen[n] = true;
                todo.push(n);
            }
        }
    }
    (0..seen.len()).filter(|&n| seen[n]).sum()
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[test]
fn buttons() {
    for (label, from, to) in [
        ("3", 0, 3), ("3", 3, 33), ("*11", 0, 0), ("*11", 123, 1353), ("/7", 118, 16), ("/7", 16, 2),
        ("1->8", 101, 808), ("0->8", 0, 8), ("oct", 123, 173), ("oct", 173, 255), ("bksp", 26, 2), ("bksp", 2, 0), ("bksp", 0, 0),
    ] {
        assert_eq!(press(&button(label), from), to, "{label}");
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
