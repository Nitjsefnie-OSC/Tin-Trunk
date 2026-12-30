"""Reads a JSON file that can be larger than the memory, one value at a time."""

import json
import re
from collections.abc import Iterator
from io import TextIOWrapper
from typing import IO, Any

from tintrunk.errors import TinTrunkError
from tintrunk.export import Export

SPACE = re.compile(r"[ \t\r\n]*")
CHUNK = 1 << 16
MAX_VALUE = 4 << 20  # characters of one message


class JsonReader:
    """Walks through a JSON file and keeps only a small part of it in memory."""

    def __init__(self, file: IO[bytes], export: Export) -> None:
        self._file = TextIOWrapper(file, encoding="utf-8-sig", errors="replace")
        self._export = export
        self._decode = json.JSONDecoder().raw_decode
        self._text, self._at, self._end = "", 0, False

    def keys(self) -> Iterator[str]:
        """Each key of an object. The caller must read or skip the value before the next key."""
        for _ in self._each("{", "}"):
            key = self.value()
            self._take(":")
            yield key

    def items(self) -> Iterator[None]:
        """One step for each item of a list. The caller must read or skip the item."""
        return self._each("[", "]")

    def value(self) -> Any:
        """The next value as a whole."""
        self._peek()
        while True:
            try:
                value, end = self._decode(self._text, self._at)
                if end < len(self._text) or self._end:  # else a number can go on
                    self._at = end
                    return value
            except json.JSONDecodeError:
                if self._end:
                    raise self._error() from None
            if len(self._text) - self._at > MAX_VALUE:
                raise self._error()
            self._more()

    def skip(self) -> None:
        """Leave out the next value. It can be larger than the memory."""
        first = self._peek()
        if first == "{":
            for _ in self.keys():
                self.skip()
        elif first == "[":
            for _ in self.items():
                self.skip()
        else:
            self.value()

    def is_next(self, char: str) -> bool:
        """Whether the next value starts with this character."""
        return self._peek() == char

    def end(self) -> None:
        """Check that nothing comes after the last value."""
        if self._peek():
            raise self._error()

    def _each(self, first: str, last: str) -> Iterator[None]:
        self._take(first)
        if self._peek() == last:
            self._take(last)
            return
        while True:
            yield
            if self._peek() == last:
                self._take(last)
                return
            self._take(",")

    def _take(self, char: str) -> None:
        if self._peek() != char:
            raise self._error()
        self._at += 1

    def _peek(self) -> str:
        """The next character that is not a space, or nothing at the end of the file."""
        while True:
            match = SPACE.match(self._text, self._at)
            self._at = match.end() if match else self._at
            if self._at < len(self._text) or self._end:
                return self._text[self._at : self._at + 1]
            self._more()

    def _more(self) -> None:
        new = self._file.read(CHUNK)
        self._end = not new
        self._text, self._at = self._text[self._at :] + new, 0

    def _error(self) -> TinTrunkError:
        return self._export.error("the file is not complete or is not valid JSON")
