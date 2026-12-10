"""Recherche dense : embeddings BAAI/bge-small-en-v1.5 (via fastembed, sur CPU) et similarité cosinus.

Les embeddings des passages sont calculés une fois puis gardés dans data/cache/.
"""

import hashlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "data" / "cache"
MODEL_NAME = "BAAI/bge-small-en-v1.5"


class DenseIndex:
    def __init__(self, documents: list[str], model_name: str = MODEL_NAME):
        from fastembed import TextEmbedding

        self.model = TextEmbedding(model_name)
        digest = hashlib.sha1(("\n\x00".join(documents) + model_name).encode()).hexdigest()[:12]
        cache = CACHE_DIR / f"embeddings_{digest}.npy"
        if cache.exists():
            self.matrix = np.load(cache)
        else:
            print(f"Calcul des embeddings de {len(documents)} passages (une seule fois) ...")
            # Petits paquets : avec 8 Go de RAM, des paquets de 256 font swapper (19 min au lieu de ~2).
            vecs = np.array(list(self.model.passage_embed(documents, batch_size=16)), dtype=np.float32)
            self.matrix = vecs / np.linalg.norm(vecs, axis=1, keepdims=True)
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            np.save(cache, self.matrix)

    def search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        q = np.array(next(iter(self.model.query_embed(query))), dtype=np.float32)
        q /= np.linalg.norm(q)
        sims = self.matrix @ q
        top = np.argsort(-sims)[:k]
        return [(int(i), float(sims[i])) for i in top]
