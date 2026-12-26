"""Instagram: the JSON files from "Download your information".

Written from public descriptions of the format, not from a new export (26 December 2026).
Each chat is a folder with message_1.json, message_2.json and so on.
"""

import re
from collections.abc import Iterator
from datetime import UTC, datetime

from tintrunk.export import Export
from tintrunk.importers.base import Message

FILE = re.compile(r"(?:^|/)inbox/([^/]+)/message_\d+\.json$")


class Instagram:
    name = "instagram"

    def detect(self, export: Export) -> bool:
        # Messenger uses the same file names in a folder with "facebook" in its name.
        return any(FILE.search(n) and "facebook" not in n for n in export.names())

    def read(self, export: Export) -> Iterator[Message]:
        for name in export.names():
            if not (match := FILE.search(name)):
                continue
            chat = export.json(name)  # the app starts a new file after some thousand messages
            title = fix_text(chat.get("title", "")) or match[1]
            for m in chat["messages"]:
                files = m.get("photos") or m.get("videos") or m.get("audio_files") or []
                body = fix_text(m.get("content", ""))
                if not body and not files:
                    export.skipped["messages without text"] += 1
                    continue
                yield Message(
                    chat=title,
                    sender=fix_text(m["sender_name"]),
                    sent_at=datetime.fromtimestamp(m["timestamp_ms"] / 1000, UTC),
                    body=body,
                    attachment=files[0]["uri"] if files else None,
                )


def fix_text(text: str) -> str:
    """The export writes each byte of the UTF-8 text as its own character. Join them again."""
    try:
        return text.encode("latin-1").decode("utf-8")
    except UnicodeError:
        return text  # this text is already correct
