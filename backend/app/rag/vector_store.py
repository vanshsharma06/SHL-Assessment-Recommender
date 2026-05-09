"""
RAG module for SHL Assessment Recommender.
Handles vector database operations and retrieval.
"""
import json
import os
from typing import List, Dict, Any, Optional
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from loguru import logger

from app.config import settings


class VectorStore:
    """FAISS-based vector store for SHL assessments."""

    def __init__(
        self,
        model_name: str = None,
        device: str = None,
        vector_db_path: str = None
    ):
        """Initialize the vector store."""
        self.model_name = model_name or settings.embedding_model
        self.device = device or settings.embedding_device
        self.vector_db_path = vector_db_path or settings.vector_db_path

        # Initialize embedding model
        logger.info(f"Loading embedding model: {self.model_name}")
        self.embedding_model = SentenceTransformer(self.model_name, device=self.device)

        # Initialize FAISS index
        self.index: Optional[faiss.Index] = None
        self.assessments: List[Dict[str, Any]] = []

        # Create vector_db directory if it doesn't exist
        Path(self.vector_db_path).mkdir(parents=True, exist_ok=True)

    def _create_search_text(self, assessment: Dict[str, Any]) -> str:
        """Create searchable text from assessment data."""
        parts = [
            assessment.get("assessment_name", ""),
            assessment.get("description", ""),
            assessment.get("category", ""),
            assessment.get("test_type", ""),
        ]

        # Add skills
        skills = assessment.get("skills", [])
        if skills:
            parts.append(" ".join(skills))

        # Add duration if available
        duration = assessment.get("duration")
        if duration:
            parts.append(f"duration: {duration}")

        # Add support flags
        if assessment.get("remote_testing_support"):
            parts.append("remote testing supported")
        if assessment.get("adaptive_support"):
            parts.append("adaptive testing supported")

        return " ".join(filter(None, parts))

    def create_embeddings(self, assessments: List[Dict[str, Any]]) -> np.ndarray:
        """Create embeddings for assessments."""
        texts = [self._create_search_text(assessment) for assessment in assessments]

        logger.info(f"Creating embeddings for {len(texts)} assessments")
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings

    def build_index(self, assessments: List[Dict[str, Any]]) -> None:
        """Build FAISS index from assessments."""
        if not assessments:
            raise ValueError("No assessments provided to build index")

        self.assessments = assessments

        # Create embeddings
        embeddings = self.create_embeddings(assessments)

        # Get embedding dimension
        dimension = embeddings.shape[1]

        # Create FAISS index (using Inner Product for cosine similarity)
        self.index = faiss.IndexFlatIP(dimension)
        self.index.add(embeddings.astype(np.float32))

        logger.info(f"Built FAISS index with {self.index.ntotal} vectors")

        # Save index and assessments
        self._save()

    def search(
        self,
        query: str,
        top_k: int = None,
        threshold: float = None
    ) -> List[Dict[str, Any]]:
        """Search for similar assessments."""
        if self.index is None:
            raise ValueError("Index not built. Call build_index() first.")

        top_k = top_k or settings.top_k_results
        threshold = threshold or settings.similarity_threshold

        # Create query embedding
        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        ).astype(np.float32)

        # Search
        scores, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))

        # Filter by threshold and format results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if score >= threshold and idx < len(self.assessments):
                assessment = self.assessments[idx].copy()
                assessment["similarity_score"] = float(score)
                results.append(assessment)

        logger.info(f"Found {len(results)} results above threshold {threshold}")
        return results

    def _save(self) -> None:
        """Save index and assessments to disk."""
        index_path = os.path.join(self.vector_db_path, "faiss.index")
        assessments_path = os.path.join(self.vector_db_path, "assessments.json")

        # Save FAISS index
        faiss.write_index(self.index, index_path)

        # Save assessments
        with open(assessments_path, "w", encoding="utf-8") as f:
            json.dump(self.assessments, f, ensure_ascii=False, indent=2)

        logger.info(f"Saved index and assessments to {self.vector_db_path}")

    def load(self) -> None:
        """Load index and assessments from disk."""
        index_path = os.path.join(self.vector_db_path, "faiss.index")
        assessments_path = os.path.join(self.vector_db_path, "assessments.json")

        if not os.path.exists(index_path) or not os.path.exists(assessments_path):
            raise FileNotFoundError(
                f"Vector store not found at {self.vector_db_path}. "
                "Run build_index() first."
            )

        # Load FAISS index
        self.index = faiss.read_index(index_path)

        # Load assessments
        with open(assessments_path, "r", encoding="utf-8") as f:
            self.assessments = json.load(f)

        logger.info(f"Loaded index with {self.index.ntotal} vectors")

    def get_assessment_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get assessment by name (case-insensitive)."""
        name_lower = name.lower()
        for assessment in self.assessments:
            if assessment.get("assessment_name", "").lower() == name_lower:
                return assessment.copy()
        return None

    def get_assessments_by_names(self, names: List[str]) -> List[Dict[str, Any]]:
        """Get multiple assessments by names."""
        results = []
        for name in names:
            assessment = self.get_assessment_by_name(name)
            if assessment:
                results.append(assessment)
        return results


class RAGRetriever:
    """RAG retriever for SHL assessments."""

    def __init__(self, vector_store: VectorStore):
        """Initialize the RAG retriever."""
        self.vector_store = vector_store

    def retrieve(
        self,
        query: str,
        top_k: int = None,
        threshold: float = None
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant assessments for a query."""
        return self.vector_store.search(query, top_k=top_k, threshold=threshold)

    def retrieve_for_comparison(
        self,
        assessment_names: List[str]
    ) -> List[Dict[str, Any]]:
        """Retrieve specific assessments for comparison."""
        return self.vector_store.get_assessments_by_names(assessment_names)

    def format_context(
        self,
        assessments: List[Dict[str, Any]]
    ) -> str:
        """Format retrieved assessments as context for LLM."""
        if not assessments:
            return "No relevant assessments found in the catalog."

        context_parts = ["Here are the relevant SHL assessments from the catalog:\n"]

        for i, assessment in enumerate(assessments, 1):
            context_parts.append(f"\n{i}. {assessment.get('assessment_name', 'Unknown')}")
            context_parts.append(f"   URL: {assessment.get('url', 'N/A')}")
            context_parts.append(f"   Test Type: {assessment.get('test_type', 'N/A')}")
            context_parts.append(f"   Category: {assessment.get('category', 'N/A')}")

            if assessment.get('description'):
                context_parts.append(f"   Description: {assessment['description']}")

            if assessment.get('skills'):
                context_parts.append(f"   Skills: {', '.join(assessment['skills'])}")

            if assessment.get('duration'):
                context_parts.append(f"   Duration: {assessment['duration']}")

            support_features = []
            if assessment.get('remote_testing_support'):
                support_features.append("Remote Testing")
            if assessment.get('adaptive_support'):
                support_features.append("Adaptive/IRT")

            if support_features:
                context_parts.append(f"   Features: {', '.join(support_features)}")

            if 'similarity_score' in assessment:
                context_parts.append(f"   Relevance Score: {assessment['similarity_score']:.2f}")

        return "\n".join(context_parts)
