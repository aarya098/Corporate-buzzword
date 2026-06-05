"""RAG Pipeline Service"""

from typing import List, Optional, Dict, Any, Tuple
from app.services.openai_manager import OpenAIManager
from app.database.qdrant_manager import QdrantManager
from app.database.models import BuzzwordCacheManager


class RAGPipeline:
    """Implement RAG (Retrieval-Augmented Generation) for buzzword translation."""
    
    def __init__(self):
        """Initialize RAG components."""
        self.openai_manager = OpenAIManager()
        self.qdrant_manager = QdrantManager()
        self.cache_manager = BuzzwordCacheManager()
    
    def retrieve_relevant_context(self, query: str, top_k: int = 5) -> Tuple[List[Dict], str]:
        """
        Retrieve relevant buzzword context from Qdrant.
        Returns both the raw results and a formatted context string.
        """
        # Get embedding for the query
        query_embedding = self.openai_manager.get_embedding(query)
        if not query_embedding:
            return [], ""
        
        # Search Qdrant
        search_results = self.qdrant_manager.search_buzzwords(query_embedding, limit=top_k * 2)
        
        if not search_results:
            return [], ""
        
        # Rerank results
        reranked_results = self.qdrant_manager.rerank_results(query, search_results, top_k=top_k)
        
        # Format context string
        context_parts = []
        for i, result in enumerate(reranked_results, 1):
            buzzword = result.get("buzzword", "")
            plain_english = result.get("plain_english", "")
            explanation = result.get("explanation", "")
            
            context_parts.append(
                f"{i}. '{buzzword}' means '{plain_english}' - {explanation}"
            )
        
        context_string = "\n".join(context_parts)
        
        return reranked_results, context_string
    
    def compress_and_retrieve(self, text: str, top_k: int = 5) -> Tuple[List[Dict], str, str]:
        """
        Compress long text and retrieve relevant context.
        Returns: (retrieved_terms, context_string, compressed_text)
        """
        # Compress the text if it's long
        if len(text.split()) > 200:
            compressed_text = self.openai_manager.compress_context(text, max_words=150)
            if not compressed_text:
                compressed_text = text
        else:
            compressed_text = text
        
        # Retrieve context
        retrieved_terms, context_string = self.retrieve_relevant_context(compressed_text, top_k)
        
        return retrieved_terms, context_string, compressed_text
    
    def translate_with_rag(self, text: str, mode: str = "plain_english",
                          chat_history: Optional[List[Dict]] = None,
                          use_context: bool = True) -> Dict[str, Any]:
        """
        Translate text using RAG pipeline.
        Returns: {
            "original_text": str,
            "translated_text": str,
            "mode": str,
            "retrieved_terms": List[Dict],
            "confidence_score": float,
            "context": str
        }
        """
        # Retrieve context if enabled
        retrieved_terms = []
        context_string = ""
        compressed_text = text
        
        if use_context:
            retrieved_terms, context_string, compressed_text = self.compress_and_retrieve(text)
        
        # Build chat history for context
        messages = chat_history or []
        
        # Translate based on mode
        if mode == "plain_english":
            translated = self.openai_manager.translate_to_plain_english(
                compressed_text,
                context=context_string if use_context else None,
                chat_history=messages
            )
        elif mode == "engineer":
            translated = self.openai_manager.translate_to_engineer_mode(
                compressed_text,
                context=context_string if use_context else None,
                chat_history=messages
            )
        elif mode == "sarcastic":
            translated = self.openai_manager.translate_to_sarcastic_mode(
                compressed_text,
                context=context_string if use_context else None,
                chat_history=messages
            )
        else:
            translated = None
        
        # Calculate confidence score based on retrieved context
        confidence_score = min(1.0, len(retrieved_terms) / 5.0) if retrieved_terms else 0.5
        
        return {
            "original_text": text,
            "translated_text": translated,
            "mode": mode,
            "retrieved_terms": retrieved_terms,
            "confidence_score": confidence_score,
            "context": context_string,
            "compressed_text": compressed_text
        }
    
    def extract_and_index_buzzwords(self, text: str, session_id: Optional[str] = None) -> List[Dict]:
        """
        Extract buzzwords from text and index them in Qdrant.
        Returns list of indexed buzzwords.
        """
        # Extract buzzwords
        buzzwords = self.openai_manager.extract_buzzwords(text)
        
        if not buzzwords:
            return []
        
        indexed_buzzwords = []
        
        for buzzword in buzzwords:
            # Check cache first
            cached = self.cache_manager.get_cached_buzzword(buzzword)
            if cached:
                indexed_buzzwords.append(cached)
                continue
            
            # Get embedding for buzzword
            embedding = self.openai_manager.get_embedding(buzzword)
            if not embedding:
                continue
            
            # Translate to plain English
            plain_english = self.openai_manager.translate_to_plain_english(buzzword)
            explanation = self.openai_manager.translate_to_engineer_mode(buzzword)
            
            if not plain_english or not explanation:
                continue
            
            # Add to Qdrant
            buzzword_id = f"{session_id}_{buzzword}" if session_id else buzzword
            self.qdrant_manager.add_buzzword(
                buzzword_id=buzzword_id,
                buzzword=buzzword,
                plain_english=plain_english,
                explanation=explanation,
                embedding=embedding,
                metadata={"session_id": session_id} if session_id else None
            )
            
            # Cache it
            self.cache_manager.cache_buzzword(
                buzzword=buzzword,
                plain_english=plain_english,
                explanation=explanation,
                embedding_id=buzzword_id
            )
            
            indexed_buzzwords.append({
                "buzzword": buzzword,
                "plain_english": plain_english,
                "explanation": explanation,
                "embedding_id": buzzword_id
            })
        
        return indexed_buzzwords
    
    def get_rag_stats(self) -> Dict[str, Any]:
        """Get RAG pipeline statistics."""
        qdrant_stats = self.qdrant_manager.get_collection_stats()
        cached_buzzwords = self.cache_manager.get_all_cached_buzzwords()
        
        return {
            "qdrant": qdrant_stats,
            "cached_buzzwords_count": len(cached_buzzwords),
            "total_indexed": qdrant_stats.get("points_count", 0)
        }
