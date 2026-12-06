"""LLM service: translates natural language to SQL using Groq."""
import logging
from groq import Groq
from fastapi import HTTPException
from app.core.config import get_settings

logger = logging.getLogger(__name__)

def get_schema_definition(conn) -> str:
    """Reads the database schema to provide context to the LLM."""
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    schema = ""
    for (table_name,) in tables:
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        col_defs = [f"{col[1]} {col[2]}" for col in columns]
        schema += f"Table {table_name}: {', '.join(col_defs)}\n"
    return schema

def generate_sql(question: str, schema: str) -> str:
    """Calls Groq to generate a SQLite query based on the question and schema."""
    settings = get_settings()
    if not settings.groq_api_key:
        raise HTTPException(status_code=500, detail="LLM API key not configured.")

    client = Groq(api_key=settings.groq_api_key, timeout=settings.groq_timeout_seconds)
    
    system_prompt = (
        "You are an expert SQLite developer. Given a database schema and a user question, "
        "output ONLY a valid, read-only SQLite query that answers the question. "
        "Do NOT wrap the output in markdown blocks. Do NOT include explanations. "
        "Only output the raw SQL string."
    )
    
    user_prompt = f"Schema:\n{schema}\n\nQuestion: {question}"

    try:
        response = client.chat.completions.create(
            model=settings.groq_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.0,
        )
        sql = response.choices[0].message.content.strip()
        
        # Clean up markdown formatting if the LLM hallucinated it
        if sql.startswith("```sql"):
            sql = sql[6:]
        if sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
            
        return sql.strip()
        
    except Exception as e:
        logger.error(f"LLM generation failed: {str(e)}")
        raise HTTPException(status_code=502, detail="Failed to generate SQL from LLM.")
