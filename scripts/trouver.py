"""Liste les passages du corpus qui contiennent un mot.

Sert à noter la source (fichier > section) de chaque cas du jeu de test,
sans passer par la recherche du niveau 1 (pour ne pas la favoriser).
"""
import json
import sys

mot = sys.argv[1].lower()
for ligne in open("data/passages.jsonl", encoding="utf-8"):
    p = json.loads(ligne)
    if mot in p["texte"].lower():
        print(p["fichier"], ">", p["section"])