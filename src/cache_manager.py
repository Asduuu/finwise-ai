"""
LangChain Cache Manager Module
-------------------------------
Provides InMemoryCache and SQLiteCache configuration for LangChain LLM calls.
Implements switching between in-memory caching, persistent disk caching, or disabling cache.
"""

import os
from typing import Tuple
from langchain_community.cache import InMemoryCache, SQLiteCache
from langchain_core.globals import set_llm_cache

def setup_cache(cache_type: str, db_path: str = ".langchain_cache.db") -> Tuple[bool, str]:
    """
    Configures global LangChain LLM cache according to user selection.
    
    Args:
        cache_type: "InMemoryCache", "SQLiteCache", or "Disabled".
        db_path: Path for SQLite database file if SQLiteCache is selected.
        
    Returns:
        Tuple of (success_boolean, status_message_string)
    """
    try:
        if cache_type == "InMemoryCache":
            set_llm_cache(InMemoryCache())
            return True, "RAM In-Memory Cache Active (Fastest response for duplicate prompts during current session)."
        
        elif cache_type == "SQLiteCache":
            set_llm_cache(SQLiteCache(database_path=db_path))
            return True, f"SQLite Disk Cache Active (Persists across app restarts in '{db_path}')."
        
        else:  # Disabled / None
            set_llm_cache(None)
            return True, "LLM Cache Disabled (All queries will generate live API calls)."
            
    except Exception as e:
        return False, f"Failed to initialize {cache_type}: {str(e)}"

def clear_sqlite_cache(db_path: str = ".langchain_cache.db") -> bool:
    """Removes SQLite cache database file if it exists."""
    try:
        if os.path.exists(db_path):
            os.remove(db_path)
            return True
        return False
    except Exception:
        return False
