# Assistant du maître du jeu (SRD 5.1)

Projet d'IA générative, parcours Texte : un assistant qui répond aux questions de règles d'un jeu de rôle à partir du SRD 5.1, en citant ses passages. Équipe : DJABALI Messade, DIMAILIG Maureen, KONE Dossongui.

## Installation

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Pour le LLM (niveaux 0 à 3) : installer [Ollama](https://ollama.com), puis :

```bash
ollama pull qwen2.5:3b
```

## Partie A : données et recherche (niveau 1)

### 1. Préparer le corpus

```bash
.venv/bin/python -m srd.corpus
```

- Télécharge le SRD 5.1 en Markdown ([oldmanumby/dnd.srd.5.1](https://github.com/oldmanumby/dnd.srd.5.1)) au commit figé `cecde944`, dans `data/raw/` (non versionné).
- Nettoie le texte (caractères parasites, renvois « appendix ## », encadrés en citation).
- Découpe en passages dans `data/passages.jsonl` :
  - une fiche courte (un sort, un objet, un monstre, une race) = un passage ;
  - les autres fichiers sont coupés par section, puis par paragraphes au-delà de 1 800 caractères ;
  - un grand tableau est coupé par groupes de lignes, avec son en-tête répété.
- Exclus : les compilations `_A-Z` (doublons des fiches), `Spell_Lists_Wikilinked.md`, `Legal.md`, `README.md`.

Chaque passage garde son **fichier** et sa **section**, ce qui relie le jeu de test aux passages quel que soit le découpage.

### 2. Rechercher

```python
from srd.search import rechercher

passages = rechercher("What is the range of Fireball?", k=5)            # hybride (défaut)
passages = rechercher("What is the range of Fireball?", k=5, mode="bm25")  # ou "dense"
```

Chaque passage renvoyé est un dict : `numero` (1 à k, pour les citations [n]), `id`, `fichier`, `section`, `chemin_section`, `texte`, `score`.

| Mode | Méthode |
| --- | --- |
| `bm25` | BM25 Okapi écrit sans framework (`srd/bm25.py`, k1 = 1,5, b = 0,75) |
| `dense` | Embeddings `BAAI/bge-small-en-v1.5` (fastembed, CPU), similarité cosinus (`srd/dense.py`) |
| `hybride` | Les 50 meilleurs de chaque méthode, fusionnés par RRF écrit sans framework (`srd/fusion.py`, k = 60) |

Les embeddings des passages sont calculés une fois (environ 2 minutes sur CPU) puis gardés dans `data/cache/`. Dans BM25, la ligne de titre de chaque passage compte 3 fois : sans ce poids, « range of Fireball » remonte *Necklace of Fireballs* avant `Fireball.md`.

Réglages vérifiés sur 10 questions de développement, distinctes du jeu de test : `.venv/bin/python scripts/dev_recherche.py`.

### 3. Niveau 1 complet

```bash
.venv/bin/python -m srd.niveau1 "What is the range of Acid Arrow?"
```

`srd.niveau1.repondre(question)` donne les 5 passages numérotés à Qwen (même prompt système qu'aux autres niveaux, dans `srd/llm.py`) et renvoie la réponse, les passages, les passages cités, l'abstention (« I don't know »), les tokens et la latence.

### 4. Recall@k (pour `eval.py`, rôle B)

```python
from srd.metrics import recall_at_k

recall_at_k(passages, ["Order_of_Combat.md > Surprise"], k=5)  # 1.0 si la source est dans les 5
```

Une source attendue s'écrit `"Fichier.md"` ou `"Fichier.md > Section"`. Un cas sans réponse (aucune source) renvoie `None` et ne compte pas dans la moyenne.

### 5. Reranking pour l'extension 3a (rôle C)

```python
from srd.rerank import reclasser

passages = reclasser(question, rechercher(question, k=20), k=5)
passages[0]["score_rerank"]  # score du meilleur passage, à comparer au seuil de 3a
```

Cross-encoder `Xenova/ms-marco-MiniLM-L-6-v2` (fastembed, CPU).

## Sources et licence

Ce travail contient du contenu du System Reference Document 5.1 (« SRD 5.1 ») de Wizards of the Coast LLC, disponible sur https://dnd.wizards.com/resources/systems-reference-document. Le SRD 5.1 est publié sous la licence Creative Commons Attribution 4.0 International, disponible sur https://creativecommons.org/licenses/by/4.0/legalcode.

## Partie B : jeu de test et évaluation

### 1. Le jeu de test

40 cas en anglais dans `tests/cas.jsonl`, écrits avant les mesures puis figés (tag git `jeu-de-test-v1`) :

| Type | Cas | Nombre |
| --- | --- | --- |
| Réponse dans un document | D01 à D20 | 20 |
| Plusieurs étapes (règle et calcul) | M01 à M10 | 10 |
| Sans réponse dans le SRD 5.1 | S01 à S05 | 5 |
| Ambigus | A01 à A05 | 5 |

- `tests/h1_verification.md` : 9 règles qui changent entre le SRD 5.1 (2014) et le SRD 5.2.1 (2024), vérifiées sur les PDF officiels.
- `scripts/verifier_sources.py` : vérifie que chaque source attendue existe dans les passages.
- `tests/analyse_erreurs.md` : au moins 5 cas relus et commentés par niveau mesuré.

### 2. Lancer l'évaluation

Ollama doit tourner, avec le modèle `qwen2.5:3b`. Sous Windows, remplacer `.venv/bin/python` par `.venv\Scripts\python`.

```bash
.venv/bin/python eval.py                        # tous les niveaux disponibles
.venv/bin/python eval.py --niveaux 0 0b 1       # seulement certains niveaux
.venv/bin/python eval.py --niveaux 1 --cas D01  # test rapide, non enregistré
.venv/bin/python eval.py --tableau              # recalcule les chiffres sans relancer le LLM
.venv/bin/python eval.py --voir D06 M05         # affiche les réponses enregistrées
```

| Niveau | Contenu |
| --- | --- |
| `0` | LLM seul, prompt commun |
| `0b` | LLM seul, sans la consigne « I don't know » |
| `1` | RAG |
| `2` | Agent : recherche, calcul, dés (graine fixée), fiche de personnage (`srd/niveau2.py`) |
| `3a` | Niveau 2 + reranking, une reformulation puis « I don't know » sous le seuil (`srd/niveau3a.py`) |
| `3b` | Niveau 2 + demande de précision avant de répondre (`srd/niveau3b.py`) |

### 3. Les résultats

`results.csv` contient une ligne par essai, avec la date, la graine (42), la réponse, la notation, les tokens et la latence. `eval.py --tableau` en recalcule tous les chiffres, à partir de la dernière exécution de chaque niveau.

- **Notation automatique** : recherche des éléments clés attendus dans la réponse.
- **pass^3** : 3 essais par cas sur les niveaux 2, 3a et 3b ; un cas est réussi si les 3 essais sont justes.
- **Latence** : elle dépend de la machine, tous les niveaux sont donc à mesurer sur le même PC.

Le notebook `notebooks/PartieB_Evaluation.ipynb` présente le jeu de test, les erreurs et les résultats globaux.
