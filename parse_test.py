#! /usr/bin/env python3

import aoc


def main():
    parse = (
        aoc.NewParse.mocking("1,2,3,4,5\n6\n7\n8\n9\n\n10\n11\n12\n13")
        .comma_integers()
        .integers()
        .integers()
    )
    print(parse)
    print("-----------")
    print(parse.get())
    print(parse.parent.get())
    print(parse.parent.parent.get())
    print("-----------")
    print(list(parse.__iter__()))
    a, b, c = parse
    print(a, b, c)
    print("-----------")
    print(parse[0])
    print(parse[1])
    print(parse[2])


if __name__ == "__main__":
    main()
