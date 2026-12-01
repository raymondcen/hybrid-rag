# 0001. Use the Kubernetes docs as the benchmark corpus

- Status: Accepted
- Date: 2026-12-01

## Context

Every retrieval change must be measured against a fixed corpus that is the yardstick for evals, not the product (`CLAUDE.md`, "Benchmark corpus"). Issue #1 set the criteria: large, keyword-heavy (error codes, API names, flags), permissive license, stable snapshot.

The corpus has to stress the part of the system this project is about: hybrid retrieval. Dense retrieval alone handles paraphrase well but misses exact tokens such as flag names, API kinds and feature-gate names. A corpus full of such tokens is where BM25 and RRF fusion can show a measurable gain.

No shortlist of alternative corpora was built or measured. Issue #1's "shortlist 2-3 candidates" item was skipped by choice.

## Decision

Use `content/en/docs` from https://github.com/kubernetes/website, pinned to commit `5cea26e314a6a876863a65456c7599f6480b3a95` (main HEAD on 2026-12-01).

- `scripts/fetch_corpus.sh` fetches it into `data/raw/k8s-docs/` with a shallow, sparse checkout at that SHA. The SHA is the only place the pin lives.
- Raw files are gitignored and never committed.
- `scripts/corpus_stats.py` reports size and composition. `docs/corpus.md` records the stats, license, markup findings and open scoping questions.

This ADR covers the choice of corpus only. Which parts of it get indexed (generated reference pages, feature-gate fragments, files outside `content/en/docs`) are separate decisions, listed as open questions in `docs/corpus.md`.

## Consequences

- Eval numbers are reproducible: anyone can fetch the same bytes from the pinned SHA.
- The license is CC BY 4.0 (root `LICENSE` at the pinned SHA). Any redistributed excerpt, such as a published eval dataset quoting the docs, needs attribution to The Kubernetes Authors.
- The source is Hugo markdown, not plain text. The loader must handle YAML front matter, Hugo shortcodes (some pull content from other files), HTML tables and heading anchors. See `docs/corpus.md`.
- Some content referenced by the docs lives outside the snapshot (`content/en/includes/`, `content/en/examples/`). Leaving it out loses text; adding it widens the fetch.
- Generated reference pages are over half the words. The scoping decision on them will change corpus size, chunk count and BM25 startup cost substantially.
- Moving the pin is a new decision: changing `SHA` changes the corpus, so eval results from different SHAs are not comparable. Record a pin change in a superseding ADR.
- Because no alternatives were measured, this choice rests on the issue #1 criteria and the measured stats below, not on a comparison.

## Evidence

From `python scripts/corpus_stats.py data/raw/k8s-docs/content/en/docs` at the pinned SHA (full output in `docs/corpus.md`):

| | files | words | bytes | est. chunks @512 (chars/4) |
|---|---|---|---|---|
| all `.md` | 1,729 | 1,861,501 | 16,244,765 | 8,757 |
| generated reference pages | 438 | 1,007,805 | 9,475,318 | 4,713 |
| remaining after dropping generated, not-rendered and near-empty index files | 734 | 821,875 | 6,484,579 | 3,509 |

Token and chunk counts are approximations; no tokenizer was used.

License verified in the root `LICENSE` file at the pinned SHA: line 1 `Attribution 4.0 International`, line 57 `Creative Commons Attribution 4.0 International Public License`.
