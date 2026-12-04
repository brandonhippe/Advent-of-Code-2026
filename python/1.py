import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def part1(data: list[str]) -> Any:
    """2026 Day 1 Part 1
    >>> part1(["57", "57", "55", "57", "76", "78", "57", "45", "43", "78", "43", "76", "43", "78", "57", "45", "57", "76", "43", "43", "76"])
    186276
    """
    counts = defaultdict(int)
    for line in data:
        counts[int(line)] += 1

    by_count = sorted(counts.keys(), key=lambda k: counts[k], reverse=True)
    return by_count[0] * by_count[1] * by_count[2]


def part2(data: list[str]) -> Any:
    """2025 Day 1 Part 2
    >>> part2(["57", "57", "55", "57", "76", "78", "57", "45", "43", "78", "43", "76", "43", "78", "57", "45", "57", "76", "43", "43", "76"])
    193050
    """
    counts = defaultdict(int)
    for line in data:
        counts[int(line)] += 1

    by_count = sorted(counts.keys(), key=lambda k: counts[k], reverse=False)
    return by_count[0] * by_count[1] * by_count[2]


def main(
    input_path: Path | str | None= None, verbose: bool = False
) -> tuple[tuple[Any, float], ...]:
    year, day = re.findall(r'\d+', str(__file__))[-2:]
    input_path = input_path or (sys.argv[1] if len(sys.argv) > 1 else None) or Path(Path(__file__).parents[2], "Inputs", os.environ["AOC_COOKIE"], f"{year}_{day}.txt")
    input_path = Path(input_path)
    assert input_path.exists(), "No input file!"

    with open(input_path, encoding="UTF-8") as f:
        data = [line.strip("\n") for line in f]

    with Timer() as p1_time:
        p1 = part1(data)

    if verbose:
        print(
            f"\nPart 1:\nProduct of 3 most common IDs: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nProduct of 3 least common IDs: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
