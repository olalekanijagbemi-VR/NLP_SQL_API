import pytest
from unittest.mock import MagicMock, patch
from app.services.llm import generate_sql

# We mock the Groq client so we don't spend API credits during tests
@patch("app.services.llm.Groq")
def test_generate_sql_success(mock_groq):
    # Setup mock response
    mock_client = MagicMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock()]
    mock_completion.choices[0].message.content = "SELECT * FROM orders"
    mock_client.chat.completions.create.return_value = mock_completion
    mock_groq.return_value = mock_client

    # Call function
    sql = generate_sql("Show me all orders", "Table orders: id INTEGER, amount REAL")
    
    # Assertions
    assert sql == "SELECT * FROM orders"
    mock_client.chat.completions.create.assert_called_once()

@patch("app.services.llm.Groq")
def test_generate_sql_strips_markdown(mock_groq):
    mock_client = MagicMock()
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock()]
    mock_completion.choices[0].message.content = "```sql\nSELECT COUNT(*) FROM orders\n```"
    mock_client.chat.completions.create.return_value = mock_completion
    mock_groq.return_value = mock_client

    sql = generate_sql("How many orders?", "Table orders: id INTEGER")
    
    assert sql == "SELECT COUNT(*) FROM orders"
