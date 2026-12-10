"""Préparation du corpus : téléchargement du SRD 5.1, nettoyage, découpage en passages.

Usage :
    python -m srd.corpus            # télécharge (si besoin), nettoie, découpe
Sortie :
    data/passages.jsonl             # un passage par ligne

Chaque passage garde son fichier source et sa section, pour que le jeu de test
(noté par fichier et section, ex. "Order_of_Combat.md > Surprise") se relie
automatiquement aux passages, quel que soit le découpage.
"""

import io
import json
import re
import urllib.request
import zipfile
from pathlib import Path

# Version figée du corpus : un commit précis du dépôt Markdown du SRD 5.1.
SRD_REPO = "oldmanumby/dnd.srd.5.1"
SRD_COMMIT = "cecde944c90b50e630aad031b76af35933805013"  # 2026-05-25
SRD_ZIP_URL = f"https://codeload.github.com/{SRD_REPO}/zip/{SRD_COMMIT}"

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
SRD_DIR = RAW_DIR / f"dnd.srd.5.1-{SRD_COMMIT}"
PASSAGES_PATH = ROOT / "data" / "passages.jsonl"

# Taille des passages, en caractères (bge-small lit environ 512 tokens, soit ~2 000 caractères).
MAX_CHARS = 1800

# Fichiers exclus : les compilations A-Z répètent les fichiers "_Each" (doublons),
# la version "Wikilinked" répète Spell_Lists.md, Legal et README ne sont pas des règles.
EXCLUDED_PARTS = ("_A-Z", "Wikilinked", ".github")
EXCLUDED_FILES = {"Legal.md", "README.md"}


def download_srd() -> None:
    """Télécharge le SRD 5.1 au commit figé, s'il n'est pas déjà là."""
    if SRD_DIR.exists():
        return
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Téléchargement de {SRD_ZIP_URL} ...")
    with urllib.request.urlopen(SRD_ZIP_URL) as resp:
        data = resp.read()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extractall(RAW_DIR)


# --- Nettoyage ---------------------------------------------------------------

_REPLACEMENTS = [
    ("̶", "—"),  # trait combinant parasite ("are̶how") -> tiret cadratin
    ("­", ""),        # trait d'union conditionnel invisible
    ("‐", "-"), ("‑", "-"), ("‒", "-"),  # tirets typographiques -> "-"
    ("’", "'"), ("ʼ", "'"),                   # apostrophes -> "'"
    ("“", '"'), ("”", '"'),
]


def clean_text(text: str) -> str:
    for old, new in _REPLACEMENTS:
        text = text.replace(old, new)
    text = re.sub(r"-{2,}(?=[a-z])", "-", text)          # "long---lost" -> "long-lost"
    text = text.replace("(see appendix ##)", "(see the Conditions appendix)")
    text = text.replace("appendix ##", "the Conditions appendix")
    text = re.sub(r"\*\*Table- ", "**Table: ", text)
    # Encadrés en citation : on retire le "> " pour garder du texte simple.
    text = re.sub(r"^>\s?", "", text, flags=re.MULTILINE)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# --- Découpage ---------------------------------------------------------------

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def _sections(text: str) -> list[tuple[list[str], str]]:
    """Coupe un fichier en sections : (chemin des titres, texte de la section)."""
    stack: list[tuple[int, str]] = []
    out: list[tuple[list[str], str]] = []
    body: list[str] = []

    def flush() -> None:
        content = "\n".join(body).strip()
        if content:
            out.append(([t for _, t in stack], content))
        body.clear()

    for line in text.split("\n"):
        m = _HEADING.match(line)
        if m:
            flush()
            level, title = len(m.group(1)), m.group(2).strip()
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, title))
        else:
            body.append(line)
    flush()
    return out


