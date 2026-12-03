r"""Library to get advent of code input.

It uses a cookie file (.aoc-cookie) to authenticate you on the aoc server. It
then downloads and caches the input as not to spam the server.

The cookie is a long hexadecimal number that you can manually extract from a
manual request in your browser. Extract it and put it into the file .aoc-cookie
next to your main Python scripts. Remember to append .aoc-cookie to your
.gitignore.

Files will be downloaded to a directory named `input` in the same directory as
your main Python script. It will be created if it does not exist. For every day
the script downloads the input and returns it from there. You don't need to
manually call code to download the file, it will just happen automatically the
first time you request anything for that day. All you have to do is call one
of the following lines:

    aoc.get() # bytes data for today
    aoc.get_str() # string data for today
    aoc.get_lines() # input lines for today
    aoc.get_integers() # integers for today (one per line)
    aoc.get_comma_integers() # get one line of integers separated by commas
    aoc.get_dense_int_matrix() # get a 2d matrix of ints with one per character

    aoc.get_integers() # when called from `01-minimal.py` gets ints for day 1.
    aoc.get_integers(2) # get integers for day 2 explicitly

You can also leave out the number and it will get guessed from the file name of
the main Python file by just taking all the numbers in the file name. So for
example `day_03.py` or `03-alternate.py` would query day 3; however files like
`aoc-2024-day-03-part-2.py` would attempt to query day 2024032 which is not
what you want. You can rewrite that method, rename your files, or specify the
day manually.

Complex queries are possible, read the documentation for :class:`SectionParser`:

    foo, bar = aoc.SectionParser.for_today().add_comma_integer_line().add_regex_lines(r"(\d+) => (.+)", lambda m: (int(m[1]), m[2]))

would parse a file that looks like

    1,2,3,4,5,6

    1 => a
    2 => b
    3 => c

and write a list of integers into foo, and a list of tuples, here `[(1, "a"),
(2, "b"), ...]` into bar.

This module also provides timer functionality. Read the documentation for :class:`Timer`.

Attributes:
    CACHE_DIRECTORY (Path): The directory to put the daily inputs in.
    CACHE_FILE_NAME_TEMPLATE (str): The name template for daily cache files.
    COOKIE_PATH (Path): The computed path to the cookie file.
    MOCKS (dict[int | None, bytes]): Mocked inputs for testing.
    PROJECT_FOLDER (Path): The computed directory the main file is in.
    URL (str): A format url for a given day.
    YEAR (int): The year of the Advent of Code event. Derived from the project folder name.
"""

from __future__ import annotations

from contextlib import AbstractContextManager
import re
import sys
import time
from itertools import pairwise
from pathlib import Path
from types import TracebackType
from typing import Any, Callable, Self, cast

import requests

PROJECT_FOLDER = Path(__file__).parent
YEAR = int("".join(letter for letter in PROJECT_FOLDER.name if letter.isdigit()))
COOKIE_PATH = PROJECT_FOLDER / ".aoc-cookie"
URL = f"https://adventofcode.com/{YEAR}/day/{{}}/input"
CACHE_FILE_NAME_TEMPLATE = "{:02d}.txt"
CACHE_DIRECTORY = PROJECT_FOLDER / "input"
MOCKS: dict[int | None, bytes] = {}

# ==============================================================================
# General functions to interface with AOC and fetch files


def cache_file_for_day(day: int) -> Path:
    """Return the cache file path for a given day.

    Args:
        day (int): The day number

    Returns:
        Path: The cache file for the day.
    """
    return CACHE_DIRECTORY / CACHE_FILE_NAME_TEMPLATE.format(day)


def ensure_downloaded(day: int) -> None:
    """Ensure the input for a given day is downloaded.

    Args:
        day (int): The day number.
    """
    cache_file = cache_file_for_day(day)
    if not cache_file.exists():
        cookies = {"session": COOKIE_PATH.read_text().strip()}
        CACHE_DIRECTORY.mkdir(exist_ok=True)
        cache_file.write_bytes(requests.get(URL.format(day), cookies=cookies).content)


def guess_day_from_filename() -> int:
    """Compute the day from the main filename.

    Every digit character is put together and converted to integer.

    Returns:
        int: The guessed day.
    """
    filename = Path(sys.argv[0]).name
    numbers = "".join([letter for letter in filename if letter.isdigit()])
    if not numbers:
        return 0
    return int(numbers)


TODAY = guess_day_from_filename()


