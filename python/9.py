import os
import re
import sys
from collections import defaultdict, deque
from functools import reduce
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def parse_board(
    lines: list[str],
) -> tuple[
    set[tuple[int, int]],
    dict[tuple[int, int], set[tuple[int, int]]],
    set[tuple[int, int]],
]:
    damaged: set[tuple[int, int]] = set()
    connections: dict[tuple[int, int], set[tuple[int, int]]] = defaultdict(set)
    blocked: set[tuple[int, int]] = set()

    connection_dirs = {
        "|": [(0, -1), (0, 1)],
        "-": [(-1, 0), (1, 0)],
        "F": [(0, 1), (1, 0)],
        "7": [(0, 1), (-1, 0)],
        "L": [(0, -1), (1, 0)],
        "J": [(0, -1), (-1, 0)],
    }
    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            if c == ".":
                damaged.add((x, y))
            elif c == "#":
                blocked.add((x, y))
            else:
                for xo, yo in connection_dirs[c]:
                    connection = (x + xo, y + yo)
                    connections[(x, y)].add(connection)
                    connections[connection].add((x, y))

    for y in range(-1, len(lines) + 1):
        blocked.add((-1, y))
        blocked.add((len(lines[0]), y))

    for x in range(-1, len(lines[0]) + 1):
        blocked.add((x, -1))
        blocked.add((x, len(lines)))

    return connect_required(damaged, connections, blocked)


def connect_required(
    damaged: set[tuple[int, int]],
    connections: dict[tuple[int, int], set[tuple[int, int]]],
    blocked: set[tuple[int, int]],
) -> tuple[
    set[tuple[int, int]],
    dict[tuple[int, int], set[tuple[int, int]]],
    set[tuple[int, int]],
]:
    finished = False
    while not finished:
        new_damaged = set()
        for pos in damaged:
            x, y = pos
            existing = connections[pos]
            if len(existing) == 2:
                continue

            available = {
                (x + xo, y + yo)
                for xo, yo in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                if (x + xo, y + yo) not in blocked
                and len(connections[(x + xo, y + yo)]) < 2
            } | existing

            if len(available) == 2:
                for npos in available:
                    connections[pos].add(npos)
                    connections[npos].add(pos)
                continue

            new_damaged.add(pos)

        finished = len(new_damaged.symmetric_difference(damaged)) == 0
        damaged = new_damaged

    return damaged, connections, blocked


def extend_segments(
    damaged: set[tuple[int, int]],
    connections: dict[tuple[int, int], set[tuple[int, int]]],
    blocked: set[tuple[int, int]],
    segments: list[set[tuple[int, int]]],
) -> tuple[
    set[tuple[int, int]],
    dict[tuple[int, int], set[tuple[int, int]]],
    set[tuple[int, int]],
    list[set[tuple[int, int]]],
]:
    def get_segment(pos: tuple[int, int]) -> int | None:
        return next(
            map(
                lambda it: it[0],
                filter(lambda it: pos in it[1], enumerate(segments or [])),
            ),
            None,
        )

    while len(damaged) > 2:
        p_damaged = damaged.copy()

        reduced_segments = False
        for segment in segments:
            open_list = deque(filter(lambda p: p in damaged, segment))
            while open_list:
                pos = open_list.popleft()
                x, y = pos

                available = {
                    (x + xo, y + yo)
                    for xo, yo in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    if (x + xo, y + yo) not in blocked
                    and len(connections[(x + xo, y + yo)]) < 2
                    and get_segment((x + xo, y + yo)) != get_segment(pos)
                } | connections[pos]

                if len(available) == 2:
                    damaged.remove(pos)

                    for npos in available:
                        connections[pos].add(npos)
                        connections[npos].add(pos)

                        if (n_seg_ix := get_segment(npos)) is None:
                            open_list.append(npos)
                            segments[get_segment(pos)].add(npos)
                        elif n_seg_ix != get_segment(pos):
                            segments[get_segment(pos)] |= segments[n_seg_ix]
                            open_list.extend(
                                filter(lambda p: p in damaged, segments.pop(n_seg_ix))
                            )
                            reduced_segments = True

            if reduced_segments:
                break

        assert p_damaged != damaged, "Did not find any reductions, must implement fix!"

    return damaged, connections, blocked, segments


