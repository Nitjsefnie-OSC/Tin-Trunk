"""Hinglish words in English letters.

A pair that fails is useful. Mark it like this, with a short reason:

    pytest.param("mein", "main", marks=pytest.mark.xfail(reason="ei and ai are different")),
"""

import pytest
from pairs import report, same_key

MATCH = [
    ("milte", "milthe"),
    ("kal", "kaal"),
    ("hain", "hai"),
    ("kya", "kyaa"),
    ("theek", "thik"),
    ("accha", "acha"),
    ("accha", "achha"),
    ("nahi", "nahin"),
    ("nahi", "nahee"),
    ("phir", "fir"),
    ("zindagi", "jindagi"),
    ("wapas", "vapas"),
    ("khoon", "khun"),
    ("sambandh", "sanbandh"),
    pytest.param("mein", "main", marks=pytest.mark.xfail(reason="ei and ai are different")),
]

# These words are different. Their key can be the same, because search ranks the exact word first.
DIFFERENT = [
    ("kal", "kala"),
    ("kam", "kaam"),
    ("ghar", "gar"),
    ("bat", "baat"),
    ("dal", "daal"),
    ("man", "maan"),
    ("kar", "car"),
    ("din", "dil"),
    ("ghar", "gaon"),
]
MOST_JOINED = 6  # explain in the pull request why this number must grow


@pytest.mark.parametrize(("a", "b"), MATCH)
def test_match(a: str, b: str) -> None:
    assert same_key(a, b)


def test_different() -> None:
    report("hinglish", DIFFERENT)
    assert sum(same_key(*pair) for pair in DIFFERENT) <= MOST_JOINED
