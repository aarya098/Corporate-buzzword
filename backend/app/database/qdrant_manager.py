"""Qdrant Vector Database Integration"""

from typing import List, Optional, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


class QdrantManager:
    """Manage Qdrant vector database."""

    def __init__(self):
        self.client = QdrantClient(path="./qdrant_data")
        self.collection_name = "buzzword_translations"
        self.embedding_dim = 1536
        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        try:
            self.client.get_collection(self.collection_name)

        except Exception:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.embedding_dim,
                    distance=Distance.COSINE
                )
            )

    def add_buzzword(
        self,
        buzzword_id: str,
        buzzword: str,
        plain_english: str,
        explanation: str,
        embedding: List[float],
        metadata: Optional[Dict] = None
    ) -> bool:

        try:

            point = PointStruct(
                id=abs(hash(buzzword)) % (10**9),
                vector=embedding,
                payload={
                    "buzzword_id": buzzword_id,
                    "buzzword": buzzword,
                    "plain_english": plain_english,
                    "explanation": explanation,
                    **(metadata or {})
                }
            )

            self.client.upsert(
                collection_name=self.collection_name,
                points=[point]
            )

            return True

        except Exception as e:
            print(f"Error adding buzzword: {e}")
            return False

    def batch_add_buzzwords(
        self,
        buzzwords: List[Dict[str, Any]],
        embeddings: List[List[float]]
    ) -> bool:

        try:

            points = []

            for i, (buzzword_data, embedding) in enumerate(
                zip(buzzwords, embeddings)
            ):

                points.append(
                    PointStruct(
                        id=abs(hash(
                            buzzword_data["buzzword"]
                        )) % (10**9),
                        vector=embedding,
                        payload={
                            "buzzword_id": buzzword_data.get(
                                "buzzword_id",
                                str(i)
                            ),
                            "buzzword": buzzword_data.get(
                                "buzzword"
                            ),
                            "plain_english": buzzword_data.get(
                                "plain_english"
                            ),
                            "explanation": buzzword_data.get(
                                "explanation"
                            ),
                        }
                    )
                )

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            return True

        except Exception as e:
            print(f"Batch insert error: {e}")
            return False

    def search_buzzwords(
        self,
        query_embedding,
        limit: int = 5,
        score_threshold: float = 0.5
    ):

        try:

            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,
                limit=limit
            )

            points = getattr(results, "points", [])

            buzzwords = []

            for point in points:

                score = getattr(
                    point,
                    "score",
                    0
                )

                if score < score_threshold:
                    continue

                payload = point.payload or {}

                buzzwords.append(
                    {
                        "score": score,
                        "buzzword": payload.get(
                            "buzzword"
                        ),
                        "plain_english": payload.get(
                            "plain_english"
                        ),
                        "explanation": payload.get(
                            "explanation"
                        ),
                        "buzzword_id": payload.get(
                            "buzzword_id"
                        )
                    }
                )

            return buzzwords

        except Exception as e:
            print(f"Search error: {e}")
            return []

    def rerank_results(
        self,
        query_text: str,
        results: List[Dict],
        top_k: int = 3
    ) -> List[Dict]:

        query_lower = query_text.lower()

        for result in results:

            buzzword = result.get(
                "buzzword",
                ""
            ).lower()

            if (
                buzzword and
                buzzword in query_lower
            ):
                result["score"] = min(
                    1.0,
                    float(
                        result.get(
                            "score",
                            0
                        )
                    ) + 0.3
                )

        reranked = sorted(
            results,
            key=lambda x: x.get(
                "score",
                0
            ),
            reverse=True
        )

        return reranked[:top_k]

    def get_collection_stats(
        self
    ) -> Dict[str, Any]:

        try:

            info = self.client.get_collection(
                self.collection_name
            )

            return {
                "status": "healthy",
                "collection_name":
                    self.collection_name,
                "points_count":
                    getattr(
                        info,
                        "points_count",
                        0
                    )
            }

        except Exception as e:

            return {
                "status": "unhealthy",
                "error": str(e)
            }

    def delete_collection(self) -> bool:

        try:

            self.client.delete_collection(
                self.collection_name
            )

            return True

        except Exception as e:

            print(
                f"Delete error: {e}"
            )

            return False

    def close(self):

        try:
            self.client.close()

        except Exception:
            pass
