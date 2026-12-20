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

- **Vector store & large artifacts:** `embeddings.csv`, `index.faiss`, and `index.pkl` are intentionally **not** copied here and are ignored by `.gitignore`. `src/agents/shared_resources.py` loads `index.faiss` and `index.pkl` directly from `../PARTB/`.
- **Environment variables:** Copy `.env.example` to `.env` and fill in `GOOGLE_API_KEY` (or rely on the workspace-root `.env` loaded by `python-dotenv`).
- **Additional runtime packages:** `requirements.txt` is copied directly from the workspace root; the agents, orchestrator, and Streamlit UI also import `langchain-google-genai`, `langchain-classic`, `langsmith`, and `streamlit`.

## Running the App

From inside `production_level/`:

```bash
streamlit run src/app/main.py
```

Or import the pipeline as a package:

```python
from src.orchestrator.pipeline_multi_agent import run_multi_agent_pipeline
```
