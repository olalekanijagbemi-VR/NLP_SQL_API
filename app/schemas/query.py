from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    question: str = Field(..., description="Natural language question to ask the database", min_length=3)
    db_id: str = Field(..., description="The ID of the database (filename without .sqlite)", example="sales")

class QueryResponse(BaseModel):
    sql: str = Field(..., description="The generated SQL query")
    columns: list[str] = Field(..., description="The column names from the result set")
    rows: list[list] = Field(..., description="The rows returned by the query")
    row_count: int = Field(..., description="Number of rows returned")
    latency_ms: int = Field(..., description="Time taken to process the request in milliseconds")
