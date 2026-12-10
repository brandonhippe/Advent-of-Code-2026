import os
import re
import sys
from collections import deque
from itertools import product
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))

from Modules.timer import Timer


def push_button(value: str, button: str) -> str:
    if not button:
        return value

    if button == "bksp":
        value = value[:-1]
    elif button == "oct":
        value = format(int(value), "o")
    elif button[0] == "*":
        value = str(int(value) * int(button[1:]))
    elif button[0] == "/":
        value = str(int(value) // int(button[1:]))
    elif "->" in button:
        left, right = button.split("->")
        value = value.replace(left, right)
    else:
        value += button

    if value:
        return value
    return "0"


def part1(data: list[str]) -> Any:
    """2026 Day 5 Part 1
    >>> part1(["[9]  [*9]  [/2]  [1->9]  [oct]  [bksp]"])
    4268
    """
    buttons = [""] + [m.group(1) for m in re.finditer(r"\[([^]]+)\]", data[0])]

    valid_screens: set[int] = set()
    for pushing in product(buttons, repeat=3):
        value = "0"
        for button in pushing:
            value = push_button(value, button)

        valid_screens.add(int(value))

    return sum(valid_screens)


def part2(data: list[str]) -> Any:
    """2026 Day 5 Part 2
    >>> part2(["[9]  [*9]  [/2]  [1->9]  [oct]  [bksp]"])
    35332647
    """
    buttons = [m.group(1) for m in re.finditer(r"\[([^]]+)\]", data[0])]

    all_values: set[int] = set()
    queue = deque(["0"])

    # BFS through all possible values
    while queue:
        pre_value = queue.popleft()

        # Check if value is too long or if we've already found this value, if so continue and don't do more presses
        if len(pre_value) > 4 or (v := int(pre_value)) in all_values:
            continue
        all_values.add(v)

        # Press all buttons, but remove those that reset display to 0 (removing leading zeros in the process)
        queue.extend(
            filter(
                None,
                (
                    re.sub(r"^0+", "", push_button(pre_value, button))
                    for button in buttons
                ),
            )
        )

    return sum(all_values)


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
            f"\nPart 1:\nSum of all values reachable in 3 presses: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nSum of all possible 4-digit values: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
