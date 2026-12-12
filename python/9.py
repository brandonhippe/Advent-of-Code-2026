import os
import re
import sys
from collections import defaultdict, deque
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
    directions = (
        (-1, 0),
        (1, 0),
        (0, -1),
        (0, 1),
    )

    def enqueue(pos: tuple[int, int]):
        if pos in damaged and pos not in queued:
            queue.append(pos)
            queued.add(pos)

    def enqueue_neighbors(pos: tuple[int, int]):
        x, y = pos
        for xo, yo in directions:
            enqueue((x + xo, y + yo))

    queue = deque(damaged)
    queued = set(damaged)

    while queue:
        pos = queue.popleft()
        queued.discard(pos)

        if pos not in damaged:
            continue

        x, y = pos
        available = list(connections[pos])

        if len(available) == 2:
            damaged.discard(pos)
            continue

        for xo, yo in directions:
            npos = (x + xo, y + yo)
            if (
                npos not in blocked
                and len(connections[npos]) < 2
                and npos not in available
            ):
                available.append(npos)
                if len(available) > 2:
                    break

        if len(available) == 2:
            damaged.discard(pos)

            for npos in available:
                if npos in connections[pos]:
                    continue

                connections[pos].add(npos)
                connections[npos].add(pos)

                enqueue_neighbors(npos)

    return damaged, connections, blocked


def extend_segments(
    damaged: set[tuple[int, int]],
    connections: dict[tuple[int, int], set[tuple[int, int]]],
    blocked: set[tuple[int, int]],
    segments: dict[int, set[tuple[int, int]]],
) -> tuple[
    set[tuple[int, int]],
    dict[tuple[int, int], set[tuple[int, int]]],
    set[tuple[int, int]],
    dict[int, set[tuple[int, int]]],
]:
    def get_segment(pos: tuple[int, int]) -> int | None:
        return segment_map.get(pos, None)

    def enqueue(pos: tuple[int, int]):
        if pos in damaged and pos not in queued:
            queue.append(pos)
            queued.add(pos)

    segment_map: dict[tuple[int, int], int] = {
        pos: i for i, segment in segments.items() for pos in segment
    }
    segment_damaged: dict[int, set[tuple[int, int]]] = {
        seg_id: segment & damaged for seg_id, segment in segments.items()
    }

    queue = deque(damaged)
    queued = set(damaged)

    while queue and len(damaged) > 2:
        pos = queue.popleft()
        queued.discard(pos)

        if pos not in damaged:
            continue

        x, y = pos
        seg_id = segment_map[pos]

        available = list(connections[pos])
        for npos in (
            (x - 1, y),
            (x + 1, y),
            (x, y - 1),
            (x, y + 1),
        ):
            if (
                npos not in blocked
                and len(connections[npos]) < 2
                and get_segment(npos) != seg_id
                and npos not in available
            ):
                available.append(npos)
                if len(available) > 2:
                    break

        if len(available) == 2:
            damaged.remove(pos)
            segment_damaged[seg_id].remove(pos)

            for npos in available:
                connections[pos].add(npos)
                connections[npos].add(pos)

                if (n_seg_ix := get_segment(npos)) is None:
                    enqueue(npos)
                    segments[seg_id].add(npos)
                    if npos in damaged:
                        segment_damaged[seg_id].add(npos)
                elif n_seg_ix != seg_id:
                    for n_seg_pos in segments.pop(n_seg_ix):
                        segment_map[n_seg_pos] = seg_id
                        segments[seg_id].add(n_seg_pos)
                        if n_seg_pos in segment_damaged[n_seg_ix]:
                            enqueue(n_seg_pos)
                            segment_damaged[seg_id].add(n_seg_pos)

                    del segment_damaged[n_seg_ix]
        else:
            enqueue(pos)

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
    segments: dict[int, set[tuple[int, int]]] = {}
    visited: set[tuple[int, int]] = set()

    for pos in connections:
        if pos in visited:
            continue

        segment = {pos}
        open_list = deque(connections[pos])

        while open_list:
            npos = open_list.popleft()
            if npos in visited:
                continue

            visited.add(npos)
            segment.add(npos)
            open_list.extend(connections[npos])

        segments[len(segments)] = segment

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
