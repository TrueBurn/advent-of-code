// Shape, print time, and connections as a bitmask of directions: 1 up, 2 right, 4 down, 8 left.
const SHAPES: [(u8, usize, u8); 6] = [(b'|', 2, 0b0101), (b'-', 3, 0b1010), (b'F', 5, 0b0110), (b'7', 7, 0b1100), (b'L', 11, 0b0011), (b'J', 13, 0b1001)];

#[derive(Clone)]
struct Board {
    /// Row width, including a border of '#' all around.
    w: usize,
    tiles: Vec<u8>,
    /// Which sides of each tile are known, and which of those are connected.
    known: Vec<u8>,
    connected: Vec<u8>,
    /// Tiles with a side that became known since they were last looked at.
    todo: Vec<usize>,
    /// Union-find over tiles that are linked together.
    group: Vec<usize>,
    links: usize,
    loops: usize,
}

impl Board {
    fn new(input: &str) -> Board {
        let w = input.lines().next().unwrap().len() + 2;
        let mut tiles = vec![b'#'; w];
        for line in input.lines() {
            tiles.push(b'#');
            tiles.extend(line.bytes());
            tiles.push(b'#');
        }
        tiles.resize(tiles.len() + w, b'#');
        let n = tiles.len();
        // Nothing connects to the rows above and below; the other borders are handled like any '#'.
        let known = (0..n).map(|i| (i < 2 * w) as u8 | ((i >= n - 2 * w) as u8) << 2).collect();
        let todo = (0..n).filter(|&i| tiles[i] == b'.').collect();
        let mut b = Board { w, known, connected: vec![0; n], todo, group: (0..n).collect(), links: 0, loops: 0, tiles };
        for i in w..n - w {
            if b.tiles[i] != b'.' {
                let sides = SHAPES.iter().find(|s| s.0 == b.tiles[i]).map_or(0, |s| s.2);
                (0..4).for_each(|d| b.set(i, d, sides >> d & 1 == 1));
            }
        }
        b
    }

    fn neighbor(&self, i: usize, d: usize) -> usize {
        match d {
            0 => i - self.w,
            1 => i + 1,
            2 => i + self.w,
            _ => i - 1,
        }
    }

    fn root(&mut self, mut i: usize) -> usize {
        while self.group[i] != i {
            self.group[i] = self.group[self.group[i]];
            i = self.group[i];
        }
        i
    }

    /// Record whether the unknown side `d` of tile `i` is connected.
    fn set(&mut self, i: usize, d: usize, on: bool) {
        if self.known[i] >> d & 1 == 1 {
            return;
        }
        let j = self.neighbor(i, d);
        for (tile, side) in [(i, 1 << d), (j, 1 << ((d + 2) % 4))] {
            self.known[tile] |= side;
            self.connected[tile] |= if on { side } else { 0 };
            self.todo.push(tile);
        }
        if on {
            let (a, b) = (self.root(i), self.root(j));
            self.links += 1;
            self.loops += (a == b) as usize;
            self.group[a] = b;
        }
    }

    /// Repeatedly narrow each damaged tile to the shapes that fit its known sides, and share every
    /// side those shapes agree on with the neighbor. Returns false if some tile has no shape left.
    fn deduce(&mut self) -> bool {
        while let Some(i) = self.todo.pop() {
            if self.tiles[i] != b'.' {
                continue;
            }
            let known = self.known[i];
            let fits = SHAPES.iter().filter(|s| s.2 & known == self.connected[i]);
            // Sides that all fitting shapes have, sides that any of them has, and the last shape.
            let (all, any, shape) = fits.fold((15, 0, b'.'), |(all, any, _), s| (all & s.2, any | s.2, s.0));
            if any == 0 {
                return false;
            }
            if all == any {
                self.tiles[i] = shape;
            }
            let agreed = (all | !any) & !known;
            (0..4).filter(|d| agreed >> d & 1 == 1).for_each(|d| self.set(i, d, all >> d & 1 == 1));
        }
        true
    }

