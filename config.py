import os

class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "llm_training_secret_key")
    EMBEDDING_MODEL = "models/all-MiniLM-L6-v2"
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() == "true"
    LOG_LEVEL = "INFO"
    # Summarization model has been removed