import faiss
import numpy as np
from .embeddings import get_model
import sqlite3
from .config import settings

_index = None

def load_index():
    global _index
    if _index is None:
        _index = faiss.read_index(settings.VECTOR_INDEX_PATH)
    return _index

def semantic_search(query, k=None):
    k = k or settings.TOP_K
    model = get_model()
    q_emb = model.encode([query], convert_to_numpy=True)
    index = load_index()
    D, I = index.search(q_emb, k)
    ids = [int(i) for i in I[0] if i != -1]
    # Fetch metadata from sqlite for each id
    conn = sqlite3.connect(settings.METADATA_DB_PATH)
    c = conn.cursor()
    results = []
    for i, idx in enumerate(ids):
        c.execute("SELECT id, name, address, city, state, pincode, phone, meta FROM hospitals WHERE id=?", (idx,))
        row = c.fetchone()
        if row:
            results.append({
                "id": row[0],
                "name": row[1],
                "address": row[2],
                "city": row[3],
                "state": row[4],
                "pincode": row[5],
                "phone": row[6],
                "meta": row[7],
                "score": float(D[0][i])
            })
    conn.close()
    return results
