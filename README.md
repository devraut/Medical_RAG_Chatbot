# Medical Document RAG Assistant 🏥

AI-powered assistant for healthcare organizations to manage and query medical documents with citations.

## Features ✨

- 📄 **Multi-format Support**: PDF, Word, Excel, Images
- 🤖 **AI Q&A**: Google Gemini powered question answering
- 📚 **Source Citations**: Every answer includes document references
- ☁️ **Google Drive Integration**: Sync and query cloud documents
- 💬 **Conversation Memory**: Natural multi-turn conversations
- 🔍 **No Hallucinations**: Answers only from provided documents

## Architecture
```
┌─────────────┐
│  Streamlit  │  Frontend (Port 8501)
│   Frontend  │
└──────┬──────┘
       │ REST API
┌──────▼──────┐
│   FastAPI   │  Backend (Port 8000)
│   Backend   │
└──────┬──────┘
       │
   ┌───▼───────┐
   │ ChromaDB  │  Vector Store
   │  Gemini   │  LLM & Embeddings
   └───────────┘
```

## Tech Stack

**Backend:**
- FastAPI (API framework)
- LangChain (RAG orchestration)
- ChromaDB (Vector database)
- Google Gemini Pro (LLM)
- Google Gemini Embeddings (text-embedding-004)

**Frontend:**
- Streamlit (UI framework)

**Document Processing:**
- PyPDF (PDF extraction)
- python-docx (Word files)
- pandas (Excel files)
- pytesseract (OCR)

**Cloud Integration:**
- Google Drive API (Document sync)

## Quick Start

### 1. Setup Environment
```bash
# Clone repository
git clone <your-repo-url>
cd medical-rag-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

Create `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
GOOGLE_DRIVE_FOLDER_ID=your_folder_id_here
```

**Get Google API Key:**
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy and paste into `.env` file

**Get Google Drive Folder ID:**
- From the Drive link: `https://drive.google.com/drive/folders/FOLDER_ID_HERE`
- Extract the `FOLDER_ID_HERE` part

### 3. Run Backend
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Backend will be available at: http://localhost:8000

### 4. Run Frontend
```bash
# Open new terminal
cd frontend
streamlit run app.py
```

Frontend will open automatically at: http://localhost:8501

## API Endpoints

### Health Check
- `GET /health` - Check API status

### Documents
- `POST /api/documents/upload` - Upload documents
```bash
  curl -X POST "http://localhost:8000/api/documents/upload" \
    -F "files=@document.pdf"
```
- `GET /api/documents` - List all documents
```bash
  curl "http://localhost:8000/api/documents"
```

### Chat
- `POST /api/chat/query` - Ask questions with RAG
```bash
  curl -X POST "http://localhost:8000/api/chat/query" \
    -H "Content-Type: application/json" \
    -d '{
      "query": "What are the patient symptoms?",
      "session_id": "user_123"
    }'
```

**Response Format:**
```json
{
  "answer": "Based on the medical records...",
  "citations": [
    {
      "document_name": "patient_report.pdf",
      "document_url": "https://drive.google.com/file/d/...",
      "page_number": 3,
      "chunk_text": "Relevant excerpt from document..."
    }
  ]
}
```

### Google Drive
- `GET /api/drive/sync` - Sync Google Drive documents
```bash
  curl "http://localhost:8000/api/drive/sync"
```

## Usage Guide

### 1. Upload Documents
- Click **"Upload Medical Documents"** in sidebar
- Select PDF, Word, Excel, or text files
- Click **"Process Documents"** button
- Wait for success confirmation

### 2. Sync Google Drive
- Click **"Sync Google Drive"** button
- System will index all documents from configured Drive folder
- Check document count to verify

### 3. Ask Questions
- Type your question in the chat input box
- Press Enter or click Send
- View AI response with citations
- Click **"View Sources"** to see referenced documents
- Click document links to open original files

