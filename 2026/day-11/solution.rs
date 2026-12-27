struct Op {
    negate: bool, // acc = x - acc, otherwise acc = acc + x
    x: i64,
    cond: Option<(bool, i64)>, // (true, y) means acc < y, (false, y) means acc > y
}

fn parse(input: &str) -> Vec<Op> {
    let num = |s: &str| s.parse().unwrap();
    input
        .lines()
        .map(|l| {
            let w: Vec<&str> = l.split_whitespace().collect();
            let negate = w[3] == "-";
            Op {
                negate,
                x: num(if negate { w[2] } else { w[4] }),
                cond: (w.len() > 5).then(|| (w[7] == "<", num(w[8]))),
            }
        })
        .collect()
}

fn run(ops: &[Op], mut acc: i64) -> i64 {
    for op in ops {
        let go = op.cond.is_none_or(|(less, y)| if less { acc < y } else { acc > y });
        if go {
            acc = if op.negate { op.x - acc } else { acc + op.x };
        }
    }
    acc
}

fn part1(input: &str) -> i64 {
    run(&parse(input), 2026)
}

/// Walk the program backwards, keeping the set of values that lead to `target` as disjoint ranges.
fn sources(ops: &[Op], target: i64) -> Vec<(i64, i64)> {
    let mut ranges = vec![(target, target)];
    for op in ops.iter().rev() {
        // Values for which the instruction runs, and for which it is skipped.
        let (runs, skips) = match op.cond {
            None => ((i64::MIN, i64::MAX), (1, 0)),
            Some((true, y)) => ((i64::MIN, y - 1), (y, i64::MAX)),
            Some((false, y)) => ((y + 1, i64::MAX), (i64::MIN, y)),
        };
        let mut before = vec![];
        for &(lo, hi) in &ranges {
            let (a, b) = if op.negate { (op.x - hi, op.x - lo) } else { (lo - op.x, hi - op.x) };
            before.push((a.max(runs.0), b.min(runs.1)));
            before.push((lo.max(skips.0), hi.min(skips.1)));
        }
        before.retain(|&(lo, hi)| lo <= hi);
        before.sort();
        ranges.clear();
        for (lo, hi) in before {
            match ranges.last_mut() {
                Some(last) if last.1 + 1 >= lo => last.1 = last.1.max(hi),
                _ => ranges.push((lo, hi)),
            }
        }
    }
    ranges
}

fn part2(input: &str) -> i64 {
    sources(&parse(input), 2026).iter().map(|(lo, hi)| hi - lo + 1).sum()
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[cfg(test)]
const EXAMPLE: &str = "acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359";

#[test]
fn example1() {
    assert_eq!(part1(EXAMPLE), 3545);
}

#[test]
fn example2() {
    let ids: Vec<i64> = sources(&parse(EXAMPLE), 2026).iter().flat_map(|&(lo, hi)| lo..=hi).collect();
    assert_eq!(
        ids,
        [
            412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447, 448, 449, 450, 455, 456, 459, 460, 463,
            464, 469, 470, 471, 472, 477, 478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507
        ]
    );
    assert_eq!(part2(EXAMPLE), 40);
}
