"""Telegram: the file result.json from "Export chat history" or "Export Telegram data".

Written from public descriptions of the format, not from a new export (28 December 2026).
An export of one chat is one object with "messages". An export of all chats has a list of such
objects. The file can be larger than the memory, so it is read one message at a time.
"""

import re
from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Any

from tintrunk.export import Export
from tintrunk.importers.base import Message
from tintrunk.importers.json_reader import JsonReader

# One chat starts with name, type and id. Saved Messages has no name. All chats start with "about".
START = re.compile(
    rb'\s*\{\s*(?:"about"\s*:'
    rb'|(?:"name"\s*:\s*(?:null|"(?:[^"\\]|\\.)*")\s*,\s*)?"type"\s*:\s*"\w+"\s*,\s*"id"\s*:)'
)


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
                    yield from _chats(JsonReader(file, export), export, folder, known)


def _files(export: Export) -> list[str]:
    """Only the highest folder counts, because a file in a chat can have the same name."""
    found = [n for n in export.names() if n.rsplit("/", 1)[-1] == "result.json"]
    top = min((n.count("/") for n in found), default=0)
    return [n for n in found if n.count("/") == top]


def _is_telegram(export: Export, name: str) -> bool:
    with export.open(name) as file:
        return START.match(file.read(4096)) is not None


def _chats(data: JsonReader, export: Export, folder: str, known: set[str]) -> Iterator[Message]:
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