def part1(data: list[str]) -> Any:
    """2026 Day 9 Part 1
    >>> part1(["F-7", "|#|", "L-J"])
    50104
    >>> part1(["...#..", "......", "F...F.", "L..7..", "......", "...#.."])
    290521
    >>> part1(["..........", ".|.F..|...", "..|....-..", "...L.F-..J", "L...#...-.", ".....-...|", "..7#L..|..", "|.........", "..||..-.-.", ".........."])
    1853455
    """
    _, connections, blocked = parse_board(data)

    offset_times = {
        tuple(sorted([(0, -1), (0, 1)])): 2,
        tuple(sorted([(-1, 0), (1, 0)])): 3,
        tuple(sorted([(0, 1), (1, 0)])): 5,
        tuple(sorted([(0, 1), (-1, 0)])): 7,
        tuple(sorted([(0, -1), (1, 0)])): 11,
        tuple(sorted([(0, -1), (-1, 0)])): 13,
    }

    total_time = 0
    for y in range(len(data)):
        for x in range(len(data[0])):
            if (x, y) in blocked:
                continue

            offsets = tuple(
                sorted([(xo - x, yo - y) for xo, yo in connections[(x, y)]])
            )
            if len(offsets) == 2:
                total_time += offset_times[offsets] * (1 + y + 1000 * x)

    return total_time


def part2(data: list[str]) -> Any:
    """2026 Day 9 Part 2
    >>> part2(["...#..", "......", "F...F.", "L..7..", "......", "...#.."])
    662985
    >>> part2(["..........", ".|.F..|...", "..|....-..", "...L.F-..J", "L...#...-.", ".....-...|", "..7#L..|..", "|.........", "..||..-.-.", ".........."])
    2663193
    """
    damaged, connections, blocked = parse_board(data)

    # Find the segments that are connected
    segments: list[set[tuple[int, int]]] = []
    for pos in connections:
        if pos in reduce(lambda a, b: a | b, segments, set()):
            continue

        segment = {pos}
        open_list = deque(connections[pos])
        while open_list:
            npos = open_list.popleft()
            if npos in segment:
                continue

            segment.add(npos)
            open_list.extend(connections[npos])

        segments.append(segment)

    damaged, connections, blocked, segments = extend_segments(
        damaged, connections, blocked, segments
    )

    # Check to make sure the final 2 damaged spots are adjacent
    assert tuple(a - b for a, b in zip(*damaged)) in [
        (0, 1),
        (0, -1),
        (-1, 0),
        (1, 0),
    ], "Last two damaged points are not adjacent!"
    a, b = damaged
    connections[a].add(b)
    connections[b].add(a)

    offset_times = {
        tuple(sorted([(0, -1), (0, 1)])): 2,
        tuple(sorted([(-1, 0), (1, 0)])): 3,
        tuple(sorted([(0, 1), (1, 0)])): 5,
        tuple(sorted([(0, 1), (-1, 0)])): 7,
        tuple(sorted([(0, -1), (1, 0)])): 11,
        tuple(sorted([(0, -1), (-1, 0)])): 13,
    }

    total_time = 0
    for y in range(len(data)):
        for x in range(len(data[0])):
            if (x, y) in blocked:
                continue

            offsets = tuple(
                sorted([(xo - x, yo - y) for xo, yo in connections[(x, y)]])
            )
            assert len(offsets) == 2, f"({x}, {y}) connected to more than 1 neighbor!"
            total_time += offset_times[offsets] * (1 + y + 1000 * x)

    return total_time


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
        print(f"\nPart 1:\nPrint time: {p1}\nRan in {p1_time.elapsed:0.4f} seconds")

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(f"\nPart 2:\nPrint time: {p2}\nRan in {p2_time.elapsed:0.4f} seconds")

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
