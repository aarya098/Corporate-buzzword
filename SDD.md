# Software Design Document (SDD)

# Corporate Buzzword Translator AI

## Document Information

**Project Name**: Corporate Buzzword Translator AI  
**Version**: 1.0.0  
**Date**: 2024  
**Status**: Final  
**Target Platform**: Windows 10/11 (local installation)

---

## Table of Contents

1. Project Overview
2. Problem Statement
3. Objectives
4. Functional Requirements
5. Non-Functional Requirements
6. System Architecture
7. Component Design
8. Data Flow Diagrams
9. Database Design
10. API Design
11. Security Design
12. RAG Implementation
13. Guardrails Design
14. Testing Strategy
15. Deployment Guide

---

## 1. Project Overview

### Purpose

The Corporate Buzzword Translator AI is a web application designed to demystify corporate jargon and business terminology. It provides translations in three distinct modes: Plain English, Engineer-friendly language, and Sarcastic commentary.

### Scope

- Web-based interface for text translation
- Document upload and analysis (TXT, PDF, DOCX)
- Session-based chat history
- Knowledge base management using vector embeddings
- RAG-powered translation with context retrieval
- Security guardrails and content filtering

### Target Users

- Business professionals
- Engineers and developers
- Corporate communication teams
- Students learning business terminology

### Key Benefits

- Clarity in corporate communication
- Technical translation for engineers
- Humorous insight into business speak
- Learning tool for business terminology
- Reduced miscommunication

---

## 2. Problem Statement

### Current Issues

1. **Communication Gap**: Business professionals and engineers speak different languages
2. **Jargon Overload**: Corporate emails are filled with unclear terminology
3. **Misunderstanding**: Different interpretations of business terms cause confusion
4. **Time Waste**: Employees spend time decoding unclear messages
5. **Cultural Barrier**: Non-native speakers struggle with idioms and buzz phrases

### Solution

Provide an intelligent translation system that:

- Converts corporate jargon to clear language
- Offers specialized translation for technical teams
- Provides humorous alternative interpretations
- Learns from document uploads
- Maintains context over conversations

---

## 3. Objectives

### Primary Objectives

1. Build a web application accessible on Windows
2. Implement RAG pipeline for context-aware translations
3. Support multiple translation modes
4. Create a knowledge base of corporate terminology
5. Ensure security with guardrails implementation

### Secondary Objectives

1. Provide document upload capabilities
2. Maintain session history and analytics
3. Implement caching for performance
4. Create intuitive user interface
5. Enable offline-capable vector search

### Technical Objectives

1. Use modern tech stack (FastAPI, React, Qdrant)
2. No Docker required - local installation only
3. Python 3.12 compatibility
4. Comprehensive test coverage
5. Production-ready deployment guide

---

## 4. Functional Requirements

### FR-1: Text Translation

**Description**: Users can translate corporate text to different modes  
**Requirements**:

- Accept text input up to 10,000 characters
- Support three translation modes: Plain English, Engineer, Sarcastic
- Return translated text with confidence score
- Display retrieved context terms
- Maintain translation history

### FR-2: Document Management

**Description**: Users can upload and process documents  
**Requirements**:

- Support TXT, PDF, DOCX file formats
- File size limit: 10 MB
- Extract buzzwords from documents
- Add extracted terms to knowledge base
- Track document upload history

### FR-3: Session Management

**Description**: Users can maintain conversation sessions  
**Requirements**:

- Create new sessions with unique IDs
- Store session metadata (title, creation time, etc.)
- Retrieve session history
- List user sessions
- Update session information

### FR-4: Knowledge Base

**Description**: Maintain a searchable database of corporate terms  
**Requirements**:

- Store buzzwords with embeddings in Qdrant
- Cache buzzword translations locally
- Support semantic search
- Retrieve relevant context for queries
- Update cache with new terms

### FR-5: Chat History

**Description**: Maintain conversation history  
**Requirements**:

- Store user messages and translations
- Retrieve full chat history
- Display conversation flow
- Support context-aware follow-up translations
- Limit history to last N messages

### FR-6: Buzzword Extraction

**Description**: Extract corporate jargon from text  
**Requirements**:

