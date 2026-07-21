# FastAPI app entrypoint: routes for /upload, /ask, /documents, /health
import os

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.ingest import ingest_pdf
from app.models import (
    AskRequest,
    AskResponse,
    DocumentInfo,
    DocumentResponse,
    HealthResponse,
    UploadResponse,
)
from app.query import ask_question
from app.vectorstore import get_vectorstore

app = FastAPI(title="AskMyDocs")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", message="Service is running")

@app.post("/upload", response_model=UploadResponse)
async def upload(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    os.makedirs(settings.upload_dir, exist_ok=True)
    file_path = os.path.join(settings.upload_dir, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    chunks_count = ingest_pdf(file_path, file.filename)
    return UploadResponse(filename=file.filename, chunks_indexed=chunks_count,message="File uploaded and processed successfully")      
@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    return ask_question(request.question)

@app.get("/documents", response_model=DocumentResponse)
def documents():
    collection = get_vectorstore()._collection
    data = collection.get(include=["metadatas"])

    counts: dict[str, int] = {}
    for meta in data["metadatas"]:
        source = meta.get("source", "unknown")
        counts[source] = counts.get(source, 0) + 1

    return DocumentResponse(
        documents=[
            DocumentInfo(filename=name, chunk_count=count)
            for name, count in counts.items()
        ]
    )
