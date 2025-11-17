import requests
import time

BACKEND_URL = "http://localhost:8000"

def test_health():
    """Check if backend is running"""
    response = requests.get(f"{BACKEND_URL}/health")
    assert response.status_code == 200, "❌ Health check failed"
    print("✅ Health check passed")

def test_upload():
    """Upload a sample text file"""
    test_content = b"Sample medical document content"
    files = {"files": ("test.txt", test_content, "text/plain")}
    response = requests.post(f"{BACKEND_URL}/api/documents/upload", files=files)
    assert response.status_code == 200, "❌ Document upload failed"
    print("✅ Document upload passed")

def test_query():
    """Send a test query to Gemini RAG backend"""
    data = {
        "query": "What information do you have?",
        "session_id": "test_session"
    }
    response = requests.post(f"{BACKEND_URL}/api/chat/query", json=data)
    assert response.status_code == 200, "❌ Query endpoint failed"
    
    result = response.json()
    print("✅ Query test passed")
    print("\n--- Response Received ---")
    print(result)
    print("-------------------------")

if __name__ == "__main__":
    print("Running system tests...")
    time.sleep(1)
    test_health()
    test_upload()
    test_query()
    print("\n🎉 All tests completed successfully!")