    /// Links that are not known yet, each listed once as (tile, direction) with direction right or down.
    fn unknown(&self) -> Vec<(usize, usize)> {
        let tiles = self.known.iter().enumerate().filter(|(i, k)| *k & 0b0110 != 0b0110 && self.tiles[*i] == b'.');
        tiles.flat_map(|(i, k)| [1, 2].into_iter().filter(move |d| k >> d & 1 == 0).map(move |d| (i, d))).collect()
    }

    /// Deduce shapes, now also ruling out links that would close a loop too early.
    /// Returns false on a contradiction.
    fn settle(&mut self) -> bool {
        let traces = self.tiles.iter().filter(|&&t| t != b'#').count();
        loop {
            if !self.deduce() {
                return false;
            }
            if self.loops > 0 {
                return self.loops == 1 && self.links == traces;
            }
            for (i, d) in self.unknown() {
                if self.links + 1 < traces && self.root(i) == self.root(self.neighbor(i, d)) {
                    self.set(i, d, false);
                }
            }
            if self.todo.is_empty() {
                return true;
            }
        }
    }

    /// Complete the board as a single loop: settle, then rule out links by trying them both ways,
    /// and only guess when that finds nothing more.
    fn solve(mut self) -> Option<Board> {
        if !self.settle() {
            return None;
        }
        loop {
            let unknown = self.unknown();
            if unknown.is_empty() {
                return Some(self);
            }
            let mut progress = false;
            for &(i, d) in &unknown {
                if self.known[i] >> d & 1 == 1 {
                    continue; // settled meanwhile
                }
                for on in [true, false] {
                    let mut trial = self.clone();
                    trial.set(i, d, on);
                    if !trial.settle() {
                        self.set(i, d, !on);
                        if !self.settle() {
                            return None;
                        }
                        progress = true;
                        break;
                    }
                }
            }
            if !progress {
                let (i, d) = unknown[0];
                return [true, false].into_iter().find_map(|on| {
                    let mut trial = self.clone();
                    trial.set(i, d, on);
                    trial.solve()
                });
            }
        }
    }

    fn time(&self) -> usize {
        let mut times = [0; 256];
        SHAPES.iter().for_each(|s| times[s.0 as usize] = s.1);
        self.tiles.iter().enumerate().map(|(i, &t)| if t == b'#' { 0 } else { times[t as usize] * (i / self.w + 1000 * (i % self.w - 1)) }).sum()
    }

    #[cfg(test)]
    fn text(&self) -> String {
        let rows: Vec<&str> = self.tiles.chunks(self.w).map(|row| std::str::from_utf8(&row[1..self.w - 1]).unwrap()).collect();
        rows[1..rows.len() - 1].join("\n")
    }
}

fn part1(board: &mut Board) -> usize {
    assert!(board.deduce(), "a damaged tile fits no shape");
    board.time()
}

/// Goes on with the board of part 1.
fn part2(board: Board) -> usize {
    board.solve().expect("no single loop exists").time()
}

fn main() {
    let input = std::fs::read_to_string("input.txt").unwrap();
    let mut board = Board::new(&input);
    println!("Part 1: {}", part1(&mut board));
    println!("Part 2: {}", part2(board));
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
    assert_eq!(b.text(), "F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ");
    assert_eq!(part1(&mut Board::new(SMALL)), 290521);
    assert_eq!(part1(&mut Board::new("F-7\n|#|\nL-J")), 50104);
    assert_eq!(part1(&mut Board::new(LARGE)), 1853455);
}

#[test]
fn example2() {
    let small = Board::new(SMALL).solve().unwrap();
    assert_eq!(small.text(), "F-7#F7\nL7|FJ|\nFJLJFJ\nL7F7L7\nFJ|L7|\nL-J#LJ");
    assert_eq!(part2(Board::new(SMALL)), 662985);
    assert_eq!(part2(Board::new(LARGE)), 2663193);
}
