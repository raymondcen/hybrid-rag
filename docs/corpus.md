# Benchmark corpus: Kubernetes docs

The fixed eval yardstick (see "Benchmark corpus" in `CLAUDE.md`). It is not the product. Raw files are never committed.

## Source

| | |
|---|---|
| Repository | https://github.com/kubernetes/website |
| Path | `content/en/docs` |
| Pinned SHA | `5cea26e314a6a876863a65456c7599f6480b3a95` (main HEAD on fetch date; commit date 2026-12-01T16:53:20Z) |
| Fetch date | 2026-12-01 |
| Local path | `data/raw/k8s-docs/` (gitignored) |
| Fetch | `bash scripts/fetch_corpus.sh` |
| Stats | `python scripts/corpus_stats.py data/raw/k8s-docs/content/en/docs` |

`fetch_corpus.sh` does a shallow (`--depth 1`), blobless, cone-mode sparse checkout at the pinned SHA. Cone mode also checks out the repo's root files (`LICENSE`, `README.md`, `hugo.toml`), which the stats script ignores. It sets `core.autocrlf false` so file bytes match upstream on every OS. It is idempotent: it exits early if the checkout is at the SHA with a clean tree, otherwise it deletes `data/raw/k8s-docs/` and fetches again. To move the pin, edit `SHA` at the top of the script and rerun both scripts.

## License

**Creative Commons Attribution 4.0 International (CC BY 4.0).**

Verified in the repo's root `LICENSE` file at the pinned SHA. Line 1 reads `Attribution 4.0 International`. Line 57 reads `Creative Commons Attribution 4.0 International Public License`. `README.md` contains no license statement. CC BY 4.0 requires attribution when redistributing. The repo's `hugo.toml` sets `copyright_k8s = "The Kubernetes Authors"`.

Unverified: the license of `content/en/examples/` (the YAML pulled in by `code_sample`). It is outside the snapshot and was not checked.

## Stats

Output of `scripts/corpus_stats.py`, pasted verbatim (headings demoted one level). Definitions:

- **words**: whitespace-split tokens of the whole file, front matter included.
- **bytes**: file size on disk (LF line endings).
- **tok_chars / tok_pieces**: token approximations on the body (front matter and HTML comments removed, shortcodes kept). No tokenizer is installed. `tok_chars` is characters / 4. `tok_pieces` counts regex matches of `\w+|[^\w\s]`. Neither has been calibrated against a real embedding tokenizer.
- **chunksN**: `sum(ceil(tokens / N))` per file, no overlap, no chunk spans two files. The real chunker will strip markup first, so treat these as upper-bound-ish estimates.
- **generated**: front matter `auto_generated: true`, or the file opens with an HTML comment saying it is auto-generated (the kubeadm fragments have no front matter).

All files under docs dir (any extension): 17,577,557 bytes

### Totals (.md only)

| group | files | generated | words | bytes | tok_chars | tok_pieces | chunks512_chars | chunks512_pieces | chunks1024_chars | chunks1024_pieces |
|---|---|---|---|---|---|---|---|---|---|---|
| all .md | 1,729 | 438 | 1,861,501 | 16,244,765 | 3,904,535 | 4,181,449 | 8,757 | 9,262 | 4,986 | 5,207 |

### By top-level subdirectory

| group | files | generated | words | bytes | tok_chars | tok_pieces | chunks512_chars | chunks512_pieces | chunks1024_chars | chunks1024_pieces |
|---|---|---|---|---|---|---|---|---|---|---|
| (root) | 2 | 0 | 1,928 | 12,254 | 3,022 | 3,326 | 6 | 7 | 3 | 4 |
| concepts | 189 | 0 | 297,259 | 2,290,711 | 562,455 | 484,982 | 1,196 | 1,043 | 643 | 569 |
| contribute | 44 | 0 | 44,487 | 360,503 | 88,194 | 79,041 | 198 | 183 | 113 | 104 |
| doc-contributor-tools | 1 | 0 | 450 | 3,470 | 868 | 878 | 2 | 2 | 1 | 1 |
| home | 2 | 0 | 373 | 3,043 | 99 | 70 | 1 | 1 | 1 | 1 |
| reference | 1,201 | 438 | 1,215,728 | 11,205,032 | 2,669,849 | 3,076,699 | 6,069 | 6,846 | 3,510 | 3,878 |
| setup | 22 | 0 | 25,854 | 206,677 | 50,812 | 47,411 | 110 | 104 | 58 | 57 |
| tasks | 223 | 0 | 221,192 | 1,737,544 | 424,833 | 392,356 | 951 | 870 | 531 | 482 |
| tutorials | 45 | 0 | 54,230 | 425,531 | 104,403 | 96,686 | 224 | 206 | 126 | 111 |

