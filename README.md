# Multi-Agent News Pipeline (`production_level`)

Organized copy of the code, notebooks, example traces, test results, and documentation from `PARTA`, `PARTB`, `PARTC`, and `FINALE`, keeping original filenames and code intact while updating imports and the FAISS index path so it runs from this directory.

## Project Structure

```text
production_level/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── docs/
│   ├── part_a/README.md
│   ├── part_b/README.md
│   ├── part_c/README.md
│   └── finale/
│       ├── README.md
│       ├── Readme_finale.md
│       └── design.md
├── examples/
│   └── exampleoutput.txt
├── notebooks/
│   ├── part_a/
│   │   ├── kaggle_nb.ipynb
│   │   └── test.ipynb
│   └── part_b/
│       └── notebook92bfa1fc24.ipynb
├── scripts/
│   └── download_index.py
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── shared_resources.py
│   │   ├── pipeline_summerizer.py
│   │   ├── pipeline_qa.py
│   │   └── pipeline_factchecker.py
│   ├── orchestrator/
│   │   ├── __init__.py
│   │   └── pipeline_multi_agent.py
│   └── app/
│       ├── __init__.py
│       └── main.py
└── tests/
    └── test_results/
        ├── result.json
        └── test_case.json
```

## Notes

- **Vector store & large artifacts:** `embeddings.csv`, `index.faiss`, and `index.pkl` are intentionally **not** committed to Git (ignored by `.gitignore`). The FAISS index files (`index.faiss` and `index.pkl`) are hosted on Hugging Face Hub: https://huggingface.co/datasets/krishpatel75670/newsqa-faiss-index.
  - `src/agents/shared_resources.py` checks `data/vectorstore/` first and falls back to `../PARTB/` if present locally.
  - **Security note:** `FAISS.load_local(..., allow_dangerous_deserialization=True)` unpickles `index.pkl`. Only load `index.pkl` from the official dataset repo above or rebuild it yourself using the notebooks in `notebooks/`.
- **Environment variables:** Copy `.env.example` to `.env` and fill in `GOOGLE_API_KEY` (or rely on the workspace-root `.env` loaded by `python-dotenv`).
- **Additional runtime packages:** `requirements.txt` is copied directly from the workspace root; the agents, orchestrator, download script, and Streamlit UI also import `langchain-google-genai`, `langchain-classic`, `langsmith`, `huggingface-hub`, and `streamlit`.

## Setup & Running the App

From inside `production_level/`:

1. Download the FAISS index (not needed if `../PARTB/index.faiss` and `../PARTB/index.pkl` already exist locally):

```bash
python scripts/download_index.py
```

2. Launch the Streamlit app:

```bash
streamlit run src/app/main.py
```

Or import the pipeline as a package:

```python
from src.orchestrator.pipeline_multi_agent import run_multi_agent_pipeline
```
