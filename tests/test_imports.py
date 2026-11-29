import importlib

import pytest

IMPORTS = [
    ("langchain_community.retrievers", "BM25Retriever"),
    ("langchain_classic.retrievers", "EnsembleRetriever"),
    ("langchain_classic.retrievers", "ContextualCompressionRetriever"),
    ("langchain_postgres", "PGVector"),
    ("langchain_openai", "OpenAIEmbeddings"),
    ("langchain_anthropic", "ChatAnthropic"),
    ("langchain_openai", "ChatOpenAI"),
    ("langchain_huggingface", "HuggingFaceEmbeddings"),
    ("langchain_community.cross_encoders", "HuggingFaceCrossEncoder"),
    ("rank_bm25", "BM25Okapi"),
]


@pytest.mark.parametrize(("module", "name"), IMPORTS)
def test_import_path(module, name):
    assert hasattr(importlib.import_module(module), name), (
        f"{module}.{name} missing. LangChain moved it; find the v1 path and update CLAUDE.md."
    )