def get(day: int = TODAY) -> bytes:
    """Get bytes input for a specified day.

    If no day is specified it will try to guess from your file name by grabbing
    all of the integers.

    Args:
        day (int | None, optional): The day number.

    Returns:
        bytes: The input for they day.
    """
    if (mocked := MOCKS.get(None)) is not None:
        return mocked
    if (mocked := MOCKS.get(day)) is not None:
        return mocked
    ensure_downloaded(day)
    return cache_file_for_day(day).read_bytes()


def get_str(day: int = TODAY) -> str:
    """Get the string input for a specified day.

    If no day is specified it will try to guess from your file name by grabbing
    all of the integers.

    Args:
        day (int | None, optional): The day number.

    Returns:
        str: The input for the day.
    """
    return get(day).decode("utf8")


def get_lines(day: int = TODAY) -> list[str]:
    """Get one string per line for a specified day.

    If no day is specified it will try to guess from your file name by grabbing
    all of the integers.

    Args:
        day (int | None, optional): The day number.

    Returns:
        list[str]: The lines.
    """
    return get_str(day).strip().splitlines()


# ==============================================================================
# Mocking inputs


def mock_bytes(data: bytes, day: int | None = None) -> None:
    """Mock a bytes content for a given day or any.

    Args:
        content (str): The mocked bytes message.
        day (int | None, optional): The day to mock for; otherwise mock all.
    """
    MOCKS[day] = data


def mock(content: str, day: int | None = None) -> None:
    """Mock a string content for a given day or any.

    Args:
        content (str): The mocked string message.
        day (int | None, optional): The day to mock for; otherwise mock all.
    """
    mock_bytes(content.encode("utf8"), day)


# ==============================================================================
# Getting complex queries


