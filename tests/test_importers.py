"""One test for each importer: the fake chat goes in, and the same messages come out."""

from datetime import UTC
from pathlib import Path

import pytest
import trunkgen

from tintrunk.errors import TinTrunkError
from tintrunk.export import Export
from tintrunk.importers import IMPORTERS, Message


def read(tmp_path: Path, name: str, files: dict[str, bytes]) -> tuple[str, list[Message]]:
    path = tmp_path / name
    path.write_bytes(trunkgen.zipped(files))
    with Export(path) as export:
        found = [i for i in IMPORTERS if i.detect(export)]
        assert len(found) == 1, "exactly one importer must know the export"
        return found[0].name, list(found[0].read(export))


def texts(messages: list[Message]) -> list[tuple[str, str]]:
    return [(m.sender, m.body) for m in messages]


EXPECTED = [(sender, text) for _, sender, text in trunkgen.CHAT]


def test_whatsapp_android(tmp_path: Path) -> None:
    name, got = read(tmp_path, "x.zip", trunkgen.whatsapp("Asha", trunkgen.CHAT))
    assert (name, got[0].chat, texts(got)) == ("whatsapp", "Asha", EXPECTED)
    assert got[0].sent_at == trunkgen.START.replace(tzinfo=None)


def test_whatsapp_iphone(tmp_path: Path) -> None:
    files = trunkgen.whatsapp_iphone(trunkgen.CHAT)
    name, got = read(tmp_path, "WhatsApp Chat - Family (1).zip", files)
    assert (name, got[0].chat, texts(got)) == ("whatsapp", "Family", EXPECTED)


def test_whatsapp_attachment(tmp_path: Path) -> None:
    lines = [(trunkgen.START, "Asha", "IMG-1.jpg (file attached)")]
    assert read(tmp_path, "x.zip", trunkgen.whatsapp("A", lines))[1][0].attachment == "IMG-1.jpg"


@pytest.mark.parametrize("line", ["14.03.25, 21:05 - Asha: SECRET", "03/14/25, 21:05 - A: SECRET"])
def test_whatsapp_unknown_date(tmp_path: Path, line: str) -> None:
    with pytest.raises(TinTrunkError, match="line 1: ") as error:
        read(tmp_path, "x.zip", {"WhatsApp Chat with A.txt": line.encode()})
    assert "SECRET" not in str(error.value)


def test_instagram(tmp_path: Path) -> None:
    name, got = read(tmp_path, "x.zip", trunkgen.instagram("Asha 🌻", trunkgen.CHAT))
    assert (name, got[0].chat, texts(got[::-1])) == ("instagram", "Asha 🌻", EXPECTED)
    assert got[-1].sent_at == trunkgen.START.astimezone(UTC)