### 4. View Conversation History
- Scroll up to see previous messages
- System maintains context across conversation
- Each session preserves last 10 exchanges

## Project Structure
```
medical-rag-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py                      # FastAPI application
│   │   ├── services/
│   │   │   ├── document_service.py      # Document processing & vector DB
│   │   │   ├── rag_service.py           # RAG query handling
│   │   │   └── google_drive_service.py  # Google Drive integration
│   │   └── models/
│   │       └── schemas.py               # Pydantic data models
│   ├── data/
│   │   ├── uploads/                     # User uploaded documents
│   │   ├── google_drive/                # Synced Drive documents
│   │   └── chroma_db/                   # Vector database storage
│   └── requirements.txt
├── frontend/
│   └── app.py                           # Streamlit interface
├── .env                                 # Configuration (DO NOT COMMIT)
├── .gitignore
└── README.md
```

## Dependencies
```txt
# Core Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
streamlit==1.28.1

# Google AI
google-generativeai==0.3.1
langchain-google-genai==0.0.6

# RAG Components
langchain==0.1.0
chromadb==0.4.18

# Document Processing
pypdf==3.17.1
python-docx==1.1.0
pandas==2.1.3
openpyxl==3.1.2
Pillow==10.1.0
pytesseract==0.3.10

# Google Drive
google-api-python-client==2.108.0
google-auth-httplib2==0.1.1
google-auth-oauthlib==1.1.0

# Utilities
python-multipart==0.0.6
pydantic==2.5.0
python-dotenv==1.0.0
```

## Features Implemented

### ✅ Core Requirements (Part 1)
- [x] Multi-format document upload (PDF, Word, Excel, TXT)
- [x] Q&A using only document content
- [x] Source citations with document names
- [x] Chunk-level references
- [x] Google Drive integration
- [x] Clickable links to Drive files
- [x] Multi-turn conversation memory
- [x] No hallucination (grounded responses only)

### ✅ Backend & Frontend (Part 3)
- [x] RESTful API with FastAPI
- [x] Interactive Streamlit frontend
- [x] Document upload interface
- [x] Chat interface with citations
- [x] Session management

### 🚧 Advanced Features (Optional)
- [ ] Report generation with PDF export
- [ ] LLM function calling for structured reports
- [ ] Agentic workflow
- [ ] Docker containerization
- [ ] Cloud deployment

## Configuration

### Environment Variables

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `GOOGLE_API_KEY` | Google Gemini API key | Yes | `AIzaSy...` |
| `GOOGLE_DRIVE_FOLDER_ID` | Google Drive folder ID | Yes | `1a2b3c4d...` |

### Model Settings

The system uses the following Gemini models:

- **LLM**: `gemini-1.5-pro` (for question answering)
- **Embeddings**: `models/text-embedding-004` (for semantic search)

**To change models**, edit `backend/app/services/rag_service.py`:
```python
self.llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",  # Faster, cheaper option
    temperature=0
)
```

### Vector Database Settings

**Chunk Settings** (in `document_service.py`):
```python
chunk_size = 800      # Tokens per chunk
chunk_overlap = 200   # Overlap between chunks
```

**Retrieval Settings** (in `rag_service.py`):
```python
k = 5  # Number of chunks to retrieve
```

## Google Drive Setup (Detailed)

### Option 1: Service Account (Recommended for Production)

1. **Create Google Cloud Project**
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create new project

2. **Enable Google Drive API**
   - Navigate to "APIs & Services" > "Library"
   - Search "Google Drive API"
   - Click Enable

3. **Create Service Account**
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "Service Account"
   - Fill in details and create

4. **Download Credentials**
   - Click on created service account
   - Go to "Keys" tab
   - Click "Add Key" > "Create New Key" > "JSON"
   - Save as `backend/service-account-key.json`

5. **Share Drive Folder**
   - Open Google Drive folder
   - Click Share
   - Add service account email (found in JSON file)
   - Give "Viewer" permission

