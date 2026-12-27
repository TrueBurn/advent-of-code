import unittest
from solution import *

EXAMPLE = "57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76"


class Test(unittest.TestCase):
    def test_part1(self):
        self.assertEqual(part1(EXAMPLE), 186276)

    def test_part2(self):
        self.assertEqual(part2(EXAMPLE), 193050)


if __name__ == "__main__":
    unittest.main()
