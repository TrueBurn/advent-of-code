import unittest
from solution import *


class Test(unittest.TestCase):
    def test_part1(self):
        for program, distance in [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)]:
            self.assertEqual(part1(program), distance)

    def test_part2(self):
        for program, distance in [("rybryb", 32), ("vrvbvg", 33), ("groovyyoyo", 55), ("roygbvroygbvroygbv", 103)]:
            self.assertEqual(part2(program), distance)


if __name__ == "__main__":
    unittest.main()
