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

/// The number of starting values with which the program ends at `target`.
fn sources(ops: &[Op], target: i64) -> i128 {
    // The number of starting values that get to v is `base` plus all jumps (p, n) with p <= v.
    // An instruction adds at most two jumps, so there are never many.
    let mut base = 1i128;
    let mut jumps: Vec<(i64, i128)> = vec![];
    let total = |jumps: &[(i64, i128)]| jumps.iter().map(|j| j.1).sum::<i128>();
    for op in ops {
        // Split into the values for which the instruction runs and those for which it is skipped.
        let ((mut run, mut run_base), (skip, skip_base)) = match op.cond {
            None => ((jumps, base), (vec![], 0)),
            Some((less, y)) => {
                let at = if less { y } else { y + 1 };
                let (mut low, mut high): (Vec<_>, Vec<_>) = jumps.into_iter().partition(|j| j.0 < at);
                let here = base + total(&low);
                low.push((at, -here));
                high.push((at, here));
                if less { ((low, base), (high, 0)) } else { ((high, 0), (low, base)) }
            }
        };
        if op.negate {
            run_base += total(&run);
            run.iter_mut().for_each(|j| *j = (op.x - j.0 + 1, -j.1));
        } else {
            run.iter_mut().for_each(|j| j.0 += op.x);
        }
        run.extend(skip);
        jumps = run;
        base = run_base + skip_base;
    }
    base + jumps.iter().filter(|j| j.0 <= target).map(|j| j.1).sum::<i128>()
}

fn part2(input: &str) -> i128 {
    sources(&parse(input), 2026)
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
    let ops = parse(EXAMPLE);
    let ids: Vec<i64> = (-9999..=9999).filter(|&id| run(&ops, id) == 2026).collect();
    assert_eq!(
        ids,
        [
            412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447, 448, 449, 450, 455, 456, 459, 460, 463,
            464, 469, 470, 471, 472, 477, 478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507
        ]
    );
    assert_eq!(part2(EXAMPLE), 40);
}