class SectionParser[*Ts](tuple[*Ts]):
    """A parser for sections of input for a specific day.

    This class allows for parsing and transforming sections of input lines for a given day.

    Example:
        For an input like:
        ```
        1,2,3,4,5,6
        3
        4
        5
        6
        7
        ```

        You can use

        ```python
        (a, b) = SectionParser.for_today().add_comma_integer_line().add_integer_lines()
        ```

        Which yields

        ```
        a = [1, 2, 3, 4, 5, 6]
        b = [3, 4, 5, 6, 7]
        ```

    Attributes:
        remaining (list[str]): The remaining lines of input for the day.
    """

    remaining: list[str]

    def __new__(cls, remaining: list[str], elements: tuple[*Ts]) -> Self:
        self = super().__new__(cls, elements)
        self.remaining = remaining
        return self

    @classmethod
    def for_day(cls, day: int) -> SectionParser[*()]:
        """Get a SectionParser for a specific day.

        Args:
            day (int): The day number.

        Returns:
            SectionParser[*()]: The section parser for the day.
        """
        return SectionParser(get_lines(day), ())

    @classmethod
    def for_today(cls) -> SectionParser[*()]:
        """Get a SectionParser for today.

        Returns:
            SectionParser[*()]: The section parser for today.
        """
        return cls.for_day(TODAY)

    @classmethod
    def mocking(cls, content: str) -> SectionParser[*()]:
        """Get a SectionParser mocking the content for the fictional day 0.

        Args:
            content (str): The mocked string content.

        Returns:
            SectionParser[*()]: The section parser for the mocked content.
        """
        return SectionParser[*()](content.splitlines(), ())

    ############################################################################

    def transforming_last_to[*Head, Tail, X](
        self: SectionParser[*Head, Tail], value: X
    ) -> SectionParser[*Head, X]:
        """Transform the last element of the section parser to a new value.

        Args:
            value (X): The new value to replace the last element with.

        Returns:
            SectionParser[*Head, X]: A new section parser with the last element transformed.
        """
        return SectionParser(remaining=self.remaining, elements=(*self[:-1], value))

    def transforming_last[*Head, Tail, X](
        self: SectionParser[*Head, Tail], func: Callable[[Tail], X]
    ) -> SectionParser[*Head, X]:
        """Transform the last element of the section parser using a function.

        Args:
            func (Callable[[Tail], X]): The function to transform the last element.

        Returns:
            SectionParser[*Head, X]: A new section parser with the last element transformed.
        """
        return self.transforming_last_to(func(self[-1]))

    def mapping_last[*Head, X, Y](
        self: SectionParser[*Head, list[X]], func: Callable[[X], Y]
    ) -> SectionParser[*Head, list[Y]]:
        """Map each element of the last list in the section parser using a function.

        Args:
            func (Callable[[X], Y]): The function to apply to each element of the last list.

        Returns:
            SectionParser[*Head, list[Y]]: A new section parser with the last list mapped.
        """
        return self.transforming_last(
            lambda elements: [func(element) for element in elements]
        )

    ############################################################################

    def add_line(self) -> SectionParser[*Ts, str]:
        """Add the next line from the remaining lines to the section parser.

        Returns:
            SectionParser[*Ts, str]: A new section parser with the next line added.
        """
        elements = cast(tuple[*Ts, str], (*self, self.remaining[0]))
        return SectionParser(remaining=self.remaining[1:], elements=elements)

    def add_lines[X](
        self, type: Callable[[str], X] = str
    ) -> SectionParser[*Ts, list[X]]:
        """Add the next block of lines from the remaining lines to the section parser, converting each line using the specified type.

        It will keep going until an empty line is encountered or the remaining lines are exhausted.

        Args:
            type (Callable[[str], X], optional): The function to convert each line. Defaults to str.

        Returns:
            SectionParser[*Ts, list[X]]: A new section parser with the next block of lines added and converted.
        """
        index = (
            self.remaining.index("") if "" in self.remaining else len(self.remaining)
        )
        elements = cast(tuple[*Ts, list[str]], (*self, self.remaining[:index]))
        return SectionParser(
            remaining=self.remaining[index + 1 :],
            elements=elements,
        ).mapping_last(type)

    def add_integer_lines(self) -> SectionParser[*Ts, list[int]]:
        """Add the next block of lines from the remaining lines to the section parser, converting each line to an integer.

        Returns:
            SectionParser[*Ts, list[int]]: A new section parser with the next block of lines added and converted to integers.
        """
        return self.add_lines(int)

    def add_comma_integer_line(
        self, separator: str = ","
    ) -> SectionParser[*Ts, list[int]]:
        """Add the next line from the remaining lines to the section parser, splitting it by the specified separator and converting each part to an integer.

        Args:
            separator (str, optional): The separator to use for splitting the line. Defaults to ",".

        Returns:
            SectionParser[*Ts, list[int]]: A new section parser with the next line added and converted to a list of integers.
        """
        return self.add_line().transforming_last(
            lambda line: [int(x) for x in line.split(separator)]
        )

    def add_dense_int_matrix(self) -> SectionParser[*Ts, list[list[int]]]:
        """Add the next block of lines from the remaining lines to the section parser, converting each line to a list of integers.

        Example:
            If the next block of lines is:

            ```
            123
            456
            789
            ```

            It will be converted to `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]`

        Returns:
            SectionParser[*Ts, list[list[int]]]: A new section parser with the next block of lines added and converted to a dense integer matrix.
        """
        return self.add_lines(lambda line: [int(x) for x in line])

    def add_remaining_lines(self) -> SectionParser[*Ts, list[str]]:
        """Add all remaining lines from the remaining lines to the section parser.

        Returns:
            SectionParser[*Ts, list[str]]: A new section parser with all remaining lines added.
        """
        elements = cast(tuple[*Ts, list[str]], (*self, self.remaining))
        return SectionParser(remaining=[], elements=elements)

    def add_regex_lines[X](
        self: SectionParser[*Ts],
        pattern: str,
        func: Callable[[tuple[str, ...]], X] = lambda x: x,
    ) -> SectionParser[*Ts, list[X]]:
        """Add the next block of lines from the remaining lines to the section parser, parsing each line with the specified regular expression pattern.

        Args:
            pattern (str): The regular expression pattern to use for parsing each line.
            func (Callable[[tuple[str, ...]], X], optional): A function to transform the matched groups into the desired type. Defaults to the identity function.

        Returns:
            SectionParser[*Ts, list[X]]: A new section parser with the next block of lines added and parsed according to the pattern.
        """
        compiled_pattern = re.compile(pattern)

        def map_line(line: str) -> tuple[str, ...]:
            match = compiled_pattern.fullmatch(line)
            if not match:
                raise ValueError(f"Line does not match pattern: {line}")
            return match.groups()

        return self.add_lines().transforming_last(
            lambda lines: [func(map_line(line)) for line in lines]
        )

    def regex_lines_single[X](
        self, pattern: str, data_type: Callable[[str], X]
    ) -> SectionParser[*Ts, list[X]]:
        """Like add_regex_lines but does not return a tuple but a single element."""
        return self.add_regex_lines(pattern, func=lambda line: data_type(line[0]))


# ==============================================================================
# Simple aliases


def get_integers() -> list[int]:
    """Get input as lines of integers.

    Returns:
        list[int]: The list of integers parsed from the input lines.
    """
    (integers,) = SectionParser.for_today().add_integer_lines()
    return integers


def get_comma_integers(separator: str = ",") -> list[int]:
    """Get input as a single line of comma separated integers.

    Args:
        separator (str, optional): The separator used in the line. Defaults to ",".

    Returns:
        list[int]: The list of integers parsed from the line.
    """
    (comma_integers,) = SectionParser.for_today().add_comma_integer_line(separator)
    return comma_integers


