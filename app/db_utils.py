import sqlite3
from rapidfuzz import fuzz, process
from .config import settings

def fetch_by_name(name, limit=10):
    conn = sqlite3.connect(settings.METADATA_DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, name, address, city, state FROM hospitals")
    rows = c.fetchall()
    conn.close()
    # Use rapidfuzz to find best matches
    choices = {r[0]: f"{r[1]} {r[3]} {r[2]}" for r in rows}
    results = process.extract(name, choices, scorer=fuzz.WRatio, limit=limit)
    # results: list of tuples (match_string, score, key)
    out = []
    for match_name, score, key in results:
        # find row by key=id
        r = next(filter(lambda t: t[0]==key, rows))
        out.append({
            "id": r[0],
            "name": r[1],
            "address": r[2],
            "city": r[3],
            "state": r[4],
            "score": score
        })
    return out
