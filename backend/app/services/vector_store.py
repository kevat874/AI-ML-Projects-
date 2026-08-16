"""
Vector store service.

Implements hybrid search: dense retrieval via Chroma (cosine similarity over
sentence-transformer embeddings) fused with sparse BM25 keyword scoring over
the same corpus, combined by a weighted-sum re-rank (HYBRID_ALPHA controls
the vector/keyword balance). Pure vector search misses exact terms (model
names, acronyms, numbers); pure BM25 misses paraphrase/semantic matches --
hybrid covers both.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

import chromadb
from rank_bm25 import BM25Okapi

from app.core.config import settings
from app.services.embeddings import embed_texts, embed_query

_client = None
_collection = None


def _get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        _collection = _client.get_or_create_collection(
            name=settings.CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


@dataclass
class SearchResult:
    chunk_id: str
    doc_id: str
    text: str
    page: int | None
    title: str | None
    source: str | None
    score: float
    vector_score: float = 0.0
    bm25_score: float = 0.0


def upsert_chunks(doc_id: str, title: str | None, source: str, chunks: list) -> int:
    """chunks: list[pdf_processor.Chunk]. Embeds and stores each chunk in Chroma."""
    if not chunks:
        return 0
    collection = _get_collection()
    ids = [f"{doc_id}::{c.chunk_index}" for c in chunks]
    texts = [c.text for c in chunks]
    metadatas = [
        {"doc_id": doc_id, "page": c.page, "title": title or "", "source": source, "chunk_index": c.chunk_index}
        for c in chunks
    ]
    embeddings = embed_texts(texts)
    collection.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
    return len(chunks)


def delete_document(doc_id: str) -> None:
    collection = _get_collection()
    collection.delete(where={"doc_id": doc_id})


def _vector_search(query: str, doc_ids: list[str] | None, k: int) -> list[SearchResult]:
    collection = _get_collection()
    where = {"doc_id": {"$in": doc_ids}} if doc_ids else None
    query_emb = embed_query(query)
    res = collection.query(
        query_embeddings=[query_emb],
        n_results=k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )
    out: list[SearchResult] = []
    if not res["ids"] or not res["ids"][0]:
        return out
    for i, cid in enumerate(res["ids"][0]):
        meta = res["metadatas"][0][i]
        distance = res["distances"][0][i]
        similarity = 1.0 - distance  # cosine distance -> similarity
        out.append(SearchResult(
            chunk_id=cid,
            doc_id=meta["doc_id"],
            text=res["documents"][0][i],
            page=meta.get("page"),
            title=meta.get("title"),
            source=meta.get("source"),
            score=similarity,
            vector_score=similarity,
        ))
    return out


def _bm25_search(query: str, doc_ids: list[str] | None, k: int) -> list[SearchResult]:
    collection = _get_collection()
    where = {"doc_id": {"$in": doc_ids}} if doc_ids else None
    # BM25 needs the full corpus (or at least the filtered subset) in memory.
    all_docs = collection.get(where=where, include=["documents", "metadatas"])
    if not all_docs["ids"]:
        return []
    corpus_tokens = [_tokenize(d) for d in all_docs["documents"]]
    bm25 = BM25Okapi(corpus_tokens)
    scores = bm25.get_scores(_tokenize(query))
    ranked = sorted(zip(all_docs["ids"], scores, all_docs["documents"], all_docs["metadatas"]),
                     key=lambda x: x[1], reverse=True)[:k]
    max_score = max((s for _, s, _, _ in ranked), default=1.0) or 1.0
    out = []
    for cid, score, doc, meta in ranked:
        norm_score = score / max_score
        out.append(SearchResult(
            chunk_id=cid, doc_id=meta["doc_id"], text=doc, page=meta.get("page"),
            title=meta.get("title"), source=meta.get("source"), score=norm_score, bm25_score=norm_score,
        ))
    return out


def hybrid_search(query: str, doc_ids: list[str] | None = None, k: int | None = None) -> list[SearchResult]:
    """Fuse vector + BM25 results with a weighted sum, deduped by chunk_id."""
    k = k or settings.TOP_K_FINAL
    vec_results = _vector_search(query, doc_ids, settings.TOP_K_VECTOR)
    bm25_results = _bm25_search(query, doc_ids, settings.TOP_K_BM25)

    merged: dict[str, SearchResult] = {}
    for r in vec_results:
        merged[r.chunk_id] = r
    for r in bm25_results:
        if r.chunk_id in merged:
            merged[r.chunk_id].bm25_score = r.bm25_score
        else:
            merged[r.chunk_id] = r

    alpha = settings.HYBRID_ALPHA
    for r in merged.values():
        r.score = alpha * r.vector_score + (1 - alpha) * r.bm25_score

    ranked = sorted(merged.values(), key=lambda r: r.score, reverse=True)
    return ranked[:k]
