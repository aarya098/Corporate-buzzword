"""FastAPI Main Application"""

import os
import uuid
import json
from datetime import datetime
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.database.models import (
    init_db, SessionManager, ChatManager, DocumentManager, 
    BuzzwordCacheManager, TranslationHistoryManager
)
from app.services.rag_pipeline import RAGPipeline
from app.utils.guardrails import SecurityGuardrails
from app.utils.document_processor import DocumentProcessor, FileManager
from app.utils.logger import app_logger, api_logger


# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title="Corporate Buzzword Translator AI",
    description="Translate corporate jargon to plain English, engineer mode, or sarcastic mode",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG pipeline
rag_pipeline = RAGPipeline()
session_manager = SessionManager()
chat_manager = ChatManager()
document_manager = DocumentManager()
buzzword_cache = BuzzwordCacheManager()
translation_history = TranslationHistoryManager()


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class TranslateRequest(BaseModel):
    text: str
    mode: str = "plain_english"  # plain_english, engineer, sarcastic
    session_id: Optional[str] = None
    use_context: bool = True


class TranslateResponse(BaseModel):
    id: str
    original_text: str
    translated_text: str
    mode: str
    retrieved_terms: List[Dict[str, Any]]
    confidence_score: float
    timestamp: str


class CreateSessionRequest(BaseModel):
    title: str
    user_id: str = "default_user"
    metadata: Optional[Dict[str, Any]] = None


class SessionResponse(BaseModel):
    session_id: str
    title: str
    created_at: str
    message_count: int


class ChatMessage(BaseModel):
    role: str  # user or assistant
    content: str
    mode: Optional[str] = None
    retrieved_terms: Optional[List[Dict]] = None


class ExtractBuzzwordsRequest(BaseModel):
    text: str


class ExtractBuzzwordsResponse(BaseModel):
    buzzwords: List[Dict[str, Any]]
    indexed_count: int


# ============================================================================
# HEALTH AND INFO ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        stats = rag_pipeline.get_rag_stats()
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "rag_stats": stats
        }
    except Exception as e:
        api_logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Service unhealthy")


@app.get("/stats")
async def get_stats():
    """Get application statistics."""
    try:
        stats = rag_pipeline.get_rag_stats()
        return {
            "timestamp": datetime.now().isoformat(),
            "rag": stats
        }
    except Exception as e:
        api_logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail="Error getting statistics")


# ============================================================================
# SESSION ENDPOINTS
# ============================================================================

@app.post("/sessions", response_model=SessionResponse)
async def create_session(request: CreateSessionRequest):
    """Create a new chat session."""
    try:
        session_id = str(uuid.uuid4())
        
        success = session_manager.create_session(
            session_id=session_id,
            user_id=request.user_id,
            title=request.title,
            metadata=request.metadata
        )
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to create session")
        
        api_logger.info(f"Created session: {session_id}")
        
        return SessionResponse(
            session_id=session_id,
            title=request.title,
            created_at=datetime.now().isoformat(),
            message_count=0
        )
    except Exception as e:
        api_logger.error(f"Error creating session: {e}")
        raise HTTPException(status_code=500, detail="Error creating session")