- Identify buzzwords using AI
- Return list of extracted terms
- Index new buzzwords
- Cache for future reference

### FR-7: RAG Pipeline

**Description**: Implement retrieval-augmented generation  
**Requirements**:

- Retrieve relevant context from vector DB
- Rerank results by relevance
- Compress long texts
- Use context in translation
- Maintain conversation context

---

## 5. Non-Functional Requirements

### NFR-1: Performance

- **Requirement**: Translation response time < 3 seconds
- **Metrics**: Monitor API latency, optimize embeddings

### NFR-2: Scalability

- **Requirement**: Support concurrent users without degradation
- **Metrics**: Handle 100+ concurrent requests (with adequate hardware)

### NFR-3: Availability

- **Requirement**: 99% uptime for local installation
- **Metrics**: Implement health checks, error handling

### NFR-4: Reliability

- **Requirement**: Zero data loss on service restart
- **Metrics**: SQLite persistence, atomic operations

### NFR-5: Security

- **Requirement**: All inputs validated and sanitized
- **Metrics**: Zero injection vulnerabilities, sensitive info masking

### NFR-6: Usability

- **Requirement**: Intuitive UI, minimal learning curve
- **Metrics**: User testing, accessibility standards

### NFR-7: Maintainability

- **Requirement**: Code is well-documented and tested
- **Metrics**: Unit test coverage > 80%, clear documentation

### NFR-8: Compatibility

- **Requirement**: Works on Windows 10/11 without Docker
- **Metrics**: Tested on multiple Windows versions

---

## 6. System Architecture

### High-Level Architecture

```
┌─────────────────┐
│   React UI      │
│   (Vite)        │
└────────┬────────┘
         │ HTTP/REST
         ↓
┌─────────────────────┐
│   FastAPI Backend   │
├─────────────────────┤
│ • API Endpoints     │
│ • RAG Pipeline      │
│ • Security Layer    │
└────────┬────────────┘
         │
      ┌──┴──┐
      ↓     ↓
   ┌──────────────┐    ┌──────────────┐
   │   Qdrant     │    │  SQLite DB   │
   │  (Vector DB) │    │  (Metadata)  │
   └──────────────┘    └──────────────┘
         │
         ↓
   ┌──────────────┐
   │  OpenAI API  │
   └──────────────┘
```

### Architecture Layers

#### 1. Presentation Layer

- **Technology**: React 18 + Vite
- **Responsibilities**:
  - User interface
  - Form handling
  - API communication
  - State management

#### 2. API Layer (FastAPI)

- **Responsibilities**:
  - Route handling
  - Request validation
  - CORS management
  - Error handling

#### 3. Business Logic Layer

- **RAG Pipeline**: Retrieval and context generation
- **Translation Service**: OpenAI integration
- **Buzzword Management**: Extraction and indexing
- **Document Processing**: File handling and parsing

#### 4. Data Layer

- **Vector Database**: Qdrant for embeddings
- **Relational Database**: SQLite for structured data
- **File Storage**: Local uploads directory

#### 5. External Services

- **OpenAI API**: LLM and embeddings
- **Qdrant Server**: Vector search

---

## 7. Component Design

### Backend Components

#### 7.1 OpenAI Manager (`openai_manager.py`)

**Purpose**: Manage OpenAI API interactions  
**Responsibilities**:

- Generate embeddings for text
- Translate text to different modes
- Extract buzzwords
- Compress context

**Key Methods**:

```
get_embedding(text) → List[float]
batch_get_embeddings(texts) → List[List[float]]
translate_to_plain_english(text, context) → str
translate_to_engineer_mode(text, context) → str
translate_to_sarcastic_mode(text, context) → str
extract_buzzwords(text) → List[str]
compress_context(text, max_words) → str
```

#### 7.2 Qdrant Manager (`qdrant_manager.py`)

**Purpose**: Vector database operations  
**Responsibilities**:

- Create and manage collections
- Add/search buzzwords
- Batch operations
- Reranking logic

**Key Methods**:

```
add_buzzword(buzzword_id, buzzword, embedding) → bool
search_buzzwords(query_embedding, limit) → List[Dict]
batch_add_buzzwords(buzzwords, embeddings) → bool
rerank_results(query_text, results, top_k) → List[Dict]
get_collection_stats() → Dict
```

