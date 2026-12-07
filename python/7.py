import os
import re
import sys
from pathlib import Path
from typing import Any

from z3 import Real, Solver, sat

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def part1(data: list[str]) -> Any:
    """2026 Day 7 Part 1
    >>> part1(["A is at 10606,13707", "B is +17,-161 from A", "C is -91,+60 from D", "E is at 10379,13888", "G is +0,-0 from H", "SHOVEL is between F and C", "F is at 9960,13817", "D is between E and B"])
    '10185,13797'
    """
    locations: dict[str, tuple[int, ...]] = {}
    to_parse: list[list[str]] = [line.split(" is ") for line in data]

    loc_re = re.compile(r"at (-?\d+),(-?\d+)")
    dist_re = re.compile(r"([+-]?\d+),([+-]?\d+) from (\w+)")
    between_re = re.compile(r"between (\w+) and (\w+)")

    while to_parse:
        still_unknown = []
        for item, loc_str in to_parse:
            parsed = False
            if m := loc_re.match(loc_str):
                locations[item] = tuple(map(int, m.group(1, 2)))
                parsed = True
            elif m := dist_re.match(loc_str):
                if m.group(3) in locations:
                    locations[item] = tuple(
                        c + o
                        for c, o in zip(locations[m.group(3)], map(int, m.group(1, 2)))
                    )
                    parsed = True
            elif m := between_re.match(loc_str):
                if all(map(lambda it: it in locations, m.group(1, 2))):
                    locations[item] = tuple(
                        (c1 + c2) // 2
                        for c1, c2 in zip(*map(lambda g: locations[g], m.group(1, 2)))
                    )
                    parsed = True

            if parsed:
                if item == "SHOVEL":
                    return ",".join(map(str, locations["SHOVEL"]))
            else:
                still_unknown.append((item, loc_str))

        if still_unknown == to_parse:
            break
        to_parse = still_unknown

    raise AttributeError("Could not find SHOVEL!")


def part2(data: list[str]) -> Any:
    """2026 Day 7 Part 2"""

    def get_var(s: str):
        if s not in variables:
            variables[s] = Real(s)
        return variables[s]

    to_parse: list[list[str]] = [line.split(" is ") for line in data]
    variables: dict[str, Real] = {}

    loc_re = re.compile(r"at (-?\d+),(-?\d+)")
    dist_re = re.compile(r"([+-]?\d+),([+-]?\d+) from (\w+)")
    between_re = re.compile(r"between (\w+) and (\w+)")

    s = Solver()
    for item, constraint_str in to_parse:
        if m := loc_re.match(constraint_str):
            for ix, v in enumerate(map(int, m.group(1, 2))):
                s.add(get_var(f"{item}_{ix}") == v)
        elif m := dist_re.match(constraint_str):
            other_item = m.group(3)
            for ix, o in enumerate(map(int, m.group(1, 2))):
                s.add(get_var(f"{item}_{ix}") == get_var(f"{other_item}_{ix}") + o)
        elif m := between_re.match(constraint_str):
            loc_a, loc_b = m.group(1, 2)
            for ix in range(2):
                s.add(
                    get_var(f"{item}_{ix}")
                    == (get_var(f"{loc_a}_{ix}") + get_var(f"{loc_b}_{ix}")) / 2
                )

    assert s.check() == sat, "No solution found!"
    model = s.model()
    return ",".join(str(model[get_var(f"X_{ix}")]) for ix in range(2))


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
            f"\nPart 1:\nCoordinates of the SHOVEL: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nCoordinates of the X: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
