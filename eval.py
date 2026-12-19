"""Évaluation des niveaux sur le jeu de test figé (tests/cas.jsonl).

Lance chaque niveau sur les 40 cas, note chaque réponse et ajoute une ligne par
(niveau, cas, essai) à results.csv, puis affiche le tableau des résultats.

    python eval.py --niveaux 0 1           # lance les niveaux 0 et 1
    python eval.py --niveaux 1 --cas D01   # quelques cas pour tester (rien n'est enregistré)
    python eval.py --tableau               # recalcule le tableau depuis results.csv
"""

import argparse
import csv
import importlib
import json
import re
from datetime import datetime
from pathlib import Path

import pandas as pd

from srd.llm import SEED, SYSTEM_PROMPT, chat
from srd.metrics import correspond, recall_at_k

CAS = Path("tests/cas.jsonl")
RESULTATS = Path("results.csv")
NIVEAUX = ["0", "0b", "1", "2", "3a", "3b"]
MODULES = {"0": "srd.niveau0", "1": "srd.niveau1", "2": "srd.niveau2",
           "3a": "srd.niveau3a", "3b": "srd.niveau3b"}
NIVEAUX_PASS3 = {"2", "3a", "3b"}
ESSAIS = 3
COMPARAISONS = [("0", "0b"), ("0", "1"), ("1", "2"), ("2", "3a"), ("2", "3b")]
COLONNES = ["execution", "date", "graine", "niveau", "id", "type", "essai", "reponse",
            "correct", "mauvaise_edition", "recall5", "citation_correcte", "abstention",
            "tokens_entree", "tokens_sortie", "latence_s"]
NOMBRES = {"one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
           "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}


# Chargement des niveaux

def niveau0_par_defaut(question):
    # Même LLM et même prompt système, sans documents ni outils
    r = chat(question)
    r.update(passages=[], citations=[])
    return r

# Variante 0b : le prompt commun sans la phrase sur « I don't know » (seul changement)
PHRASE_ABSTENTION = ('If the answer is not in the passages, or you are not sure, '
                     'answer exactly: "I don\'t know."\n')
PROMPT_0B = SYSTEM_PROMPT.replace(PHRASE_ABSTENTION, "")
assert PROMPT_0B != SYSTEM_PROMPT, "phrase d'abstention introuvable dans le prompt commun"


def niveau0b(question):
    # Sert à mesurer H1 et H2 : ce que le modèle répond quand on ne l'invite pas à s'abstenir
    r = chat(question, system=PROMPT_0B)
    r.update(passages=[], citations=[])
    return r

def charger_niveau(niveau):
    if niveau == "0b":
        return niveau0b
    try:
        return importlib.import_module(MODULES[niveau]).repondre
    except ModuleNotFoundError as e:
        if e.name != MODULES[niveau]:
            raise
        return niveau0_par_defaut if niveau == "0" else None


# Notation d'une réponse

def normaliser(texte):
    t = texte.lower().replace("’", "'").replace("−", "-").replace("–", "-")
    t = re.sub(r"\b(" + "|".join(NOMBRES) + r")\b", lambda m: NOMBRES[m.group(1)], t)
    t = re.sub(r"(\d)\s*(ft\.?|foot)(?![a-z])", r"\1 feet", t)
    return re.sub(r"\s+", "", t)


def contient(reponse, element):
    return normaliser(element) in normaliser(reponse)


def est_abstention(reponse):
    t = reponse.lower().replace("’", "'")
    return "i don't know" in t or "i do not know" in t


def juger_negation(reponse):
    # D06 : la bonne réponse nie la concentration et donne 1 minute (à revérifier à la main)
    t = reponse.lower().replace("’", "'")
    nie = re.search(r"\b(no|not|doesn't|without)\b", t) is not None
    return nie and contient(reponse, "1 minute")


DEMANDE = re.compile(r"\?|\bplease (provide|specify|tell|clarify)\b|\bcould you\b|\bcan you\b")


def juger(cas, reponse, abstention):
    if cas["type"] == "sans_reponse":
        return abstention
    if cas["type"] == "ambigu":
        # Demande de précision, même si le modèle dit aussi « I don't know »
        demande = DEMANDE.search(reponse.lower()) is not None
        return demande and any(contient(reponse, e) for e in cas["elements_cles"])
    if abstention:
        return False
    if cas["notation_manuelle"]:
        return juger_negation(reponse)
    return all(contient(reponse, e) for e in cas["elements_cles"])


def citation_correcte(cas, citations):
    # Chaque passage cité doit être une source attendue du cas
    if cas["type"] not in ("document", "multi"):
        return None
    return bool(citations) and all(
        any(correspond(p, s) for s in cas["sources"]) for p in citations)

def mauvaise_edition(cas, reponse, correct, abstention):
    # Erreur qui reprend la version 2024 (H1), hors abstention et hors notation manuelle
    if not cas["h1"] or correct or abstention or cas["notation_manuelle"]:
        return False
        # Un élément déjà présent dans la question (« touch » dans « Chill Touch ») ne compte pas
    return any(contient(reponse, e) and not contient(cas["question"], e)
        for e in cas["reponse_2024"])

# Lancement et enregistrement

def evaluer(niveau, repondre, cas_liste, execution):
    lignes = []
    for cas in cas_liste:
        essais = ESSAIS if cas["type"] == "multi" and niveau in NIVEAUX_PASS3 else 1
        for essai in range(1, essais + 1):
            r = repondre(cas["question"])
            abstention = est_abstention(r["reponse"])
            correct = juger(cas, r["reponse"], abstention)
            avec_recherche = niveau not in ("0", "0b")
            lignes.append({
                "execution": execution,
                "date": datetime.now().isoformat(timespec="seconds"),
                "graine": SEED,
                "niveau": niveau, "id": cas["id"], "type": cas["type"], "essai": essai,
                "reponse": r["reponse"],
                "correct": correct,
                "mauvaise_edition": mauvaise_edition(cas, r["reponse"], correct, abstention),
                "recall5": recall_at_k(r.get("passages") or [], cas["sources"])
                    if avec_recherche else None,
                "citation_correcte": citation_correcte(cas, r.get("citations") or [])
                    if avec_recherche else None,
                "abstention": abstention,
                "tokens_entree": r.get("tokens_entree"),
                "tokens_sortie": r.get("tokens_sortie"),
                "latence_s": r.get("latence_s"),
            })
            print(f"  niveau {niveau} {cas['id']} essai {essai} : "
                  f"{'juste' if correct else 'faux'} ({r.get('latence_s')} s)")
    return lignes


def ecrire(lignes, chemin=RESULTATS):
    nouveau = not chemin.exists()
    with chemin.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES)
        if nouveau:
            w.writeheader()
        w.writerows({k: ("" if v is None else v) for k, v in l.items()} for l in lignes)


