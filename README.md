# NLP_SQL_API

A production-grade, headless analytics API. Send a natural language question and a database ID, and the API returns the generated SQL query along with the JSON data results.

## 🚀 Live Demo
**URL:** `https://nlp-sql-api.onrender.com`
**Interactive Docs (Swagger):** `https://nlp-sql-api.onrender.com/docs`

*(Note: The live demo is hosted on Render's free tier and may take ~50 seconds to spin up on the first request).*

## 🛠 Tech Stack
- **Framework:** FastAPI (Python 3.12)
- **LLM:** Groq (openai/gpt-oss-20b)
- **Database:** SQLite
- **Testing:** Pytest, HTTPX
- **Deployment:** Docker, Render, GitHub Actions (CI/CD)

## 📡 How to Use

### 1. Authentication
All requests require an API Key passed in the header:
`X-API-Key: <your_api_key>`

### 2. Endpoints

**Health Check**
`GET /health` -> Returns `{"status":"ok"}`

**Natural Language Query**
`POST /v1/query`

**Example Request:**
```bash
curl -X POST https://nlp-sql-api.onrender.com/v1/query \
-H "Content-Type: application/json" \
-H "X-API-Key: my-secret-key-123" \
-d '{"question": "how many orders are there?", "db_id": "sales"}'