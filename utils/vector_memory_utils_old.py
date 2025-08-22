import os
import logging
import re
from typing import List, Tuple, Optional, Dict, Any
import chromadb
from chromadb.utils import embedding_functions
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

logger = logging.getLogger(__name__)

class VectorMemoryEnhancer:
    """
    A class to enhance model memory by storing and retrieving training examples using a vector database.
    This helps the model better remember specific training data.
    """

    def __init__(self, training_file_path: Optional[str] = None, 
                 model_path: Optional[str] = None,
                 similarity_model: str = None, 
                 similarity_threshold: float = 0.5,  # Increased threshold for better quality matches
                 collection_name: str = "qa_pairs"):
        """
        Initialize the vector memory enhancer.

        Args:
            training_file_path: Path to the training data file
            model_path: Path to the model directory where vector DB will be stored
            similarity_model: Name of the sentence-transformer model for semantic similarity
            similarity_threshold: Threshold for considering a match based on semantic similarity
            collection_name: Name of the collection in the vector database
        """
        # Use Config.EMBEDDING_MODEL as default if similarity_model is None
        if similarity_model is None:
            similarity_model = Config.EMBEDDING_MODEL
            
        self.training_data = ""
        self.model_path = model_path
        self.db_path = os.path.join(model_path, "vector_db") if model_path else "vector_db"
        self.similarity_model = similarity_model
        self.similarity_threshold = similarity_threshold
        self.collection_name = collection_name
        
        # Initialize the embedding function with error handling
        try:
            self.sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name=similarity_model
            )
            
            # Initialize ChromaDB client with settings to handle large data
            os.makedirs(self.db_path, exist_ok=True)
            # Configure ChromaDB with settings to handle larger payloads
            self.client = chromadb.PersistentClient(
                path=self.db_path,
                settings=chromadb.Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            logger.info(f"Initialized ChromaDB client with path: {self.db_path}")
            
            # Get or create collection
            try:
                self.collection = self.client.get_collection(
                    name=collection_name,
                    embedding_function=self.sentence_transformer_ef
                )
                logger.info(f"Retrieved existing collection: {collection_name}")
            except Exception as e:
                logger.info(f"Creating new collection: {collection_name}")
                self.collection = self.client.create_collection(
                    name=collection_name,
                    embedding_function=self.sentence_transformer_ef,
                    metadata={"hnsw:space": "cosine"}  # Explicitly set cosine distance
                )
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            logger.error(f"This could be due to NumPy 2.x compatibility issues or HeaderTooLarge errors")
            self.sentence_transformer_ef = None
            self.client = None
            self.collection = None
        
        # Load training data if provided
        if training_file_path and os.path.exists(training_file_path):
            self.load_training_data(training_file_path)

    def load_training_data(self, file_path: str) -> None:
        """Load and parse training data from file in chat template format."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            if not content:
                logger.warning(f"Training data file is empty: {file_path}")
                return

            # Store raw training data
            self.training_data = content

            # Parse chat template
            messages = re.split(r'</s>', content, flags=re.DOTALL)
            qa_pairs = []
            current_question = None

            for message in messages:
                message = message.strip()
                if not message:
                    continue

                if message.startswith('<|user|>'):
                    current_question = message.replace('<|user|>', '').strip()
                elif message.startswith('<|assistant|>') and current_question:
                    answer = message.replace('<|assistant|>', '').strip()
                    if answer:
                        qa_pairs.append((current_question, answer))
                    current_question = None

            if not qa_pairs:
                logger.warning(f"No valid QA pairs found in {file_path}")
                return

            # Add QA pairs to the vector database
            self.add_qa_pairs_to_db(qa_pairs)
            logger.info(f"Loaded {len(qa_pairs)} QA pairs from {file_path}")

        except Exception as e:
            logger.error(f"Error loading training data: {e}")
            logger.exception(e)

    def add_qa_pairs_to_db(self, qa_pairs: List[Tuple[str, str]], batch_size: int = 1) -> None:
        """Add QA pairs to the vector database in batches.
        
        Uses a very small batch size (default=1) to avoid HeaderTooLarge errors.
        """
        if not self.collection:
            logger.error("Vector database collection not initialized")
            return
            
        try:
            # Process one item at a time
            successful_additions = 0
            
            for i, (question, answer) in enumerate(qa_pairs):
                try:
                    # Severely truncate both question and answer to avoid HeaderTooLarge errors
                    # Limit question to 1000 characters and answer to 5000 characters
                    truncated_question = question[:1000] if len(question) > 1000 else question
                    truncated_answer = answer[:5000] if len(answer) > 5000 else answer
                    
                    # Log the truncation if it happened
                    if len(question) > 1000 or len(answer) > 5000:
                        logger.warning(f"Truncated QA pair {i}: Q({len(question)} -> {len(truncated_question)}), A({len(answer)} -> {len(truncated_answer)})")
                    
                    # Add a single item to the collection
                    self.collection.add(
                        ids=[f"qa_{i}"],
                        documents=[truncated_question],
                        metadatas=[{"answer": truncated_answer}]
                    )
                    
                    successful_additions += 1
                    logger.info(f"Added QA pair {i+1}/{len(qa_pairs)} to vector database")
                    
                except Exception as item_error:
                    logger.error(f"Failed to add QA pair {i+1}/{len(qa_pairs)}: {item_error}")
                    
                    # Try with even more aggressive truncation
                    try:
                        logger.info(f"Retrying with more aggressive truncation for QA pair {i+1}")
                        very_truncated_question = question[:500] if len(question) > 500 else question
                        very_truncated_answer = answer[:1000] if len(answer) > 1000 else answer
                        
                        self.collection.add(
                            ids=[f"qa_{i}"],
                            documents=[very_truncated_question],
                            metadatas=[{"answer": very_truncated_answer}]
                        )
                        
                        successful_additions += 1
                        logger.info(f"Successfully added QA pair {i+1} with aggressive truncation")
                    except Exception as retry_error:
                        logger.error(f"Failed even with aggressive truncation for QA pair {i+1}: {retry_error}")
                
            logger.info(f"Successfully added {successful_additions} out of {len(qa_pairs)} QA pairs to vector database")
        except Exception as e:
            logger.error(f"Error adding QA pairs to vector database: {e}")
            
    def find_best_match(self, query: str, threshold: Optional[float] = None, top_k: int = 1) -> Optional[str]:
        """
        Find the best matching question in the vector database using semantic similarity.

        Args:
            query: The user's query
            threshold: Similarity threshold to consider a match (overrides self.similarity_threshold if provided)
            top_k: Number of top results to retrieve

        Returns:
            The corresponding answer if a match is found, None otherwise
        """
        if not self.collection or not self.sentence_transformer_ef:
            logger.debug("Vector database collection or embedding function not initialized")
            return None

        threshold = threshold if threshold is not None else self.similarity_threshold

        # Clean query: remove code or irrelevant text
        query = re.sub(r'import\s+.*|from\s+.*|class\s+.*|def\s+.*', '', query, flags=re.DOTALL).strip()
        logger.debug(f"Cleaned query: {query[:50]}...")

        try:
            # Query the vector database
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                include=["metadatas", "distances"]
            )
            
            if not results["metadatas"] or not results["metadatas"][0]:
                logger.info(f"No matches found for query: {query[:30]}...")
                return None
                
            # Get the best match
            best_match_metadata = results["metadatas"][0][0]
            best_match_distance = results["distances"][0][0]
            
            # Convert distance to similarity score (ChromaDB returns L2 distance by default)
            # For cosine distance, similarity = 1 - distance
            similarity_score = 1 - best_match_distance
            
            logger.info(f"Best semantic match score: {similarity_score:.4f} for query: {query[:30]}...")
            
            if similarity_score >= threshold:
                logger.info(f"Match found above threshold ({threshold}), returning answer from vector database")
                return best_match_metadata["answer"]
            else:
                logger.info(f"Match score {similarity_score:.4f} below threshold {threshold}, falling back to fine-tuned model")
                return None  # Returning None will trigger the fallback to fine-tuned model in enhance_generation
            
        except Exception as e:
            logger.error(f"Error querying vector database: {e}")
            return None

    def enhance_prompt(self, prompt: str, tokenizer=None, max_length: int = 512) -> str:
        """
        Enhance the prompt with relevant context from vector database.

        Args:
            prompt: The original prompt
            tokenizer: The model's tokenizer (for length calculations)
            max_length: Maximum token length for the enhanced prompt

        Returns:
            Enhanced prompt with relevant context
        """
        if not self.collection or not self.sentence_transformer_ef:
            return prompt

        # Find a matching answer
        matched_answer = self.find_best_match(prompt)
        if not matched_answer:
            return prompt

        # Create an enhanced prompt with context
        enhanced_prompt = f"{prompt}\n\n[Relevant context]: {matched_answer}"

        # Truncate to max_length if tokenizer is provided
        if tokenizer:
            tokens = tokenizer.encode(enhanced_prompt, truncation=True, max_length=max_length)
            enhanced_prompt = tokenizer.decode(tokens, skip_special_tokens=True)

        return enhanced_prompt

    def enhance_generation(self, prompt: str, generated_text: str, model_output: dict) -> str:
        """
        Enhance the model's output by prioritizing answers from vector database when appropriate.
        If no good match is found in the vector database, falls back to the fine-tuned model's output.

        Args:
            prompt: The original prompt
            generated_text: The text generated by the fine-tuned model
            model_output: The full model output object

        Returns:
            Enhanced generated text - either from vector database or fine-tuned model
        """
        matched_answer = self.find_best_match(prompt)
        if matched_answer:
            logger.info(f"Found matching answer in vector database for: {prompt[:30]}...")
            return matched_answer
        
        # No good match in vector database, use the fine-tuned model's output
        logger.info(f"Using fine-tuned model output for: {prompt[:30]}...")
        return generated_text
        
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector database collection."""
        if not self.collection or not self.sentence_transformer_ef:
            return {"error": "Vector database collection or embedding function not initialized"}
            
        try:
            count = self.collection.count()
            return {
                "collection_name": self.collection_name,
                "count": count,
                "embedding_model": self.similarity_model
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {"error": str(e)}