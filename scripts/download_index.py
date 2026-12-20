"""Download the FAISS vector index files from Hugging Face Hub."""

from pathlib import Path
from huggingface_hub import hf_hub_download

REPO_ID = "krishpatel75670/newsqa-faiss-index"
FILES = ("index.faiss", "index.pkl")
TARGET_DIR = Path(__file__).resolve().parents[1] / "data" / "vectorstore"


def main() -> None:
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    for filename in FILES:
        print(f"Downloading {filename} from {REPO_ID}...")
        local_path = hf_hub_download(
            repo_id=REPO_ID,
            filename=filename,
            repo_type="dataset",
            local_dir=str(TARGET_DIR),
        )
        print(f"Saved to: {local_path}")
    print("Done! FAISS index is ready.")


if __name__ == "__main__":
    main()
