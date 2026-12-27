import unittest
from solution import *

EXAMPLE = "Seed: abcde\nPassword start: 60\nPassword length: 8\n"


class Test(unittest.TestCase):
    def test_part1(self):
        self.assertEqual(part1(EXAMPLE), "dceacbed")

    def test_part2(self):
        self.assertEqual(part2(EXAMPLE), "edebcaac")


if __name__ == "__main__":
    unittest.main()
