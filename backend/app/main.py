from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Medical RAG Assistant")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import Gemini-compatible services
from app.services.document_service import DocumentService
from app.services.rag_service import RAGService

# Initialize services
doc_service = DocumentService()
rag_service = RAGService()

# ======== MODELS ========

class QueryRequest(BaseModel):
    query: str
    session_id: str = "default"

class Citation(BaseModel):
    document_name: str
    document_url: Optional[str] = None
    page_number: Optional[int] = None
    chunk_text: str

class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation]

# ======== ROUTES ========

@app.post("/api/documents/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """Upload and process documents"""
    results = []
    for file in files:
        try:
            result = await doc_service.process_upload(file)
            results.append(result)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    return {"status": "success", "processed": results}


@app.get("/api/documents")
async def list_documents():
    """List all documents"""
    try:
        return doc_service.list_documents()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """Ask a question and get an answer from Gemini"""
    try:
        response = await rag_service.query(request.query, request.session_id)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/drive/sync")
async def sync_drive():
    """Sync Google Drive documents"""
    try:
        result = await doc_service.sync_google_drive()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health():
    return {"status": "healthy"}
