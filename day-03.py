#! /usr/bin/env python3

import aoc

from dataclasses import dataclass
import itertools


@dataclass(frozen=True)
class V2:
    x: int
    y: int

    def __add__(self, other: V2):
        return V2(self.x + other.x, self.y + other.y)

    def __neg__(self):
        return V2(-self.x, -self.y)

    def __sub__(self, other: V2):
        return V2(self.x - other.x, self.y - other.y)

    @property
    def rotated_clockwise(self):
        return V2(-self.y, self.x)


def main(timer: aoc.Timer) -> None:
    tree_list = [
        V2(x, y)
        for y, line in enumerate(aoc.get_str().strip().splitlines())
        for x, c in enumerate(line)
        if c == "#"
    ]
    tree_list_as_tuples = [(tree.x, tree.y) for tree in tree_list]
    tree_set = set(tree_list)
    tree_set_as_tuples = set(tree_list_as_tuples)
    trees_by_row = {
        y: {tree.x for tree in tree_list if tree.y == y}
        for y in set(tree.y for tree in tree_list)
    }

    def tree_exists(tree: V2) -> bool:
        return tree in tree_set

    def tree_exists_2(tree: V2) -> bool:
        return tree.y in trees_by_row and tree.x in trees_by_row[tree.y]

    def c(a: V2, b: V2) -> V2:
        return a + (b - a).rotated_clockwise

    def d(a: V2, b: V2) -> V2:
        return b + (b - a).rotated_clockwise

    def has_square(a: V2, b: V2) -> bool:
        return tree_exists(c(a, b)) and tree_exists(d(a, b))

    def has_square_2(a: V2, b: V2) -> bool:
        return tree_exists_2(c(a, b)) and tree_exists_2(d(a, b))

    timer.mark("Prepare")

    print(
        sum(
            has_square(a, b)
            for a, b in itertools.combinations(tree_list, 2)
            if a.y == b.y
        )
    )
    timer.mark("Part 1 Set")

    print(
        sum(
            has_square_2(a, b)
            for a, b in itertools.combinations(tree_list, 2)
            if a.y == b.y
        )
    )
    timer.mark("Part 1 Dict[Set]")

    print(
        sum(
            has_square(a, b)
            for a, b in itertools.combinations(tree_list, 2)
            if b.x > a.x and b.y >= a.y
        )
    )
    timer.mark("Part 2 Set")

    print(
        sum(
            has_square_2(a, b)
            for a, b in itertools.combinations(tree_list, 2)
            if b.x > a.x and b.y >= a.y
        )
    )
    timer.mark("Part 2 Dict[Set]")

    print(
        sum(
            (a_x + a_y - b_y, a_y + b_x - a_x) in tree_set_as_tuples
            and (b_x + a_y - b_y, b_y + b_x - a_x) in tree_set_as_tuples
            for (a_x, a_y), (b_x, b_y) in itertools.combinations(tree_list_as_tuples, 2)
            if b_x >= a_x and b_y > a_y
        )
    )
    timer.mark("Part 2 No dataclass Set")

    print(
        sum(
            (y1 := a_y + b_x - a_x) in trees_by_row
            and a_x + a_y - b_y in trees_by_row[y1]
            and (y2 := b_y + b_x - a_x) in trees_by_row
            and b_x + a_y - b_y in trees_by_row[y2]
            for (a_x, a_y), (b_x, b_y) in itertools.combinations(tree_list_as_tuples, 2)
            if b_x >= a_x and b_y > a_y
        )
    )
    timer.mark("Part 2 No dataclass Dict[Set]")
    timer.finished = True


if __name__ == "__main__":
    if aoc.is_test():
        aoc.mock("#.#.#\n.....\n#.#.#\n.....\n#.#.#")

    with aoc.Timer() as timer:
        main(timer)
