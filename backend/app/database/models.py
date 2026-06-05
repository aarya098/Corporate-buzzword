"""SQLite Database Models"""

import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
import json
import os

DB_PATH = os.getenv("DATABASE_PATH", "./data/buzzword_translator.db")


def init_db():
    """Initialize SQLite database with schema."""
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Sessions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            metadata TEXT
        )
    """)
    
    # Chat messages table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            mode TEXT DEFAULT 'plain_english',
            retrieved_terms TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    """)
    
    # Uploaded documents table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            filename TEXT NOT NULL,
            file_type TEXT NOT NULL,
            content TEXT NOT NULL,
            extracted_buzzwords TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    """)
    
    # Buzzword cache table (local cache from Qdrant)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS buzzword_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buzzword TEXT UNIQUE NOT NULL,
            plain_english TEXT NOT NULL,
            explanation TEXT,
            context TEXT,
            embedding_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Translation history for analytics
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS translations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            original_text TEXT NOT NULL,
            translated_text TEXT NOT NULL,
            mode TEXT NOT NULL,
            retrieved_terms TEXT,
            confidence_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions(id)
        )
    """)
    
    conn.commit()
    conn.close()


def get_db_connection():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


class SessionManager:
    """Manage user sessions."""
    
    @staticmethod
    def create_session(session_id: str, user_id: str, title: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Create a new session."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO sessions (id, user_id, title, metadata)
                VALUES (?, ?, ?, ?)
            """, (session_id, user_id, title, json.dumps(metadata) if metadata else None))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating session: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def get_session(session_id: str) -> Optional[Dict]:
        """Get session by ID."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    @staticmethod
    def get_user_sessions(user_id: str) -> List[Dict]:
        """Get all sessions for a user."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM sessions 
            WHERE user_id = ? 
            ORDER BY updated_at DESC
        """, (user_id,))
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    @staticmethod
    def update_session(session_id: str, title: Optional[str] = None, metadata: Optional[Dict] = None) -> bool:
        """Update session."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            if title and metadata:
                cursor.execute("""
                    UPDATE sessions 
                    SET title = ?, metadata = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (title, json.dumps(metadata), session_id))
            elif title:
                cursor.execute("""
                    UPDATE sessions 
                    SET title = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (title, session_id))
            elif metadata:
                cursor.execute("""
                    UPDATE sessions 
                    SET metadata = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (json.dumps(metadata), session_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating session: {e}")
            return False
        finally:
            conn.close()


class ChatManager:
    """Manage chat messages."""
    
    @staticmethod
    def add_message(session_id: str, role: str, content: str, mode: str = "plain_english", 
                   retrieved_terms: Optional[List[Dict]] = None) -> bool:
        """Add a message to chat history."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            terms_json = json.dumps(retrieved_terms) if retrieved_terms else None
            cursor.execute("""
                INSERT INTO chat_messages (session_id, role, content, mode, retrieved_terms)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, role, content, mode, terms_json))
            
            # Update session updated_at
            cursor.execute("""
                UPDATE sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = ?
            """, (session_id,))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding message: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def get_session_messages(session_id: str, limit: int = 100) -> List[Dict]:
        """Get messages for a session."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM chat_messages 
            WHERE session_id = ? 
            ORDER BY created_at ASC
            LIMIT ?
        """, (session_id, limit))
        rows = cursor.fetchall()
        conn.close()
        
        messages = []
        for row in rows:
            msg = dict(row)
            if msg['retrieved_terms']:
                msg['retrieved_terms'] = json.loads(msg['retrieved_terms'])
            messages.append(msg)
        
        return messages


class DocumentManager:
    """Manage uploaded documents."""
    
    @staticmethod
    def add_document(session_id: str, filename: str, file_type: str, content: str, 
                    extracted_buzzwords: Optional[List[str]] = None) -> bool:
        """Add uploaded document."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            buzzwords_json = json.dumps(extracted_buzzwords) if extracted_buzzwords else None
            cursor.execute("""
                INSERT INTO documents (session_id, filename, file_type, content, extracted_buzzwords)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, filename, file_type, content, buzzwords_json))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding document: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def get_session_documents(session_id: str) -> List[Dict]:
        """Get all documents in a session."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM documents 
            WHERE session_id = ? 
            ORDER BY created_at DESC
        """, (session_id,))
        rows = cursor.fetchall()
        conn.close()
        
        documents = []
        for row in rows:
            doc = dict(row)
            if doc['extracted_buzzwords']:
                doc['extracted_buzzwords'] = json.loads(doc['extracted_buzzwords'])
            documents.append(doc)
        
        return documents


class BuzzwordCacheManager:
    """Manage local buzzword cache."""
    
    @staticmethod
    def cache_buzzword(buzzword: str, plain_english: str, explanation: str = "", 
                      context: str = "", embedding_id: Optional[str] = None) -> bool:
        """Cache a buzzword translation."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO buzzword_cache 
                (buzzword, plain_english, explanation, context, embedding_id, updated_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (buzzword, plain_english, explanation, context, embedding_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error caching buzzword: {e}")
            return False
        finally:
            conn.close()
    
    @staticmethod
    def get_cached_buzzword(buzzword: str) -> Optional[Dict]:
        """Get cached buzzword."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM buzzword_cache WHERE buzzword = ?", (buzzword,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    @staticmethod
    def get_all_cached_buzzwords() -> List[Dict]:
        """Get all cached buzzwords."""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM buzzword_cache ORDER BY buzzword ASC")
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]


class TranslationHistoryManager:
    """Manage translation history for analytics."""
    
    @staticmethod
    def record_translation(session_id: str, original_text: str, translated_text: str, 
                          mode: str, retrieved_terms: Optional[List[Dict]] = None, 
                          confidence_score: Optional[float] = None) -> bool:
        """Record a translation."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            terms_json = json.dumps(retrieved_terms) if retrieved_terms else None
            cursor.execute("""
                INSERT INTO translations 
                (session_id, original_text, translated_text, mode, retrieved_terms, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (session_id, original_text, translated_text, mode, terms_json, confidence_score))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error recording translation: {e}")
            return False
        finally:
            conn.close()
