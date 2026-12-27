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

fn part2(input: &str) -> usize {
    let g = parse(input);
    let tree = |r: isize, c: isize| r >= 0 && c >= 0 && g.get(r as usize).and_then(|row| row.get(c as usize)) == Some(&true);
    let mut trees = vec![];
    for r in 0..g.len() {
        trees.extend((0..g[r].len()).filter(|&c| g[r][c]).map(|c| (r as isize, c as isize)));
    }
    let mut count = 0;
    for &(r, c) in &trees {
        for &(r2, c2) in &trees {
            // Of a square's four sides, taken in turning order, exactly one has dr >= 0 and dc > 0.
            let (dr, dc) = (r2 - r, c2 - c);
            if dr >= 0 && dc > 0 && tree(r + dc, c - dr) && tree(r2 + dc, c2 - dr) {
                count += 1;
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
