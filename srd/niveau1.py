"""Niveau 1 (RAG) : recherche hybride, passages numérotés, citations [n], droit de dire « I don't know ».

    from srd.niveau1 import repondre
    r = repondre("What is the range of Acid Arrow?")
    r["reponse"], r["citations"], r["passages"]

En ligne de commande :
    python -m srd.niveau1 "What is the range of Acid Arrow?"
"""

import re

from .llm import chat
from .search import rechercher

K = 5  # nombre de passages donnés au LLM (le Recall@5 mesure exactement ce qu'il voit)


def construire_message(question: str, passages: list[dict]) -> str:
    blocs = "\n\n".join(f"[{p['numero']}] {p['texte']}" for p in passages)
    return f"Passages:\n\n{blocs}\n\nQuestion: {question}"


def citations(reponse: str, passages: list[dict]) -> list[dict]:
    """Passages cités dans la réponse ([n]), pour mesurer les citations correctes."""
    numeros = {int(n) for n in re.findall(r"\[(\d+)\]", reponse)}
    return [p for p in passages if p["numero"] in numeros]


def repondre(question: str, k: int = K, mode: str = "hybride") -> dict:
    passages = rechercher(question, k=k, mode=mode)
    resultat = chat(construire_message(question, passages))
    resultat["passages"] = passages
    resultat["citations"] = citations(resultat["reponse"], passages)
    resultat["abstention"] = "i don't know" in resultat["reponse"].lower()
    return resultat


if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) or "What is the range of Acid Arrow?"
    r = repondre(q)
    print("Passages :")
    for p in r["passages"]:
        print(f"  [{p['numero']}] {p['fichier']} > {p['chemin_section']}")
    print(f"\nRéponse ({r['latence_s']} s, {r['tokens_entree']}+{r['tokens_sortie']} tokens) :\n{r['reponse']}")
