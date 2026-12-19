"""Niveau 2 avec reranking et une seule reformulation si la recherche est insuffisante."""
from functools import lru_cache

from .niveau2 import agent
from .rerank import reclasser
from .search import rechercher

# Questions de développement rédigées pour la calibration, avec disponibilité dans le SRD.
CALIBRATION = (
    ("How heavy is a merchant's scale?", True),
    ("How much ginger can I buy for one gold piece?", True),
    ("What is the carrying capacity of a camel?", True),
    ("What is the baggage allowance of the Abidjan sky tram?", False),
    ("Who won the annual Moonbridge pie contest?", False),
)


def _classer(question, requete):
    return reclasser(question, rechercher(requete, k=20), k=5)


@lru_cache(maxsize=1)
def calibration():
    """Seuil maximisant l'exactitude sur les cinq exemples, hors chronométrage du LLM."""
    scores = [(_classer(q, q)[0]["score_rerank"], attendu) for q, attendu in CALIBRATION]
    valeurs = sorted({s for s, _ in scores})
    candidats = [(a + b) / 2 for a, b in zip(valeurs, valeurs[1:])]
    candidats.extend([valeurs[0], valeurs[-1] + 0.0001])
    seuil = max(candidats, key=lambda t: sum((s >= t) == attendu for s, attendu in scores))
    return seuil, scores


def _recherche(question, appeler):
    seuil, _ = calibration()
    passages = _classer(question, question)
    if passages and passages[0]["score_rerank"] >= seuil:
        return passages, True
    requete = appeler("Rewrite the following as a short English SRD search query. Preserve "
                      "the entities and constraints. Output only the query.\n" + question)
    # La nouvelle requête retrouve des candidats ; la question initiale juge leur pertinence.
    passages = _classer(question, requete)
    return passages, bool(passages and passages[0]["score_rerank"] >= seuil)


def repondre(question):
    return agent(question, recherche=_recherche)
