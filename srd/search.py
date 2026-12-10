"""Point d'entrée de la recherche (niveau 1), et outil de recherche de l'agent (niveau 2).

    from srd.search import rechercher
    passages = rechercher("What is the range of Fireball?", k=5)

Chaque passage renvoyé est un dict :
    numero          1, 2, ... (pour les citations [n] dans la réponse)
    id              ex. "Fireball#000"
    fichier         ex. "Fireball.md"
    section         ex. "Fireball" ou "Surprise"
    chemin_section  ex. "Combat Step by Step > Surprise"
    texte           le texte du passage (précédé de son titre)
    score           score de la méthode utilisée

Modes : "hybride" (BM25 + dense fusionnés par RRF, par défaut), "bm25", "dense".
"""

from functools import lru_cache

from .bm25 import BM25
from .corpus import load_passages
from .fusion import rrf

CANDIDATS = 50  # nombre de résultats de chaque méthode avant fusion

# Poids du titre dans BM25 : la ligne de titre (ex. "Fireball") est indexée 3 fois.
# Sans ce poids, "range of Fireball" remonte Necklace of Fireballs avant Fireball.md.
# Réglé sur les questions de développement (scripts/dev_recherche.py), pas sur le jeu de test.
POIDS_TITRE = 3


def _texte_bm25(passage: dict) -> str:
    titre = passage["texte"].split("\n", 1)[0]
    return (titre + "\n") * (POIDS_TITRE - 1) + passage["texte"]


@lru_cache(maxsize=1)
def _index():
    passages = load_passages()
    return passages, BM25([_texte_bm25(p) for p in passages])


@lru_cache(maxsize=1)
def _dense():
    from .dense import DenseIndex

    passages, _ = _index()
    return DenseIndex([p["texte"] for p in passages])


def _classement(question: str, mode: str, n: int) -> list[tuple[int, float]]:
    _, bm25 = _index()
    if mode == "bm25":
        return bm25.search(question, n)
    if mode == "dense":
        return _dense().search(question, n)
    if mode == "hybride":
        listes = [
            [i for i, _ in bm25.search(question, CANDIDATS)],
            [i for i, _ in _dense().search(question, CANDIDATS)],
        ]
        return rrf(listes)[:n]
    raise ValueError(f"mode inconnu : {mode!r} (attendu : hybride, bm25 ou dense)")


def rechercher(question: str, k: int = 5, mode: str = "hybride") -> list[dict]:
    """Renvoie les k passages les plus pertinents pour la question, numérotés à partir de 1."""
    passages, _ = _index()
    resultats = []
    for numero, (i, score) in enumerate(_classement(question, mode, k), start=1):
        p = passages[i]
        resultats.append({
            "numero": numero,
            "id": p["id"],
            "fichier": p["fichier"],
            "section": p["section"],
            "chemin_section": p["chemin_section"],
            "texte": p["texte"],
            "score": round(score, 4),
        })
    return resultats


if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) or "What is the range of Fireball?"
    for mode in ("bm25", "dense", "hybride"):
        print(f"\n=== {mode}")
        for r in rechercher(q, k=5, mode=mode):
            print(f"[{r['numero']}] {r['fichier']} > {r['chemin_section']}  ({r['score']})")
