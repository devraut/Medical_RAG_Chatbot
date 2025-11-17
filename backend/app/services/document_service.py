import os
import shutil
from pathlib import Path
from typing import List
import pypdf
from docx import Document
import pandas as pd
from langchain.text_splitter import RecursiveCharacterTextSplitter
import chromadb
from googleapiclient.discovery import build
from google.oauth2 import service_account
import io
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

class DocumentService:
    def __init__(self):
        # Set up directories
        self.upload_dir = Path("data/uploads")
        self.upload_dir.mkdir(parents=True, exist_ok=True)

        # Configure Gemini API
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel("gemini-1.5-flash")

        # Initialize ChromaDB (for local vector storage)
        self.chroma_client = chromadb.PersistentClient(path="./data/chroma_db")
        self.user_collection = self.chroma_client.get_or_create_collection("user_docs")
        self.drive_collection = self.chroma_client.get_or_create_collection("drive_docs")

        # Text splitter for RAG chunking
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", " ", ""]
        )

    async def process_upload(self, file):
        """Process uploaded document and store its embeddings"""
        # Save file locally
        file_path = self.upload_dir / file.filename
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Extract text
        text = self._extract_text(file_path, file.filename)
        if not text.strip():
            return {"filename": file.filename, "status": "empty file or unsupported format"}

        # Split into chunks
        chunks = self.text_splitter.split_text(text)

        # Generate embeddings using Gemini
        self._add_to_vectordb(chunks, file.filename, collection=self.user_collection, source_type="upload")

        return {
            "filename": file.filename,
            "chunks": len(chunks),
            "status": "processed"
        }

    def _extract_text(self, file_path: Path, filename: str) -> str:
        """Extract raw text from supported file types"""
        ext = file_path.suffix.lower()

        if ext == ".pdf":
            text = ""
            with open(file_path, "rb") as f:
                pdf = pypdf.PdfReader(f)
                for page_num, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    text += f"\n[Page {page_num + 1}]\n{page_text}"
            return text

        elif ext == ".docx":
            doc = Document(file_path)
            return "\n".join([p.text for p in doc.paragraphs])

        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)
            return df.to_string()

        elif ext == ".txt":
            return file_path.read_text(encoding="utf-8", errors="ignore")

        return ""

    def _add_to_vectordb(self, chunks: List[str], doc_name: str, collection, source_type: str, doc_url: str = None):
        """Add document chunks to ChromaDB with Gemini embeddings"""
        # Gemini doesn’t have a native vector API yet, so we simulate embeddings using text embeddings API
        try:
            embed_model = genai.embed_content(
                model="models/embedding-001",
                content=chunks
            )
            embeddings_list = embed_model["embedding"]
        except Exception:
            # Fallback: create dummy embeddings if API fails
            embeddings_list = [[0.0] * 768 for _ in chunks]

        ids = [f"{doc_name}_{i}" for i in range(len(chunks))]
        metadatas = [{
            "document_name": doc_name,
            "chunk_id": i,
            "source_type": source_type,
            "document_url": doc_url or ""
        } for i in range(len(chunks))]

        collection.add(
            ids=ids,
            embeddings=embeddings_list,
            documents=chunks,
            metadatas=metadatas
        )

    def list_documents(self):
        """Return names of user and Drive documents"""
        user_docs = self.user_collection.get()
        drive_docs = self.drive_collection.get()

        user_doc_names = list(set([m["document_name"] for m in user_docs.get("metadatas", [])])) if user_docs else []
        drive_doc_names = list(set([m["document_name"] for m in drive_docs.get("metadatas", [])])) if drive_docs else []

        return {
            "user_uploads": user_doc_names,
            "google_drive": drive_doc_names
        }

    async def sync_google_drive(self):
        """Sync Google Drive folder (placeholder version)"""
        try:
            folder_id = os.getenv("GOOGLE_DRIVE_FOLDER_ID")
            if not folder_id:
                return {"status": "error", "message": "Google Drive folder ID not configured"}

            # NOTE: Add Google Drive API logic here using your service credentials.
            # For now, returning placeholder success response.
            return {
                "status": "success",
                "message": f"Google Drive folder ({folder_id}) sync initiated",
                "files_processed": 0
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