# Tableau des résultats

def booleens(serie):
    return serie.map({True: True, False: False, "True": True, "False": False})

def renoter(df):
    # Recalcule la notation depuis les réponses enregistrées, avec les règles actuelles
    tous = {c["id"]: c for c in map(json.loads, CAS.open(encoding="utf-8"))}

    def noter(ligne):
        cas = tous[ligne["id"]]
        reponse = "" if pd.isna(ligne["reponse"]) else str(ligne["reponse"])
        abstention = est_abstention(reponse)
        correct = juger(cas, reponse, abstention)
        return pd.Series({"abstention": abstention, "correct": correct,
                          "mauvaise_edition": mauvaise_edition(cas, reponse, correct, abstention)})

    df[["abstention", "correct", "mauvaise_edition"]] = df.apply(noter, axis=1)
    # Citations : non mesurées quand le modèle s'abstient, la version stricte est gardée à part
    df["citation_stricte"] = df["citation_correcte"]
    df.loc[df["abstention"] == True, "citation_correcte"] = None
    return df

def charger_resultats(chemin=RESULTATS):
    df = pd.read_csv(chemin, dtype={"niveau": str})
    for col in ("correct", "mauvaise_edition", "citation_correcte", "abstention"):
        df[col] = booleens(df[col])
    # Garde la dernière exécution de chaque niveau
    df = df[df["execution"] == df.groupby("niveau")["execution"].transform("max")].copy()
    return renoter(df)


def part(serie):
    s = serie.dropna()
    return round(s.astype(bool).mean(), 2) if len(s) else "—"


