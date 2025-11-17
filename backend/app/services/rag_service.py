import os
import chromadb
import google.generativeai as genai
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

class RAGService:
    def __init__(self):
        # Configure Gemini API
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel("gemini-1.5-flash")

        # Initialize ChromaDB client (for vector retrieval)
        self.chroma_client = chromadb.PersistentClient(path="./data/chroma_db")

        try:
            self.user_collection = self.chroma_client.get_collection("user_docs")
            self.drive_collection = self.chroma_client.get_collection("drive_docs")
        except:
            self.user_collection = None
            self.drive_collection = None

        # Simple in-memory conversation history
        self.conversations = {}

    async def query(self, query: str, session_id: str):
        """Process query with RAG using Gemini"""
        # Retrieve relevant document chunks
        retrieved_docs = self._retrieve_documents(query)

        if not retrieved_docs:
            return {
                "answer": "I don't have information about this in the provided documents.",
                "citations": []
            }

        # Build RAG context
        context = self._build_context(retrieved_docs)
        history = self.conversations.get(session_id, [])

        # Build system + user prompts
        system_prompt = (
            "You are a helpful **medical document assistant**. "
            "Answer questions **only** using the provided context from medical documents.\n\n"
            "CRITICAL RULES:\n"
            "1. If the answer is not in the context, say: \"I don't have this information in the provided documents.\"\n"
            "2. Always cite your sources as [Source: document_name].\n"
            "3. Be medically accurate and concise.\n"
            "4. Never invent information not found in the context.\n"
        )

        user_prompt = f"""
{system_prompt}

Context from documents:
{context}

Previous conversation:
{self._format_history(history)}

Question: {query}

Answer the question using ONLY the context above. Include citations for facts.
"""

        # Call Gemini model
        response = self.model.generate_content(user_prompt)
        answer = response.text.strip() if hasattr(response, "text") else "No response generated."

        # Create citations from retrieved documents
        citations = self._create_citations(retrieved_docs)

        # Update conversation memory
        history.append({"role": "user", "content": query})
        history.append({"role": "assistant", "content": answer})
        self.conversations[session_id] = history[-10:]  # Keep last few turns

        return {
            "answer": answer,
            "citations": citations
        }

    def _retrieve_documents(self, query: str, k: int = 5):
        """Retrieve most relevant chunks from ChromaDB"""
        results = []

        # Search in user uploads
        if self.user_collection:
            user_results = self.user_collection.query(query_texts=[query], n_results=k)
            if user_results.get("documents"):
                for i in range(len(user_results["documents"][0])):
                    results.append({
                        "text": user_results["documents"][0][i],
                        "metadata": user_results["metadatas"][0][i],
                        "distance": user_results["distances"][0][i]
                    })

        # Search in Google Drive docs
        if self.drive_collection:
            drive_results = self.drive_collection.query(query_texts=[query], n_results=k)
            if drive_results.get("documents"):
                for i in range(len(drive_results["documents"][0])):
                    results.append({
                        "text": drive_results["documents"][0][i],
                        "metadata": drive_results["metadatas"][0][i],
                        "distance": drive_results["distances"][0][i]
                    })

        # Sort by similarity distance (lower = better)
        results.sort(key=lambda x: x["distance"])
        return results[:k]

    def _build_context(self, docs: List[Dict]) -> str:
        """Combine retrieved chunks into a single context block"""
        context_parts = []
        for i, doc in enumerate(docs):
            context_parts.append(
                f"[Source {i+1}: {doc['metadata']['document_name']}]\n{doc['text']}\n"
            )
        return "\n".join(context_parts)

    def _create_citations(self, docs: List[Dict]):
        """Generate structured citation data"""
        citations = []
        seen_docs = set()
        for doc in docs:
            doc_name = doc["metadata"]["document_name"]
            if doc_name not in seen_docs:
                citations.append({
                    "document_name": doc_name,
                    "document_url": doc["metadata"].get("document_url"),
                    "page_number": doc["metadata"].get("page_number"),
                    "chunk_text": doc["text"][:200] + "..."
                })
                seen_docs.add(doc_name)
        return citations

    def _format_history(self, history: List[Dict]) -> str:
        """Format previous conversation into readable string"""
        if not history:
            return "No previous conversation."
        formatted = []
        for msg in history[-4:]:
            role = msg["role"].capitalize()
            formatted.append(f"{role}: {msg['content']}")
        return "\n".join(formatted)
