"""Language folding: many spellings of a word get the same search key."""

import re
import unicodedata

from tintrunk.folding.base import Language
from tintrunk.folding.hindi import HINDI
from tintrunk.folding.kannada import KANNADA

LANGUAGES: list[Language] = [HINDI, KANNADA]

# \w does not match the vowel signs of Indian scripts, so the pattern names them.
_MARKS = "".join(chr(c) for c in range(0x300, 0xE00) if unicodedata.category(chr(c))[0] == "M")
_WORD = re.compile(rf"(?:[^\W_]|[{_MARKS}])+")


def words(text: str) -> list[str]:
    """The words of a text in lower case."""
    text = unicodedata.normalize("NFC", text).lower()
    return _WORD.findall(text.replace("\u200c", "").replace("\u200d", ""))


def fold_word(word: str) -> set[str]:
    """The search keys of one word. It has more than one if two languages have different rules."""
    if word.isascii():
        # Nobody marks the language of a word in English letters, so every language gives a key.
        return {lang.key(word) for lang in LANGUAGES} if word.isalpha() else {word}
    return {lang.key(lang.romanise(word)) for lang in LANGUAGES if lang.owns(word)} or {word}


def fold(text: str) -> str:
    """All search keys of a text, for the index."""
    return " ".join(key for word in words(text) for key in sorted(fold_word(word)))


def spelling(word: str) -> str:
    """The word in English letters, to compare two spellings."""
    if not word.isascii():
        for lang in LANGUAGES:
            if lang.owns(word):
                return lang.romanise(word)
    return word
