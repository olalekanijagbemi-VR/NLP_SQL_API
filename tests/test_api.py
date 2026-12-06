from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app
from app.core.config import get_settings

client = TestClient(app)
settings = get_settings()

# Use the first key from .env for the test
import os
TEST_API_KEY = os.environ.get('API_KEYS', 'dev-key-change-me')

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_query_unauthorized():
    # No API key
    response = client.post("/v1/query", json={"question": "show all orders", "db_id": "sales"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API Key"

@patch("app.services.llm.generate_sql")
def test_query_success(mock_generate_sql):
    # We mock the LLM to return a known SQL query
    mock_generate_sql.return_value = "SELECT * FROM orders LIMIT 2"
    
    headers = {"X-API-Key": TEST_API_KEY}
    payload = {"question": "show me two orders", "db_id": "sales"}
    
    response = client.post("/v1/query", json=payload, headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify SQL and response structure
    assert data["sql"].rstrip(";").strip() == "SELECT * FROM orders LIMIT 2"
    assert "product" in data["columns"]
    assert data["row_count"] == 2
    assert len(data["rows"]) == 2
    assert "latency_ms" in data
