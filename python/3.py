import os
import re
import sys
from pathlib import Path
from typing import Any, List, Optional, Tuple

sys.path.append(str(Path(__file__).parent.parent.parent))
import itertools

from Modules.timer import Timer


def part1(data: List[str]) -> Any:
    """2026 Day 3 Part 1
    >>> part1(["#...#", ".....", ".....", ".....", "#...#"])
    1
    >>> part1([".#..#", ".....", ".....", ".#..#", "....."])
    1
    >>> part1([".....", ".....", ".##..", ".##..", "....."])
    1
    >>> part1(["#.###", ".##.#", "##.##", ".#.#.", ".##.#"])
    1
    >>> part1(["#..#", ".##.", ".##.", "#..#"])
    2
    >>> part1(["#...#", ".....", "..#.#", ".....", "#.#.#"])
    2
    >>> part1(["#...#..", ".......", "..#...#", ".......", "#...#..", ".......", "..#...#"])
    2
    >>> part1([".##..", ".##.#", ".....", "#.##.", "..##."])
    2
    >>> part1(["#.#.#", ".....", "#.#.#", ".....", "#.#.#"])
    5
    >>> part1(["#####", "#####", "#####", "#####", "#####"])
    30
    """
    points: set[tuple[int, int]] = set()
    max_x: int = 0
    max_y: int = 0
    for y, line in enumerate(data):
        for x, l in enumerate(line):
            if l == "#":
                points.add((x, y))
                max_x = max(x, max_x)
                max_y = max(y, max_y)

    square_counts = 0
    for x, y in points:
        for side_len in range(
            1, 1 + min(m - c for m, c in zip((max_x, max_y), (x, y)))
        ):
            square_counts += (
                (x + side_len, y) in points
                and (x, y + side_len) in points
                and (x + side_len, y + side_len) in points
            )

    return square_counts


def part2(data: List[str]) -> Any:
    """2026 Day 3 Part 2
    >>> part2(["#...#", ".....", ".....", ".....", "#...#"])
    1
    >>> part2([".#...", "....#", ".....", "#....", "...#."])
    1
    >>> part2(["..#..", ".....", "#...#", ".....", "..#.."])
    1
    >>> part2(["....#..", ".......", "#......", ".......", "......#", ".......", "..#...."])
    1
    >>> part2(["#..#..#", ".......", ".......", "#..#..#", ".......", ".......", "#..#..#"])
    6
    >>> part2(["..#....", "....#..", ".#....#", "...#...", "#....#.", "..#....", "....#.."])
    6
    >>> part2(["#.###", ".##.#", "##.##", ".#.#.", ".##.#"])
    5
    >>> part2(["#######", "#######", "#######", "#######", "#######", "#######", "#######"])
    196
    """

    points: set[tuple[int, int]] = {
        (x, y) for y, line in enumerate(data) for x, l in enumerate(line) if l == "#"
    }

    squares: set[tuple[tuple[int, int], ...]] = set()
    # For each segment, check if the possible opposite segments at this distance exist
    for p1, p2 in itertools.combinations(sorted(points), 2):
        x1, y1 = p1
        x2, y2 = p2
        dx = x2 - x1
        dy = y2 - y1

        # Direction 1: Rotate +90 degrees (-dy, dx)
        p3 = (x1 - dy, y1 + dx)
        if p3 in points:
            p4 = (x2 - dy, y2 + dx)
            if p4 in points:
                squares.add(tuple(sorted((p1, p2, p3, p4))))

        # Direction 2: Rotate -90 degrees (dy, -dx)
        p3 = (x1 + dy, y1 - dx)
        if p3 in points:
            p4 = (x2 + dy, y2 - dx)
            if p4 in points:
                squares.add(tuple(sorted((p1, p2, p3, p4))))

    return len(squares)


def main(
    input_path: Optional[Path | str] = None, verbose: bool = False
) -> Tuple[Tuple[Any, float], ...]:
    if not input_path:
        if not (input_path := sys.argv[1] if len(sys.argv) > 1 else None):
            year, day = re.findall(r"\d+", str(__file__))[-2:]
            input_path = Path(
                Path(__file__).parent.parent.parent,
                "Inputs",
                os.environ["AOC_COOKIE"],
                f"{year}_{day}.txt",
            )

    with open(input_path, encoding="UTF-8") as f:
        data = [line.strip("\n") for line in f.readlines()]

    with Timer() as p1_time:
        p1 = part1(data)

    if verbose:
        print(
            f"\nPart 1:\n# of grid-aligned squares: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\n# of all orientation squares: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