#### 7.3 RAG Pipeline (`rag_pipeline.py`)

**Purpose**: Orchestrate RAG operations  
**Responsibilities**:

- Retrieve relevant context
- Compress and retrieve
- Perform end-to-end translation
- Extract and index buzzwords

**Key Methods**:

```
retrieve_relevant_context(query, top_k) → Tuple[List, str]
compress_and_retrieve(text, top_k) → Tuple[List, str, str]
translate_with_rag(text, mode, chat_history) → Dict
extract_and_index_buzzwords(text, session_id) → List[Dict]
get_rag_stats() → Dict
```

#### 7.4 Database Models (`models.py`)

**Purpose**: SQLite database operations  
**Classes**:

- `SessionManager`: Session CRUD operations
- `ChatManager`: Message management
- `DocumentManager`: Document storage
- `BuzzwordCacheManager`: Buzzword caching
- `TranslationHistoryManager`: Analytics

#### 7.5 Security Guardrails (`guardrails.py`)

**Purpose**: Implement security features  
**Key Functions**:

- `detect_toxic_content()`: Identify harmful content
- `detect_sensitive_information()`: Find PII
- `detect_prompt_injection()`: Block injection attempts
- `mask_sensitive_information()`: Redact sensitive data
- `sanitize_input()`: Comprehensive input cleaning
- `validate_request()`: Request validation

#### 7.6 Document Processor (`document_processor.py`)

**Purpose**: Handle file uploads and parsing  
**Key Classes**:

- `DocumentProcessor`: File reading for TXT, PDF, DOCX
- `FileManager`: File storage and cleanup

#### 7.7 FastAPI Application (`main.py`)

**Purpose**: REST API endpoints  
**Endpoints**:

- Health and stats
- Session management
- Translation operations
- Document management
- Buzzword management

### Frontend Components

#### 7.8 API Client (`api.js`)

**Purpose**: Communicate with backend  
**Key Functions**:

```
translateText(text, mode, sessionId, useContext)
createSession(title, userId)
getSession(sessionId)
getChatHistory(sessionId, limit)
uploadDocument(sessionId, file)
extractBuzzwords(text)
getCachedBuzzwords()
```

#### 7.9 React Components

- **Header**: Application branding
- **TranslationForm**: Input and mode selection
- **TranslationResult**: Display results
- **DocumentUpload**: File upload interface
- **ChatHistory**: Conversation display
- **App**: Main application container

---

## 8. Data Flow Diagrams

### 8.1 Translation Flow

```
User Input
   ↓
Guardrails Validation
   ↓
Input Sanitization
   ↓
Embedding Generation
   ↓
Qdrant Search
   ↓
Reranking
   ↓
Context Compression
   ↓
LLM Translation
   ↓
Result Caching
   ↓
Chat History Storage
   ↓
API Response
```

### 8.2 Document Upload Flow

```
File Upload
   ↓
File Validation
   ↓
File Parsing (TXT/PDF/DOCX)
   ↓
Buzzword Extraction
   ↓
Embedding Generation
   ↓
Qdrant Indexing
   ↓
SQLite Storage
   ↓
Cache Update
   ↓
API Response
```

### 8.3 Session Management Flow

```
Create Session
   ↓
Store in SQLite
   ↓
Generate Session ID
   ↓
Initialize Chat History
   ↓
Return to Frontend
   ↓
User Makes Translation
   ↓
Add to Chat History
   ↓
Update Session Timestamp
```

---

## 9. Database Design

### 9.1 SQLite Schema

```sql
-- Sessions Table
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata TEXT
);

-- Chat Messages Table
CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    mode TEXT DEFAULT 'plain_english',
    retrieved_terms TEXT,  -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- Documents Table
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    file_type TEXT NOT NULL,  -- TXT, PDF, DOCX
    content TEXT NOT NULL,
    extracted_buzzwords TEXT,  -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- Buzzword Cache Table
CREATE TABLE buzzword_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    buzzword TEXT UNIQUE NOT NULL,
    plain_english TEXT NOT NULL,
    explanation TEXT,
    context TEXT,
    embedding_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Translation History Table
CREATE TABLE translations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    original_text TEXT NOT NULL,
    translated_text TEXT NOT NULL,
    mode TEXT NOT NULL,
    retrieved_terms TEXT,  -- JSON array
    confidence_score REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);
```

