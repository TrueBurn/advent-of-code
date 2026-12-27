import unittest
from solution import *

EXAMPLE = "7-8 6-9,8 1-4,6 5-7,6,2 9-2,4 3-1 8-3"


class Test(unittest.TestCase):
    def test_part1(self):
        self.assertEqual(part1(EXAMPLE), 6)

    def test_part2(self):
        self.assertEqual(part2(EXAMPLE, ((11, 20), (10, 22), (12, 20)), 7), "12,22")


if __name__ == "__main__":
    unittest.main()
