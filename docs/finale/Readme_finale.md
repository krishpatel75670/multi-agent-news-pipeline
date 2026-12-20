# Finale: News Article Multi-Agent System

## Overview

This project is the final integration of Parts A, B and C. It provides a Streamlit assistant that can summarize a news article, answer questions using retrieved evidence and fact-check claims against a NewsQA knowledge base. A multi-agent controller selects the relevant tools from a single natural-language request.

## Features

- Concise article summarization.
- Retrieval-augmented question answering with supporting passages.
- Fact-checking with CORROBORATED, CONTRADICTED and UNVERIFIABLE verdicts.
- Article and chunk IDs for grounded answers and verdicts.
- Single-tool and multi-tool request handling.
- Streamlit interface with a processing status and final response.

## Technology stack

| Component | Technology |
|---|---|
| Corpus | NewsQA |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector database | FAISS |
| Generation model | Google Gemini via `langchain-google-genai` |
| Controller | LangChain Classic ReAct agent and AgentExecutor |
| Prompt source | LangSmith ReAct prompt with project-specific routing instructions |
| Interface | Streamlit |
| Language | Python |

## Project structure

The Finale reuses the earlier stages rather than duplicating the knowledge base and specialist agents.

```text
multi-agent-news-pipeline/
├── PARTA/                         # Corpus preparation and embedding generation
├── PARTB/
│   ├── __init__.py
│   ├── index.faiss
│   ├── index.pkl
│   ├── pipeline_summerizer.py
│   ├── pipeline_qa.py
│   └── pipeline_factchecker.py
├── PARTC/
│   ├── __init__.py
│   └── pipeline_multi_agent.py
└── FINALE/
    ├── design.md
    ├── README.md
    ├── src/
    │   └── main.py
    └── test_results/
        ├── test_cases.json
        └── results.json
```

## How it works

1. The user enters a news article, question, claim or combined request.
2. The Streamlit interface passes the input to `run_multi_agent_pipeline(input_text)`.
3. The controller selects one or more specialist tools.
4. Each tool runs its corresponding Part B function and retrieves relevant NewsQA chunks as needed.
5. Gemini generates the task-specific result from the provided information.
6. The controller combines the tool outputs into a final response containing answers, verdicts and supporting evidence where applicable.

See [design.md](design.md) for the routing logic, evidence policy and design trade-offs.

## Installation and execution

Use a Python environment with the project's dependencies installed. From the repository root, or with the appropriate path to the existing requirements file, install the dependencies:

```bash
python -m pip install -r requirements.txt
```

The core dependencies are `streamlit`, `python-dotenv`, `langchain-core`, `langchain-classic`, `langchain-community`, `langchain-huggingface`, `langchain-google-genai`, `langsmith`, `sentence-transformers` and `faiss-cpu`.

Create a local `.env` file in the repository root:

```env
GOOGLE_API_KEY=your_api_key_here
```

Do not commit real API keys. Configure a Gemini model available to your API project in the agent code. The controller was configured with `gemini-3.5-flash-lite` during development; model availability and quota depend on the API project. The publicly hosted ReAct prompt also requires network access.

Place the existing FAISS files, `index.faiss` and `index.pkl`, in `PARTB/`. Use the same embedding model and compatible settings that were used to build the index. Only deserialize a pickle file created by a trusted source.

Run the interface from the repository root:

```bash
python -m streamlit run FINALE/src/main.py
```

The entry point must have access to the repository root so Python can import `PARTC` and `PARTB`. The existing controller can also be imported directly for integration with another interface.

## Test results

Ten manually executed cases are documented using [test_cases.json](test_results/test_cases.json) and [results.json](test_results/results.json). The evaluation compares the recorded responses against the expected answers and supplied reference excerpts.

| Test | Task | Observed outcome | Assessment |
|---|---|---|---|
| TC01 | Summarization | Correct victory margin, but names India as the opponent without support in the supplied passage | Partial |
| TC02 | Summarization | Preserves the result and Laxman's century; adds 103 runs and 16th Test century, which are not established by the reference excerpt | Partial |
| TC03 | QA | Correctly answers two wickets with evidence | Pass |
| TC04 | QA | Correctly identifies Ian Gould and the 46-run margin with evidence | Pass |
| TC05 | QA | Reports insufficient attendance information rather than guessing | Pass |
| TC06 | Fact-checking | CORROBORATED: India's five-wicket victory against Sri Lanka | Pass |
| TC07 | Fact-checking | CONTRADICTED: Australia's margin was two wickets, not five | Pass |
| TC08 | Fact-checking | UNVERIFIABLE: the retrieved evidence does not establish attendance | Pass |
| TC09 | QA + fact-checking | Correct bowling figures and contradiction of the four-wicket claim | Pass |
| TC10 | All three agents | Correct answer and verdict; summary again introduces an unsupported opponent | Partial |

**Manual assessment:** 7 passed, 3 partially passed, 0 failed outright. Strict full-pass rate: 70% (7/10).

The three standalone QA cases and the three standalone fact-checking cases matched their expected outcomes. Both mixed-task cases returned the requested types of results, although the all-three-agent case had a summary grounding issue.

These are manual checks of recorded outputs, not a statistically representative accuracy benchmark. The corpus/index and complete tool traces were not independently audited for all ten cases. The negative tests assess absence of supporting information in retrieved context, not proven absence across the entire NewsQA corpus.

## What worked

- The three standalone agents can be connected through a single controller without changing their individual responsibilities.
- The QA agent provides specific supporting text rather than only giving an answer.
- The fact-checker demonstrates all three verdicts, including appropriate abstention when retrieved evidence is insufficient.
- Combined requests can produce multiple task-specific results in one response. During integration testing, the execution logs showed calls to all three specialist tools.
- Streamlit makes interactive manual evaluation easier.

## What did not work perfectly

- Summaries sometimes introduced facts that were not supported by the supplied passage. The added details in TC02 may be present in the full corpus, but they were not established by the test excerpt.
- Similarity search occasionally retrieved unrelated cricket events, and duplicated passages appeared under different article IDs.
- An earlier ReAct run produced a fabricated intermediate observation even though the actual QA tool and final answer gave the correct result.
- Occasional Gemini quota and service-availability errors interrupted runs.
- The test set is small, relies mainly on cricket excerpts and does not establish reliable behavior on genuinely conflicting articles. Independent cross-article corroboration is not enforced.
- Earlier logs showed the embedding model loading separately for each specialist; shared resource initialization is an optimization to confirm or implement.

## Future improvements

- Make the summarizer strictly faithful to the supplied article, with optional context used only for clarification.
- Initialize the embedding model and FAISS store once instead of loading duplicate instances.
- Improve retrieval precision, deduplicate passages and distinguish independent sources.
- Add explicit mixed-evidence testing and source exclusion for cross-article verification.
- Replace the remote ReAct prompt dependency with a reviewed local prompt or structured tool-calling workflow.
- Validate citations against the retrieved documents and return structured outputs.
- Expand evaluation using complete NewsQA articles, reference answers and more diverse topics.
- Add retry handling, resource caching and performance measurements when preparing for production.

## Conclusion

The prototype demonstrates the full flow from document embeddings to standalone specialist agents, multi-tool orchestration and an interactive interface. The recorded results show effective grounded QA and basic corpus-based claim checking, while summarization fidelity and evidence independence remain the main areas for improvement.
