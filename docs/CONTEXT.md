# CONTEXT.md
 
Shared vocabulary for hybrid-rag. Use these terms in code, issues, commits and docs. When a term here conflicts with casual usage, this file wins. Rules, stack and decisions live in `CLAUDE.md`; this file only defines what words mean.
 
## Product
 
**Deployment**
One running instance of the product (API + Postgres via Docker Compose) serving one company's docs. Single-tenant. The rcen.dev instance is a deployment like any other.
 
**Operator**
Whoever runs a deployment: points ingestion at a folder, holds the admin key, runs `docker compose up`.
 
**End user**
Whoever sends questions to the Q&A API. Never uploads docs in v1.
 
**Admin key**
The only auth in v1. Guards admin actions such as ingestion.
 
## Data
 
**Corpus**
The full set of source docs a deployment answers from.
 
**Benchmark corpus**
The fixed, large, keyword-heavy public docs set used for evals. A yardstick, not the product. Not yet chosen.
 
**Document**
One source file in the corpus. Read once, at ingestion.
 
**Chunk**
A slice of a document, the unit that is embedded, retrieved, reranked and cited. Stored in Postgres with its text, metadata and vector.
 
**Chunk ID**
Stable identifier for a chunk. Passed into the prompt and returned in citations.
 
**Source of truth**
Postgres. Everything at serve time is built from or read from it. Raw docs are never re-read after ingestion.
 
## Pipeline phases
 
**Ingestion (indexing)**
Offline batch step: load -> chunk -> embed -> store in pgvector. Run by a CLI or admin step pointed at a folder.
 
**Startup**
When the API container boots: builds the in-memory BM25 index from chunks in Postgres.
 
**Serve time (query time)**
Handling a single question. Only the query is embedded; documents never are.
 
## Retrieval
 
**Hybrid search**
Dense retrieval and BM25 run in parallel, fused with RRF. Not Postgres full-text search.
 
**Dense retrieval**
Nearest-neighbor search over chunk vectors in pgvector.
 
**Embedding model**
The model that turns text into vectors. Identified by model and provider together: local BGE and Workers AI BGE are different embedding models for indexing purposes.
 
**Vector index**
The set of chunk vectors built by one embedding model. One per embedding model. Queries must be embedded with the model that built the index they search.
 
**BM25**
Keyword ranking with term frequency, length normalization and IDF. Here it always means LangChain's `BM25Retriever` (backed by `rank_bm25`), held in memory.
 
**Full-text search (FTS)**
Postgres `ts_rank` / `ts_rank_cd`. No IDF, so it is not BM25. Never call it BM25.
 
**RRF (Reciprocal Rank Fusion)**
Merges the dense and BM25 ranked lists by rank position, not score. Provided by `EnsembleRetriever`.
 
**Candidates**
The fused list after RRF and before rerank, 25-50 chunks.
 
**Reranker**
Cross-encoder that scores each (query, chunk) pair and cuts candidates down to about 5. Swappable: local `bge-reranker-base` (default) or Workers AI.
 
**Context**
The reranked chunks placed in the prompt, each tagged with its chunk ID.
 
## Generation
 
**Grounded answer**
An answer whose claims all come from the context.
 
**Citation**
An inline reference to a chunk ID supporting a claim.
 
**Refusal**
Answering "not in the docs" when the context does not support an answer. A correct outcome, not a failure.
 
**Generator**
The LLM that writes the answer. Claude or OpenAI behind a config flag. Swappable; not where the value is.
 
## Evals
 
**Eval set**
30-50 labeled questions on the benchmark corpus. File in `evals/` is the source of truth, synced to a LangSmith dataset.
 
**Unanswerable question**
An eval question whose answer is not in the corpus. The correct response is a refusal.
 
**Config**
One combination of swappable parts (embedding model, reranker, generator, chunking, k values). Evals compare configs.
 
**Hit rate@k**
Share of answerable questions where a relevant chunk appears in the top k. Measured @5 after rerank and @50 before rerank (candidate recall).
 
**MRR**
Mean reciprocal rank of the first relevant chunk, after rerank.
 
**Faithfulness**
Whether every claim in the answer is supported by the context.
 
**Citation correctness**
Whether each citation points to a chunk that supports its claim.
 
**Correct refusal rate**
How often the system refuses on unanswerable questions (and does not refuse on answerable ones).
 
**Judge**
The LLM that scores faithfulness, citation correctness and refusals. Different model family from the generator. Validated against ~15 hand labels. Not yet chosen.
 
**Paired bootstrap CI**
Confidence interval on the difference between two configs run on the same questions. The test for "config B is better than A".
 
## rcen.dev path
 
**Widget**
The chat UI on rcen.dev.
 
**Worker**
Cloudflare Worker between the widget and the API. Proxy only: rate limit, spend cap, CORS, holds the API key. RAG never runs here.
 
**Spend cap**
Limit on LLM cost over a window. Enforced in both the Worker and FastAPI, since other deployments have no Worker.
