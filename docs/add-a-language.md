# Add a language

People write the same word in many ways: `milte`, `milthe`, `मिलते`. Tin Trunk turns each of them into one **search key**, so one search finds them all. This is called folding.

You need to read and write the language. You need very little Python.

## How a key is made

1. A table changes each letter of the script into English letters. `मिलते` becomes `milate`.
2. A list of rules joins spellings that people mix. `milate`, `milte` and `milthe` all become `milte`.

The rules are in [`hinglish.py`](../src/tintrunk/folding/hinglish.py). All languages share them. You write the table.

The key also joins some different words, such as `kam` (less) and `kaam` (work). This is expected. Search shows the exact word first and the others under "Other spellings".

## 1. Write the table

This example starts Gujarati with a few letters. Create `src/tintrunk/folding/gujarati.py`:

```python
"""Gujarati."""

from tintrunk.folding.base import Language

GUJARATI = Language(
    name="gujarati",
    consonants={"ક": "k", "છ": "chh", "મ": "m", "ત": "t", "ર": "r", "સ": "s", "ન": "n"},
    vowels={"અ": "a", "આ": "a", "એ": "e"},
    signs={"ા": "a", "ે": "e", "ો": "o", "ી": "i", "ં": "n"},
    virama="્",
)
```

| Part | What it is |
| --- | --- |
| `consonants` | A letter such as ક. Write `k`, not `ka`. The code adds the `a` when no vowel sign follows. |
| `vowels` | A vowel at the start of a word |
| `signs` | A vowel sign after a consonant |
| `virama` | The sign that removes the `a` from a consonant |

Put in **all** letters of the script. If a word has a letter that the table does not have, the word gets no key in English letters. If your script has a nasal sign such as ં, also add it to `NASAL` in [`base.py`](../src/tintrunk/folding/base.py).

For a language that shares a script with another one, start from its table:

```text
consonants={**HINDI.consonants, "ळ": "l"},
```

## 2. Add it to the list

In `src/tintrunk/folding/__init__.py`:

```python
from tintrunk.folding.gujarati import GUJARATI
```

```python
LANGUAGES: list[Language] = [HINDI, KANNADA, GUJARATI]
```

## 3. Write the test lists

Create `tests/folding/test_gujarati.py`:

```python
import pytest
from pairs import report, same_key

MATCH = [
    ("કેમ", "kem"),
    ("છો", "chho"),
    ("છો", "cho"),
    ("સારા", "saara"),
]
DIFFERENT = [("કેમ", "kam"), ("મા", "મારા")]
MOST_JOINED = 0


@pytest.mark.parametrize(("a", "b"), MATCH)
def test_match(a: str, b: str) -> None:
    assert same_key(a, b)


def test_different() -> None:
    report("gujarati", DIFFERENT)
    assert sum(same_key(*pair) for pair in DIFFERENT) <= MOST_JOINED
```

- `MATCH` has the same word in two spellings. Use words from normal chats, but do not copy a sentence from a real person.
- `DIFFERENT` has two words with different meanings. `MOST_JOINED` is the number of them that get the same key today. It does not have to be 0.

Run the tests:

```sh
pytest -s tests/folding
```

`-s` shows how many different pairs are joined. If a pair in `MATCH` fails and you cannot fix it, keep it and mark it as an expected failure. `test_hinglish.py` shows how.

## 4. If the shared rules do not fit

In some languages, one letter has more than one sound. For example, the Tamil letter க is `k` in one word and `g` in another. Do not change `hinglish.py` for this, because that changes the results of every language. Give your language its own `key` function:

```python
def key(word: str) -> str:
    return hinglish.key(word).replace("g", "k")


TAMIL = Language(..., key=key)
```

A word in English letters then gets one more key, and the keys of the other languages stay the same.

## 5. Try a search

```sh
python tools/trunkgen.py samples
tintrunk --home samples/home add "samples/WhatsApp Chat with Asha.zip"
tintrunk --home samples/home find "beku"
```

Tin Trunk writes the keys at import. After you change a rule or a table, delete the folder `samples/home` and import again.
