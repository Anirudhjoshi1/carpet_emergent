import lancedb
from pathlib import Path
import os
from datetime import datetime
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path: str = "./data/lancedb"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.db = lancedb.connect(db_path)
        self.table_name = "carpets"
        self._ensure_table()
    
    def _ensure_table(self):
        """Ensure the carpets table exists"""
        try:
            self.table = self.db.open_table(self.table_name)
            logger.info(f"Opened existing table '{self.table_name}'")
        except Exception as e:
            logger.info(f"Creating new table '{self.table_name}'")
            # Create with initial empty schema - will be populated on first insert
            self.table = None
    
    def add_carpet(self, record: dict) -> str:
        """Add a new carpet record to the database"""
        try:
            if self.table is None:
                # First record - create table
                self.table = self.db.create_table(self.table_name, data=[record])
                logger.info(f"Created table '{self.table_name}' with first record")
            else:
                # Add to existing table
                self.table.add([record])
                logger.info(f"Added record with id: {record.get('id')}")
            return record.get('id')
        except Exception as e:
            logger.error(f"Error adding carpet: {e}")
            raise
    
    def search_by_vector(self, query_vector: list, limit: int = 10) -> list:
        """Search for similar carpets using vector similarity"""
        if self.table is None:
            return []
        
        try:
            results = (
                self.table
                .search(query_vector)
                .limit(limit)
                .to_list()
            )
            return results
        except Exception as e:
            logger.error(f"Error searching: {e}")
            return []
    
    def get_all_carpets(self, limit: int = 100) -> list:
        """Get all carpets from the database"""
        if self.table is None:
            return []
        
        try:
            results = self.table.to_pandas().to_dict('records')
            return results[:limit]
        except Exception as e:
            logger.error(f"Error getting all carpets: {e}")
            return []
    
    def delete_carpet(self, carpet_id: str) -> bool:
        """Delete a carpet by ID"""
        if self.table is None:
            return False
        
        try:
            self.table.delete(f"id = '{carpet_id}'")
            logger.info(f"Deleted carpet with id: {carpet_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting carpet: {e}")
            return False

# Singleton instance
_db_instance = None

def get_db() -> DatabaseManager:
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseManager()
    return _db_instance
