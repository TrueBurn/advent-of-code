import unittest
from solution import *

SMALL = """\
...#..
......
F...F.
L..7..
......
...#.."""

SMALL_DEDUCED = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""

SMALL_REPAIRED = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""

TINY = """\
F-7
|#|
L-J"""

BIG = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""

BIG_DEDUCED = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""

BIG_REPAIRED = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J"""


class Test(unittest.TestCase):
    def test_part1(self):
        self.assertEqual(deduce(SMALL), SMALL_DEDUCED.split())
        self.assertEqual(part1(SMALL), 290521)
        self.assertEqual(part1(TINY), 50104)
        self.assertEqual(deduce(BIG), BIG_DEDUCED.split())
        self.assertEqual(part1(BIG), 1853455)

    def test_part2(self):
        self.assertEqual(repair(SMALL), SMALL_REPAIRED.split())
        self.assertEqual(part2(SMALL), 662985)
        self.assertEqual(repair(BIG), BIG_REPAIRED.split())
        self.assertEqual(part2(BIG), 2663193)


if __name__ == "__main__":
    unittest.main()
