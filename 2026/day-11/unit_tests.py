import unittest
from solution import *

EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""


class Test(unittest.TestCase):
    def test_part1(self):
        self.assertEqual(len(parse(EXAMPLE)), 12)
        self.assertEqual(part1("acc = 93 - acc"), 93 - 2026)
        self.assertEqual(part1(EXAMPLE), 3545)

    def test_part2(self):
        program = parse(EXAMPLE)
        self.assertEqual([i for i in range(-9999, 9999) if run(program, i) == 2026], [
            412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
            448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
            478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507])
        self.assertEqual(part2(EXAMPLE), 40)


if __name__ == "__main__":
    unittest.main()
