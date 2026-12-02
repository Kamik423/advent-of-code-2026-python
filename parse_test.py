#! /usr/bin/env python3

import aoc


def main():
    source = "1,2,3,4,5\n6\n7\n8\n9\n\n10\n11\n12\n13"
    print(source)
    print("-----------")
    parse = (
        aoc.SectionParser.mocking(source)
        .add_comma_integer_line()
        .add_integer_lines()
        .add_integer_lines()
    )
    print(parse)
    print("-----------")
    print(list(parse.__iter__()))
    a, b, c = parse
    print(a, b, c)
    print("-----------")
    print(parse[0])
    print(parse[1])
    print(parse[2])

    print("=============")


if __name__ == "__main__":
    main()
