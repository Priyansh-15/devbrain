"""Run the tiny labelled retrieval experiment without indexing the current directory."""
import json
from pathlib import Path

from retrieval import Index, evaluate

SOURCES = {
    "lease.py": "def lease_expired(deadline, now):\n    return now >= deadline",
    "retry.py": "def can_retry(attempt, limit):\n    return attempt < limit",
    "timer.py": "def elapsed(start, now):\n    return now - start",
}

if __name__ == "__main__":
    labels = json.loads(Path(__file__).with_name("queries.json").read_text(encoding="utf-8"))
    index = Index(SOURCES)
    for case in labels:
        matches = index.rank(case["query"])
        print(f'{case["query"]:20} -> {", ".join(matches) or "no match"}')
    recall, mrr = evaluate(index, labels)
    print(f"Recall@10 {recall:.3f} | MRR@10 {mrr:.3f}")
