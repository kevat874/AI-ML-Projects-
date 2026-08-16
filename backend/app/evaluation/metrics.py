"""
Lightweight RAG evaluation harness -- no external eval-framework dependency
(RAGAS etc. pull in a lot of transitive deps for a portfolio build), but
implements the same core ideas so results are directly comparable:

- retrieval precision@k / recall@k against a labeled gold set of relevant chunk_ids
- answer faithfulness: cosine similarity between the answer and its cited source
  chunks (proxy for "is the answer actually grounded in what it cites")
- answer relevancy: cosine similarity between the answer and the original question

Run via `python -m app.evaluation.run_eval` against a small hand-labeled
JSON test set (see app/evaluation/sample_eval_set.json).
"""
from dataclasses import dataclass

import numpy as np

from app.services.embeddings import embed_texts


@dataclass
class RetrievalExample:
    query: str
    retrieved_chunk_ids: list[str]
    gold_relevant_chunk_ids: list[str]


def precision_at_k(example: RetrievalExample, k: int) -> float:
    top_k = example.retrieved_chunk_ids[:k]
    if not top_k:
        return 0.0
    hits = sum(1 for c in top_k if c in example.gold_relevant_chunk_ids)
    return hits / len(top_k)


def recall_at_k(example: RetrievalExample, k: int) -> float:
    if not example.gold_relevant_chunk_ids:
        return 0.0
    top_k = set(example.retrieved_chunk_ids[:k])
    hits = sum(1 for c in example.gold_relevant_chunk_ids if c in top_k)
    return hits / len(example.gold_relevant_chunk_ids)


def _cosine(a: list[float], b: list[float]) -> float:
    a, b = np.array(a), np.array(b)
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def answer_relevancy(question: str, answer: str) -> float:
    """Cosine similarity between question and answer embeddings -- higher means
    the answer is on-topic. Not a substitute for correctness, but catches
    off-topic or degenerate answers cheaply."""
    q_emb, a_emb = embed_texts([question, answer])
    return _cosine(q_emb, a_emb)


def answer_faithfulness(answer: str, cited_chunk_texts: list[str]) -> float:
    """Cosine similarity between the answer and the concatenation of its cited
    source chunks -- a proxy for groundedness. Low score suggests the answer
    may contain unsupported claims."""
    if not cited_chunk_texts:
        return 0.0
    context = " ".join(cited_chunk_texts)
    a_emb, c_emb = embed_texts([answer, context])
    return _cosine(a_emb, c_emb)


def evaluate_retrieval_batch(examples: list[RetrievalExample], k: int = 5) -> dict:
    if not examples:
        return {"precision_at_k": 0.0, "recall_at_k": 0.0, "k": k, "n": 0}
    precisions = [precision_at_k(e, k) for e in examples]
    recalls = [recall_at_k(e, k) for e in examples]
    return {
        "precision_at_k": round(float(np.mean(precisions)), 4),
        "recall_at_k": round(float(np.mean(recalls)), 4),
        "k": k,
        "n": len(examples),
    }
