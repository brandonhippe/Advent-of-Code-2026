import heapq
import os
import re
import sys
from collections import defaultdict, deque
from functools import cache, reduce
from pathlib import Path
from typing import Any, Callable

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def parse_area(
    lines: list[str], pos_to_integer: Callable[tuple[int, int], int]
) -> tuple[
    set[int],
    set[int],
    set[int],
]:
    robots: set[int] = set()
    shelters: set[int] = set()
    blocked: set[int] = set()

    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            if c == "@":
                robots.add(pos_to_integer((x, y)))
            elif c == "S":
                shelters.add(pos_to_integer((x, y)))
            elif c == "#":
                blocked.add(pos_to_integer((x, y)))

    return robots, shelters, blocked


@cache
def orthogonal_neighbors(pos: int, row_width: int) -> tuple[int, int, int, int]:
    x_pos = pos % row_width

    return (
        pos + row_width,  # Down
        pos - 1 if x_pos > 0 else pos,  # Left
        pos + 1 if x_pos < row_width - 1 else pos,  # Right
        pos - row_width if pos >= row_width else pos,  # Up
    )


def precalc_region_heuristics(
    region: set[int], shelter: int, row_width: int
) -> dict[int, int]:
    region_heuristics: dict[int, int] = {}
    open_list = deque([(0, shelter)])

    while open_list:
        steps, pos = open_list.popleft()
        if pos in region_heuristics:
            continue
        region_heuristics[pos] = steps

        for npos in orthogonal_neighbors(pos, row_width):
            if npos not in region_heuristics and npos in region:
                open_list.append((steps + 1, npos))

    return region_heuristics


def find_path(
    region: set[int],
    robots: tuple[int],
    shelters: list[int],
    row_width: int,
) -> int:
    moves = {
        pos: tuple(
            npos if npos in region else pos
            for npos in orthogonal_neighbors(pos, row_width)
        )
        for pos in region
    }

    heuristics: dict[int, int] = reduce(
        lambda a, b: {**a, **b},
        map(
            lambda shelter: precalc_region_heuristics(region, shelter, row_width),
            shelters,
        ),
        {},
    )

    def heuristic(positions: tuple[int, ...]) -> int:
        result = 0
        for pos in positions:
            if (distance := heuristics[pos]) > result:
                result = distance

        return result

    best_g = {robots: 0}
    open_list = [(heuristic(robots), 0, robots)]

    shelter_set = set(shelters)
    while open_list:
        f, steps, robot_positions = heapq.heappop(open_list)

        if steps != best_g[robot_positions]:
            continue

        if all(robot in shelter_set for robot in robot_positions):
            return steps

        for direction in range(4):
            new_positions = tuple(moves[pos][direction] for pos in robot_positions)
            new_steps = steps + 1

            if new_steps >= best_g.get(new_positions, float("inf")):
                continue
            best_g[new_positions] = new_steps

            nf = new_steps + heuristic(new_positions)
            heapq.heappush(open_list, (nf, new_steps, new_positions))

    raise ValueError("No path between robots and shelters")


def part1(data: list[str]) -> Any:
    """2026 Day 10 Part 1
    >>> part1([ \
        "###################", \
        "#@#...#@....#@....#", \
        "#.#.#.#.###.#.#####", \
        "#...#.#.#.#.#.#...#", \
        "#.#####.#.#.#.#.#.#", \
        "#....S#...#S#...#S#", \
        "###################", \
        "", \
        "#########################", \
        "#@..#.#@....#@..#.#@....#", \
        "#.###.#.#####.#.#.#####.#", \
        "#.....#.#...#.#.#.#.#...#", \
        "#####.#.#.###.###.#.#.###", \
        "#....S#....S#....S#....S#", \
        "#########################", \
        "", \
        "#########################", \
        "#@..#...#@....#.#@......#", \
        "#.#.#.#.#.#####.#.#.#####", \
        "#.#...#.#.#.....#.#.....#", \
        "#.#######.#.###.#.#####.#", \
        "#...#...#.#...#.#.#...#.#", \
        "#.#.#.###.###.#.#.###.#.#", \
        "#.#....S#.....#S#...#..S#", \
        "#########################" \
    ])
    48384
    """
    area_lines = []
    instruction_product = 1
    for line in data + [""]:
        if line:
            area_lines.append(line)
            continue

        row_width = len(area_lines[0])
        pos_to_integer = lambda pos: pos[0] + pos[1] * row_width

        robots, shelters, blocked = parse_area(area_lines, pos_to_integer)
        regions: list[set[int]] = []

        for robot in robots:
            assert not any(
                robot in region for region in regions
            ), f"Robot at f{robot} already in another region!"

            regions.append(set())
            open_list = deque([(0, robot)])

            while open_list:
                steps, pos = open_list.popleft()
                if pos in regions[-1]:
                    continue

                regions[-1].add(pos)
                for npos in orthogonal_neighbors(pos, row_width):
                    if npos not in blocked and npos not in regions[-1]:
                        open_list.append((steps + 1, npos))

        instruction_product *= sum(
            find_path(
                region,
                tuple(filter(lambda p: p in region, robots)),
                list(filter(lambda p: p in region, shelters)),
                row_width,
            )
            for region in regions
        )
        area_lines = []

    return instruction_product


def part2(data: list[str]) -> Any:
    """2026 Day 10 Part 2
    >>> part2([ \
        "###################", \
        "#@#...#@....#@....#", \
        "#.#.#.#.###.#.#####", \
        "#...#.#.#.#.#.#...#", \
        "#.#####.#.#.#.#.#.#", \
        "#....S#...#S#...#S#", \
        "###################", \
        "", \
        "#########################", \
        "#@..#.#@....#@..#.#@....#", \
        "#.###.#.#####.#.#.#####.#", \
        "#.....#.#...#.#.#.#.#...#", \
        "#####.#.#.###.###.#.#.###", \
        "#....S#....S#....S#....S#", \
        "#########################", \
        "", \
        "#########################", \
        "#@..#...#@....#.#@......#", \
        "#.#.#.#.#.#####.#.#.#####", \
        "#.#...#.#.#.....#.#.....#", \
        "#.#######.#.###.#.#####.#", \
        "#...#...#.#...#.#.#...#.#", \
        "#.#.#.###.###.#.#.###.#.#", \
        "#.#....S#.....#S#...#..S#", \
        "#########################" \
    ])
    11424
    """
    area_lines = []
    instruction_product = 1
    for line in data + [""]:
        if line:
            area_lines.append(line)
            continue

        row_width = len(area_lines[0])
        pos_to_integer = lambda pos: pos[0] + pos[1] * row_width

        robots, shelters, blocked = parse_area(area_lines, pos_to_integer)
        regions: list[set[int]] = []

        for robot in robots:
            assert not any(
                robot in region for region in regions
            ), f"Robot at f{robot} already in another region!"

            regions.append(set())
            open_list = deque([robot])

            while open_list:
                pos = open_list.popleft()
                if pos in regions[-1]:
                    continue

                regions[-1].add(pos)
                for npos in orthogonal_neighbors(pos, row_width):
                    if npos not in blocked and npos not in regions[-1]:
                        open_list.append(npos)

        region_map = {pos: ix for ix, region in enumerate(regions) for pos in region}

        ordered_shelters = sorted(shelters, key=region_map.__getitem__)

        instruction_product *= find_path(
            reduce(lambda a, b: a | b, regions, set()),
            tuple(robots),
            ordered_shelters,
            row_width,
        )
        area_lines = []

    return instruction_product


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
            f"\nPart 1:\nProduct of region instruction counts: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nProduct of region instruction counts: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
