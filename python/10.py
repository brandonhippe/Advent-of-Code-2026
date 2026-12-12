import heapq
import os
import re
import sys
from collections import defaultdict, deque
from functools import reduce
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def parse_area(lines: list[str]) -> tuple[
    set[tuple[int, int]],
    set[tuple[int, int]],
    set[tuple[int, int]],
]:
    robots: set[tuple[int, int]] = set()
    shelters: set[tuple[int, int]] = set()
    blocked: set[tuple[int, int]] = set()

    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            if c == "@":
                robots.add((x, y))
            elif c == "S":
                shelters.add((x, y))
            elif c == "#":
                blocked.add((x, y))

    return robots, shelters, blocked


def find_path(
    region: set[tuple[int, int]],
    robots: tuple[tuple[int, int]],
    shelters: list[tuple[int, int]],
) -> int:
    def manhat_dist(pos_a: tuple[int, ...], pos_b: tuple[int, ...]) -> int:
        return sum(abs(a - b) for a, b in zip(pos_a, pos_b, strict=True))

    def heuristic(positions: tuple[tuple[int, int]]) -> int:
        return max(
            manhat_dist(robot, shelter) for robot, shelter in zip(positions, shelters)
        )

    closed_dict: dict[tuple[tuple[int, int], ...], int | float] = defaultdict(
        lambda: float("inf")
    )
    open_dict: dict[tuple[tuple[int, int], ...], int | float] = defaultdict(
        lambda: float("inf")
    )
    open_list = [(heuristic(robots), 0, robots)]

    while open_list:
        f, steps, robot_positions = heapq.heappop(open_list)

        if all(robot in shelters for robot in robot_positions):
            return steps
        if closed_dict[robot_positions] <= f:
            continue

        if robot_positions in open_dict:
            del open_dict[robot_positions]
        closed_dict[robot_positions] = f

        for offset in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_positions = tuple(
                (
                    npos
                    if (npos := tuple(p + o for p, o in zip(pos, offset))) in region
                    else pos
                )
                for pos in robot_positions
            )
            nf = steps + 1 + heuristic(new_positions)

            if closed_dict[new_positions] > nf and open_dict[new_positions] > nf:
                heapq.heappush(open_list, (nf, steps + 1, new_positions))
                open_dict[new_positions] = nf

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
    # def find_path(
    #     region: set[tuple[int, int]], robot: tuple[int, int], shelter: tuple[int, int]
    # ) -> int:
    #     def manhat_dist(pos_a: tuple[int, ...], pos_b: tuple[int, ...]) -> int:
    #         return sum(abs(a - b) for a, b in zip(pos_a, pos_b, strict=True))

    #     visited: dict[tuple[int, int], int | float] = defaultdict(lambda: float("inf"))
    #     open_list = [(manhat_dist(robot, shelter), 0, robot)]

    #     while open_list:
    #         h, steps, pos = heapq.heappop(open_list)

    #         if pos == shelter:
    #             return steps
    #         if visited[pos] <= h:
    #             continue

    #         visited[pos] = h

    #         for offset in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
    #             npos = tuple(p + o for p, o in zip(pos, offset))
    #             if npos not in region:
    #                 continue

    #             nh = steps + 1 + manhat_dist(npos, shelter)
    #             if visited[npos] > nh:
    #                 heapq.heappush(open_list, (nh, steps + 1, npos))

    #     raise ValueError(f"No path between {robot} and {shelter}")

    area_lines = []
    instruction_product = 1
    for line in data + [""]:
        if line:
            area_lines.append(line)
            continue

        robots, shelters, blocked = parse_area(area_lines)
        regions: list[set[tuple[int, int]]] = []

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
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    npos = (pos[0] + dx, pos[1] + dy)
                    if npos not in blocked and npos not in regions[-1]:
                        open_list.append(npos)

        instruction_product *= sum(
            find_path(
                region,
                tuple(filter(lambda p: p in region, robots)),
                list(filter(lambda p: p in region, shelters)),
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
    # def find_path(
    #     robots: tuple[tuple[int, int]],
    #     shelters: list[tuple[int, int]],
    #     blocked: set[tuple[int, int]],
    # ) -> int:
    #     def manhat_dist(pos_a: tuple[int, ...], pos_b: tuple[int, ...]) -> int:
    #         return sum(abs(a - b) for a, b in zip(pos_a, pos_b, strict=True))

    #     def heuristic(positions: tuple[tuple[int, int]]) -> int:
    #         return max(
    #             manhat_dist(robot, shelter)
    #             for robot, shelter in zip(positions, shelters)
    #         )

    #     closed_dict: dict[tuple[tuple[int, int], ...], int | float] = defaultdict(
    #         lambda: float("inf")
    #     )
    #     open_dict: dict[tuple[tuple[int, int], ...], int | float] = defaultdict(
    #         lambda: float("inf")
    #     )
    #     open_list = [(heuristic(robots), 0, robots)]

    #     while open_list:
    #         f, steps, robot_positions = heapq.heappop(open_list)

    #         if all(robot in shelters for robot in robot_positions):
    #             return steps
    #         if closed_dict[robot_positions] <= f:
    #             continue

    #         if robot_positions in open_dict:
    #             del open_dict[robot_positions]
    #         closed_dict[robot_positions] = f

    #         for offset in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
    #             new_positions = tuple(
    #                 (
    #                     npos
    #                     if (npos := tuple(p + o for p, o in zip(pos, offset)))
    #                     not in blocked
    #                     else pos
    #                 )
    #                 for pos in robot_positions
    #             )
    #             nf = steps + 1 + heuristic(new_positions)

    #             if closed_dict[new_positions] > nf and open_dict[new_positions] > nf:
    #                 heapq.heappush(open_list, (nf, steps + 1, new_positions))
    #                 open_dict[new_positions] = nf

    #     raise ValueError("No path between robots and shelters")

    area_lines = []
    instruction_product = 1
    for line in data + [""]:
        if line:
            area_lines.append(line)
            continue

        robots, shelters, blocked = parse_area(area_lines)
        regions: list[set[tuple[int, int]]] = []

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
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    npos = (pos[0] + dx, pos[1] + dy)
                    if npos not in blocked and npos not in regions[-1]:
                        open_list.append(npos)

        # instruction_product *= find_path(
        #     tuple(robots),
        #     sorted(
        #         shelters,
        #         key=lambda shelter: next(
        #             map(
        #                 lambda it: it[0],
        #                 filter(lambda it: shelter in it[1], enumerate(regions)),
        #             )
        #         ),
        #     ),
        #     blocked,
        # )
        instruction_product *= find_path(
            reduce(lambda a, b: a | b, regions, set()),
            tuple(robots),
            sorted(
                shelters,
                key=lambda shelter: next(
                    map(
                        lambda it: it[0],
                        filter(lambda it: shelter in it[1], enumerate(regions)),
                    )
                ),
            ),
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