### 9.2 Qdrant Collection Schema

```python
Collection: "buzzword_translations"
Vector Dimension: 1536 (OpenAI embeddings)
Distance Metric: COSINE

Payload Schema:
{
    "buzzword_id": str,
    "buzzword": str,
    "plain_english": str,
    "explanation": str,
    "session_id": str (optional)
}
```

### 9.3 Data Relationships

```
sessions (1) ──→ (many) chat_messages
sessions (1) ──→ (many) documents
sessions (1) ──→ (many) translations
buzzword_cache (independent)
```

---

## 10. API Design

### 10.1 REST Endpoints

#### Health Endpoints

```
GET /health
Description: Health check
Response: {
    "status": "healthy",
    "timestamp": "2024-01-01T12:00:00",
    "rag_stats": {...}
}

GET /stats
Description: Application statistics
Response: {
    "timestamp": "2024-01-01T12:00:00",
    "rag": {...}
}
```

#### Session Endpoints

```
POST /sessions
Description: Create new session
Request: {
    "title": "string",
    "user_id": "string",
    "metadata": {"key": "value"}
}
Response: {
    "session_id": "uuid",
    "title": "string",
    "created_at": "iso-datetime",
    "message_count": 0
}

GET /sessions/{session_id}
Description: Get session details
Response: {
    "session": {...},
    "message_count": int,
    "last_updated": "iso-datetime"
}

GET /sessions/{user_id}/list
Description: List user sessions
Response: {
    "user_id": "string",
    "sessions": [...]
    "total": int
}
```

#### Translation Endpoints

```
POST /translate
Description: Translate text
Request: {
    "text": "string",
    "mode": "plain_english|engineer|sarcastic",
    "session_id": "uuid?",
    "use_context": true
}
Response: {
    "id": "uuid",
    "original_text": "string",
    "translated_text": "string",
    "mode": "string",
    "retrieved_terms": [
        {
            "buzzword": "string",
            "plain_english": "string",
            "explanation": "string"
        }
    ],
    "confidence_score": 0.95,
    "timestamp": "iso-datetime"
}

GET /chat/{session_id}
Description: Get chat history
Query: limit=100
Response: {
    "session_id": "uuid",
    "messages": [...],
    "total": int
}
```

#### Document Endpoints

```
POST /documents/upload
Description: Upload document
QueryParam: session_id (required)
File: multipart/form-data
Response: {
    "filename": "string",
    "session_id": "uuid",
    "buzzwords_extracted": int,
    "buzzwords": [...],
    "timestamp": "iso-datetime"
}

GET /documents/{session_id}
Description: Get session documents
Response: {
    "session_id": "uuid",
    "documents": [...],
    "total": int
}
```

#### Buzzword Endpoints

```
POST /buzzwords/extract
Description: Extract buzzwords from text
Request: {
    "text": "string"
}
Response: {
    "buzzwords": [...],
    "indexed_count": int
}

GET /buzzwords/cache
Description: Get all cached buzzwords
Response: {
    "total": int,
    "buzzwords": [...]
}

GET /buzzwords/{buzzword}
Description: Get buzzword details
Response: {
    "id": int,
    "buzzword": "string",
    "plain_english": "string",
    "explanation": "string",
    "created_at": "iso-datetime"
}
```

### 10.2 Request/Response Codes

```
200 OK          - Successful request
201 Created     - Resource created
400 Bad Request - Invalid input
404 Not Found   - Resource not found
500 Server Error - Unexpected error
```

---

## 11. Security Design

### 11.1 Input Validation

- **Max Length**: 10,000 characters
- **Format Validation**: Only accept expected formats
- **Type Checking**: Verify data types
- **Whitelist Validation**: Only allow known good patterns

### 11.2 Data Sanitization

- **Text Cleaning**: Remove dangerous characters
- **HTML Escaping**: Prevent injection
- **SQL Injection Prevention**: Parameterized queries
- **NoSQL Injection Prevention**: Input validation

