"""Fusion RRF (Reciprocal Rank Fusion), écrite sans framework.

Chaque document reçoit la somme de 1 / (k + rang) sur toutes les listes où il apparaît
(rang à partir de 1). k = 60 est la valeur de l'article d'origine (Cormack et al., 2009).
"""


def rrf(rankings: list[list[int]], k: int = 60) -> list[tuple[int, float]]:
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            scores[doc] = scores.get(doc, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: -x[1])
