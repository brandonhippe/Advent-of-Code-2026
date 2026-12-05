import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def barcode_instructions(barcode: str) -> int:
    positions = defaultdict(list)
    for ix, c in enumerate(barcode):
        if c != "?":
            positions[c].append(ix)

    # Handle case of only "?"
    if not positions:
        return 1

    for test_len in range(len(positions), len(barcode) + 1):
        valid = True

        instruction_positions: set[int] = set()
        instruction = ["r"] * test_len

        for c, posset in positions.items():
            instrs = {v % test_len for v in posset}
            if instruction_positions.isdisjoint(instrs):
                instruction_positions |= instrs
                for ix in instrs:
                    instruction[ix] = c
            else:
                valid = False
                break

        if valid:
            return test_len

    raise ValueError(f"No solution for barcode: {barcode}")


def part1(data: list[str]) -> Any:
    """2026 Day 4 Part 1
    >>> part1(["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"])
    16
    """
    return sum(map(barcode_instructions, data))


def part2(data: list[str]) -> Any:
    """2026 Day 4 Part 2
    >>> part2(["rro??", "?g", "?g???", "??r?????", "??g?", "??", "yy?v?o", "???v", "b?g??", "?y??v?or", "????r?o", "??", "?????", "?r??v?r"])
    16
    """
    return barcode_instructions("".join(data))


def main(
    input_path: Path | str | None = None, verbose: bool = False
) -> tuple[tuple[Any, float], ...]:
    year, day = re.findall(r"\d+", str(__file__))[-2:]
    input_path = (
        input_path
        or (sys.argv[1] if len(sys.argv) > 1 else None)
        or Path(
            Path(__file__).parents[2],
            "Inputs",
            os.environ["AOC_COOKIE"],
            f"{year}_{day}.txt",
        )
    )
    input_path = Path(input_path)
    assert input_path.exists(), "No input file!"

    with open(input_path, encoding="UTF-8") as f:
        data = [line.strip("\n") for line in f]

    with Timer() as p1_time:
        p1 = part1(data)

    if verbose:
        print(
            f"\nPart 1:\nFewest # of instructions to print all barcodes: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nFewest # of instructions to print full barcode: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
