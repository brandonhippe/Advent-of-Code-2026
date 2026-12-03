import re
import sys
from pathlib import Path
from typing import Any, List, Optional, Tuple

sys.path.append(str(Path(__file__).parent.parent.parent))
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


def part1(data: List[str]) -> Any:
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


def part2(data: List[str]) -> Any:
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
    input_path: Optional[Path | str] = None, verbose: bool = False
) -> Tuple[Tuple[Any, float], ...]:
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
