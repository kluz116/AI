from huggingface_hub import snapshot_download
import os

model_dir = os.path.join("models", "all-MiniLM-L6-v2")
os.makedirs(model_dir, exist_ok=True)

try:
    snapshot_download(
        repo_id="sentence-transformers/all-MiniLM-L6-v2",
        local_dir=model_dir,
        local_dir_use_symlinks=False,
        force_download=True  # Force re-download to overwrite corrupted files
    )
    print(f"Model re-downloaded to {model_dir}")
except Exception as e:
    print(f"Error downloading model: {e}")