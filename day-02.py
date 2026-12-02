#! /usr/bin/env python3

import aoc
import itertools

WORLD = "roygbv"


def to_index(c: str) -> int:
    return WORLD.index(c)


def to_nice_representation(indices: list[int]) -> str:
    return "".join(WORLD[i] for i in indices)


def distance(start: int, end: int, stop_allowed: bool = False) -> int:
    offset = 0 if stop_allowed else 1
    return (end - start - offset) % len(WORLD) + offset


def total_distance(input: list[int]) -> int:
    return distance(0, input[0]) + sum(
        distance(a, b) for a, b in itertools.pairwise(input)
    )


def main(timer: aoc.Timer) -> None:
    input = [to_index(c) for c in aoc.get_str().strip()]

    timer.mark("parse")

    print(total_distance(input))

    timer.mark()

    longest_input = sorted(
        input, key=lambda i: len(WORLD) if i == 0 else i, reverse=True
    )
    print(total_distance(longest_input))

    timer.mark()

    # since we start at 'r' we want to definitely include that in the set.
    # first it is filtered from the original set but then added a guaranteed element for the start.
    unique_characters = (set(input) - {0}) | {len(WORLD)}
    print(len(input) * len(WORLD) - (max(unique_characters) - min(unique_characters)))

    timer.mark("Part 2 alternate")


if __name__ == "__main__":
    if aoc.is_test():
        aoc.mock("vrvbvg")

    with aoc.Timer() as timer:
        main(timer)
