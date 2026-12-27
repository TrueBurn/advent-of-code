from posix import _exit, close, fork, pipe, read, write  # like os, but that takes longer to load


def squares(text, tilted, first=1, step=1):
    rows = text.split()
    size = max(len(rows), len(rows[0]))
    # The whole map as one number. Rows are twice as wide as needed, so that shifts can't wrap around.
    width = 2 * size
    trees = int("".join(row.rjust(width, ".") for row in rows).replace(".", "0").replace("#", "1"), 2)
    count = 0
    for right in range(first, size, step):
        # Going round a square, exactly one side points right and not up.
        for down in range(size - right if tilted else 1):
            sides = trees & trees >> down * width + right
            if sides:
                count += (sides & sides >> right * width - down).bit_count()
    return count


def part1(text):
    return squares(text, False)


def part2(text):
    # A second process counts half of the squares.
    result, send = pipe()
    if not fork():
        write(send, b"%d" % squares(text, True, 2, 2))
        _exit(0)
    close(send)  # so that reading ends, even if the other process fails
    return squares(text, True, 1, 2) + int(read(result, 99))


if __name__ == "__main__":
    text = open("input.txt").read()
    print(f"Part 1: {part1(text)}", flush=True)
    print(f"Part 2: {part2(text)}")
