import unittest
from solution import *

EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"


class Test(unittest.TestCase):
    def test_press(self):
        for button, before, after in [
            ("3", 0, 3), ("3", 3, 33), ("*11", 0, 0), ("*11", 123, 1353), ("/7", 118, 16), ("/7", 16, 2),
            ("1->8", 101, 808), ("0->8", 0, 8), ("oct", 123, 173), ("oct", 173, 255),
            ("bksp", 26, 2), ("bksp", 2, 0), ("bksp", 0, 0),
        ]:
            self.assertEqual(press(button, before), after)

    def test_part1(self):
        self.assertEqual(sorted(reachable(EXAMPLE, 3)), [
            0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99, 119, 121, 143, 729, 819, 891, 999])
        self.assertEqual(part1(EXAMPLE), 4268)

    def test_part2(self):
        self.assertEqual(part2(EXAMPLE), 35332647)


if __name__ == "__main__":
    unittest.main()
