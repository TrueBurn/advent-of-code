import unittest
from solution import *

EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


class Test(unittest.TestCase):
    def test_part1(self):
        self.assertEqual(part1(EXAMPLE), "10185,13797")

    # Part 2 has no worked example, so these small cases are not from the puzzle.
    def test_part2_backwards(self):
        self.assertEqual(part2("A is at 10,20\nA is +1,-2 from B\nB is between A and X\n"), "8,24")

    def test_part2_rules_combined(self):
        # X = (A + B) / 2 and B = X + (5,3), so X = A + (5,3).
        self.assertEqual(part2("X is between A and B\nB is +5,+3 from X\nA is at 100,200\n"), "105,203")


if __name__ == "__main__":
    unittest.main()