6. **Update .env**
```env
   GOOGLE_DRIVE_FOLDER_ID=extracted_from_drive_url
```

### Option 2: Manual Sync (Quickest for Development)

1. Download files from Google Drive manually
2. Place in `backend/data/google_drive/`
3. Create `backend/data/drive_links.json`:
```json
   {
     "document1.pdf": "https://drive.google.com/file/d/FILE_ID/view",
     "document2.docx": "https://drive.google.com/file/d/FILE_ID/view"
   }
```
4. System will load them on startup

## Troubleshooting

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### "Invalid API key" error
- Verify `GOOGLE_API_KEY` in `.env`
- Check key at [Google AI Studio](https://makersuite.google.com/app/apikey)

### ChromaDB errors
```bash
# Clear database and restart
rm -rf backend/data/chroma_db/
```

### Google Drive sync fails
- Verify `GOOGLE_DRIVE_FOLDER_ID` is correct
- Check service account has folder access
- Ensure `service-account-key.json` exists

### Documents not appearing in search
- Check upload success message
- Verify documents in `data/uploads/`
- Restart backend to rebuild index

## Performance Optimization

### Speed up embeddings
Use Gemini Flash for faster processing:
```python
# In document_service.py
from langchain_google_genai import GoogleGenerativeAIEmbeddings

self.embeddings = GoogleGenerativeAIEmbeddings(
    model="models/embedding-001"  # Faster option
)
```

### Reduce chunk size
For faster retrieval:
```python
chunk_size = 500      # Smaller chunks
chunk_overlap = 100
```

### Increase cache
For better performance:
```python
self.chroma_client = chromadb.PersistentClient(
    path="./data/chroma_db",
    settings=Settings(anonymized_telemetry=False)
)
```

## Testing

### Run backend tests
```bash
cd backend
python test_system.py
```

### Test API endpoints
```bash
# Health check
curl http://localhost:8000/health

# Upload test
curl -X POST http://localhost:8000/api/documents/upload \
  -F "files=@test.pdf"

# Query test
curl -X POST http://localhost:8000/api/chat/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "session_id": "test"}'
```

## Deployment

### Docker (Coming Soon)
```dockerfile
# Dockerfile example
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

### Cloud Platforms

**Recommended platforms:**
- **Google Cloud Run**: Native Gemini integration
- **Railway**: Easy deployment with free tier
- **Render**: Simple setup with automatic deploys

## Security Considerations

⚠️ **Important Security Notes:**

1. **Never commit `.env` file** - Add to `.gitignore`
2. **Keep API keys secret** - Don't share in code
3. **Use service accounts** - Don't use personal credentials
4. **Validate uploads** - Check file types and sizes
5. **Rate limiting** - Implement for production use

## Limitations

- **Gemini API Rate Limits**: 60 requests per minute (free tier)
- **Document Size**: Large PDFs (>10MB) may be slow
- **Conversation Memory**: Limited to last 10 exchanges
- **File Types**: Limited to PDF, DOCX, XLSX, TXT
- **OCR**: Requires tesseract installation for images

## Future Enhancements

- [ ] Report generation with customizable sections
- [ ] Advanced table and chart extraction
- [ ] Multi-language document support
- [ ] Real-time collaboration features
- [ ] Advanced analytics dashboard
- [ ] Export conversation history
- [ ] Custom embedding models
- [ ] Batch document processing
- [ ] User authentication and roles
- [ ] Audit logging

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Create an issue on GitHub
- Check existing documentation
- Review troubleshooting section

## Acknowledgments

- **Google Gemini**: AI model provider
- **LangChain**: RAG framework
- **ChromaDB**: Vector database
- **Streamlit**: Frontend framework
- **FastAPI**: Backend framework

---

**Built with ❤️ for healthcare professionals**

*Last updated: November 2025*