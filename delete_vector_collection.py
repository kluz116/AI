import os
import logging
import argparse
import ssl
import urllib3
import chromadb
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
        logging.FileHandler("vector_db_delete.log")
    ]
)
logger = logging.getLogger(__name__)

# Define model path constant
MODEL_PATH = os.path.join("models", "vector_db")

def delete_collection(model_path: str, collection_name: str):
    """
    Delete a collection from the vector database.
    
    Args:
        model_path: Path to the vector database
        collection_name: Name of the collection to delete
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Initialize ChromaDB client
        db_path = os.path.abspath(model_path)
        logger.info(f"Connecting to ChromaDB at {db_path}")
        
        client = chromadb.PersistentClient(path=db_path)
        
        # Check if collection exists
        try:
            collection = client.get_collection(name=collection_name)
            logger.info(f"Found collection '{collection_name}' with {collection.count()} items")
            
            # Delete the collection
            client.delete_collection(name=collection_name)
            logger.info(f"Successfully deleted collection '{collection_name}'")
            
            return True
        except Exception as e:
            logger.error(f"Collection '{collection_name}' not found or could not be deleted: {e}")
            return False
            
    except Exception as e:
        logger.error(f"Error connecting to ChromaDB: {e}")
        return False

def list_collections(model_path: str):
    """
    List all collections in the vector database.
    
    Args:
        model_path: Path to the vector database
        
    Returns:
        List of collection names
    """
    try:
        # Initialize ChromaDB client
        db_path = os.path.abspath(model_path)
        logger.info(f"Connecting to ChromaDB at {db_path}")
        
        client = chromadb.PersistentClient(path=db_path)
        
        # Get all collections
        collections = client.list_collections()
        
        return collections
    except Exception as e:
        logger.error(f"Error listing collections: {e}")
        return []

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Delete a collection from the vector database")
    parser.add_argument("--model-path", default=MODEL_PATH, help="Vector database directory path")
    parser.add_argument("--collection", help="Vector database collection name to delete")
    parser.add_argument("--list", action="store_true", help="List all collections in the database")
    
    args = parser.parse_args()
    
    if args.list:
        collections = list_collections(args.model_path)
        if collections:
            print("Available collections:")
            for collection in collections:
                print(f"  - {collection.name}")
        else:
            print("No collections found or error connecting to database")
    elif args.collection:
        success = delete_collection(args.model_path, args.collection)
        if success:
            print(f"Successfully deleted collection '{args.collection}'")
        else:
            print(f"Failed to delete collection '{args.collection}'")
    else:
        parser.print_help()
        print("\nError: Either --collection or --list argument is required")