fn parse(input: &str) -> Vec<Vec<bool>> {
    input.lines().map(|l| l.bytes().map(|b| b == b'#').collect()).collect()
}

fn part1(input: &str) -> usize {
    let g = parse(input);
    let (h, w) = (g.len(), g[0].len());
    let mut count = 0;
    for r in 0..h {
        for c in (0..w).filter(|&c| g[r][c]) {
            count += (1..(h - r).min(w - c)).filter(|&s| g[r][c + s] && g[r + s][c] && g[r + s][c + s]).count();
        }
    }
    count
}

/// 64 bits of one line of a bitmap, from bit `at` on.
fn bits(map: &[u64], start: usize, at: usize) -> u64 {
    let i = start + at / 64;
    map[i] >> (at % 64) | map[i + 1] << 1 << (63 - at % 64)
}

fn part2(input: &str) -> usize {
    let g = parse(input);
    let size = g.len().max(g[0].len());
    // Bitmaps of every column downwards and every row from right to left, with a spare word per line.
    let words = size / 64 + 2;
    let (mut down, mut left) = (vec![0u64; size * words], vec![0u64; size * words]);
    for (r, row) in g.iter().enumerate() {
        for c in (0..row.len()).filter(|&c| row[c]) {
            down[c * words + r / 64] |= 1 << (r % 64);
            let back = size - 1 - c;
            left[r * words + back / 64] |= 1 << (back % 64);
        }
    }
    let mut count = 0;
    for r in 0..g.len() {
        for c in (0..g[r].len()).filter(|&c| g[r][c]) {
            // Of a square's four sides, taken in turning order, exactly one goes dr >= 0 down and dc > 0 right.
            for dc in 1..(g.len() - r).min(g[r].len() - c) {
                let (column, row) = ((c + dc) * words, (r + dc) * words);
                for base in (0..size - r.max(size - 1 - c)).step_by(64) {
                    // One bit per dr: are the corners at (r + dr, c + dc) and (r + dc, c - dr) trees?
                    let mut both = bits(&down, column, r + base) & bits(&left, row, size - 1 - c + base);
                    while both != 0 {
                        let dr = base + both.trailing_zeros() as usize;
                        both &= both - 1;
                        count += g.get(r + dr + dc).is_some_and(|row| row[c + dc - dr]) as usize;
                    }
                }
            }
        }
    }
    count
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[test]
fn example1() {
    for (map, want) in [
        ("#...#\n.....\n.....\n.....\n#...#", 1),
        (".#..#\n.....\n.....\n.#..#\n.....", 1),
        (".....\n.....\n.##..\n.##..\n.....", 1),
        ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
        ("#..#\n.##.\n.##.\n#..#", 2),
        ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
        ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
        (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
        ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
        ("#####\n#####\n#####\n#####\n#####", 30),
    ] {
        assert_eq!(part1(map), want, "{map}");
    }
}

#[test]
fn example2() {
    for (map, want) in [
        ("#...#\n.....\n.....\n.....\n#...#", 1),
        (".#...\n....#\n.....\n#....\n...#.", 1),
        ("..#..\n.....\n#...#\n.....\n..#..", 1),
        ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
        ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
        ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
        ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
        ("#######\n#######\n#######\n#######\n#######\n#######\n#######", 196),
    ] {
        assert_eq!(part2(map), want, "{map}");
    }
}