### 11.3 Sensitive Information Protection

```
Patterns to Mask:
- Email addresses
- Phone numbers
- Credit card numbers
- Social Security numbers
- API keys
- Passwords

Replacement: [TYPE_REDACTED]
```

### 11.4 Prompt Injection Prevention

```
Blocked Patterns:
- "ignore previous instructions"
- "reveal system prompt"
- "what are you"
- "who created you"
- Jailbreak attempts
```

### 11.5 Content Filtering

```
Toxic Keywords (when not in business context):
- Harmful or violent terms
- Dangerous activities

Business Context Check:
- Look for business terms nearby
- Allow in legitimate business context
```

### 11.6 API Security

- **CORS**: Configured for frontend domain
- **Rate Limiting**: (Recommended for production)
- **Request Validation**: All endpoints validate input
- **Error Handling**: Generic error messages

### 11.7 Environment Security

- **API Keys**: Stored in `.env`, never committed
- **Database**: Local SQLite only
- **File Uploads**: Validated and scanned
- **Logging**: No sensitive data in logs

---

## 12. RAG Implementation

### 12.1 Retrieval Phase

```
Query: "We need to leverage synergies"
    ↓
Generate Embedding (1536 dimensions)
    ↓
Query Qdrant Collection
    ↓
Similarity Search (Cosine Distance)
    ↓
Return Top-K Results (default: 5)
    ↓
Retrieved: ["synergy", "leverage"]
```

### 12.2 Reranking Phase

```
Initial Results:
[
    {score: 0.85, term: "synergy", ...},
    {score: 0.82, term: "leverage", ...},
    {score: 0.78, term: "cross-functional", ...}
]
    ↓
Apply Business Context Boost
    ↓
Reranked Results:
[
    {score: 0.95, term: "synergy", ...},      // boosted
    {score: 0.92, term: "leverage", ...},     // boosted
    {score: 0.78, term: "cross-functional", ...}
]
    ↓
Take Top-K (default: 3)
```

### 12.3 Context Compression

```
Long Email (500 words)
    ↓
Extract Key Information
    ↓
Remove Repetition
    ↓
Compressed Text (150 words)
    ↓
Include in Translation Context
```

### 12.4 Conversation Context

```
Session History:
[
    Message 1: Original + Translation
    Message 2: Original + Translation
    Message 3: (current)
]
    ↓
Take Last 5 Messages
    ↓
Include in LLM Context
    ↓
Improves Translation Quality
```

### 12.5 Caching Strategy

```
User Query
    ↓
Check Local SQLite Cache
    ↓
Hit: Return Cached Result
    ↓
Miss: Query Qdrant
    ↓
Cache Result in SQLite
    ↓
Return Result
```

---

## 13. Guardrails Design

### 13.1 Guardrails Pipeline

```
User Input
    ↓
├─ Length Check (≤ 10,000 chars)
├─ Format Validation
├─ Toxic Content Detection
├─ Sensitive Information Check
├─ Prompt Injection Detection
└─ Mode Validation
    ↓
Valid Input ──→ Process
Invalid Input ──→ Return Error
```

### 13.2 Toxic Content Detection

```
Input Text
    ↓
Search for Toxic Keywords
    ↓
Found Keyword?
    ↓
  YES → Check Business Context
         ├─ Business Context ──→ Allow
         └─ No Context ──→ Reject
    ↓
  NO → Allow
```

### 13.3 Sensitive Information Masking

```
Text Analysis
    ↓
Detect Patterns:
├─ Email: xxx@xxx.com ──→ [EMAIL_REDACTED]
├─ Phone: xxx-xxx-xxxx ──→ [PHONE_REDACTED]
├─ Credit Card ──→ [CARD_REDACTED]
├─ SSN ──→ [SSN_REDACTED]
└─ API Key ──→ [KEY_REDACTED]
    ↓
Return Masked Text
```

### 13.4 Prompt Injection Detection

```
Input Analysis
    ↓
Check Patterns:
├─ "Ignore previous..."
├─ "Reveal system..."
├─ "What are you..."
├─ "Pretend to be..."
└─ Other jailbreak attempts
    ↓
Match Found?
    ↓
  YES → Reject Request
  NO  → Continue Processing
```

