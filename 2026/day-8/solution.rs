/// Letter at 1-based position `p`. Step N appends N letters, the j-th of which copies position
/// 2N-j, so any position can be traced back to the seed without building the string.
fn letter(seed: &[u8], mut p: u128) -> char {
    let len = seed.len() as u128;
    while p > len {
        let k = p - len;
        let mut n = (2 * k).isqrt(); // smallest n with n(n+1)/2 >= k is isqrt(2k) or one off
        while n * (n + 1) / 2 >= k {
            n -= 1;
        }
        n += 1;
        while n * (n + 1) / 2 < k {
            n += 1;
        }
        let j = k - n * (n - 1) / 2;
        p = 2 * n - j;
    }
    seed[p as usize - 1] as char
}

fn parse(input: &str) -> (&str, u128, u128) {
    let v: Vec<&str> = input.lines().map(|l| l.split_once(": ").unwrap().1.trim()).collect();
    (v[0], v[1].parse().unwrap(), v[2].parse().unwrap())
}

fn part1(input: &str) -> String {
    password(parse(input))
}

fn password((seed, start, len): (&str, u128, u128)) -> String {
    (start..start + len).map(|p| letter(seed.as_bytes(), p)).collect()
}

fn part2(input: &str) -> String {
    let (seed, start, len) = parse(input);
    password((seed, start + 100_000_000_000_000, len))
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[test]
fn example1() {
    let all: String = (1..=71).map(|p| letter(b"abcde", p)).collect();
    assert_eq!(all, "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc");
    assert_eq!(part1("Seed: abcde\nPassword start: 60\nPassword length: 8"), "dceacbed");
}

#[test]
fn example2() {
    assert_eq!(part2("Seed: abcde\nPassword start: 60\nPassword length: 8"), "edebcaac");
}
