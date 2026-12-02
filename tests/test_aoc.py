from typing import assert_type

import aoc


def test_parse_simple() -> None:
    source = "1,2,3,4,5\n6\n7\n8\n9\n\n10\n11\n12\n13"
    parse = (
        aoc.SectionParser.mocking(source)
        .add_comma_integer_line()
        .add_integer_lines()
        .add_integer_lines()
    )
    a, b, c = parse
    assert a == [1, 2, 3, 4, 5]
    assert b == [6, 7, 8, 9]
    assert c == [10, 11, 12, 13]


def test_parse_rest() -> None:
    source = "1,2,3,4,5\n6\n7\n8\n9\n\n10\n11\n12\n13"
    a, b = (
        aoc.SectionParser.mocking(source).add_comma_integer_line().add_remaining_lines()
    )
    assert a == [1, 2, 3, 4, 5]
    assert b == ["6", "7", "8", "9", "", "10", "11", "12", "13"]


def test_dense_int_matrix() -> None:
    source = "123\n456\n789"
    (matrix,) = aoc.SectionParser.mocking(source).add_dense_int_matrix()
    assert matrix == [
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
    ]


def test_regex_lines() -> None:
    source = "1 -> a\n2 -> b\n3 -> c\n40 -> f"
    (tuples,) = aoc.SectionParser.mocking(source).add_regex_lines(r"(\d+) -> (\w)")
    assert tuples == [
        ("1", "a"),
        ("2", "b"),
        ("3", "c"),
        ("40", "f"),
    ]


def test_regex_lines_single() -> None:
    source = "[[1]]\n[[2]]\n[[3]]"
    (letters,) = aoc.SectionParser.mocking(source).regex_lines_single(
        r"\[\[(\d+)\]\]", int
    )
    assert_type(letters, list[int])
    assert letters == [1, 2, 3]
