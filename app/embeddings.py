import os
import pandas as pd
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import sqlite3
from .config import settings
from tqdm import tqdm

MODEL = None

def get_model():
    global MODEL
    if MODEL is None:
        MODEL = SentenceTransformer(settings.EMBEDDING_MODEL)
    return MODEL

def build_index(csv_path=None, index_path=None, metadata_db=None):
    csv_path = csv_path or settings.HOSPITAL_CSV_PATH
    index_path = index_path or settings.VECTOR_INDEX_PATH
    metadata_db = metadata_db or settings.METADATA_DB_PATH

    df = pd.read_csv(csv_path)
    # Ensure required columns
    # Create text for embedding
    df['text_for_embed'] = df[['name','address','city','state']].fillna('').agg(', '.join, axis=1)
    texts = df['text_for_embed'].tolist()
    model = get_model()
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
    d = embeddings.shape[1]

    # Build faiss index
    index = faiss.IndexFlatL2(d)
    index.add(embeddings)
    faiss.write_index(index, index_path)

    # Store metadata in sqlite for retrieval
    conn = sqlite3.connect(metadata_db)
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS hospitals (id INTEGER PRIMARY KEY, name TEXT, address TEXT, city TEXT, state TEXT, pincode TEXT, phone TEXT, meta TEXT)')
    c.execute('DELETE FROM hospitals')  # overwrite
    for i,row in df.iterrows():
        c.execute('INSERT INTO hospitals (id,name,address,city,state,pincode,phone,meta) VALUES (?,?,?,?,?,?,?,?)',
                  (int(i), row.get('name',''), row.get('address',''), row.get('city',''), row.get('state',''),
                   str(row.get('pincode','')), str(row.get('phone','')), str(row.to_json())))
    conn.commit()
    conn.close()
    return index_path, metadata_db
