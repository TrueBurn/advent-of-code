def fits(code, period):
    for i in range(period):
        if len({"?", *code[i::period]}) > 2:
            return False
    return True


def shortest(code):
    return next(p for p in range(1, len(code) + 1) if fits(code, p))


def part1(text):
    """The sum of the shortest periods, worked out for all codes at once with one bit per code."""
    codes = text.split()
    size = max(map(len, codes))
    padded = "".join([code.ljust(size, "?") for code in codes])
    colors = "".join(set(padded) - {"?"})
    # Per position in the code: the codes with a known color there, then the binary digits of that color.
    tables = [str.maketrans("?" + colors, "0" + "".join(str((2 * n + 1) >> bit & 1) for n in range(len(colors))))
              for bit in range(len(colors).bit_length() + 1)]
    columns = [[int(padded[i::size].translate(table), 2) for table in tables] for i in range(size)]
    total = 0
    left = (1 << len(codes)) - 1  # codes without a period yet
    for period in range(1, size + 1):
        clash = 0
        for i in range(size):
            for j in range(i + period, size, period):
                (known, *a), (also_known, *b) = columns[i], columns[j]
                differ = 0
                for x, y in zip(a, b):
                    differ |= x ^ y
                clash |= known & also_known & differ
        total += period * (left & ~clash).bit_count()
        left &= clash
    return total


def part2(text):
    return shortest("".join(text.split()))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}")
    print(f"Part 2: {part2(text)}")
