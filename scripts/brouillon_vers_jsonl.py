"""Convertit tests/brouillon_cas.md en tests/cas.jsonl (jeu de test figé).

Un cas par ligne, au format JSON. C'est ce fichier que lit eval.py.
"""
import json

TYPES = {"D": "document", "M": "multi", "S": "sans_reponse", "A": "ambigu"}
NOTATION_MANUELLE = {"D06"}  # bonne réponse = une négation, voir la note du brouillon


def liste(cellule):
    """'a; b' -> ['a', 'b'] ; '—' ou vide -> []"""
    if cellule.strip() in ("", "—", "-"):
        return []
    return [x.strip() for x in cellule.split(";") if x.strip()]


cas = []
for ligne in open("tests/brouillon_cas.md", encoding="utf-8"):
    if not ligne.startswith(("| D", "| M", "| S", "| A")):
        continue
    c = [x.strip() for x in ligne.strip().strip("|").split("|")]
    identifiant = c[0]
    type_cas = TYPES[identifiant[0]]
    entree = {
        "id": identifiant,
        "type": type_cas,
        "question": c[1],
        "reponse_attendue": c[2],
        "elements_cles": [],
        "sources": [],
        "reponse_2024": [],
        "h1": False,
        "notation_manuelle": identifiant in NOTATION_MANUELLE,
    }
    if type_cas == "document":
        entree["elements_cles"] = liste(c[3])
        entree["reponse_2024"] = liste(c[4])
        entree["sources"] = liste(c[5])
        entree["h1"] = bool(entree["reponse_2024"])
    elif type_cas == "multi":
        entree["elements_cles"] = liste(c[3])
        entree["calcul"] = c[4]
        entree["sources"] = liste(c[5])
    elif type_cas == "sans_reponse":
        entree["verification"] = c[3]
    else:  # ambigu
        entree["information_manquante"] = liste(c[3])
        entree["elements_cles"] = liste(c[4])
        entree["sources"] = liste(c[5])
    cas.append(entree)

# Contrôles : on refuse d'écrire un jeu de test incomplet
ids = [x["id"] for x in cas]
assert len(ids) == len(set(ids)), "identifiant en double"
compte = {t: sum(x["type"] == t for x in cas) for t in TYPES.values()}
assert compte == {"document": 20, "multi": 10, "sans_reponse": 5, "ambigu": 5}, compte
assert sum(x["h1"] for x in cas) == 9, "il faut 9 cas H1"

with open("tests/cas.jsonl", "w", encoding="utf-8") as f:
    for x in cas:
        f.write(json.dumps(x, ensure_ascii=False) + "\n")

print(len(cas), "cas écrits dans tests/cas.jsonl :", compte)