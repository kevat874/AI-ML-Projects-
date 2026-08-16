from app.evaluation.metrics import RetrievalExample, precision_at_k, recall_at_k, evaluate_retrieval_batch


def test_precision_at_k_perfect():
    ex = RetrievalExample(query="q", retrieved_chunk_ids=["a", "b", "c"],
                           gold_relevant_chunk_ids=["a", "b", "c"])
    assert precision_at_k(ex, 3) == 1.0


def test_precision_at_k_partial():
    ex = RetrievalExample(query="q", retrieved_chunk_ids=["a", "x", "y"],
                           gold_relevant_chunk_ids=["a", "b"])
    assert precision_at_k(ex, 3) == 1 / 3


def test_recall_at_k():
    ex = RetrievalExample(query="q", retrieved_chunk_ids=["a", "x"],
                           gold_relevant_chunk_ids=["a", "b"])
    assert recall_at_k(ex, 2) == 0.5


def test_evaluate_retrieval_batch_empty():
    result = evaluate_retrieval_batch([], k=5)
    assert result["n"] == 0
