"""The contract between Tin Trunk and one chat app. docs/add-an-importer.md explains it."""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from tintrunk.export import Export


@dataclass(frozen=True, slots=True)
class Message:
    chat: str
    sender: str
    sent_at: datetime  # without a time zone if the export does not say it
    body: str
    source_id: str | None = None  # the app's own ID, unique in the whole app
    reply_to: str | None = None  # the source_id of another message
    attachment: str | None = None  # path inside the export


class Importer(Protocol):
    name: str

    def detect(self, export: Export) -> bool:
        """Say if this export comes from the app. Look at the file names first."""
        ...

    def read(self, export: Export) -> Iterator[Message]:
        """Yield one message at a time. Never build a full list."""
        ...
