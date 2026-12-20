# Design: News Article Multi-Agent System

## 1. Objective and architecture

The system summarizes news articles, answers natural-language questions and verifies claims against a NewsQA corpus. Instead of using one prompt for every task, it separates the three responsibilities into standalone agents and uses a controller to select the appropriate tools.

Part A prepares the knowledge base: unique article texts are split into chunks and embedded using `sentence-transformers/all-MiniLM-L6-v2`. FAISS stores the vectors, while the associated document store preserves the text, article ID and chunk ID. Part B implements the specialist agents. Part C connects them using a LangChain ReAct agent and tool wrappers. The Finale exposes the controller through a Streamlit interface.

```mermaid
flowchart TD
    U[User / Streamlit] --> C[ReAct controller]
    C --> S[Summarizer tool]
    C --> Q[Query-answering tool]
    C --> F[Fact-checking tool]
    S --> R[FAISS retriever]
    Q --> R
    F --> R
    R --> D[NewsQA chunks and metadata]
    S --> C
    Q --> C
    F --> C
    C --> O[Final response with evidence]
```

The agents use Gemini through LangChain for language generation and reasoning. A local sentence-transformer is used for retrieval, not for generation. This approach reuses the existing corpus and avoids training a separate model for each task.

## 2. Controller and routing

The controller receives a raw text request, including an article, a question, a claim or any combination of these. It selects tools by interpreting the user's intent and the tools' descriptions.

| User intent | Selected tool |
|---|---|
| Summarize an article | Summarizer |
| Answer a question about news | Query-answering |
| Verify a statement | Fact-checker |
| Answer a question and verify a claim | Query-answering and fact-checker |
| Summarize, answer and verify | All three tools |

A ReAct agent can make multiple tool calls before producing its final response. The routing instructions require the controller to resolve references such as "that match" using the original request so that each tool receives self-contained input. Tool outputs provide the information used to compose the final answer. The controller should not invent tool observations or overwrite retrieved evidence.

For example, if a user asks how many wickets Australia won by and whether the margin was five wickets, the controller first obtains the grounded answer and then checks the claim. It returns both the answer and the verdict with relevant passages and source IDs.

## 3. Specialist agents and evidence

- **Summarizer:** Takes the original article as the primary source, retrieves related context when useful and generates a concise paraphrase. Retrieved information should only clarify the input, not introduce unrelated events or unsupported details.
- **Query-answering agent:** Embeds the question, retrieves similar chunks from FAISS and uses a grounded prompt to answer. It returns supporting passages with article and chunk IDs. If the retrieved context cannot support the answer, it explicitly reports insufficient information rather than guessing. This is a retrieval-level finding, not proof that the information is absent from the entire corpus.
- **Fact-checker:** Retrieves chunks relevant to a self-contained claim and compares their meaning with the claim. The LLM performs an inference-style classification rather than treating vector similarity as proof.

| Verdict | Meaning |
|---|---|
| CORROBORATED | Relevant evidence supports the claim. |
| CONTRADICTED | Relevant evidence about the same event directly conflicts with the claim. |
| UNVERIFIABLE | Available evidence cannot establish or refute the claim. |

## 4. Multiple articles and mixed evidence

The fact-checker searches the corpus rather than depending exclusively on the article from which the claim originated. Its intended decision policy is:

1. Compare the claim with passages from the retrieved articles, checking that names, dates and events match.
2. Treat duplicate passages as duplicate evidence, not independent corroboration.
3. When relevant articles disagree, retain both supporting and conflicting passages with their source IDs. If the conflict cannot be resolved, return UNVERIFIABLE and explain the disagreement.
4. When no relevant passage is retrieved, return UNVERIFIABLE instead of labeling the claim false.

The current prototype relies on semantic retrieval and prompting. It does not enforce source-article exclusion, deduplicate evidence programmatically or implement a deterministic conflict-resolution algorithm. Genuine conflicting reports have not been evaluated. Therefore, the system checks consistency with available NewsQA evidence, not independent real-world truth.

## 5. Evaluation plan and further work

The ten-case manual test set covers both summarization and grounded QA, all three verdicts, missing information and multi-tool requests. The expected results are compared with the actual outputs; evidence and source identifiers are reviewed wherever applicable. The prototype uses article excerpts for these cases rather than complete articles.

With more time and resources, I would:

- Separate article-only summarization from optional context enrichment to prevent unrelated facts from entering summaries.
- Share one embedding model and FAISS instance across the agents, and cache these resources in Streamlit.
- Improve evidence retrieval with metadata filters, hybrid search, reranking and duplicate detection.
- Exclude the original claim's source article when testing independent cross-article corroboration, and explicitly test mixed evidence.
- Use structured outputs, validate source IDs and adopt reliable tool-call logging to prevent fabricated observations.
- Add a broader NewsQA evaluation set using complete articles, reference question-answer pairs and automated metrics.
- Add API retry handling and monitor latency and token usage for deployment.

The implementation prioritizes learning, modularity and a functioning end-to-end prototype over production-grade reliability.
