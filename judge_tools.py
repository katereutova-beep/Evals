# /// script
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""Semantic (cosine) and surface (Levenshtein) similarity. Usage: uv run judge_tools.py FILE_A FILE_B"""
import json
import sys

MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
_model = None


def levenshtein_sim(a, b):
    from rapidfuzz.distance import Levenshtein
    m = max(len(a), len(b))
    return 1.0 if m == 0 else 1 - Levenshtein.distance(a, b) / m


def cosine_sim(a, b):
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL)
    va, vb = _model.encode([a, b], normalize_embeddings=True)
    return float((va * vb).sum())


def metrics(a, b):
    c = cosine_sim(a, b)
    return {"levenshtein_sim": round(levenshtein_sim(a, b), 2),
            "cosine_sim": round(c, 2), "cosine_dist": round(1 - c, 2)}


if __name__ == "__main__":
    a = open(sys.argv[1], encoding="utf-8").read().strip()
    b = open(sys.argv[2], encoding="utf-8").read().strip()
    print(json.dumps(metrics(a, b)))
