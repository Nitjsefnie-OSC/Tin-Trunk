import pytest
from pairs import report, same_key

MATCH = [
    ("ಬೇಕು", "beku"),
    ("ಇಲ್ಲ", "illa"),
    ("ಇಲ್ಲ", "ila"),
    ("ಮಾಡು", "maadu"),
    ("ಮಾಡು", "madu"),
    ("ಹೇಗೆ", "hege"),
    ("ಯಾಕೆ", "yaake"),
    ("ಊಟ", "oota"),
    ("ಊಟ", "uta"),
    ("ನಾಳೆ", "naale"),
    ("ಸರಿ", "sari"),
    ("ಹೋಗು", "hogu"),
    ("ಎಲ್ಲಿ", "elli"),
    ("ಚೆನ್ನಾಗಿ", "chennagi"),
    ("ಗೊತ್ತು", "gottu"),
    ("ಗೊತ್ತು", "gotthu"),
]
DIFFERENT = [
    ("ಬೇಕು", "beda"),
    ("ಕಾಲು", "kallu"),
    ("ಊಟ", "aata"),
    ("ಹಾಲು", "haalina"),
    ("ಮನೆ", "mana"),
]
MOST_JOINED = 1


@pytest.mark.parametrize(("a", "b"), MATCH)
def test_match(a: str, b: str) -> None:
    assert same_key(a, b)


def test_different() -> None:
    report("kannada", DIFFERENT)
    assert sum(same_key(*pair) for pair in DIFFERENT) <= MOST_JOINED