def get_dense_int_matrix() -> list[list[int]]:
    """Get input as a dense integer matrix, i.e., one integer per character.

    See add_dense_int_matrix for more details on the expected input format.

    Returns:
        list[list[int]]: The dense integer matrix parsed from the input lines.
    """
    (dense_int_matrix,) = SectionParser.for_today().add_dense_int_matrix()
    return dense_int_matrix


# ==============================================================================
# Checks for --test command line argument


def is_test() -> bool:
    if "test" in sys.argv:
        sys.argv.remove("test")
        return True
    return False


# ==============================================================================
# Timing code runtime


class Timer(AbstractContextManager["Timer"]):
    """Used to time days.

    Usage like:

        with aoc.Timer() as timer:
            part1()
            timer.mark()
            part2()

    It will automatically print a timed table. The initializer can get a custom
    day name if you feel like it. If you don't call mark it will be timed as one
    piece. I prefer to use it as

        import aoc

        def main(timer: aoc.Timer) -> None:
            # part 1 code
            timer.mark()
            # part 2 code


        if __name__ == "__main__":
            with aoc.Timer() as timer:
                main(timer)

    Mark can be used with a title too: mark("Fetching") to label the previous
    section. The ones which you do not provide a title for will be labeled
    "Part 1", "Part 2" and "Postprocessing" in order. The ones after will not
    receive a label.
    """

    times: list[int]
    sections: list[str]
    remaining_labels: list[str]
    finished: bool = False
    silent: bool = False

    day: str = ""

    # classvariable
    shared: Timer | None = None

    def __init__(self, day: Any | None = None, silent: bool = False):
        self.day = str(day) if day is not None else str(guess_day_from_filename())
        self.remaining_labels = ["Part 1", "Part 2", "Postprocessing"]
        self.times = []
        self.sections = []
        self.finished = False
        self.silent = silent
        Timer.shared = self

    def next_label(self) -> str:
        """Get the next automatically computed label

        Returns:
            str: The next free one of ["Part 1", "Part 2", "Postprocessing"].
                Otherwise just ""
        """
        return self.remaining_labels.pop(0) if self.remaining_labels else ""

    def __enter__(self) -> Timer:
        self.times = [time.perf_counter_ns()]
        return self

    def mark(self, name: str | None = None) -> None:
        """Mark the end current part or section.

        Args:
            name (str, optional): The name of the section. Autolabeled usually.
        """
        self.times.append(time.perf_counter_ns())
        self.sections.append(name or self.next_label())

    def last_mark(self, name: str | None = None) -> None:
        """Mark the end current part or section. Don't start a sequence after.

        Args:
            name (str, optional): The name of the section. Autolabeled usually.
        """
        self.mark(name)
        self.finished = True

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if not self.finished:
            self.times.append(time.perf_counter_ns())
            self.sections.append(self.next_label())

        if self.silent or exception_type is not None:
            return

        self.times_ms = [float(t) / 1_000_000.0 for t in self.times]

        label_length = max(len(label) for label in self.sections)
        last_col_length = len(f"{self.times_ms[-1] - self.times_ms[0]:.03f}") + 3

        def separator(character: str, continuous: bool = True) -> str:
            return (
                (character * label_length)
                + (character if continuous else " ") * 4
                + (character * last_col_length)
            )

        toprule = separator("━")
        midrule = separator("─")
        bottomrule = toprule

        print(toprule)
        print(f"{'Day'.ljust(label_length)}    {self.day.rjust(last_col_length)}")
        print(midrule)
        if len(self.times_ms) > 2:
            for (time_a, time_b), label in zip(pairwise(self.times_ms), self.sections):
                print(
                    label.ljust(label_length)
                    + "    "
                    + f"{time_b - time_a:.03f} ms".rjust(last_col_length)
                )
            print(midrule)
        print(
            "Total".ljust(label_length)
            + "    "
            + f"{self.times_ms[-1] - self.times_ms[0]:.03f} ms".rjust(last_col_length)
        )

        print(bottomrule)


def mark(name: str | None = None) -> None:
    """Mark the end current part or section in the default timer.

    Args:
        name (str, optional): The name of the section. Autolabeled usually.
    """
    timer = Timer.shared
    assert timer is not None, "timer must be set to be marked!"
    timer.mark(name)


def last_mark(name: str | None = None) -> None:
    """Mark the end current part or section in the default timer. Don't start a
    sequence after.

    Args:
        name (str, optional): The name of the section. Autolabeled usually.
    """
    timer = Timer.shared
    assert timer is not None, "timer must be set to be marked!"
    timer.last_mark(name)