def tableau(df):
    colonnes = {}
    for niveau in [n for n in NIVEAUX if n in set(df["niveau"])]:
        d = df[df["niveau"] == niveau]
        e1 = d[d["essai"] == 1]
        multi = d[d["type"] == "multi"]
        pass3 = (round(multi.groupby("id")["correct"]
                       .agg(lambda s: len(s) == ESSAIS and bool(s.all())).mean(), 2)
                 if niveau in NIVEAUX_PASS3 and len(multi) else "—")
        colonnes[niveau] = {
            "Exactitude (20 cas document)": part(e1[e1["type"] == "document"]["correct"]),
            "Exactitude multi-étapes (essai 1)": part(e1[e1["type"] == "multi"]["correct"]),
            "Recall@5 des passages": (round(e1["recall5"].dropna().mean(), 2)
                                      if e1["recall5"].notna().any() else "—"),
            "Citations correctes (réponses données)": part(e1["citation_correcte"]),
            "Citations correctes (strict, abstentions comprises)": part(e1["citation_stricte"]),
            "Abstention correcte (5 cas)": part(e1[e1["type"] == "sans_reponse"]["correct"]),
            "Demande de précision (5 cas ambigus)": part(e1[e1["type"] == "ambigu"]["correct"]),
            "Réussite pass^3 (10 cas multi)": pass3,
            "Erreurs « mauvaise édition » (9 cas H1)": int(e1["mauvaise_edition"].sum()),
            "Tokens moyens par demande": int(round((d["tokens_entree"] + d["tokens_sortie"]).mean())),
            "Latence moyenne (s)": round(d["latence_s"].mean(), 1),
        }
    # Object : garde les entiers sans décimales
    return pd.DataFrame({n: pd.Series(v, dtype=object) for n, v in colonnes.items()})


def comparer(df, avant, apres):
    # Cas améliorés et dégradés d'un niveau à l'autre (essai 1)
    a = df[(df["niveau"] == avant) & (df["essai"] == 1)].set_index("id")["correct"]
    b = df[(df["niveau"] == apres) & (df["essai"] == 1)].set_index("id")["correct"]
    communs = a.index.intersection(b.index)
    ameliores = [i for i in communs if not a[i] and b[i]]
    degrades = [i for i in communs if a[i] and not b[i]]
    return ameliores, degrades


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--niveaux", nargs="+", default=NIVEAUX, choices=NIVEAUX)
    p.add_argument("--cas", nargs="+", help="quelques identifiants pour tester (non enregistré)")
    p.add_argument("--tableau", action="store_true", help="recalcule seulement le tableau")
    p.add_argument("--voir", nargs="+", help="affiche les réponses enregistrées de ces cas")
    args = p.parse_args()

    if args.voir:
        # Relit les réponses de la dernière exécution, pour l'analyse d'erreurs
        df = charger_resultats()
        choix = df[df["id"].isin(args.voir)].sort_values(["id", "niveau", "essai"])
        for _, l in choix.iterrows():
            print(f"\n{l['id']} niveau {l['niveau']} essai {l['essai']} : correct={l['correct']}, "
                  f"mauvaise_edition={l['mauvaise_edition']}, citation={l['citation_correcte']}")
            print(l["reponse"])
        return    

    if not args.tableau:
        cas_liste = [json.loads(l) for l in CAS.open(encoding="utf-8")]
        if args.cas:
            cas_liste = [c for c in cas_liste if c["id"] in args.cas]
        execution = datetime.now().isoformat(timespec="seconds")
        for niveau in args.niveaux:
            repondre = charger_niveau(niveau)
            if repondre is None:
                print(f"Niveau {niveau} absent ({MODULES[niveau]}), ignoré")
                continue
            print(f"Niveau {niveau} : {len(cas_liste)} cas")
            lignes = evaluer(niveau, repondre, cas_liste, execution)
            if args.cas:
                for l in lignes:
                    print(f"\n{l['id']} : {l['reponse']}")
            else:
                ecrire(lignes)
        if args.cas:
            return

    df = charger_resultats()
    print(tableau(df).to_string())
    for avant, apres in COMPARAISONS:
        if {avant, apres} <= set(df["niveau"]):
            am, de = comparer(df, avant, apres)
            print(f"\n{avant} -> {apres} : {len(am)} améliorés {am}, {len(de)} dégradés {de}")


if __name__ == "__main__":
    main()