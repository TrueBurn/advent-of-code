// Directions: 0 up, 1 right, 2 down, 3 left.
const STEP: [(isize, isize); 4] = [(-1, 0), (0, 1), (1, 0), (0, -1)];
// Shape, print time, connections.
const SHAPES: [(u8, usize, [bool; 4]); 6] = [
    (b'|', 2, [true, false, true, false]),
    (b'-', 3, [false, true, false, true]),
    (b'F', 5, [false, true, true, false]),
    (b'7', 7, [false, false, true, true]),
    (b'L', 11, [true, true, false, false]),
    (b'J', 13, [true, false, false, true]),
];

#[derive(Clone)]
struct Board {
    tiles: Vec<Vec<u8>>,
    /// What is known of each side of each tile: connected, not connected, or unknown.
    sides: Vec<Vec<[Option<bool>; 4]>>,
}

impl Board {
    fn new(input: &str) -> Board {
        let tiles: Vec<Vec<u8>> = input.lines().map(|l| l.as_bytes().to_vec()).collect();
        let (h, w) = (tiles.len(), tiles[0].len());
        let mut b = Board { sides: vec![vec![[None; 4]; w]; h], tiles };
        for r in 0..h {
            for c in 0..w {
                for d in 0..4 {
                    if b.neighbor(r, c, d).is_none() || b.tiles[r][c] == b'#' {
                        b.set(r, c, d, false);
                    }
                }
                if let Some(s) = SHAPES.iter().find(|s| s.0 == b.tiles[r][c]) {
                    (0..4).for_each(|d| b.set(r, c, d, s.2[d]));
                }
            }
        }
        b
    }

    fn neighbor(&self, r: usize, c: usize, d: usize) -> Option<(usize, usize)> {
        let (r, c) = (r.checked_add_signed(STEP[d].0)?, c.checked_add_signed(STEP[d].1)?);
        (r < self.tiles.len() && c < self.tiles[0].len()).then_some((r, c))
    }

    fn set(&mut self, r: usize, c: usize, d: usize, on: bool) {
        self.sides[r][c][d] = Some(on);
        if let Some((r, c)) = self.neighbor(r, c, d) {
            self.sides[r][c][(d + 2) % 4] = Some(on);
        }
    }

    /// Repeatedly narrow each damaged tile to the shapes that fit its known sides, and share every
    /// side those shapes agree on with the neighbor. Returns false if some tile has no shape left.
    fn deduce(&mut self) -> bool {
        let mut todo: Vec<(usize, usize)> = vec![];
        for r in 0..self.tiles.len() {
            todo.extend((0..self.tiles[0].len()).map(|c| (r, c)));
        }
        while let Some((r, c)) = todo.pop() {
            if self.tiles[r][c] != b'.' {
                continue;
            }
            let sides = self.sides[r][c];
            let fits: Vec<_> = SHAPES.iter().filter(|s| (0..4).all(|d| sides[d].is_none_or(|on| on == s.2[d]))).collect();
            if fits.is_empty() {
                return false;
            }
            for d in (0..4).filter(|&d| sides[d].is_none()) {
                if fits.iter().all(|s| s.2[d] == fits[0].2[d]) {
                    self.set(r, c, d, fits[0].2[d]);
                    todo.extend(self.neighbor(r, c, d));
                }
            }
            if fits.len() == 1 {
                self.tiles[r][c] = fits[0].0;
            }
        }
        true
    }

    /// Links between tiles in the given state, each listed once as (row, column, direction) with direction right or down.
    fn links(&self, state: Option<bool>) -> Vec<(usize, usize, usize)> {
        let mut out = vec![];
        for (r, row) in self.sides.iter().enumerate() {
            for (c, sides) in row.iter().enumerate() {
                out.extend([1, 2].into_iter().filter(|&d| sides[d] == state).map(|d| (r, c, d)));
            }
        }
        out
    }

