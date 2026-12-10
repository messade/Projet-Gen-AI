"""Recall@k des passages, écrit sans framework (réutilisé par eval.py, rôle B).

Le jeu de test note la source attendue de chaque cas par fichier et, si besoin, section :
    "Fireball.md"                       -> n'importe quel passage de Fireball.md
    "Order_of_Combat.md > Surprise"     -> un passage de Order_of_Combat.md dont le chemin
                                           de sections contient "Surprise"
Un cas peut avoir plusieurs sources attendues (cas multi-étapes) : on mesure alors la part
des sources retrouvées parmi les k passages.
"""


def correspond(passage: dict, source: str) -> bool:
    """Vrai si le passage correspond à la source attendue ("Fichier.md" ou "Fichier.md > Section")."""
    if ">" in source:
        fichier, section = source.split(">", 1)
    else:
        fichier, section = source, ""
    fichier, section = fichier.strip(), section.strip()
    if passage["fichier"].lower() != fichier.lower():
        return False
    if not section:
        return True
    # "A > B" attendu : chaque morceau doit apparaître dans le chemin de sections du passage.
    chemin = passage["chemin_section"].lower()
    return all(morceau.strip().lower() in chemin for morceau in section.split(">"))


def recall_at_k(passages: list[dict], sources: list[str], k: int = 5) -> float | None:
    """Part des sources attendues retrouvées dans les k premiers passages.

    Renvoie None si le cas n'a pas de source attendue (cas « sans réponse ») :
    il ne compte pas dans le Recall@k moyen.
    """
    if not sources:
        return None
    top = passages[:k]
    trouvees = sum(any(correspond(p, s) for p in top) for s in sources)
    return trouvees / len(sources)


def recall_moyen(resultats: list[tuple[list[dict], list[str]]], k: int = 5) -> float:
    """Moyenne du Recall@k sur les cas qui ont au moins une source attendue."""
    valeurs = [r for r in (recall_at_k(p, s, k) for p, s in resultats) if r is not None]
    return sum(valeurs) / len(valeurs) if valeurs else 0.0
