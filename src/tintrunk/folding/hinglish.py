"""The search key for words in English letters. Each rule joins spellings that people mix."""

import re

RULES = [
    (re.compile(pattern), new)
    for pattern, new in [
        (r"w", "v"),  # wapas, vapas
        (r"z", "j"),  # zindagi, jindagi
        (r"q", "k"),
        (r"ee", "i"),  # theek, thik
        (r"oo", "u"),  # khoon, khun
        (r"ph", "f"),  # phir, fir
        (r"c+h+(?:c*h*)*", "c"),  # accha, achha, acha
        (r"([kgjtdb])h", r"\1"),  # milthe, milte
        (r"n([pbf])", r"m\1"),  # sanbandh, sambandh
        (r"(.)\1+", r"\1"),  # double letters
        (r"(?<=...)n$", ""),  # nahin, nahi
        (r"(?<=.)a(?![iu])", ""),  # kaal, kal
    ]
]


def key(word: str) -> str:
    """One key for many spellings. It also joins some different words, so search ranks them."""
    for pattern, new in RULES:
        word = pattern.sub(new, word)
    return word
