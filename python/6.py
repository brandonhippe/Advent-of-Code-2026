import heapq
import os
import re
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

import numpy as np

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer


def part1(data: list[str]) -> Any:
    """2026 Day 6 Part 1
    >>> part1(["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"])
    6
    """
    connections: dict[int, set[int]] = defaultdict(set)
    for line in data:
        src, dests = line.split("-")
        for dest in dests.split(","):
            connections[int(src)].add(int(dest))
            connections[int(dest)].add(int(src))

    open_list: deque[int] = deque(
        [light for light in connections.keys() if len(connections[light]) == 2]
    )
    visited: set[int] = set()
    last_visited = None

    while open_list:
        if (light := open_list.popleft()) in visited:
            continue
        visited.add(light)
        last_visited = light
        open_list.extend(filter(lambda new: new not in visited, connections[light]))

    assert last_visited is not None, "No lights in grid!"
    return last_visited


def part2(
    data: list[str],
    *,
    pos_1=(47, 30),
    pos_2=(29, 59),
    pos_3=(56, 35),
    test_id: int = 2026,
) -> Any:
    """2026 Day 6 Part 2
    >>> part2(["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"], pos_1=(11,20), pos_2=(10,22), pos_3=(12,20), test_id=7)
    '12,22'
    """

    def bfs_distances(start_id: int) -> dict[int, int]:
        open_list = deque([(start_id, 0)])
        dists = {}
        while open_list:
            pos, dist = open_list.popleft()
            if pos in dists:
                continue

            dists[pos] = dist
            open_list.extend((next, dist + 1) for next in connections[pos])

        return dists

    def solve_exact_position(
        anchors: list[tuple[int, int, int]],
    ) -> tuple[int, int] | None:
        u_min, v_min = [-float("inf")] * 2
        u_max, v_max = [float("inf")] * 2

        for xi, yi, di in anchors:
            u_c = xi + yi
            v_c = xi - yi
            u_min = max(u_min, u_c - di)
            u_max = min(u_max, u_c + di)
            v_min = max(v_min, v_c - di)
            v_max = min(v_max, v_c + di)

        if u_min > u_max or v_min > v_max:
            return None

        raw_corners = np.unique(
            [
                (u_min, v_min),
                (u_min, v_max),
                (u_max, v_min),
                (u_max, v_max),
            ],
            axis=0,
        )
        valid_points = []
        for u, v in raw_corners:
            if (u + v) % 2 != 0:
                continue

            x = (u + v) // 2
            y = (u - v) // 2
            valid_points.append((x, y))
            for xi, yi, di in anchors:
                if abs(x - xi) + abs(y - yi) != di:
                    valid_points.pop(-1)
                    break

        if len(valid_points) == 1:
            return valid_points[0]
        return None

    connections: dict[int, set[int]] = defaultdict(set)
    for line in data:
        src, dests = line.split("-")
        for dest in dests.split(","):
            connections[int(src)].add(int(dest))
            connections[int(dest)].add(int(src))

    node_distances: dict[int, dict[int, int]] = {
        ix: bfs_distances(ix) for ix in range(1, 4)
    }
    check_order = [(int(k != test_id) * len(connections[k]), k) for k in connections]
    heapq.heapify(check_order)

    positions: dict[int, tuple[int, int]] = {1: pos_1, 2: pos_2, 3: pos_3}
    past_failed: list[tuple[int, int]] = []

    while check_order:
        score, check_id = heapq.heappop(check_order)

        # Trilaterate with existing positions
        anchors = [(*positions[a], node_distances[a][check_id]) for a in node_distances]
        if check_pos := solve_exact_position(anchors):
            positions[check_id] = check_pos
            if check_id == test_id:
                break
            node_distances[check_id] = bfs_distances(check_id)
            for v in past_failed:
                heapq.heappush(check_order, v)
            past_failed = []
        else:
            past_failed.append((score, check_id))

    return ",".join(map(str, positions[test_id]))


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
    assert input_path.exists(), f"No input file at {input_path}!"

    with open(input_path, encoding="UTF-8") as f:
        data = [line.strip("\n") for line in f]

    with Timer() as p1_time:
        p1 = part1(data)

    if verbose:
        print(
            f"\nPart 1:\nCenter light in grid: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(
            f"\nPart 2:\nPosition of light ID 2026: {p2}\nRan in {p2_time.elapsed:0.4f} seconds"
        )

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
