"""
Chat service for handling conversation logic.
"""
from typing import List, Dict, Any, Optional
from loguru import logger

from app.models.schemas import Message, Recommendation, ChatResponse
from app.services.llm_service import LLMService, Intent
from app.rag.vector_store import RAGRetriever


class ChatService:
    """Service for handling chat conversations."""

    def __init__(
        self,
        llm_service: LLMService,
        rag_retriever: RAGRetriever
    ):
        """Initialize the chat service."""
        self.llm_service = llm_service
        self.rag_retriever = rag_retriever

    def process_message(
        self,
        messages: List[Dict[str, str]]
    ) -> ChatResponse:
        """Process a user message and generate a response."""
        if not messages:
            raise ValueError("No messages provided")

        # Get the latest user message
        latest_message = messages[-1]
        user_content = latest_message.get("content", "")

        logger.info(f"Processing message: {user_content[:100]}...")

        # Safety check
        safety_result = self.llm_service.check_safety(user_content)
        if not safety_result["is_safe"] or not safety_result["is_in_scope"]:
            logger.warning(f"Request out of scope or unsafe: {safety_result}")
            return ChatResponse(
                reply=self.llm_service.generate_refusal(safety_result.get("reason", "")),
                recommendations=[],
                end_of_conversation=False
            )

        # Classify intent
        intent_result = self.llm_service.classify_intent(user_content)
        intent = Intent(intent_result["intent"])
        logger.info(f"Classified intent: {intent.value} (confidence: {intent_result['confidence']})")

        # Build search query from conversation
        search_query = self._build_search_query(messages)

        # Retrieve relevant assessments
        retrieved_assessments = self.rag_retriever.retrieve(search_query, top_k=10)

        # Format context
        context = self.rag_retriever.format_context(retrieved_assessments)

        # Generate response
        response_text = self.llm_service.generate_response(
            messages=messages,
            retrieved_context=context,
            intent=intent
        )

        # Extract recommendations if applicable
        recommendations = []
        end_of_conversation = False

        if intent in [Intent.RECOMMENDATION, Intent.REFINEMENT]:
            recommendations = self._extract_recommendations(
                response_text,
                retrieved_assessments
            )
            end_of_conversation = len(recommendations) > 0

        # Build response
        return ChatResponse(
            reply=response_text,
            recommendations=[
                Recommendation(**rec) for rec in recommendations
            ],
            end_of_conversation=end_of_conversation
        )

    def _build_search_query(self, messages: List[Dict[str, str]]) -> str:
        """Build a search query from the conversation history."""
        # Combine all user messages
        user_messages = [
            msg.get("content", "")
            for msg in messages
            if msg.get("role") == "user"
        ]

        # Join with spaces
        query = " ".join(user_messages)

        # Limit query length
        if len(query) > 500:
            query = query[:500]

        return query

    def _extract_recommendations(
        self,
        response_text: str,
        retrieved_assessments: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Extract recommendations from response and retrieved assessments."""
        recommendations = []

        # Create a set of assessment names mentioned in the response
        mentioned_names = set()

        for assessment in retrieved_assessments:
            name = assessment.get("assessment_name", "")
            if name and name.lower() in response_text.lower():
                mentioned_names.add(name.lower())

        # Build recommendations from mentioned assessments
        for assessment in retrieved_assessments:
            name = assessment.get("assessment_name", "")
            if name.lower() in mentioned_names:
                recommendations.append({
                    "name": name,
                    "url": assessment.get("url", ""),
                    "test_type": assessment.get("test_type", "")
                })

        # Limit to 10 recommendations
        return recommendations[:10]

    def compare_assessments(
        self,
        assessment_names: List[str]
    ) -> str:
        """Compare specific assessments."""
        # Retrieve the assessments
        assessments = self.rag_retriever.retrieve_for_comparison(assessment_names)

        if not assessments:
            return "I couldn't find those assessments in the catalog. Please check the names and try again."

        # Format context
        context = self.rag_retriever.format_context(assessments)

        # Generate comparison
        prompt = f"{context}\n\nPlease provide a comparison of these assessments, highlighting their key differences and similarities."

        try:
            response = self.llm_service.llm.invoke([HumanMessage(content=prompt)])
            return response.content.strip()
        except Exception as e:
            logger.error(f"Error generating comparison: {e}")
            return "I apologize, but I encountered an error generating the comparison. Please try again."
