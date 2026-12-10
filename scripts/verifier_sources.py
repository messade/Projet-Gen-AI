"""Vérifie que chaque source du brouillon existe dans data/passages.jsonl."""
import json

fichiers, sections = set(), set()
for ligne in open("data/passages.jsonl", encoding="utf-8"):
    p = json.loads(ligne)
    fichiers.add(p["fichier"])
    sections.add(f'{p["fichier"]} > {p["section"]}')

for ligne in open("tests/brouillon_cas.md", encoding="utf-8"):
    if not ligne.startswith(("| D", "| M", "| A")):
        continue
    colonnes = [c.strip() for c in ligne.strip().strip("|").split("|")]
    for source in colonnes[-1].split(";"):
        source = source.strip()
        ok = source in sections if ">" in source else source in fichiers
        print("OK    " if ok else "ERREUR", colonnes[0], source)