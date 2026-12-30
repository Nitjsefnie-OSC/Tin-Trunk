"""WhatsApp: the text file from "Export chat".

Written from public descriptions of the format, not from a new export (26 December 2026).
Supported lines, day first:

    14/03/25, 9:05 pm - Asha: hello        Android
    [14/03/25, 9:05:33 PM] Asha: hello     iPhone
"""

import re
from collections.abc import Iterator
from datetime import datetime

from tintrunk.export import Export
from tintrunk.importers.base import Message

# WhatsApp puts invisible direction marks before some lines, and \s also matches its narrow space.
LINE = re.compile(
    r"[\u200e\u200f]*\[?(\d{1,2})/(\d{1,2})/(\d{4}|\d{2}), (\d{1,2}):(\d{2})(?::(\d{2}))?"
    r"(?:\s?([AaPp])\.?[Mm]\.?)?(?:\]| -) (.*)"
)
# A name in quote signs, as in: Asha changed the group name to "Trip: Goa". The length limit keeps
# a line of many quote signs fast. A straight sign after a letter or a digit opens nothing: 5" Pete
QUOTED = r"(?<!\w)([\"”]).{1,200}?\2(?!\w)|“.{1,200}?”|„.{1,200}?[“”]|«.{1,200}?»|「.{1,200}?」"
# The sender ends at the first colon outside of such a name. A system line has no such colon.
SENDER = re.compile(rf"((?>{QUOTED}|.)*?): (.*)")
ATTACHED = re.compile(r"\u200e?(?:<attached: (.+?)>|(.+?) \(file attached\))")


class WhatsApp:
    name = "whatsapp"

    def detect(self, export: Export) -> bool:
        return any(_is_chat(n) for n in export.names())

    def read(self, export: Export) -> Iterator[Message]:
        for name in filter(_is_chat, export.names()):
            chat = _chat_name(name, export.name)
            message: Message | None = None
            more: list[str] = []
            for number, line in export.lines(name):
                match = LINE.match(line)
                if not match:
                    if number == 1:
                        raise export.error("this date format is not supported yet")
                    more.append(line)  # one message can use many lines
                    continue
                if message:
                    yield _finish(message, more)
                message, more = None, []
                if said := SENDER.match(match[8]):
                    sender = said[1].strip("\u200e\u200f")
                    message = Message(chat, sender, _time(match, export), said[3])
                else:
                    export.skipped["system messages"] += 1  # for example "Asha joined"
            if message:
                yield _finish(message, more)


def _is_chat(name: str) -> bool:
    file = name.rsplit("/", 1)[-1]
    return file == "_chat.txt" or (file.startswith("WhatsApp Chat") and file.endswith(".txt"))


def _chat_name(name: str, export_name: str) -> str:
    """Android names the text file after the chat. The iPhone names only the ZIP after it."""
    file = name.rsplit("/", 1)[-1]
    if file == "_chat.txt":
        file = export_name
    file = re.sub(r"\.(txt|zip)$", "", file)
    file = re.sub(r" \(\d+\)$", "", file)  # a browser adds (1) to a second download
    return re.sub(r"^WhatsApp Chat (with|-) ", "", file)


def _time(match: re.Match[str], export: Export) -> datetime:
    day, month, year, hour, minute = (int(match[i]) for i in range(1, 6))
    if match[7]:
        hour = hour % 12 + (12 if match[7] in "Pp" else 0)
    try:
        return datetime(
            year if year > 99 else 2000 + year, month, day, hour, minute, int(match[6] or 0)
        )
    except ValueError:
        raise export.error("the date is not valid with the day first") from None


def _finish(message: Message, more: list[str]) -> Message:
    body = "\n".join([message.body, *more])
    attached = ATTACHED.match(body)
    return Message(
        message.chat,
        message.sender,
        message.sent_at,
        body,
        attachment=(attached[1] or attached[2]) if attached else None,
    )
