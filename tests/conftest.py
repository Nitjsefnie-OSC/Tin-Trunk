import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest
import trunkgen

from tintrunk import pipeline, store


@pytest.fixture
def con(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    """An empty database."""
    con = store.connect(tmp_path / "home")
    yield con
    con.close()


@pytest.fixture
def filled(con: sqlite3.Connection, tmp_path: Path) -> sqlite3.Connection:
    """A database with the fake chat of trunkgen."""
    export = tmp_path / "export.zip"
    export.write_bytes(trunkgen.zipped(trunkgen.whatsapp("Asha", trunkgen.CHAT)))
    pipeline.add(con, export)
    return con
