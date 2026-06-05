"""
Data Initialization Script
Load sample buzzwords into the system
"""

import json
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.app.database.models import init_db, BuzzwordCacheManager
from backend.app.services.rag_pipeline import RAGPipeline
from backend.app.services.openai_manager import OpenAIManager


def load_sample_buzzwords():
    """Load sample buzzwords into the system."""
    
    print("=" * 60)
    print("Corporate Buzzword Translator - Data Initialization")
    print("=" * 60)
    print()
    
    # Initialize database
    print("[1/3] Initializing database...")
    try:
        init_db()
        print("✓ Database initialized")
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        return False
    
    # Load sample data
    print()
    print("[2/3] Loading sample buzzwords...")
    
    sample_data_path = "data/sample_buzzwords.json"
    if not os.path.exists(sample_data_path):
        print(f"✗ Sample data file not found: {sample_data_path}")
        return False
    
    try:
        with open(sample_data_path, 'r') as f:
            buzzwords = json.load(f)
        print(f"✓ Loaded {len(buzzwords)} sample buzzwords")
    except Exception as e:
        print(f"✗ Error loading sample data: {e}")
        return False
    
    # Index buzzwords
    print()
    print("[3/3] Indexing buzzwords in Qdrant and cache...")
    
    rag = RAGPipeline()
    openai_mgr = OpenAIManager()
    cache_mgr = BuzzwordCacheManager()
    
    indexed_count = 0
    failed_count = 0
    
    for i, bw in enumerate(buzzwords, 1):
        buzzword = bw.get("buzzword", "").lower()
        plain_english = bw.get("plain_english", "")
        explanation = bw.get("explanation", "")
        
        try:
            # Get embedding
            embedding = openai_mgr.get_embedding(buzzword)
            if not embedding:
                failed_count += 1
                continue
            
            # Add to Qdrant
            rag.qdrant_manager.add_buzzword(
                buzzword_id=buzzword,
                buzzword=buzzword,
                plain_english=plain_english,
                explanation=explanation,
                embedding=embedding
            )
            
            # Cache locally
            cache_mgr.cache_buzzword(
                buzzword=buzzword,
                plain_english=plain_english,
                explanation=explanation,
                embedding_id=buzzword
            )
            
            indexed_count += 1
            print(f"  [{i}/{len(buzzwords)}] ✓ {buzzword}")
            
        except Exception as e:
            failed_count += 1
            print(f"  [{i}/{len(buzzwords)}] ✗ {buzzword}: {e}")
    
    print()
    print("=" * 60)
    print(f"✓ Data Initialization Complete!")
    print(f"  Successfully indexed: {indexed_count}")
    print(f"  Failed: {failed_count}")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Start Qdrant: qdrant.exe")
    print("2. Start Backend: python -m uvicorn main:app --reload")
    print("3. Start Frontend: npm run dev")
    print("4. Open http://localhost:5173")
    print()
    
    return True


if __name__ == "__main__":
    try:
        success = load_sample_buzzwords()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        sys.exit(1)
