import sqlite3
import time
from fastapi import APIRouter, Depends, Request
from app.schemas.query import QueryRequest, QueryResponse
from app.services.db_registry import get_db_path
from app.services.llm import get_schema_definition, generate_sql
from app.api.deps import verify_api_key
from app.core.config import get_settings
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

@router.post("/query", response_model=QueryResponse)
@limiter.limit(get_settings().rate_limit)
async def execute_query(
    request: Request,
    payload: QueryRequest,
    api_key: str = Depends(verify_api_key)
):
    start_time = time.perf_counter()
    settings = get_settings()
    
    # 1. Get safe path to DB
    db_path = get_db_path(payload.db_id)
    
    # 2. Connect to DB and get schema
    conn = sqlite3.connect(db_path)
    try:
        schema = get_schema_definition(conn)
        
        # 3. Generate SQL
        generated_sql = generate_sql(payload.question, schema)
        
        # 4. Execute SQL
        cursor = conn.cursor()
        cursor.execute(generated_sql)
        
        # 5. Fetch results (enforce row limit)
        rows_raw = cursor.fetchmany(settings.max_rows)
        rows = [list(row) for row in rows_raw]
        
        columns = [description[0] for description in cursor.description] if cursor.description else []
        
    finally:
        conn.close()
        
    latency_ms = int((time.perf_counter() - start_time) * 1000)
    
    return QueryResponse(
        sql=generated_sql,
        columns=columns,
        rows=rows,
        row_count=len(rows),
        latency_ms=latency_ms
    )
