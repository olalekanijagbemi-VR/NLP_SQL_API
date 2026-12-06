import pytest
from fastapi import HTTPException
from app.services.db_registry import get_db_path, list_available_dbs

def test_list_dbs():
    dbs = list_available_dbs()
    assert "sales" in dbs

def test_get_valid_db():
    path = get_db_path("sales")
    assert path.name == "sales.sqlite"
    assert path.is_file()

def test_path_traversal_blocked():
    with pytest.raises(HTTPException) as excinfo:
        get_db_path("../sales")
    assert excinfo.value.status_code == 400

def test_missing_db():
    with pytest.raises(HTTPException) as excinfo:
        get_db_path("does_not_exist")
    assert excinfo.value.status_code == 404
