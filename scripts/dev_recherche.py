"""Questions de développement pour régler la recherche (partie A).

Elles sont distinctes du jeu de test (rôle B), qui sert seul aux chiffres du rapport :
régler la recherche sur le jeu de test fausserait la mesure.

    python scripts/dev_recherche.py
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from srd.metrics import recall_at_k
from srd.search import rechercher

QUESTIONS_DEV = [
    ("What is the range of Fireball?", ["Fireball.md"]),
    ("What is the range of Acid Arrow?", ["Acid_Arrow.md"]),
    ("What happens to a surprised creature on its first turn?", ["Order_of_Combat.md > Surprise"]),
    ("How do I grapple a creature?", ["Order_of_Combat.md > Grappling"]),
    ("What is the armor class of a goblin?", ["Goblin.md"]),
    ("How many hit points does Cure Wounds restore?", ["Cure_Wounds.md"]),
    ("What are the effects of each level of exhaustion?", ["Conditions.md > Exhaustion"]),
    ("What hit die does a barbarian use?", ["Barbarian.md > Hit Points"]),
    ("How long does Spiritual Weapon last?", ["Spiritual_Weapon.md"]),
    ("What does Counterspell do against a 5th level spell?", ["Counterspell.md"]),
]


def main() -> None:
    for mode in ("bm25", "dense", "hybride"):
        debut = time.perf_counter()
        recalls, manques = [], []
        for question, sources in QUESTIONS_DEV:
            passages = rechercher(question, k=5, mode=mode)
            r = recall_at_k(passages, sources, k=5)
            recalls.append(r)
            if r < 1:
                manques.append(question)
        duree = (time.perf_counter() - debut) / len(QUESTIONS_DEV)
        print(f"{mode:8s} Recall@5 = {sum(recalls) / len(recalls):.2f}   ({duree * 1000:.0f} ms/question)")
        for q in manques:
            print(f"         manqué : {q}")


if __name__ == "__main__":
    main()