def _split_table(para: str, max_chars: int) -> list[str]:
    """Coupe un grand tableau Markdown par groupes de lignes, en répétant l'en-tête."""
    lines = para.split("\n")
    # On cherche la ligne de séparation "|---|---|" : l'en-tête s'arrête juste après.
    head_end = 0
    for i, line in enumerate(lines):
        if re.match(r"^\|?\s*:?-{3,}", line):
            head_end = i + 1
            break
    if head_end == 0:
        return [para]
    header, rows = lines[:head_end], lines[head_end:]
    # Une légende éventuelle (ex. "**Table: ...**") avant l'en-tête reste avec lui.
    parts, current = [], []
    for row in rows:
        if current and len("\n".join(header + current + [row])) > max_chars:
            parts.append("\n".join(header + current))
            current = []
        current.append(row)
    if current:
        parts.append("\n".join(header + current))
    return parts


def _paragraphs(content: str, max_chars: int) -> list[str]:
    out = []
    for para in content.split("\n\n"):
        is_table = para.lstrip().startswith("|") or "\n|" in para
        if is_table and len(para) > max_chars:
            out.extend(_split_table(para, max_chars))
        else:
            out.append(para)
    return out


def _windows(content: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Coupe un texte trop long en morceaux, aux limites de paragraphes (un grand tableau est
    coupé par lignes, avec son en-tête répété)."""
    if len(content) <= max_chars:
        return [content]
    pieces, current = [], ""
    for para in _paragraphs(content, max_chars):
        if current and len(current) + len(para) + 2 > max_chars:
            pieces.append(current)
            current = para
        else:
            current = f"{current}\n\n{para}" if current else para
    if current:
        pieces.append(current)
    return pieces


def _doc_title(path: Path) -> str:
    return path.stem.replace("_", " ")


def chunk_file(path: Path, rel: str) -> list[dict]:
    text = clean_text(path.read_text(encoding="utf-8"))
    title = _doc_title(path)
    is_entry = "_Each" in rel  # un sort, un objet, un monstre ou une race par fichier

    if is_entry and len(text) <= MAX_CHARS:
        # Une fiche courte = un seul passage : son titre, puis son texte (sous-titres gardés en texte).
        lines = text.split("\n")
        if lines and _HEADING.match(lines[0]):
            title = _HEADING.match(lines[0]).group(2).strip()
            lines = lines[1:]
        body = re.sub(r"^#{1,6}\s+", "", "\n".join(lines), flags=re.MULTILINE).strip()
        units = [([], body)]
    else:
        units = _sections(text)

    passages = []
    for heading_path, content in units:
        # Évite "Barbarian > Barbarian > ..." quand le premier titre répète le nom du fichier.
        if heading_path and heading_path[0].lower() == title.lower():
            heading_path = heading_path[1:]
        for piece in _windows(content):
            section_path = " > ".join(heading_path)
            header = f"{title} > {section_path}" if section_path else title
            passages.append({
                "fichier": path.name,
                "chemin": rel,
                "section": heading_path[-1] if heading_path else title,
                "chemin_section": section_path or title,
                "texte": f"{header}\n\n{piece}",
            })
    return passages


def build_passages() -> list[dict]:
    download_srd()
    files = sorted(
        p for p in SRD_DIR.rglob("*.md")
        if p.name not in EXCLUDED_FILES and not any(x in str(p) for x in EXCLUDED_PARTS)
    )
    passages: list[dict] = []
    counters: dict[str, int] = {}
    for p in files:
        rel = str(p.relative_to(SRD_DIR))
        for psg in chunk_file(p, rel):
            n = counters.get(p.stem, 0)
            counters[p.stem] = n + 1
            passages.append({"id": f"{p.stem}#{n:03d}", **psg})
    return passages


def load_passages(path: Path = PASSAGES_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def main() -> None:
    passages = build_passages()
    PASSAGES_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(PASSAGES_PATH, "w", encoding="utf-8") as f:
        for p in passages:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    sizes = sorted(len(p["texte"]) for p in passages)
    print(f"{len(passages)} passages issus de {len({p['chemin'] for p in passages})} fichiers "
          f"-> {PASSAGES_PATH.relative_to(ROOT)}")
    print(f"taille (caractères) : min {sizes[0]}, médiane {sizes[len(sizes)//2]}, max {sizes[-1]}")


if __name__ == "__main__":
    main()