@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session details."""
    try:
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        messages = chat_manager.get_session_messages(session_id)
        
        return {
            "session": session,
            "message_count": len(messages),
            "last_updated": session.get("updated_at")
        }
    except HTTPException:
        raise
    except Exception as e:
        api_logger.error(f"Error getting session: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving session")


@app.get("/sessions/{user_id}/list")
async def list_user_sessions(user_id: str):
    """List all sessions for a user."""
    try:
        sessions = session_manager.get_user_sessions(user_id)
        return {
            "user_id": user_id,
            "sessions": sessions,
            "total": len(sessions)
        }
    except Exception as e:
        api_logger.error(f"Error listing sessions: {e}")
        raise HTTPException(status_code=500, detail="Error listing sessions")


# ============================================================================
# TRANSLATION ENDPOINTS
# ============================================================================

@app.post("/translate", response_model=TranslateResponse)
async def translate_text(request: TranslateRequest):
    """Translate corporate buzzword text."""
    try:
        # Validate input
        is_valid, error_msg = SecurityGuardrails.validate_request(request.text, request.mode)
        if not is_valid:
            api_logger.warning(f"Invalid translation request: {error_msg}")
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Sanitize input
        sanitized_text, sanitization_report = SecurityGuardrails.sanitize_input(request.text)
        
        if sanitization_report["warnings"]:
            api_logger.warning(f"Sanitization warnings: {sanitization_report['warnings']}")
        
        # Create session if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Get chat history if session exists
        chat_history = chat_manager.get_session_messages(session_id)
        
        # Perform RAG translation
        result = rag_pipeline.translate_with_rag(
            sanitized_text,
            mode=request.mode,
            chat_history=[{"role": msg.get("role"), "content": msg.get("content")} 
                         for msg in chat_history[-5:]],
            use_context=request.use_context
        )
        
        # Save to chat history
        chat_manager.add_message(
            session_id=session_id,
            role="user",
            content=sanitized_text,
            mode=request.mode,
            retrieved_terms=result.get("retrieved_terms")
        )
        
        chat_manager.add_message(
            session_id=session_id,
            role="assistant",
            content=result.get("translated_text"),
            mode=request.mode,
            retrieved_terms=result.get("retrieved_terms")
        )
        
        # Record translation
        translation_history.record_translation(
            session_id=session_id,
            original_text=sanitized_text,
            translated_text=result.get("translated_text"),
            mode=request.mode,
            retrieved_terms=result.get("retrieved_terms"),
            confidence_score=result.get("confidence_score")
        )
        
        api_logger.info(f"Translation completed for session {session_id}")
        
        return TranslateResponse(
            id=str(uuid.uuid4()),
            original_text=request.text,
            translated_text=result.get("translated_text"),
            mode=request.mode,
            retrieved_terms=result.get("retrieved_terms", []),
            confidence_score=result.get("confidence_score", 0.0),
            timestamp=datetime.now().isoformat()
        )
    except HTTPException:
        raise
    except Exception as e:
        api_logger.error(f"Translation error: {e}")
        raise HTTPException(status_code=500, detail="Translation failed")


@app.get("/chat/{session_id}")
async def get_chat_history(session_id: str, limit: int = 100):
    """Get chat history for a session."""
    try:
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        messages = chat_manager.get_session_messages(session_id, limit=limit)
        
        return {
            "session_id": session_id,
            "messages": messages,
            "total": len(messages)
        }
    except HTTPException:
        raise
    except Exception as e:
        api_logger.error(f"Error getting chat history: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving chat history")


# ============================================================================
# DOCUMENT ENDPOINTS
# ============================================================================

@app.post("/documents/upload")
async def upload_document(
    session_id: str,
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Upload and process a document."""
    try:
        # Validate session
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Read file content
        content = await file.read()
        
        # Validate file
        is_valid, error_msg = DocumentProcessor.validate_file(file.filename, len(content))
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Save file
        success, file_path = FileManager.save_uploaded_file(file.filename, content)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to save file")
        
        # Read document content
        doc_content = DocumentProcessor.read_document(file_path)
        if not doc_content:
            FileManager.delete_file(file_path)
            raise HTTPException(status_code=400, detail="Failed to read document")
        
        # Extract buzzwords
        buzzwords = rag_pipeline.extract_and_index_buzzwords(doc_content, session_id)
        
        # Save document
        document_manager.add_document(
            session_id=session_id,
            filename=file.filename,
            file_type=file.filename.split(".")[-1].upper(),
            content=doc_content,
            extracted_buzzwords=[bw.get("buzzword") for bw in buzzwords]
        )
        
        # Clean up file (optional background task)
        background_tasks.add_task(FileManager.delete_file, file_path)
        
        api_logger.info(f"Document uploaded: {file.filename} for session {session_id}")
        
        return {
            "filename": file.filename,
            "session_id": session_id,
            "buzzwords_extracted": len(buzzwords),
            "buzzwords": buzzwords,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        api_logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail="Error uploading document")


@app.get("/documents/{session_id}")
async def get_session_documents(session_id: str):
    """Get all documents in a session."""
    try:
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        documents = document_manager.get_session_documents(session_id)
        
        return {
            "session_id": session_id,
            "documents": documents,
            "total": len(documents)
        }
    except HTTPException:
        raise
    except Exception as e:
        api_logger.error(f"Error getting documents: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving documents")


# ============================================================================
# BUZZWORD ENDPOINTS
# ============================================================================

@app.post("/buzzwords/extract", response_model=ExtractBuzzwordsResponse)
async def extract_buzzwords(request: ExtractBuzzwordsRequest):
    """Extract and index buzzwords from text."""
    try:
        buzzwords = rag_pipeline.extract_and_index_buzzwords(request.text)
        
        api_logger.info(f"Extracted {len(buzzwords)} buzzwords")
        
        return ExtractBuzzwordsResponse(
            buzzwords=buzzwords,
            indexed_count=len(buzzwords)
        )
    except Exception as e:
        api_logger.error(f"Error extracting buzzwords: {e}")
        raise HTTPException(status_code=500, detail="Error extracting buzzwords")


@app.get("/buzzwords/cache")
async def get_cached_buzzwords():
    """Get all cached buzzwords."""
    try:
        buzzwords = buzzword_cache.get_all_cached_buzzwords()
        
        return {
            "total": len(buzzwords),
            "buzzwords": buzzwords
        }
    except Exception as e:
        api_logger.error(f"Error getting cached buzzwords: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving buzzwords")


@app.get("/buzzwords/{buzzword}")
async def get_buzzword_info(buzzword: str):
    """Get information about a specific buzzword."""
    try:
        info = buzzword_cache.get_cached_buzzword(buzzword)
        
        if not info:
            raise HTTPException(status_code=404, detail="Buzzword not found")
        
        return info
    except HTTPException:
        raise
    except Exception as e:
        api_logger.error(f"Error getting buzzword info: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving buzzword")


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    api_logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
