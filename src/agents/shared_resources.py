from pathlib import Path
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS


embendding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    encode_kwargs={"batch_size": 64}
)

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_LOCAL_VECTORSTORE_DIR = _PROJECT_ROOT / "data" / "vectorstore"
_LEGACY_PARTB_DIR = _PROJECT_ROOT.parent / "PARTB"

if (_LOCAL_VECTORSTORE_DIR / "index.faiss").exists() and (_LOCAL_VECTORSTORE_DIR / "index.pkl").exists():
    _VECTORSTORE_DIR = _LOCAL_VECTORSTORE_DIR
elif (_LEGACY_PARTB_DIR / "index.faiss").exists() and (_LEGACY_PARTB_DIR / "index.pkl").exists():
    _VECTORSTORE_DIR = _LEGACY_PARTB_DIR
else:
    raise FileNotFoundError(
        "FAISS index not found. Run `python scripts/download_index.py` "
        f"to download index.faiss and index.pkl into {_LOCAL_VECTORSTORE_DIR}."
    )

vector_store = FAISS.load_local(
    str(_VECTORSTORE_DIR),
    embendding_model,
    allow_dangerous_deserialization=True
)

retriever = vector_store.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 4}
)

print("Shared resources loaded!")