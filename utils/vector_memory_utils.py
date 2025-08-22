import os
import re
import logging
from typing import List, Tuple, Optional, Dict, Any

logger = logging.getLogger(__name__)


class TextMemoryEnhancer:
    """
    A class to enhance model memory by storing and retrieving training examples from a text file.
    """

    def __init__(self, training_file_path: str, **kwargs):
        """
        Initialize the text memory enhancer.

        Args:
            training_file_path: Path to the training data file.
        """
        self.training_file_path = training_file_path
        self.qa_pairs = self._load_and_parse_data(training_file_path)

    def _load_and_parse_data(self, file_path: str) -> List[Tuple[str, str]]:
        """Load and parse training data from file in chat template format."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            if not content:
                logger.warning(f"Training data file is empty: {file_path}")
                return []

            messages = re.split(r'</s>', content, flags=re.DOTALL)
            qa_pairs = []
            current_questions = []

            for message in messages:
                message = message.strip()
                if not message:
                    continue

                if message.startswith('<|user|>'):
                    user_content = message.replace('<|user|>', '').strip()
                    # Multiple user prompts can lead to one assistant response
                    current_questions.extend([q.strip() for q in user_content.split('\n') if q.strip()])
                elif message.startswith('<|assistant|>') and current_questions:
                    answer = message.replace('<|assistant|>', '').strip()
                    if answer:
                        for question in current_questions:
                            qa_pairs.append((question.lower(), answer))
                    current_questions = []
            
            logger.info(f"Loaded {len(qa_pairs)} QA pairs from {file_path}")
            return qa_pairs

        except Exception as e:
            logger.error(f"Error loading training data: {e}")
            logger.exception(e)
            return []

    def find_best_match(self, query: str, threshold: Optional[float] = None, top_k: int = 1) -> Optional[str]:
        """
        Find the best matching question in the loaded QA pairs.
        This implementation does a simple case-insensitive substring search.
        """
        query_lower = query.lower()
        best_match = None
        highest_score = 0.0

        for question, answer in self.qa_pairs:
            # Simple scoring: ratio of query length to question length if query is in question
            if query_lower in question:
                score = len(query_lower) / len(question)
                if score > highest_score:
                    highest_score = score
                    best_match = answer

        # Using a threshold to consider it a "good" match
        if threshold is None:
            threshold = 0.7 # Default threshold
            
        if highest_score >= threshold:
            logger.info(f"Found match with score {highest_score} for query: '{query}'")
            return best_match
        
        logger.info(f"No match found above threshold {threshold} for query: '{query}'")
        return None

    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the loaded data."""
        return {
            "source_file": self.training_file_path,
            "count": len(self.qa_pairs),
        }

    def enhance_prompt(self, prompt: str, **kwargs) -> str:
        """
        Enhance the prompt with relevant context.
        """
        matched_answer = self.find_best_match(prompt)
        if matched_answer:
            return f"{prompt}\n\n[Relevant context]: {matched_answer}"
        return prompt

    def enhance_generation(self, prompt: str, generated_text: str, **kwargs) -> str:
        """
        Enhance the model's output by prioritizing answers from the text file.
        """
        matched_answer = self.find_best_match(prompt)
        if matched_answer:
            logger.info(f"Found matching answer in text file for: {prompt[:30]}...")
            return matched_answer
        
        logger.info(f"Using fine-tuned model output for: {prompt[:30]}...")
        return generated_text