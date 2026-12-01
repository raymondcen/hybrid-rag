"""Report size and composition stats for the Kubernetes docs benchmark corpus.

Usage: python scripts/corpus_stats.py [DOCS_DIR]
Default DOCS_DIR: data/raw/k8s-docs/content/en/docs (fetch with scripts/fetch_corpus.sh).

Token counts are approximations; no tokenizer is installed. Two are reported:
  chars/4  : the common "4 characters per token" rule of thumb for English BPE.
  pieces   : count of regex matches \\w+|[^\\w\\s] (one per word, one per punctuation char).
Chunk estimates are per file (chunks never span files), no overlap: sum(ceil(tokens / size)).
Tokens are counted on the body: front matter and HTML comments removed, shortcodes kept.
"""

import math
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCS = ROOT / "data/raw/k8s-docs/content/en/docs"

FRONT_MATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.S)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
SHORTCODE = re.compile(r"\{\{[<%].*?[%>]\}\}", re.S)
PIECE = re.compile(r"\w+|[^\w\s]")

GENERATED_COMMENT = re.compile(r"\s*<!--[^>]*?auto-generated", re.I)
SHORTCODE_NAME =re.compile(r"\{\{([<%])\s*([\w-]+)")
MARKUP = {
    "YAML front matter": FRONT_MATTER,
    "pipe table row": re.compile(r"^\s*\|.*\|\s*$", re.M),
    "HTML <table>": re.compile(r"<table", re.I),
    "fenced code block": re.compile(r"^\s*(```|~~~)", re.M),
    "raw HTML div/details/br/img": re.compile(r"<(div|details|br|img)\b", re.I),
    "HTML comment": HTML_COMMENT,
    "heading anchor {#id}": re.compile(r"^#+ .*\{#[^}]+\}\s*$", re.M),
}

NEAR_EMPTY_WORDS = 50
MOSTLY_SHORTCODE_RATIO = 0.5
CHUNK_SIZES = (512, 1024)


def split_front_matter(text):
    m = FRONT_MATTER.match(text)
    return (m.group(1), text[m.end():]) if m else ("", text)


def classify(path, front, body):
    """Return the set of flags for one file. `body` still contains HTML comments."""
    flags = set()
    if (re.search(r"^auto_generated:\s*true\s*$", front, re.M)
            or GENERATED_COMMENT.match(body)):
        flags.add("generated")
    body = HTML_COMMENT.sub("", body)
    if re.search(r"^\s+render:\s*(false|never)\s*$", front, re.M):
        flags.add("not_rendered")
    prose = SHORTCODE.sub(" ", body)
    if path.name == "_index.md" and len(prose.split()) < NEAR_EMPTY_WORDS:
        flags.add("near_empty_index")
    stripped = body.strip()
    shortcode_chars = sum(len(m) for m in SHORTCODE.findall(stripped))
    if stripped and shortcode_chars / len(stripped) >= MOSTLY_SHORTCODE_RATIO:
        flags.add("mostly_shortcodes")
    return flags


def file_stats(path):
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    front, raw_body = split_front_matter(text)
    body = HTML_COMMENT.sub("", raw_body)
    tok_chars = math.ceil(len(body) / 4)
    tok_pieces = len(PIECE.findall(body))
    s = {
        "files": 1,
        "bytes": len(raw),
        "words": len(text.split()),
        "tok_chars": tok_chars,
        "tok_pieces": tok_pieces,
    }
    for n in CHUNK_SIZES:
        s[f"chunks{n}_chars"] = math.ceil(tok_chars / n)
        s[f"chunks{n}_pieces"] = math.ceil(tok_pieces / n)
    return s, classify(path, front, raw_body)


def add(total, s):
    for k, v in s.items():
        total[k] += v


