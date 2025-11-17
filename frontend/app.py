import streamlit as st
import requests
import json
from datetime import datetime

# Configure page
st.set_page_config(
    page_title="Medical RAG Assistant",
    page_icon="🏥",
    layout="wide"
)

# Backend URL
BACKEND_URL = "http://localhost:8000"

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'session_id' not in st.session_state:
    st.session_state.session_id = f"session_{datetime.now().timestamp()}"

# Title
st.title("🏥 Medical Document Assistant")
st.markdown("Upload medical documents and ask questions with AI-powered assistance")

# Sidebar - Document Management
with st.sidebar:
    st.header("📁 Document Management")
    
    # File upload
    uploaded_files = st.file_uploader(
        "Upload Medical Documents",
        type=['pdf', 'docx', 'xlsx', 'txt'],
        accept_multiple_files=True,
        help="Supported: PDF, Word, Excel, Text files"
    )
    
    if uploaded_files and st.button("Process Documents", type="primary"):
        with st.spinner("Processing documents..."):
            files = [("files", (f.name, f, f.type)) for f in uploaded_files]
            try:
                response = requests.post(f"{BACKEND_URL}/api/documents/upload", files=files)
                if response.status_code == 200:
                    st.success(f"✅ Processed {len(uploaded_files)} documents!")
                else:
                    st.error("Failed to process documents")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    st.divider()
    
    # Google Drive sync
    st.subheader("☁️ Google Drive")
    if st.button("Sync Google Drive"):
        with st.spinner("Syncing..."):
            try:
                response = requests.get(f"{BACKEND_URL}/api/drive/sync")
                if response.status_code == 200:
                    st.success("✅ Google Drive synced!")
                else:
                    st.warning("⚠️ Sync incomplete")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    
    st.divider()
    
    # List documents
    if st.button("📋 View All Documents"):
        try:
            response = requests.get(f"{BACKEND_URL}/api/documents")
            if response.status_code == 200:
                data = response.json()
                st.write("**Uploaded:**", len(data.get('user_uploads', [])))
                st.write("**Google Drive:**", len(data.get('google_drive', [])))
                with st.expander("See document list"):
                    st.json(data)
        except Exception as e:
            st.error(f"Error: {str(e)}")

# Main chat interface
st.header("💬 Chat with Your Documents")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Display citations if available
        if "citations" in message and message["citations"]:
            with st.expander("📚 View Sources"):
                for i, citation in enumerate(message["citations"]):
                    st.markdown(f"**Source {i+1}: {citation['document_name']}**")
                    if citation.get('document_url'):
                        st.markdown(f"[Open Document]({citation['document_url']})")
                    if citation.get('chunk_text'):
                        st.caption(citation['chunk_text'])
                    st.divider()

# Chat input
if prompt := st.chat_input("Ask a question about your medical documents..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{BACKEND_URL}/api/chat/query",
                    json={
                        "query": prompt,
                        "session_id": st.session_state.session_id
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    answer = data['answer']
                    citations = data.get('citations', [])
                    
                    st.markdown(answer)
                    
                    # Show citations
                    if citations:
                        with st.expander("📚 View Sources"):
                            for i, citation in enumerate(citations):
                                st.markdown(f"**Source {i+1}: {citation['document_name']}**")
                                if citation.get('document_url'):
                                    st.markdown(f"[Open Document]({citation['document_url']})")
                                if citation.get('chunk_text'):
                                    st.caption(citation['chunk_text'])
                                st.divider()
                    
                    # Save to session
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "citations": citations
                    })
                else:
                    st.error("Failed to get response")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Footer
st.divider()
st.caption("🏥 Medical Document Assistant | Powered by AI")