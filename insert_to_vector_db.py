import os
import logging
import argparse
import re
import ssl
import urllib3
from typing import List, Tuple
from utils.vector_memory_utils import VectorMemoryEnhancer
from config import Config

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Create a custom SSL context that doesn't verify certificates
ssl._create_default_https_context = ssl._create_unverified_context

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("vector_db_insert.log")
    ]
)
logger = logging.getLogger(__name__)

# Define model path constant
MODEL_PATH = os.path.join("models", "vector_db")

def parse_qa_pairs(file_path: str) -> List[Tuple[str, str]]:
    """
    Parse the conversation file into question-answer pairs.
    
    Args:
        file_path: Path to the conversation file
        
    Returns:
        List of (question, answer) tuples
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            
        if not content:
            logger.warning(f"File is empty: {file_path}")
            return []
            
        # Parse chat template format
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
                
        logger.info(f"Parsed {len(qa_pairs)} QA pairs from {file_path}")
        return qa_pairs
        
    except Exception as e:
        logger.error(f"Error parsing file {file_path}: {e}")
        return []

def insert_to_vector_db(file_path: str, model_path: str, embedding_model: str = None, collection_name: str = "qa_pairs"):
    """
    Insert data from a conversation file into the vector database.
    
    Args:
        file_path: Path to the conversation file
        model_path: Path to store the vector database
        embedding_model: Name of the embedding model to use
        collection_name: Name of the collection in the vector database
        
    Returns:
        True if successful, False otherwise
    """
    if embedding_model is None:
        embedding_model = Config.EMBEDDING_MODEL
        
    logger.info(f"Starting insertion from {file_path} to vector database")
    
    # Parse QA pairs from the file
    qa_pairs = parse_qa_pairs(file_path)
    
    if not qa_pairs:
        logger.error(f"No QA pairs found in {file_path}")
        return False
        
    # Initialize the vector memory enhancer
    try:
        vector_memory = VectorMemoryEnhancer(
            model_path=model_path,
            similarity_model=embedding_model,
            collection_name=collection_name
        )
        
        # Add QA pairs to the vector database
        vector_memory.add_qa_pairs_to_db(qa_pairs)
        
        # Verify insertion
        stats = vector_memory.get_collection_stats()
        logger.info(f"Vector database stats after insertion: {stats}")
        
        return True
    except Exception as e:
        logger.error(f"Error inserting data into vector database: {e}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Insert data from conversation file to vector database")
    parser.add_argument("--file", default="musembya_conversation.txt", help="Conversation file path")
    parser.add_argument("--model-path", default=MODEL_PATH, help="Vector database directory path")
    parser.add_argument("--embedding-model", default=Config.EMBEDDING_MODEL, help="Embedding model name")
    parser.add_argument("--collection", default="qa_pairs", help="Vector database collection name")
    
    args = parser.parse_args()
    
    # Get absolute path to the file
    file_path = os.path.abspath(args.file)
    if not os.path.exists(file_path):
        file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), args.file)
    
    if not os.path.exists(file_path):
        logger.error(f"File not found: {args.file}")
        print(f"Error: File not found: {args.file}")
        exit(1)
    
    success = insert_to_vector_db(
        file_path=file_path,
        model_path=args.model_path,
        embedding_model=args.embedding_model,
        collection_name=args.collection
    )
    
    if success:
        print(f"Successfully inserted data from {args.file} into vector database collection '{args.collection}'")
    else:
        print(f"Failed to insert data from {args.file} into vector database")