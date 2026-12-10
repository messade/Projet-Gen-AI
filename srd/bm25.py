"""BM25 (Okapi) écrit sans framework : le composant « sans framework » exigé par le sujet.

score(q, d) = somme sur les termes t de q de
    idf(t) * tf(t, d) * (k1 + 1) / (tf(t, d) + k1 * (1 - b + b * |d| / longueur_moyenne))
avec idf(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5)).
"""

import math
import re
from collections import Counter

# Mots vides anglais (le corpus et les questions du jeu de test sont en anglais).
STOPWORDS = set("""
a an and are as at be but by can do does for from has have how i if in into is it its
me my of on or so than that the their them then there these they this to was what when
where which who will with you your yours we our us
""".split())

_TOKEN = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Minuscules, mots et nombres, sans mots vides ; pluriel simple retiré ("spells" -> "spell")."""
    tokens = []
    for tok in _TOKEN.findall(text.lower()):
        if tok in STOPWORDS:
            continue
        if len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss"):
            tok = tok[:-1]
        tokens.append(tok)
    return tokens


class BM25:
    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.doc_tfs = [Counter(tokenize(d)) for d in documents]
        self.doc_lens = [sum(tf.values()) for tf in self.doc_tfs]
        self.n_docs = len(documents)
        self.avg_len = sum(self.doc_lens) / self.n_docs
        df = Counter()
        for tf in self.doc_tfs:
            df.update(tf.keys())
        self.idf = {t: math.log(1 + (self.n_docs - n + 0.5) / (n + 0.5)) for t, n in df.items()}
        # Index inversé : terme -> documents qui le contiennent (évite de parcourir tout le corpus).
        self.postings: dict[str, list[int]] = {}
        for i, tf in enumerate(self.doc_tfs):
            for t in tf:
                self.postings.setdefault(t, []).append(i)

    def scores(self, query: str) -> dict[int, float]:
        out: dict[int, float] = {}
        for t in set(tokenize(query)):
            if t not in self.idf:
                continue
            idf = self.idf[t]
            for i in self.postings[t]:
                tf = self.doc_tfs[i][t]
                norm = tf + self.k1 * (1 - self.b + self.b * self.doc_lens[i] / self.avg_len)
                out[i] = out.get(i, 0.0) + idf * tf * (self.k1 + 1) / norm
        return out

    def search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        """Renvoie les k meilleurs (indice du document, score), du meilleur au moins bon."""
        s = self.scores(query)
        return sorted(s.items(), key=lambda x: -x[1])[:k]