### reference/ by subdirectory

| group | files | generated | words | bytes | tok_chars | tok_pieces | chunks512_chars | chunks512_pieces | chunks1024_chars | chunks1024_pieces |
|---|---|---|---|---|---|---|---|---|---|---|
| (root) | 2 | 0 | 3,684 | 34,535 | 8,541 | 8,104 | 17 | 16 | 9 | 9 |
| access-authn-authz | 19 | 0 | 57,879 | 480,046 | 119,167 | 104,625 | 242 | 213 | 124 | 111 |
| command-line-tools-reference | 498 | 5 | 55,841 | 554,925 | 98,454 | 112,033 | 634 | 670 | 564 | 583 |
| config-api | 23 | 22 | 55,955 | 636,610 | 158,316 | 203,009 | 319 | 407 | 165 | 208 |
| debug-cluster | 2 | 0 | 1,079 | 10,551 | 2,607 | 2,008 | 6 | 4 | 3 | 2 |
| encodings | 2 | 0 | 171 | 1,234 | 250 | 216 | 2 | 1 | 2 | 1 |
| external-api | 5 | 4 | 1,342 | 21,695 | 5,283 | 8,043 | 13 | 17 | 7 | 10 |
| glossary | 163 | 0 | 15,730 | 123,788 | 20,771 | 17,713 | 163 | 162 | 163 | 162 |
| instrumentation | 8 | 1 | 27,634 | 503,743 | 125,528 | 151,180 | 249 | 299 | 125 | 150 |
| issues-security | 4 | 0 | 762 | 6,395 | 1,358 | 1,229 | 4 | 4 | 3 | 3 |
| kubectl | 120 | 110 | 157,320 | 1,477,873 | 348,899 | 530,904 | 749 | 1,092 | 407 | 578 |
| kubelet-api | 2 | 1 | 2,285 | 25,790 | 6,397 | 9,691 | 13 | 19 | 7 | 10 |
| kubernetes-api | 162 | 161 | 714,077 | 6,283,682 | 1,534,303 | 1,658,916 | 3,093 | 3,316 | 1,597 | 1,695 |
| labels-annotations-taints | 2 | 0 | 13,832 | 128,921 | 32,131 | 30,791 | 64 | 61 | 32 | 31 |
| networking | 4 | 0 | 6,564 | 46,492 | 11,526 | 9,920 | 26 | 23 | 14 | 13 |
| node | 18 | 0 | 9,771 | 78,007 | 18,957 | 17,023 | 45 | 41 | 27 | 25 |
| scheduling | 3 | 0 | 2,330 | 18,988 | 4,672 | 3,901 | 10 | 9 | 6 | 5 |
| setup-tools | 153 | 134 | 54,798 | 497,036 | 104,427 | 138,612 | 280 | 352 | 182 | 210 |
| storage | 2 | 0 | 4,058 | 30,863 | 7,651 | 7,056 | 16 | 15 | 9 | 8 |
| tools | 1 | 0 | 401 | 3,056 | 733 | 639 | 2 | 2 | 1 | 1 |
| using-api | 8 | 0 | 30,215 | 240,802 | 59,878 | 61,086 | 122 | 123 | 63 | 63 |

### Flagged files (a file can carry several flags)

| group | files | generated | words | bytes | tok_chars | tok_pieces | chunks512_chars | chunks512_pieces | chunks1024_chars | chunks1024_pieces |
|---|---|---|---|---|---|---|---|---|---|---|
| generated | 438 | 438 | 1,007,805 | 9,475,318 | 2,290,622 | 2,727,088 | 4,713 | 5,535 | 2,480 | 2,871 |
| mostly_shortcodes | 17 | 0 | 2,568 | 26,660 | 5,772 | 6,003 | 24 | 25 | 19 | 20 |
| near_empty_index | 82 | 23 | 1,676 | 13,164 | 904 | 687 | 58 | 15 | 58 | 15 |
| not_rendered | 499 | 0 | 30,406 | 274,049 | 28,869 | 23,997 | 500 | 500 | 498 | 498 |

### Remaining after dropping generated, not_rendered, near_empty_index

| group | files | generated | words | bytes | tok_chars | tok_pieces | chunks512_chars | chunks512_pieces | chunks1024_chars | chunks1024_pieces |
|---|---|---|---|---|---|---|---|---|---|---|
| remaining | 734 | 0 | 821,875 | 6,484,579 | 1,584,163 | 1,429,677 | 3,509 | 3,212 | 1,973 | 1,823 |

Flags: generated = front matter `auto_generated: true` or file opens with an HTML comment saying auto-generated; not_rendered = front matter `_build: render: false|never`; near_empty_index = _index.md with < 50 words outside shortcodes; mostly_shortcodes = shortcode text >= 50% of body chars.

