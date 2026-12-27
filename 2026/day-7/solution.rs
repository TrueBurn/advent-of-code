use std::collections::HashMap;

/// Exact arithmetic is done modulo this prime; real coordinates are far smaller than it.
const P: i64 = 2_147_483_647;

fn inverse(a: i64) -> i64 {
    // Fermat: a^(P-2)
    let (mut base, mut exp, mut out) = (a, P - 2, 1);
    while exp > 0 {
        if exp & 1 == 1 {
            out = out * base % P;
        }
        base = base * base % P;
        exp >>= 1;
    }
    out
}

fn point(s: &str) -> [i64; 2] {
    let (x, y) = s.split_once(',').unwrap();
    [x, y].map(|n| n.parse::<i64>().unwrap()) // parsing accepts a leading '+'
}

/// Every instruction is a linear equation, and some locations only follow from several equations
/// together. So eliminate all locations except `name`, and read it off an equation that is left.
fn find(input: &str, name: &str) -> String {
    let rules: Vec<Vec<&str>> = input.lines().map(|l| l.split(' ').collect()).collect();
    // Terms (location, factor) and what they add up to.
    let equations: Vec<(Vec<(&str, i64)>, [i64; 2])> = rules
        .iter()
        .map(|rule| match rule[..] {
            [a, _, "at", p] => (vec![(a, 1)], point(p)),
            [a, _, d, "from", b] => (vec![(a, 1), (b, -1)], point(d)),
            [m, _, "between", a, "and", b] => (vec![(m, 2), (a, -1), (b, -1)], [0, 0]),
            _ => panic!("bad rule {rule:?}"),
        })
        .collect();

    let mut column: HashMap<&str, usize> = HashMap::new();
    for (a, _) in equations.iter().flat_map(|e| &e.0).filter(|t| t.0 != name) {
        let next = column.len();
        column.entry(a).or_insert(next);
    }
    let n = column.len();
    column.insert(name, n);
    let mut rows = vec![vec![0; n + 3]; equations.len()];
    for (row, (terms, sum)) in rows.iter_mut().zip(&equations) {
        terms.iter().for_each(|(a, factor)| row[column[a]] += factor);
        row[n + 1..].copy_from_slice(sum);
        row.iter_mut().for_each(|v| *v = v.rem_euclid(P));
    }

    for col in 0..n {
        let Some(i) = rows.iter().position(|row| row[col] != 0) else { continue };
        let pivot = rows.swap_remove(i);
        let inv = inverse(pivot[col]);
        for row in rows.iter_mut().filter(|row| row[col] != 0) {
            let factor = P - row[col] * inv % P;
            for (v, p) in row[col..].iter_mut().zip(&pivot[col..]) {
                *v = (*v + factor * p) % P;
            }
        }
    }
    let row = rows.iter().find(|row| row[n] != 0).expect("location does not follow from the instructions");
    let inv = inverse(row[n]);
    let [x, y] = [row[n + 1], row[n + 2]].map(|v| {
        let v = v * inv % P;
        let v = if v > P / 2 { v - P } else { v };
        assert!(v.abs() < 1 << 28, "not a whole position"); // fractions end up as huge numbers
        v
    });
    format!("{x},{y}")
}

fn part1(input: &str) -> String {
    find(input, "SHOVEL")
}

// The puzzle gives no example for part 2, whose X only follows from solving instructions together;
// `without_direct_route` checks that with the positions worked out in part 1's text.
fn part2(input: &str) -> String {
    find(input, "X")
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[test]
fn example1() {
    let input = "A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B";
    assert_eq!(part1(input), "10185,13797");
}

#[test]
fn without_direct_route() {
    for input in [
        "Z is between X and Y\nY is -2,+8 from X\nX is at 123,456",
        "Z is between X and Y\nY is -2,+8 from X\nY is at 121,464",
        "Z is between X and Y\nY is -2,+8 from X\nZ is at 122,460",
        "Z is between X and Y\nY is at 121,464\nZ is at 122,460",
    ] {
        assert_eq!(part2(input), "123,456");
        assert_eq!(find(input, "Y"), "121,464");
        assert_eq!(find(input, "Z"), "122,460");
    }
}
