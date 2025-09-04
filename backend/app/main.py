from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
import uuid
from typing import List
from google.genai import types

from app.config import STORAGE_ROOT, client, GENERATION_MODEL
from app.utils import extract_text, chunk_text, add_document_to_index, search_index, load_index

app = FastAPI(title="AI File QA (Gemini)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "running"}

@app.post("/upload")
async def upload_file(
    workspace_id: str = Form(...),
    file: UploadFile = File(...)
):
    doc_id = str(uuid.uuid4())
    dest = STORAGE_ROOT / f"{doc_id}_{file.filename}"
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    text = extract_text(dest)
    chunks = chunk_text(text)
    added = add_document_to_index(workspace_id, doc_id, file.filename, chunks)

    return {
        "status": "ok",
        "document_id": doc_id,
        "chunks_indexed": added,
        "filename": file.filename
    }

@app.post("/chat")
async def chat(
    workspace_id: str = Form(...),
    question: str = Form(...),
    top_k: int = Form(5)
):
    idx = load_index(workspace_id)
    if not idx["items"]:
        return {"answer": "No documents uploaded yet.", "sources": []}

    hits = search_index(workspace_id, question, top_k=top_k)

    context_blocks = []
    sources = []
    for h in hits:
        meta = h["meta"]
        context_blocks.append(h["text"])
        sources.append(f"{meta['filename']} [chunk {meta['chunk_id']}]")

    system_prompt = (
        "You are a helpful assistant. Answer strictly from the provided context. "
        "If the answer isn't in the context, say you don't know.\n\n"
    )
    context_text = "\n\n---\n\n".join(context_blocks)
    user_prompt = f"{system_prompt}Context:\n{context_text}\n\nQuestion: {question}\nAnswer:"

    try:
        resp = client.models.generate_content(
            model=GENERATION_MODEL,
            contents=user_prompt,
            config=types.GenerateContentConfig(temperature=0.2)
        )
        answer = (resp.text or "").strip()
    except Exception as e:
        answer = f"Error: {e}"

    return {"answer": answer, "sources": sources}