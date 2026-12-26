"""Helpers for the test lists of a language."""

from tintrunk.folding import fold_word


def same_key(a: str, b: str) -> bool:
    return bool(fold_word(a) & fold_word(b))


def report(language: str, pairs: list[tuple[str, str]]) -> None:
    """Print how many pairs of different words get the same key. Run pytest -s to see it."""
    joined = [pair for pair in pairs if same_key(*pair)]
    print(f"\n{language}: {len(joined)} of {len(pairs)} different pairs are joined: {joined}")
