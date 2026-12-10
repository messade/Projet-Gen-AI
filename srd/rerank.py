"""Reranking par cross-encoder, pour l'extension 3a (CRAG simplifié).

    from srd.rerank import reclasser
    passages = rechercher(question, k=20)
    passages = reclasser(question, passages, k=5)
    meilleur = passages[0]["score_rerank"]   # à comparer au seuil de 3a

Modèle : ms-marco-MiniLM-L-6-v2 (via fastembed, sur CPU). Le score est un logit :
plus il est haut, plus le passage répond à la question. Le seuil de 3a se fixe sur
5 cas de calibration (rôle C), pas ici.
"""

from functools import lru_cache

MODEL_NAME = "Xenova/ms-marco-MiniLM-L-6-v2"


@lru_cache(maxsize=1)
def _model():
    from fastembed.rerank.cross_encoder import TextCrossEncoder

    return TextCrossEncoder(MODEL_NAME)


def reclasser(question: str, passages: list[dict], k: int = 5) -> list[dict]:
    """Reclasse les passages par score du cross-encoder, garde les k meilleurs, renumérote."""
    if not passages:
        return []
    scores = list(_model().rerank(question, [p["texte"] for p in passages]))
    classes = sorted(zip(passages, scores), key=lambda x: -x[1])[:k]
    return [
        {**p, "numero": n, "score_rerank": round(float(s), 4)}
        for n, (p, s) in enumerate(classes, start=1)
    ]
