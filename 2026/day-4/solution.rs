/// Can some instructions of length `p` print this barcode?
fn repeats(code: &[u8], p: usize) -> bool {
    (0..p).all(|start| {
        let mut known = code[start..].iter().step_by(p).filter(|&&c| c != b'?');
        let first = known.next();
        known.all(|c| Some(c) == first)
    })
}

fn part1(input: &str) -> usize {
    input.lines().map(|l| (1..=l.len()).find(|&p| repeats(l.as_bytes(), p)).unwrap()).sum()
}

fn part2(input: &str) -> usize {
    part1(&input.split_whitespace().collect::<String>())
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[test]
fn example1() {
    for (code, want) in [("rgbrgbrgbr", 3), ("?rv", 2), ("o??v???y", 5), ("??bg?v??", 4), ("??b?????", 1), ("???", 1)] {
        assert_eq!(part1(code), want, "{code}");
    }
    assert_eq!(part1("rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???"), 16);
}

#[test]
fn example2() {
    let input = "rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r";
    assert_eq!(part2(input), 16);
}
