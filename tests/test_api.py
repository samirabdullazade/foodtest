import pytest
from io import BytesIO
from fastapi.testclient import TestClient
from src.api import app

client = TestClient(app)

def test_api_analyze_rejects_invalid_file_type():
    """Sistemin JPEG/PNG formatından kənar faylları rədd etdiyini yoxlayır."""
    file_data = {"file": ("test.txt", BytesIO(b"dummy text content"), "text/plain")}
    response = client.post("/analyze", files=file_data)
    
    assert response.status_code == 400
    assert "Only JPEG or PNG" in response.json()["detail"]

def test_api_analyze_rejects_large_file():
    """5MB-dan böyük faylların rədd edildiyini test edir."""
    large_data = b"0" * (6 * 1024 * 1024)
    file_data = {"file": ("large.png", BytesIO(large_data), "image/png")}
    response = client.post("/analyze", files=file_data)
    
    assert response.status_code == 400
    assert "File size cannot exceed 5MB" in response.json()["detail"]
