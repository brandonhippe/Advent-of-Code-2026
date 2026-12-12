import operator
import os
import re
import sys
from functools import partial, reduce
from itertools import product
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def part1(data: list[str]) -> Any:
    """2026 Day 11 Part 1
    >>> part1([ \
        "acc = acc + 48 if acc < 460", \
        "acc = 1538 - acc", \
        "acc = 2109 - acc if acc > 1055", \
        "acc = acc + 513", \
        "acc = acc + -8 if acc > 1554", \
        "acc = 3937 - acc", \
        "acc = 4773 - acc if acc > 2385", \
        "acc = acc + 1 if acc > 2380", \
        "acc = 4765 - acc if acc < 2382", \
        "acc = acc + -1 if acc < 2384", \
        "acc = 4769 - acc if acc < 2385", \
        "acc = acc + -359" \
    ])
    3545
    """
    acc = 2026
    for eval_str in data:
        eval_str = eval_str.split("acc = ")[1]

        if "if" in eval_str:
            eval_str += " else acc"

        acc = eval(eval_str)

    return acc


def part2(data: list[str]) -> Any:
    """2026 Day 11 Part 2
    >>> part2([ \
        "acc = acc + 48 if acc < 460", \
        "acc = 1538 - acc", \
        "acc = 2109 - acc if acc > 1055", \
        "acc = acc + 513", \
        "acc = acc + -8 if acc > 1554", \
        "acc = 3937 - acc", \
        "acc = 4773 - acc if acc > 2385", \
        "acc = acc + 1 if acc > 2380", \
        "acc = 4765 - acc if acc < 2382", \
        "acc = acc + -1 if acc < 2384", \
        "acc = 4769 - acc if acc < 2385", \
        "acc = acc + -359" \
    ])
    40
    """
    # Ranges is list of ranges that produce output 2026 (inclusive, exclusive)
    ranges: list[tuple[int, int]] = [(2026, 2027)]

    for line in data[::-1]:
        eval_str = line.split("acc = ")[1]
        value_re = re.finditer(r"-?\d+", eval_str)
        value = int(next(value_re).group())

        if eval_str.split(" ")[0] == "acc":
            # Value gets subtracted from range
            new_ranges = [(r[0] - value, r[1] - value) for r in ranges]
        else:
            # Range get subtracted from value
            new_ranges = [(value - r[1] + 1, value - r[0] + 1) for r in ranges]

        if "if" not in eval_str:
            ranges = new_ranges
            continue

        threshold = int(next(value_re).group())
        comparison = eval_str.split("if ")[1].split(" ")[1] == "<"
        out_cmp = partial(operator.le if comparison else operator.ge, threshold)
        new_cmp = partial(operator.ge if comparison else operator.le, threshold)

        valid_ranges = []
        for cmp, in_range in list(product([out_cmp], ranges)) + list(
            product([new_cmp], new_ranges)
        ):
            in_start, in_end = in_range
            if cmp(in_start) and cmp(in_end - 1):
                valid_ranges.append(in_range)
                continue

            a, b, c = sorted([*in_range, threshold if comparison else threshold + 1])

            for test_range in [(a, b), (b, c)]:
                test_start, test_end = test_range
                # Filter out ranges with 0 width and those on the "wrong" side of the operand
                if (
                    test_range[0] != test_range[1]
                    and cmp(test_start)
                    and cmp(test_end - 1)
                ):
                    valid_ranges.append(test_range)

        assert valid_ranges, "No valid ranges found!"

        valid_ranges = sorted(valid_ranges)
        merged: list[tuple[int, int]] = [valid_ranges[0]]

        for start, end in valid_ranges[1:]:
            prev_start, prev_end = merged[-1]

            if start <= prev_end:
                # Overlapping or adjacent valid_ranges
                merged[-1] = (prev_start, max(prev_end, end))
            else:
                merged.append((start, end))

        ranges = merged

    return sum(end - start for start, end in ranges)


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
        print(f"\nPart 1:\nLocation ID: {p1}\nRan in {p1_time.elapsed:0.4f} seconds")

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nLocation IDs that produce 2026: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
