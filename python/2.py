import os
import re
import sys
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def move_robot(instructions: str) -> int:
    ix = 0
    roll_overs = 0
    color_order = "roygbv"

    for next_color in instructions:
        next_ix = color_order.index(next_color)
        if next_ix <= ix:
            roll_overs += 1
        ix = next_ix

    return roll_overs * len(color_order) + ix


def part1(data: list[str]) -> Any:
    """2026 Day 2 Part 1
    >>> part1(["obbvb"])
    16
    >>> part1(["roygbv"])
    11
    >>> part1(["vbgyor"])
    30
    >>> part1(["vvvvvv"])
    35
    """
    return move_robot("".join(filter(None, data)))


def part2(data: list[str]) -> Any:
    """2026 Day 2 Part 2
    >>> part2(["rybryb"])
    32
    >>> part2(["vrvbvg"])
    33
    >>> part2(["groovyyoyo"])
    55
    >>> part2(["roygbvroygbvroygbv"])
    103
    """
    # return 6 * len("".join(filter(None, data))) - 5
    return move_robot(
        "".join(
            sorted(
                "".join(filter(None, data)),
                key=lambda v: "oygbvr".index(v),
                reverse=True,
            )
        )
    )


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
            f"\nPart 1:\nDistance traveled: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nFurthest possible distance: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
