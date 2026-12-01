import re
import sys
from pathlib import Path
from typing import Any, List, Optional, Tuple
from collections import defaultdict

sys.path.append(str(Path(__file__).parent.parent.parent))
from Modules.timer import Timer


def part1(data: List[str]) -> Any:
    """2026 Day 1 Part 1
    >>> part1(["57", "57", "55", "57", "76", "78", "57", "45", "43", "78", "43", "76", "43", "78", "57", "45", "57", "76", "43", "43", "76"])
    186276
    """
    counts = defaultdict(int)
    for line in data:
        counts[int(line)] += 1

    by_count = sorted(counts.keys(), key=lambda k: counts[k], reverse=True)
    return by_count[0] * by_count[1] * by_count[2]


def part2(data: List[str]) -> Any:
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
    input_path: Optional[Path | str] = None, verbose: bool = False
) -> Tuple[Tuple[Any, float]]:
    if not input_path:
        if not (input_path := sys.argv[1] if len(sys.argv) > 1 else None):
            year, day = re.findall(r"\d+", str(__file__))[-2:]
            input_path = Path(
                Path(__file__).parent.parent.parent, "Inputs", f"{year}_{day}.txt"
            )

    with open(input_path, encoding="UTF-8") as f:
        data = [line.strip("\n") for line in f.readlines()]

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
