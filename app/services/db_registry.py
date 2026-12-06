"""Database registry: safely maps db_id to SQLite file paths."""
import logging
from pathlib import Path
from fastapi import HTTPException
from app.core.config import get_settings

logger = logging.getLogger(__name__)

def get_db_path(db_id: str) -> Path:
    """Return the absolute path to a SQLite DB, ensuring it stays within DATA_DIR."""
    settings = get_settings()
    data_dir = settings.data_path
    
    # Enforce .sqlite extension
    if not db_id.endswith(".sqlite"):
        db_id = f"{db_id}.sqlite"
        
    target_path = (data_dir / db_id).resolve()
    
    # Security check: ensure path is strictly within data_dir
    if data_dir not in target_path.parents:
        logger.warning(f"Path traversal attempt blocked: {db_id}")
        raise HTTPException(status_code=400, detail="Invalid database ID.")
        
    if not target_path.is_file():
        logger.warning(f"Database not found: {db_id}")
        raise HTTPException(status_code=404, detail="Database not found.")
        
    return target_path

def list_available_dbs() -> list[str]:
    """List all valid .sqlite files in the data directory."""
    settings = get_settings()
    data_dir = settings.data_path
    if not data_dir.exists():
        return []
    return [f.name.replace(".sqlite", "") for f in data_dir.glob("*.sqlite") if f.is_file()]
