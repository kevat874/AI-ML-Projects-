"""
Usage:
    python -m app.evaluation.run_eval

Runs retrieval quality metrics against a small hand-labeled test set and
answer-quality metrics against live agent outputs, then stores a summary row
in the evaluation_runs table (visible on the admin dashboard).
"""
import json
import os

from app.database import SessionLocal
from app import models
from app.services.vector_store import hybrid_search
from app.agents.graph import run_agent_turn
from app.evaluation.metrics import (
    RetrievalExample, evaluate_retrieval_batch, answer_relevancy, answer_faithfulness,
)

TEST_SET_PATH = os.path.join(os.path.dirname(__file__), "sample_eval_set.json")


def main():
    with open(TEST_SET_PATH) as f:
        test_set = json.load(f)

    retrieval_examples = []
    relevancy_scores = []
    faithfulness_scores = []

    for case in test_set:
        query = case["query"]
        doc_ids = case.get("doc_ids")

        results = hybrid_search(query, doc_ids=doc_ids)
        retrieved_ids = [r.chunk_id for r in results]
        retrieval_examples.append(RetrievalExample(
            query=query,
            retrieved_chunk_ids=retrieved_ids,
            gold_relevant_chunk_ids=case.get("gold_relevant_chunk_ids", []),
        ))

        state = run_agent_turn(query=query, conversation_history=[], doc_ids=doc_ids)
        answer = state.get("answer", "")
        cited_texts = [c["snippet"] for c in state.get("citations", [])]

        relevancy_scores.append(answer_relevancy(query, answer))
        faithfulness_scores.append(answer_faithfulness(answer, cited_texts))

    retrieval_metrics = evaluate_retrieval_batch(retrieval_examples, k=5)
    summary = {
        **retrieval_metrics,
        "avg_answer_relevancy": round(sum(relevancy_scores) / len(relevancy_scores), 4) if relevancy_scores else 0,
        "avg_answer_faithfulness": round(sum(faithfulness_scores) / len(faithfulness_scores), 4) if faithfulness_scores else 0,
    }

    print(json.dumps(summary, indent=2))

    db = SessionLocal()
    try:
        run = models.EvaluationRun(name="scheduled_eval", metrics=summary, num_examples=len(test_set))
        db.add(run)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
