#! /usr/bin/env python3

import aoc
from collections import Counter
from math import prod

# aoc.mock(
#     "57\n57\n55\n57\n76\n78\n57\n45\n43\n78\n43\n76\n43\n78\n57\n45\n57\n76\n43\n43\n76"
# )


def main(timer: aoc.Timer) -> None:
    print(prod(key for key, _ in Counter(aoc.get_integers()).most_common(3)))
    timer.mark()
    print(prod(key for key, _ in Counter(aoc.get_integers()).most_common()[-3:]))


if __name__ == "__main__":
    with aoc.Timer() as timer:
        main(timer)