    /// Deduce shapes, now also ruling out links that would close a loop too early.
    /// Returns false on a contradiction.
    fn settle(&mut self) -> bool {
        let w = self.tiles[0].len();
        let traces = self.tiles.iter().flatten().filter(|&&t| t != b'#').count();
        loop {
            if !self.deduce() {
                return false;
            }
            let on = self.links(Some(true));
            let mut group: Vec<usize> = (0..w * self.tiles.len()).collect();
            let mut loops = 0;
            for &(r, c, d) in &on {
                let (a, b) = self.ends(&mut group, r, c, d);
                loops += (a == b) as usize;
                group[a] = b;
            }
            if loops > 0 {
                return loops == 1 && on.len() == traces;
            }
            let mut changed = false;
            for (r, c, d) in self.links(None) {
                let (a, b) = self.ends(&mut group, r, c, d);
                if a == b && on.len() + 1 < traces {
                    self.set(r, c, d, false);
                    changed = true;
                }
            }
            if !changed {
                return true;
            }
        }
    }

    /// The groups (union-find roots) of the two tiles a link joins.
    fn ends(&self, group: &mut [usize], r: usize, c: usize, d: usize) -> (usize, usize) {
        let mut root = |(r, c): (usize, usize)| {
            let mut i = r * self.tiles[0].len() + c;
            while group[i] != i {
                group[i] = group[group[i]];
                i = group[i];
            }
            i
        };
        (root((r, c)), root(self.neighbor(r, c, d).unwrap()))
    }

    /// Complete the board as a single loop: settle, then rule out links by trying them both ways,
    /// and only guess when that finds nothing more.
    fn solve(mut self) -> Option<Board> {
        if !self.settle() {
            return None;
        }
        loop {
            let unknown = self.links(None);
            if unknown.is_empty() {
                return Some(self);
            }
            let mut progress = false;
            for &(r, c, d) in &unknown {
                if self.sides[r][c][d].is_some() {
                    continue; // settled meanwhile
                }
                for on in [true, false] {
                    let mut trial = self.clone();
                    trial.set(r, c, d, on);
                    if !trial.settle() {
                        self.set(r, c, d, !on);
                        if !self.settle() {
                            return None;
                        }
                        progress = true;
                        break;
                    }
                }
            }
            if !progress {
                let (r, c, d) = unknown[0];
                return [true, false].into_iter().find_map(|on| {
                    let mut trial = self.clone();
                    trial.set(r, c, d, on);
                    trial.solve()
                });
            }
        }
    }

    fn time(&self) -> usize {
        let mut total = 0;
        for (r, row) in self.tiles.iter().enumerate() {
            for (c, t) in row.iter().enumerate() {
                total += SHAPES.iter().find(|s| s.0 == *t).map_or(0, |s| s.1 * (1 + r + 1000 * c));
            }
        }
        total
    }
}

fn part1(input: &str) -> usize {
    let mut b = Board::new(input);
    b.deduce();
    b.time()
}

fn part2(input: &str) -> usize {
    Board::new(input).solve().expect("no single loop exists").time()
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    println!("Part 1: {}", part1(&input));
    println!("Part 2: {}", part2(&input));
}

#[cfg(test)]
const SMALL: &str = "...#..\n......\nF...F.\nL..7..\n......\n...#..";
#[cfg(test)]
const LARGE: &str = "..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........";

#[test]
fn example1() {
    let mut b = Board::new(SMALL);
    b.deduce();
    assert_eq!(b.tiles.join(&b'\n'), b"F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ");
    assert_eq!(part1(SMALL), 290521);
    assert_eq!(part1("F-7\n|#|\nL-J"), 50104);
    assert_eq!(part1(LARGE), 1853455);
}

#[test]
fn example2() {
    let small = Board::new(SMALL).solve().unwrap();
    assert_eq!(small.tiles.join(&b'\n'), b"F-7#F7\nL7|FJ|\nFJLJFJ\nL7F7L7\nFJ|L7|\nL-J#LJ");
    assert_eq!(part2(SMALL), 662985);
    assert_eq!(part2(LARGE), 2663193);
}
