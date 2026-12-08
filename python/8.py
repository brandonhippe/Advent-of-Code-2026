import os
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def part1(data: list[str]) -> Any:
    """2026 Day 8 Part 1
    >>> part1(["Seed: abcde", "Password start: 60", "Password length: 8"])
    'dceacbed'
    """
    total_string, start, length = (line.split(": ")[-1] for line in data)
    start = int(start)
    length = int(length)

    n = 1
    while len(total_string) < start + length:
        total_string += total_string[n - 1 : 2 * n - 1][::-1]
        n += 1

    return total_string[start - 1 : start + length - 1]


def part2(data: list[str]) -> Any:
    """2026 Day 8 Part 2
    >>> part2(["Seed: abcde", "Password start: 60", "Password length: 8"])
    'edebcaac'
    """
    seed, start, length = (line.split(": ")[-1] for line in data)
    seed = np.array([c for c in seed])
    start = int(start) + 100_000_000_000_000
    length = int(length)
    initial_length = len(seed)

    # initial_length + n * (n - 1) / 2 gives total length after step n
    # Can find what step will surpass start + length
    # n = sqrt(1 + 8 * (start + length - initial_length)) / 2

    with np.errstate(invalid="ignore"):
        cpos = np.arange(start, start + length, dtype=int) - 1
        while not np.all(finished := cpos < initial_length):
            # Convert string positions to the position of the character they were copied from
            step_added = np.floor(
                np.sqrt(1 + 8 * (cpos - initial_length)) / 2 + 0.5
            ).astype(int)
            added_ix = cpos - (
                initial_length + step_added * (step_added - 1) / 2
            ).astype(int)
            from_init = step_added - added_ix - 1
            cpos = np.where(finished, cpos, step_added + from_init - 1)

    return "".join(seed[cpos])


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
        print(f"\nPart 1:\nPassword: {p1}\nRan in {p1_time.elapsed:0.4f} seconds")

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(f"\nPart 2:\nPassword {p2}\nRan in {p2_time.elapsed:0.4f} seconds")

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
