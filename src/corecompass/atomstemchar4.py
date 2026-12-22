"""English long-document ranker used in AIR-Bench submission 661."""

import re
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache

from .bit_algebra import delta_bit_p2
from .compass import CoreCompass, compass_atoms

_TOKEN = re.compile("[a-z0-9]+")
_PEAK_BITS = 18  # Fixed-point precision frozen for the submitted fusion.


def _clean(text):
    joined = text.replace("-\n", "")
    return unicodedata.normalize("NFKD", joined).encode("ascii", "ignore").decode().lower()


@lru_cache(maxsize=60000)
def _root(word):
    if len(word) <= 3:
        return word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("shes", "ches", "xes", "sses")):
        word = word[:-2]
    elif word.endswith("s") and not word.endswith(("ss", "is", "us")):
        word = word[:-1]
    if len(word) > 5:
        for suffix in ("ingly", "edly", "ing", "ed"):
            if word.endswith(suffix) and len(word) - len(suffix) >= 3:
                word = word[:-len(suffix)]
                if len(word) > 3 and word[-1] == word[-2] and word[-1] in "bdgmnprt":
                    word = word[:-1]
                break
    if word.endswith("e") and len(word) > 3:
        word = word[:-1]
    return word


def _stems(text):
    return " ".join(map(_root, _TOKEN.findall(text)))


def _grams(text):
    return Counter(w[i:i+4] for w in _TOKEN.findall(text) for i in range(len(w) - 3))


def _index(ids, texts):
    model = CoreCompass()
    for key, text in zip(ids, texts):
        model.add_shell(key, text)
    model._compile()
    return model


def _weight(rarity, scale, tf):
    return (rarity * scale * tf) // (tf + 1)


def _scores(model, question, scale):
    scores = [0] * len(model._shells)
    for term in sorted(compass_atoms(question)):
        rarity = model._ib2.get(term, 0)
        if rarity > 0:
            for i in model._postings[term]:
                scores[i] += _weight(rarity, scale, model._shells[i].body_tfs[term])
    return scores


class AtomStemChar4:
    """Build once from an ordered mapping of string IDs to passages. Ties keep input order."""

    def __init__(self, corpus: dict[str, str]):
        if not corpus:
            raise ValueError("empty corpus")
        self._ids = list(corpus)
        n = len(corpus)
        self._scale = 1 << n.bit_length()
        texts = [_clean(corpus[key]) for key in self._ids]
        self._atoms = _index(self._ids, texts)
        self._morph = _index(self._ids, map(_stems, texts))
        postings = defaultdict(list)
        for i, text in enumerate(texts):
            for term, tf in _grams(text).items():
                postings[term].append((i, tf))
        for term, row in postings.items():
            rarity = delta_bit_p2(n, len(row))
            postings[term] = [(i, _weight(rarity, self._scale, tf)) for i, tf in row]
        self._char = postings

    def rank(self, question: str, k: int = 10) -> list[str]:
        """Return up to k IDs. Each distinct query term contributes once per channel."""
        if type(k) is not int or k < 0:
            raise ValueError("k must be a nonnegative integer")
        q = _clean(question)
        total = [0] * len(self._ids)
        char = total.copy()
        for term in _grams(q):
            for i, weight in self._char.get(term, ()):
                char[i] += weight
        for scores in (_scores(self._atoms, q, self._scale),
                       _scores(self._morph, _stems(q), self._scale), char):
            peak = max(scores)
            if peak:
                for i, value in enumerate(scores):
                    total[i] += (value << _PEAK_BITS) // peak
        order = sorted(range(len(total)), key=total.__getitem__, reverse=True)
        return [self._ids[i] for i in order[:k]]
