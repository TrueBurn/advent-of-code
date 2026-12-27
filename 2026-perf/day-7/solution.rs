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

/// The columns in which an equation is not zero, with their factors.
type Row = Vec<(usize, i64)>;

fn factor(row: &Row, col: usize) -> i64 {
    row.iter().find(|t| t.0 == col).map_or(0, |t| t.1)
}

fn add(row: &mut Row, col: usize, factor: i64) {
    match row.iter().position(|t| t.0 == col) {
        Some(i) => {
            row[i].1 = (row[i].1 + factor).rem_euclid(P);
            if row[i].1 == 0 {
                row.swap_remove(i);
            }
        }
        None => row.push((col, factor.rem_euclid(P))),
    }
}

/// Combine equations until none has any of these columns.
fn eliminate(rows: &mut [Row], mut columns: Vec<usize>, width: usize) {
    // For each column the rows that have it, or had it.
    let mut users: Vec<Vec<usize>> = vec![vec![]; width];
    rows.iter().enumerate().for_each(|(i, row)| row.iter().for_each(|t| users[t.0].push(i)));
    // Start with the least used columns, which keeps the rows short.
    for limit in 1.. {
        if columns.is_empty() {
            break;
        }
        columns.retain(|&col| {
            if users[col].len() > limit {
                return true;
            }
            let using = std::mem::take(&mut users[col]);
            let Some(&i) = using.iter().filter(|&&i| factor(&rows[i], col) != 0).min_by_key(|&&i| rows[i].len()) else { return false };
            let pivot = std::mem::take(&mut rows[i]);
            for i in using {
                let (f, g) = (factor(&pivot, col), factor(&rows[i], col));
                if g != 0 {
                    rows[i].iter_mut().for_each(|t| t.1 = t.1 * f % P);
                    for &(c, v) in &pivot {
                        if factor(&rows[i], c) == 0 {
                            users[c].push(i);
                        }
                        add(&mut rows[i], c, -g * v % P);
                    }
                }
            }
            false
        });
    }
}

/// Every instruction is a linear equation, and some locations only follow from several equations
/// together. So eliminate all locations except a wanted one, and read it off an equation that is left.
fn find<const N: usize>(input: &str, names: [&str; N]) -> [String; N] {
    // Columns 0 and 1 are the x and y that the terms add up to, then come the wanted locations.
    let mut column: HashMap<&str, usize> = names.into_iter().zip(2..).collect();
    let mut rows: Vec<Row> = vec![];
    for line in input.lines() {
        let mut words = line.split(' ');
        let mut next = || words.next().unwrap();
        let (a, _, third) = (next(), next(), next());
        let (terms, [x, y]) = match third {
            "at" => (vec![(a, 1)], point(next())),
            "between" => (vec![(a, 2), (next(), -1), ((next(), next()).1, -1)], [0, 0]),
            _ => (vec![(a, 1), ((next(), next()).1, -1)], point(third)),
        };
        let mut row: Row = [(0, x), (1, y)].into_iter().filter(|t| t.1 != 0).map(|(col, v)| (col, v.rem_euclid(P))).collect();
        for (location, factor) in terms {
            let new = column.len() + 2;
            add(&mut row, *column.entry(location).or_insert(new), factor);
        }
        rows.push(row);
    }
    let width = column.len() + 2;
    eliminate(&mut rows, (2 + N..width).collect(), width);
    rows.retain(|row| !row.is_empty());
    std::array::from_fn(|i| {
        let mut rows = rows.clone();
        eliminate(&mut rows, (2..2 + N).filter(|&col| col != i + 2).collect(), width);
        let row = rows.iter().find(|row| factor(row, i + 2) != 0).expect("location does not follow from the instructions");
        let inv = inverse(factor(row, i + 2));
        let [x, y] = [0, 1].map(|col| {
            let v = factor(row, col) * inv % P;
            let v = if v > P / 2 { v - P } else { v };
            assert!(v.abs() < 1 << 28, "not a whole position"); // fractions end up as huge numbers
            v
        });
        format!("{x},{y}")
    })
}

// The puzzle gives no example for part 2, whose X only follows from solving instructions together;
// `without_direct_route` checks that with the positions worked out in part 1's text.
fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    let [part1, part2] = find(&input, ["SHOVEL", "X"]);
    println!("Part 1: {part1}");
    println!("Part 2: {part2}");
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
    assert_eq!(find(input, ["SHOVEL"]), ["10185,13797"]);
}

#[test]
fn without_direct_route() {
    for input in [
        "Z is between X and Y\nY is -2,+8 from X\nX is at 123,456",
        "Z is between X and Y\nY is -2,+8 from X\nY is at 121,464",
        "Z is between X and Y\nY is -2,+8 from X\nZ is at 122,460",
        "Z is between X and Y\nY is at 121,464\nZ is at 122,460",
    ] {
        assert_eq!(find(input, ["X"]), ["123,456"]);
        assert_eq!(find(input, ["Y"]), ["121,464"]);
        assert_eq!(find(input, ["Z", "X"]), ["122,460", "123,456"]);
    }
}
