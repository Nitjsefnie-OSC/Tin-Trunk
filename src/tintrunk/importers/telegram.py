"""Telegram: the file result.json from "Export chat history" or "Export Telegram data".

Written from public descriptions of the format, not from a new export (28 December 2026).
An export of one chat is one object with "messages". An export of all chats has a list of such
objects. The file can be larger than the memory, so it is read one message at a time.
"""

import json
import re
from collections.abc import Iterator
from datetime import UTC, datetime
from io import TextIOWrapper
from typing import IO, Any

from tintrunk.errors import TinTrunkError
from tintrunk.export import Export
from tintrunk.importers.base import Message

# One chat starts with name, type and id. Saved Messages has no name. All chats start with "about".
START = re.compile(
    rb'\s*\{\s*(?:"about"\s*:'
    rb'|(?:"name"\s*:\s*(?:null|"(?:[^"\\]|\\.)*")\s*,\s*)?"type"\s*:\s*"\w+"\s*,\s*"id"\s*:)'
)
SPACE = re.compile(r"[ \t\r\n]*")
CHUNK = 1 << 16
MAX_VALUE = 4 << 20  # characters of one message


class Telegram:
    name = "telegram"

    def detect(self, export: Export) -> bool:
        return any(_is_telegram(export, n) for n in _files(export))

    def read(self, export: Export) -> Iterator[Message]:
        known = set(export.names())
        for name in _files(export):
            if _is_telegram(export, name):
                with export.open(name) as file:
                    folder = name.removesuffix("result.json")
                    yield from _chats(_Json(file, export), export, folder, known)


def _files(export: Export) -> list[str]:
    """Only the highest folder counts, because a file in a chat can have the same name."""
    found = [n for n in export.names() if n.rsplit("/", 1)[-1] == "result.json"]
    top = min((n.count("/") for n in found), default=0)
    return [n for n in found if n.count("/") == top]


def _is_telegram(export: Export, name: str) -> bool:
    with export.open(name) as file:
        return START.match(file.read(4096)) is not None


def _chats(data: "_Json", export: Export, folder: str, known: set[str]) -> Iterator[Message]:
    """The messages of one chat, or of each chat in an export of all chats."""
    chat: dict[str, Any] = {}
    for key in data.keys():
        if key in ("name", "type", "id"):
            chat[key] = data.value()
        elif key == "messages":
            # Saved Messages has no name, and a deleted account has the name null.
            title = chat.get("name", chat["type"].replace("_", " ").title()) or str(chat["id"])
            for _ in data.items():
                if message := _message(data.value(), title, chat["id"], export, folder, known):
                    yield message
        elif key in ("chats", "left_chats"):
            for part in data.keys():
                if part == "list":
                    for _ in data.items():
                        yield from _chats(data, export, folder, known)
                else:
                    data.skip()
        else:
            data.skip()


def _message(
    m: dict[str, Any], title: str, chat_id: int, export: Export, folder: str, known: set[str]
) -> Message | None:
    if m["type"] == "service":
        export.skipped["service messages"] += 1  # for example "Asha joined the group"
        return None
    body = _text(m.get("text"))
    # Without the file, the export has a sentence such as "(File not included...)" here.
    path = f"{folder}{m.get('file') or m.get('photo')}"
    attachment = path if path in known else None
    if not body and not attachment:
        export.skipped["messages without text"] += 1
        return None
    if "date_unixtime" in m:
        sent_at = datetime.fromtimestamp(int(m["date_unixtime"]), UTC)
    else:
        sent_at = datetime.fromisoformat(m["date"])  # an old export has only the local time
    reply = m.get("reply_to_message_id")
    if "reply_to_peer_id" in m:
        reply = None  # it answers a message in another chat
    return Message(
        chat=title,
        sender=m.get("from") or m.get("from_id") or title,
        sent_at=sent_at,
        body=body,
        source_id=f"{chat_id}/{m['id']}",
        reply_to=f"{chat_id}/{reply}" if reply else None,
        attachment=attachment,
    )


def _text(value: Any) -> str:
    """A text with links or bold parts is a list. Each part is a text or an object with a text."""
    if isinstance(value, list):
        return "".join(map(_text, value))
    if isinstance(value, dict):
        return _text(value.get("text"))
    return value if isinstance(value, str) else ""


class _Json:
    """Walks through a JSON file and keeps only a small part of it in memory."""

    def __init__(self, file: IO[bytes], export: Export) -> None:
        self._file = TextIOWrapper(file, encoding="utf-8", errors="replace")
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