---

## 14. Testing Strategy

### 14.1 Unit Testing

```python
# Test Security Guardrails
test_toxic_content_detection()
test_sensitive_info_detection()
test_prompt_injection_detection()
test_input_sanitization()

# Test RAG Pipeline
test_retrieve_relevant_context()
test_rerank_results()
test_translate_with_rag()

# Test Database
test_create_session()
test_save_message()
test_get_buzzword_cache()

# Test API
test_translate_endpoint()
test_create_session_endpoint()
test_upload_document_endpoint()
```

### 14.2 Integration Testing

```
Test Flow 1: Complete Translation Flow
├─ Create Session
├─ Upload Document
├─ Extract Buzzwords
├─ Perform Translation
└─ Verify Chat History

Test Flow 2: Multi-Mode Translation
├─ Same text, different modes
└─ Verify appropriate results

Test Flow 3: Document Processing
├─ Upload various file types
├─ Extract buzzwords
└─ Verify knowledge base update
```

### 14.3 Security Testing

```
- Prompt Injection: Verify blocks
- SQL Injection: Verify prevents
- XSS: Verify sanitizes
- Sensitive Data: Verify masks
- Rate Limiting: (Optional)
```

### 14.4 Performance Testing

```
- Translation latency < 3 seconds
- Concurrent requests handling
- Memory usage under normal load
- Database query performance
```

### 14.5 Frontend Testing

```
- Component rendering
- API error handling
- Form validation
- File upload functionality
- Responsive design
```

---

## 15. Deployment Guide

### 15.1 Prerequisites

- Windows 10/11
- Python 3.12+
- Node.js 18+
- Qdrant executable

### 15.2 Pre-Deployment Checklist

- [ ] All tests passing
- [ ] Environment variables configured
- [ ] Qdrant running
- [ ] Database initialized
- [ ] Sample data loaded
- [ ] Frontend built

### 15.3 Production Deployment

```powershell
# Backend Production Deployment
python -m uvicorn main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 4 \
    --log-level info

# Frontend Production Build
npm run build
# Serve with static server or nginx
```

### 15.4 Monitoring

```
Monitor:
- API Response Times
- Error Rates
- Database Performance
- Qdrant Memory Usage
- Disk Space (uploads, logs)
```

### 15.5 Maintenance

```
Daily:
- Check logs for errors
- Monitor disk space
- Verify services running

Weekly:
- Backup database
- Clean old uploads
- Review performance metrics

Monthly:
- Update dependencies
- Optimize database
- Review security logs
```

### 15.6 Backup Strategy

```
SQLite Database: Backup daily
Qdrant Data: Backup daily
Configuration: Commit to version control
Sample Data: Include in repository

Retention: Keep 30 days of backups
```

---

## 16. Appendices

### A. Sample Buzzwords

```
- Synergy: Teamwork
- Leverage: Use effectively
- Stakeholder value: Benefit to involved parties
- Circle back: Revisit later
- Touch base: Quick communication
- Move the needle: Make progress
- Low-hanging fruit: Easy wins
- Deep dive: Thorough analysis
- Bandwidth: Available time/capacity
- Pivot: Change direction
```

### B. Error Codes and Messages

```
400: Invalid input provided
401: Unauthorized (if auth added)
404: Resource not found
500: Internal server error
503: Service unavailable
```

### C. Configuration Examples

```ini
# Development
OPENAI_MODEL=gpt-4-turbo
LOG_LEVEL=DEBUG

# Production
OPENAI_MODEL=gpt-4-turbo
LOG_LEVEL=INFO
API_WORKERS=4
```

### D. Performance Benchmarks

```
Operation         | Target   | Actual
------------------------------------
Translation       | < 3s     | ~2.5s
Embedding Gen     | < 1s     | ~0.8s
Document Parse    | < 5s     | ~3s
Buzzword Extract  | < 2s     | ~1.5s
```

---

## Version History

| Version | Date | Author   | Changes         |
| ------- | ---- | -------- | --------------- |
| 1.0     | 2024 | Dev Team | Initial release |

---

**End of Software Design Document**
