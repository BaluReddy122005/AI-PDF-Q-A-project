from __future__ import annotations
import pickle
import pdfplumber
import docx2txt
import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Any

from google.genai import types
from app.config import STORAGE_ROOT, INDEX_ROOT, client, EMBEDDING_MODEL


# ---------- extraction ----------
def extract_text(file_path: Path) -> str:
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(file_path)
    if suffix == ".docx":
        return docx2txt.process(str(file_path)) or ""
    if suffix in {".csv", ".tsv"}:
        df = pd.read_csv(file_path) if suffix == ".csv" else pd.read_csv(file_path, sep="\t")
        return df.to_csv(index=False)
    if suffix in {".xls", ".xlsx"}:
        df = pd.read_excel(file_path)
        return df.to_csv(index=False)
    if suffix in {".txt", ".md"}:
        return file_path.read_text(encoding="utf-8", errors="ignore")

    # fallback: best-effort text load
    try:
        return file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def _extract_pdf(p: Path) -> str:
    text_parts = []
    with pdfplumber.open(p) as pdf:
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")
    return "\n".join(text_parts).strip()


# ---------- chunking ----------
def chunk_text(text: str, chunk_size: int = 1500, overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks."""
    text = " ".join(text.split())  # normalize whitespace
    chunks = []
    i = 0
    while i < len(text):
        chunk = text[i:i+chunk_size]
        chunks.append(chunk)
        i += chunk_size - overlap
    return [c for c in chunks if c.strip()]


# ---------- embeddings ----------
def embed_texts(texts: List[str], task_type: str) -> List[List[float]]:
    """
    Create embeddings for a list of texts.
    task_type can be: 'RETRIEVAL_DOCUMENT', 'RETRIEVAL_QUERY', 'QUESTION_ANSWERING', etc.
    """
    if not texts:
        return []

    cfg = types.EmbedContentConfig(task_type=task_type, output_dimensionality=768)

    result = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=texts if len(texts) > 1 else texts[0],
        config=cfg
    )

    # Gemini embeddings -> result.embeddings
    embeddings = result.embeddings if isinstance(result.embeddings, list) else [result.embeddings]
    return [e.values for e in embeddings]


def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine similarity between two vectors."""
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) or 1e-9
    return float(np.dot(a, b) / denom)


# ---------- index handling ----------
def index_path(workspace_id: str) -> Path:
    return INDEX_ROOT / f"{workspace_id}.pkl"


def load_index(workspace_id: str) -> Dict[str, Any]:
    p = index_path(workspace_id)
    if p.exists():
        with p.open("rb") as f:
            return pickle.load(f)
    return {"items": []}  # each item: {embedding, text, meta}


def save_index(workspace_id: str, index: Dict[str, Any]) -> None:
    p = index_path(workspace_id)
    with p.open("wb") as f:
        pickle.dump(index, f)


def add_document_to_index(workspace_id: str, doc_id: str, filename: str, chunks: List[str]) -> int:
    """Add a document’s text chunks into index with embeddings."""
    embs = embed_texts(chunks, task_type="RETRIEVAL_DOCUMENT")
    items = []
    for i, (text, vec) in enumerate(zip(chunks, embs)):
        items.append({
            "embedding": vec,
            "text": text,
            "meta": {"doc_id": doc_id, "filename": filename, "chunk_id": i}
        })

    idx = load_index(workspace_id)
    idx["items"].extend(items)
    save_index(workspace_id, idx)
    return len(items)


def search_index(workspace_id: str, question: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Search in the index using cosine similarity."""
    idx = load_index(workspace_id)
    if not idx["items"]:
        return []

    q_emb = embed_texts([question], task_type="RETRIEVAL_QUERY")[0]
    qv = np.array(q_emb, dtype=np.float32)

    scored = []
    for it in idx["items"]:
        sv = np.array(it["embedding"], dtype=np.float32)
        scored.append((cosine_sim(qv, sv), it))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [it for _, it in scored[:top_k]]