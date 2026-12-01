# CLAUDE.md

Self-hosted RAG app with hybrid search. One company per deployment: a company points ingestion at its own docs, runs `docker compose up`, and gets a grounded Q&A API. Portfolio project.

## What this is

Ingest docs, index with dense vectors and BM25, fuse with Reciprocal Rank Fusion, rerank with a cross-encoder, generate grounded answers with inline source citations. Say "not in the docs" instead of guessing.

The LLM is a swappable component. The value is retrieval, citations, refusal behavior and evals.

## Scope

- **Product (v1):** single-tenant. Each deployment serves one company's docs. Docs are ingested by a CLI or admin step pointed at a folder.
- **Benchmark corpus:** fixed, large, keyword-heavy public docs set. It is the yardstick for evals, not the product. Build the pipeline against it first. Kubernetes docs (`kubernetes/website`, `content/en/docs`, pinned SHA); see `docs/corpus.md`.
- **rcen.dev deployment:** Ray's own instance (resume, project READMEs) behind a chatbot widget on rcen.dev. It is a normal deployment of the product, not a special case.
- **Out of scope for v1:** multi-tenant hosting, end-user upload UI, auth beyond an admin key.

## Architecture

**Indexing (offline, batch):** load -> chunk -> embed -> store chunks and vectors in pgvector

**Startup:** build the in-memory BM25 index from the chunks in Postgres. Postgres is the single source of truth; never re-read raw docs at serve time.

**Query (online):** embed query -> dense and BM25 in parallel -> RRF -> rerank top 25-50 to ~5 -> prompt with chunk IDs -> answer with citations or refusal

The serving container never re-embeds documents. It only embeds incoming queries.

**rcen.dev request path:** rcen.dev widget -> Cloudflare Worker (rate limit, spend cap, CORS, holds API key) -> FastAPI on AWS. The Worker is a proxy only; RAG never runs in the Worker. FastAPI enforces its own rate limit and spend cap, because other deployments have no Worker and the container URL can be hit directly.

## Stack

| Layer | Choice |
|---|---|
| Language | Python |
| Orchestration | LangChain v1.0+ |
| Tracing and evals | LangSmith (tracing on from day one) |
| Vector store | Postgres + pgvector |
| Keyword search | `BM25Retriever` (in-memory, rebuilt from Postgres at startup) |
| Fusion | `EnsembleRetriever` (RRF) |
| Embeddings | Swappable: local BGE (default), OpenAI `text-embedding-3-small`, Cloudflare Workers AI BGE |
| Reranker | Swappable: local `bge-reranker-base` (default), Workers AI `@cf/baai/bge-reranker-base` |
| LLM | Claude or OpenAI behind a config flag |
| API | FastAPI |
| Packaging | Docker, Docker Compose (API + Postgres) |
| Hosting | AWS EC2, one instance running Compose |
| LangGraph | Only when the system needs routing or multi-step decisions |

## Decisions

- Starting directly in LangChain. `notebooks/` is for scratch exploration only; nothing there is imported by `src/`.
- BM25 and RRF are not hand-written. Use LangChain's `BM25Retriever` and `EnsembleRetriever`.
- `BM25Retriever` is in-memory and rebuilds at startup. Measure memory use and startup time on the benchmark corpus. Revisit only if those numbers are a problem.
- Postgres full-text search (`ts_rank`, `ts_rank_cd`) is not BM25: no IDF. Never label it BM25.
- Each embedding model gets its own index, including the same model served locally vs via Workers AI. Queries must be embedded with the model that built the index.
- Local models are the default so a self-hosting company needs no Cloudflare or OpenAI account for retrieval.
- Production embedding model and reranker are picked by the ablation: retrieval quality, p95 latency, image size, RAM and per-query cost together.
- One `requirements.txt` for runtime and tests, shared by `dev` and `main`.
- `langchain-community` is sunset (langchain-ai/langchain-community#674) and pinned exactly. Only `BM25Retriever` and `HuggingFaceCrossEncoder` come from it. Do not add new imports from it.

## Documentation

- `docs/` holds project documentation. Update the relevant doc in the same change when a component is added or changed, a config option is introduced or an eval result changes a decision. Docs must not drift from the code.
- `docs/adr/` holds Architecture Decision Records. Write one for any decision that is hard to reverse or that prompts "why did we do it this way?" later: BM25 implementation, RRF weights, chunking strategy, embedding model per index, reranker, benchmark corpus.
- **ADR filename:** `NNNN-short-kebab-title.md`, numbered sequentially from `0001`.
- **ADR sections:** Title, Status (Proposed / Accepted / Superseded by NNNN), Date, Context, Decision, Consequences, Evidence (eval numbers or links if measured).
- Accepted ADRs are immutable. To change a decision, write a new ADR that supersedes it and update only the old one's Status line.
- Before answering a design question, check `docs/adr/` for an existing decision. Follow it or explicitly propose superseding it.

## LangChain v1 imports

Many tutorials use pre-1.0 imports. Flag outdated code. Verified import paths live in `tests/test_imports.py`; add a path there before relying on it.

## Evaluation standards

Every retrieval change is measured. No unmeasured claims.

- **Dataset:** 30-50 labeled questions on the benchmark corpus, including unanswerable ones. Source of truth is a file in `evals/`, synced to a LangSmith dataset. Evals run in LangSmith.
- **Retrieval:** hit rate@5 and MRR after rerank; hit rate@50 before rerank (candidate recall).
- **Generation:** faithfulness, citation correctness, correct refusal rate. Scored by an LLM judge, validated against ~15 hand labels. Judge uses a different model family than the generator. Judge model not yet chosen.
- **System:** p50/p95 latency, per-query cost, image size, memory use
- **Statistics:** paired bootstrap confidence intervals on the difference between configs (same questions, small n)

## Issue tracking

Work is tracked in GitHub issues on `raymondcen/hybrid-rag`. Use `gh`.

- Before starting a task, find its issue (`gh issue list`). If none exists, create one first.
- When new work, a bug, or an open decision comes up mid-task, open an issue for it instead of expanding the current change.
- Do not add labels to issues. When an issue is a decision between options, record the outcome in this file when closed.
- Reference the issue in commits (`#N`). PRs into `main` use `Closes #N`.
- `Closes #N` only fires on merge to `main`. When work is finished on `dev`, close it directly: `gh issue close N -c "Done in <commit sha>"`.
- Tick the issue's checkboxes as items land. Do not close an issue with unchecked items; split the remainder into a new issue.
