fn index(color: char) -> usize {
    "roygbv".find(color).unwrap()
}

fn part1(program: &str) -> usize {
    let mut at = 0;
    let mut total = 0;
    for color in program.trim().chars() {
        let to = index(color);
        total += (to + 5 - at) % 6 + 1; // same color means a full lap of 6
        at = to;
    }
    total
}

fn part2(program: &str) -> usize {
    let mut left = [0; 6];
    program.trim().chars().for_each(|c| left[index(c)] += 1);
    let mut at = 0;
    let mut total = 0;
    // The furthest move is to the same color (6), then the color just before it (5), and so on.
    while let Some(d) = (1..=6).rev().find(|d| left[(at + d) % 6] > 0) {
        at = (at + d) % 6;
        left[at] -= 1;
        total += d;
    }
    total
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[test]
fn example1() {
    for (program, want) in [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)] {
        assert_eq!(part1(program), want, "{program}");
    }
}

#[test]
fn example2() {
    for (program, want) in [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)] {
        assert_eq!(part2(program), want, "{program}");
    }
}