### Markup: .md files containing each construct

| construct | files |
|---|---|
| YAML front matter | 1,591 |
| pipe table row | 68 |
| HTML <table> | 424 |
| fenced code block | 664 |
| raw HTML div/details/br/img | 198 |
| HTML comment | 1,061 |
| heading anchor {#id} | 404 |

### Shortcodes (opening tags; closing tags not counted)

| shortcode | uses | files |
|---|---|---|
| `{{< ref` | 2,748 | 102 |
| `{{< glossary_tooltip` | 1,307 | 420 |
| `{{% heading` | 1,181 | 534 |
| `{{< note` | 849 | 309 |
| `{{< feature-state` | 452 | 209 |
| `{{% code_sample` | 370 | 140 |
| `{{< skew` | 316 | 92 |
| `{{< include` | 173 | 152 |
| `{{% tab` | 155 | 36 |
| `{{< tab` | 145 | 16 |
| `{{< param` | 144 | 62 |
| `{{< caution` | 132 | 89 |
| `{{< tabs` | 120 | 49 |
| `{{< version-check` | 92 | 89 |
| `{{< alert` | 75 | 21 |
| `{{< table` | 65 | 26 |
| `{{< warning` | 54 | 38 |
| `{{% thirdparty-content` | 47 | 39 |
| `{{< glossary_definition` | 39 | 30 |
| `{{< mermaid` | 37 | 14 |
| `{{< figure` | 31 | 23 |
| `{{< highlight` | 28 | 8 |
| `{{< relref` | 23 | 4 |
| `{{< api-reference` | 17 | 13 |
| `{{< tutorials` | 15 | 3 |
| `{{% alert` | 14 | 9 |
| `{{< comment` | 9 | 7 |
| `{{% version-check` | 7 | 7 |
| `{{< code_sample` | 6 | 3 |
| `{{% note` | 5 | 3 |
| `{{< release-branch` | 5 | 1 |
| `{{< example` | 4 | 2 |
| `{{% legacy-repos-deprecation` | 4 | 4 |
| `{{% skew` | 3 | 2 |
| `{{< feature-gate-table` | 3 | 2 |
| `{{< details` | 2 | 2 |
| `{{< latest-version` | 2 | 2 |
| `{{< feature-gate-list` | 2 | 2 |
| `{{% dockershim-removal` | 2 | 2 |
| `{{< link` | 1 | 1 |
| `{{< feature-gate-description` | 1 | 1 |
| `{{< latest-semver` | 1 | 1 |
| `{{< latest-release-notes` | 1 | 1 |
| `{{< page-api-reference` | 1 | 1 |
| `{{< cve-feed` | 1 | 1 |
| `{{< doc-versions-list` | 1 | 1 |
| `{{< cncf-landscape` | 1 | 1 |
| `{{% pageinfo` | 1 | 1 |
| `{{< kat-button` | 1 | 1 |
| `{{% include` | 1 | 1 |

## Markup the loader must handle

Counts are from the stats output above. Shortcode behavior was read from `layouts/shortcodes/*.html` in the upstream repo at the pinned SHA (`git show <SHA>:layouts/shortcodes/<name>.html`).

### Carries content

| Construct | What it renders | Source of the content |
|---|---|---|
| YAML front matter | `title`, `description` (full summary on generated API pages), `content_type`, `auto_generated`, `_build.render` | The file. Feature-gate fragments keep their stage history (`stages:` alpha/beta/GA, versions, defaults) only in front matter. Glossary entries keep `short_description`, `full_link` and `aka` there. |
| `{{< include "x" >}}` | Body of another file | `content/en/includes/` (outside the snapshot, e.g. `task-tutorial-prereqs.md`), or a page relative to the current one (`tasks/tools/included/*`, `setup-tools/kubeadm/generated/*`, both inside the snapshot and flagged `not_rendered` or `generated`). |
| `{{% code_sample file="..." %}}` | A YAML or other file as a code block | `content/en/examples/` (outside the snapshot). |
| `{{< tab name="..." include="..." >}}` | Tab label, and with `include=` a file's body | Tab body or included file. |
| `{{< glossary_tooltip text="..." term_id="..." >}}` | Link text: `text`, else the glossary term's title | `reference/glossary/<term_id>.md` (in the snapshot). Replace with the text. |
| `{{< glossary_definition term_id="..." length="..." >}}` | First paragraph or full body of a glossary entry | `reference/glossary/` (in the snapshot). |
| `{{< skew ... >}}`, `{{< param "version" >}}`, `{{< latest-version >}}`, `{{< latest-semver >}}` | Kubernetes version numbers | `hugo.toml` params (`latest = "v1.37"` at the pinned SHA). |
| `{{< version-check >}}` | i18n strings `version_check_mustbe` / `version_check_mustbeorlater` with the minimum version, plus `version_check_tocheck` and `kubectl version` | Front matter `min-kubernetes-server-version` plus i18n strings (not in the snapshot). |
| `{{< feature-state ... >}}` | Feature stage and version banner (exact wording comes from i18n; unverified) | Its own args, or with `feature_gate_name=` the gate's front matter under `feature-gates/`. |
| `{{< feature-gate-table >}}`, `{{< feature-gate-list >}}`, `{{< feature-gate-description >}}` | Tables or lists built from every feature-gate fragment | `command-line-tools-reference/feature-gates/*.md` (in the snapshot, flagged `not_rendered`). |
| `{{% heading "synopsis" %}}` | A translated heading string | i18n files (not in the snapshot). The key is readable as-is. |
| `{{< ref "..." >}}`, `{{< relref "..." >}}`, `{{< api-reference page="..." >}}` | Internal links. `api-reference` renders `text`, else `anchor`, else the API kind | Link target paths. Keep link text, optionally keep target for citations. |
| `{{< figure ... >}}` | Image with caption / alt text | Args. Keep caption and alt. |
| `{{< mermaid >}}` | Diagram source | Inner text. Unverified whether it helps retrieval. |
| HTML `<table>` | Field tables, mostly on generated API pages | Inline. Needs HTML-to-text or table-aware chunking. |
| Fenced code blocks | Commands, flags, manifests | Inline. Keyword-heavy; keep and avoid splitting mid-block. |
| Pipe tables | Markdown tables | Inline. |
| Heading anchors `## Title {#id}` | Hugo explicit heading IDs | Inline. Strip from text, keep the ID as a citation anchor. |

### Strip

| Construct | Why |
|---|---|
| `{{< note >}}`, `{{< caution >}}`, `{{< warning >}}`, `{{< alert >}}`, `{{< table >}}`, `{{< tabs >}}`, `{{< details >}}`, `{{< highlight >}}`, `{{< example >}}` | Wrappers. Drop the tags, keep the inner text. |
| `{{< comment >}}...{{< /comment >}}` | Template is `{{ if .Inner}}{{ end }}`: renders nothing. Drop tags and inner text. |
| HTML comments | Layout markers (`<!-- overview -->`, `<!-- body -->`), the generated-file notice, and `<!--more-->` summary separators. |
| `{{% thirdparty-content %}}` | Fixed i18n disclaimer. |
| Raw HTML `div`/`details`/`br`/`img` | Presentation wrappers. Keep inner text. |

### Unverified

Each of these has one or a few uses. Their templates were not read: `tutorials`, `release-branch`, `legacy-repos-deprecation`, `dockershim-removal`, `cve-feed`, `doc-versions-list`, `cncf-landscape`, `kat-button`, `pageinfo`, `link`, `latest-release-notes`, `page-api-reference`. Some (`cve-feed`, `doc-versions-list`, `latest-release-notes`) likely pull from data files or remote feeds.

## Open scoping questions

1. **Generated reference pages.** `generated` covers `kubernetes-api`, `kubectl`, `config-api` and the kubeadm fragments under `setup-tools`. They are over half the words. They are also the most keyword-heavy part (field names, flags). Exclude, keep, or keep a subset (e.g. `kubectl` but not `kubernetes-api`)?
2. **Feature-gate fragments.** Almost all `not_rendered` files are single feature gates. Each is short, so they inflate chunk counts (about one chunk per file). Index each gate as its own doc, fold them into one feature-gates doc, or drop them? Gate names are exactly the keyword queries BM25 should win on.
3. **Content outside `content/en/docs`.** `include` and `code_sample` pull from `content/en/includes/` and `content/en/examples/`, which the snapshot does not contain. Widen the sparse checkout to include them, or leave those references unresolved?
4. **Version shortcodes.** Resolve `skew`/`param`/`latest-*` from `hugo.toml` at the pinned SHA, or leave a placeholder? Version numbers appear in many real queries.
5. **Glossary.** Index the 163 files in `reference/glossary/` as their own docs, or only inline them via `glossary_definition`?
6. **Near-empty `_index.md`.** Drop them? By definition each has under 50 words outside shortcodes.
7. **Chunk size and tokenizer.** The estimates use stdlib approximations. BGE v1.5 models document a 512-token max sequence length (not verified in this repo), which would truncate 1024-token chunks. Calibrate against the chosen embedding tokenizer before picking a size.
8. **ADR.** The corpus choice is recorded in [ADR 0001](adr/0001-use-kubernetes-docs-as-benchmark-corpus.md). Answers to the scoping questions above are separate decisions and need their own ADRs.