def table(title, groups):
    cols = ["files", "generated", "words", "bytes", "tok_chars", "tok_pieces",
            "chunks512_chars", "chunks512_pieces", "chunks1024_chars", "chunks1024_pieces"]
    print(f"\n## {title}\n")
    print("| group | " + " | ".join(cols) + " |")
    print("|---" * (len(cols) + 1) + "|")
    for name, s in groups:
        print(f"| {name} | " + " | ".join(f"{s[c]:,}" for c in cols) + " |")


def main():
    docs = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DOCS
    if not docs.is_dir():
        sys.exit(f"{docs} not found. Run scripts/fetch_corpus.sh first.")

    all_bytes = sum(p.stat().st_size for p in docs.rglob("*") if p.is_file())
    total = defaultdict(int)
    by_top = defaultdict(lambda: defaultdict(int))
    by_ref = defaultdict(lambda: defaultdict(int))
    by_flag = defaultdict(lambda: defaultdict(int))
    kept = defaultdict(int)
    markup_files = defaultdict(int)
    shortcode_uses = defaultdict(int)
    shortcode_files = defaultdict(int)

    for path in sorted(docs.rglob("*.md")):
        s, flags = file_stats(path)
        s["generated"] = int("generated" in flags)
        text =path.read_text(encoding="utf-8", errors="replace")
        for name, pattern in MARKUP.items():
            markup_files[name] += bool(pattern.search(text))
        names = [f"{{{{{d} {n}" for d, n in SHORTCODE_NAME.findall(text)]
        for n in names:
            shortcode_uses[n] += 1
        for n in set(names):
            shortcode_files[n] += 1
        parts = path.relative_to(docs).parts
        top = parts[0] if len(parts) > 1 else "(root)"
        add(total, s)
        add(by_top[top], s)
        if top == "reference":
            add(by_ref[parts[1] if len(parts) > 2 else "(root)"], s)
        for f in flags:
            add(by_flag[f], s)
        if not flags & {"generated", "not_rendered", "near_empty_index"}:
            add(kept, s)

    print(f"# Corpus stats: {docs}\n")
    print(f"All files under docs dir (any extension): {all_bytes:,} bytes")
    table("Totals (.md only)", [("all .md", total)])
    table("By top-level subdirectory", sorted(by_top.items()))
    table("reference/ by subdirectory", sorted(by_ref.items()))
    table("Flagged files (a file can carry several flags)", sorted(by_flag.items()))
    table("Remaining after dropping generated, not_rendered, near_empty_index",
          [("remaining", kept)])
    print(f"\nFlags: generated = front matter `auto_generated: true` or file opens with an HTML comment saying auto-generated; "
          f"not_rendered = front matter `_build: render: false|never`; "
          f"near_empty_index = _index.md with < {NEAR_EMPTY_WORDS} words outside shortcodes; "
          f"mostly_shortcodes = shortcode text >= {MOSTLY_SHORTCODE_RATIO:.0%} of body chars.")

    print("\n## Markup: .md files containing each construct\n")
    print("| construct | files |\n|---|---|")
    for name, n in markup_files.items():
        print(f"| {name} | {n:,} |")

    print("\n## Shortcodes (opening tags; closing tags not counted)\n")
    print("| shortcode | uses | files |\n|---|---|---|")
    for name, n in sorted(shortcode_uses.items(), key=lambda kv: -kv[1]):
        print(f"| `{name}` | {n:,} | {shortcode_files[name]:,} |")


def _selftest():
    front, body = split_front_matter("---\nauto_generated: true\n---\nsome prose here {{< x >}}\n")
    assert front == "auto_generated: true" and body == "some prose here {{< x >}}\n"
    assert classify(Path("a.md"), front, body) == {"generated"}
    assert classify(Path("_index.md"), "", "{{< note >}}{{< /note >}}") == {
        "near_empty_index", "mostly_shortcodes"}
    assert classify(Path("f.md"), "_build:\n  render: false", "x " * 100) == {"not_rendered"}
    assert classify(Path("g.md"), "", "<!--\nThe file is auto-generated\n-->\n" + "x " * 100) == {
        "generated"}


if __name__ == "__main__":
    _selftest()
    main()
