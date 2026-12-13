import heapq
import os
import re
import sys
from collections import deque
from functools import cache
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parents[2]))
from Modules.timer import Timer

Coordinate = tuple[int, int]
RecursiveRoom = tuple[tuple[int, ...], ...]
RoomTransition = dict[tuple[int, int], int]  # (Direction, edge position): minimum cost
DIR_ORDER = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def parse_recursive_room(area: str, c_order: str) -> tuple[tuple[int, ...], ...]:
    c_ix: dict[str, int] = {c: ix for ix, c in enumerate(c_order)}
    return tuple(tuple(c_ix[c] for c in line) for line in area.splitlines())


@cache
def parse_mundane(mundane_str: str) -> set[Coordinate]:
    area: set[Coordinate] = set()
    for y, line in enumerate(mundane_str.splitlines()):
        for x, c in enumerate(line):
            if c == ".":
                area.add((x, y))

    return area


@cache
def mundane_entry_point(from_dir: int, side_len: int) -> Coordinate:
    return [
        (0, side_len // 2),
        (side_len - 1, side_len // 2),
        (side_len // 2, 0),
        (side_len // 2, side_len - 1),
    ][from_dir]


@cache
def recursive_entry_point(from_dir: int, side_len: int, entry_ix: int) -> Coordinate:
    if from_dir == 0:
        return 0, entry_ix
    elif from_dir == 1:
        return side_len - 1, entry_ix
    elif from_dir == 2:
        return entry_ix, 0
    elif from_dir == 3:
        return entry_ix, side_len - 1

    raise ValueError("Not a valid entry point!")


@cache
def is_exit_point(pos: Coordinate, side_len: int) -> int | None:
    if pos[0] == 0 or pos[0] == side_len - 1:
        return pos[1]

    if pos[1] == 0 or pos[1] == side_len - 1:
        return pos[0]

    return None


@cache
def mundane_neighbor_steps(
    room_ix: int,
    from_dir: int,
    mundane_rooms: tuple[str, ...],
    side_len: int,
) -> RoomTransition:
    room_area = parse_mundane(mundane_rooms[room_ix])
    entry = mundane_entry_point(from_dir, side_len)
    assert entry in room_area, "Assumed entry point not valid!"

    transitions: RoomTransition = {}
    visited: set[Coordinate] = set()
    open_list = deque([(0, entry, from_dir)])

    while open_list:
        steps, pos, dir_here = open_list.popleft()

        if pos in visited:
            continue
        visited.add(pos)

        if steps > 0 and (exit_ix := is_exit_point(pos, side_len)) is not None:
            transitions[(dir_here, exit_ix)] = steps
            continue

        for ix, offset in enumerate(DIR_ORDER):
            if (npos := (pos[0] + offset[0], pos[1] + offset[1])) in room_area:
                open_list.append((steps + 1, npos, ix))

    return transitions


@cache
def room_neighbor_steps(
    room_ix: int,
    room_depth: int,
    from_dir: int,
    entry_ix: int,
    recursive_rooms: tuple[RecursiveRoom, ...],
    mundane_rooms: tuple[str, ...],
    side_len: int,
) -> RoomTransition:
    if room_depth == 0:
        # Mundane room
        return mundane_neighbor_steps(room_ix, from_dir, mundane_rooms, side_len)

    # Recursive room
    transitions: RoomTransition = {}
    room_area = recursive_rooms[room_ix]

    initial_state = (
        recursive_entry_point(from_dir, side_len, entry_ix),
        from_dir,
        entry_ix,
        False,
    )

    best: dict[tuple[Coordinate, int, int, bool], int] = {initial_state: 0}
    open_list = [(0, initial_state)]

    while open_list:
        steps, state = heapq.heappop(open_list)
        if steps != best[state]:
            continue

        pos, dir_here, c_in, exits_room = state
        x, y = pos

        if exits_room:
            exit_ix = y if dir_here in (0, 1) else x
            key = (dir_here, exit_ix)
            transitions[key] = min(steps, transitions.get(key, float("inf")))
            continue

        for (move_ix, c_out), move_steps in room_neighbor_steps(
            room_area[y][x],
            room_depth - 1,
            dir_here,
            c_in,
            recursive_rooms,
            mundane_rooms,
            side_len,
        ).items():
            xo, yo = DIR_ORDER[move_ix]
            nx, ny = x + xo, y + yo
            exits = not (0 <= nx < side_len and 0 <= ny < side_len)
            next_steps = steps + move_steps + (not exits)
            next_state = ((nx, ny), move_ix, c_out, exits)

            if next_steps < best.get(next_state, float("inf")):
                best[next_state] = next_steps
                heapq.heappush(open_list, (next_steps, next_state))

    return transitions


def part1(data: list[str]) -> Any:
    """2026 Day 12 Part 1
    >>> part1([ \
    'Room "T":', \
    '', \
    '92tt9', \
    '2929t', \
    'TTt2T', \
    'ttt29', \
    '99t9t', \
    '', \
    '##.##', \
    '##..#', \
    '..#..', \
    '#...#', \
    '##.##', \
    '', \
    '', \
    'Room "t":', \
    '', \
    't9tt9', \
    '9t2tt', \
    't9t9t', \
    'tt22t', \
    '9tt29', \
    '', \
    '##.##', \
    '##..#', \
    '..#..', \
    '#..##', \
    '##.##', \
    '', \
    '', \
    'Room "9":', \
    '', \
    '92229', \
    'ttt9t', \
    't2ttt', \
    't9t29', \
    '9tt9t', \
    '', \
    '##.##', \
    '###.#', \
    '..#..', \
    '#.###', \
    '##.##', \
    '', \
    '', \
    'Room "2":', \
    '', \
    '92299', \
    '222t2', \
    '222t2', \
    '9t222', \
    '29229', \
    '', \
    '##.##', \
    '#..##', \
    '..#..', \
    '##..#', \
    '##.##'])
    19472200
    """
    room_strs = "\n".join(data).split("\n\n\n")
    label_order = "".join(
        re.search(r"\"(\w+)\"", room.split("\n\n")[0]).group(1) for room in room_strs
    )
    recursive_rooms: tuple[RecursiveRoom, ...] = tuple(
        parse_recursive_room(room.split("\n\n")[1], label_order) for room in room_strs
    )
    mundane_rooms: tuple[str, ...] = tuple(room.split("\n\n")[2] for room in room_strs)
    side_len = len(mundane_rooms[0].splitlines())

    def right_output(*args) -> int | float:
        (((dir_out, _), steps),) = args
        return steps if dir_out == 0 else float("inf")

    min_length = float("inf")
    for entry_ix in range(side_len):
        if not (
            paths := room_neighbor_steps(
                label_order.index("T"),
                9,  # must be nine, 8 recursive expansions, then the final mundane
                0,
                entry_ix,
                recursive_rooms,
                mundane_rooms,
                side_len,
            )
        ):
            continue

        min_length = min(min_length, min(map(right_output, paths.items())))

    return min_length


def part2(data: list[str]) -> Any:
    """2026 Day 12 Part 2"""

    return "Christmas has been saved!"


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
            f"\nPart 1:\nShortest path through recursive workshop: {p1}\nRan in {p1_time.elapsed:0.4f} seconds"
        )

    with Timer() as p2_time:
        p2 = part2(data)

    if verbose:
        print(f"\nPart 2:\n {p2}\nRan in {p2_time.elapsed:0.4f} seconds")

    return (p1, p1_time.elapsed), (p2, p2_time.elapsed)


if __name__ == "__main__":
    main(verbose=True)
