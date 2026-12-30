"""Search a local source tree or evaluate file-level BM25 against JSON labels."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
import json
import math
import os
from pathlib import Path
import re

EXTENSIONS = {".py", ".java", ".cpp", ".go", ".rs", ".ts", ".js", ".kt", ".tsx", ".jsx"}
SKIP = {"node_modules", "build", "vendor", "target", "dist", "__pycache__", "venv"}


def terms(text):
    split = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", text)
    split = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", split)
    return re.findall(r"[a-z0-9]+", split.lower())


def read_tree(root):
    """Prune ignored directories before descending into them."""
    docs = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP)
        for name in sorted(files):
            path = Path(folder) / name
            if name.startswith(".") or path.suffix not in EXTENSIONS or path.is_symlink():
                continue
            if path.is_file() and path.stat().st_size <= 256_000:
                docs[path.relative_to(root).as_posix()] = path.read_text(
                    encoding="utf-8", errors="replace"
                )
    return docs


@dataclass(frozen=True)
class Hit:
    path: str
    score: float
    matched: list[str]
    line: int


class Index:
    def __init__(self, docs):
        self.files = {}
        self.postings = defaultdict(dict)
        for path, text in docs.items():
            counts, first_line = Counter(), {}
            for number, line in enumerate(text.splitlines(), 1):
                for word in terms(line):
                    first_line.setdefault(word, number)
                    counts[word] += 1
            self.files[path] = counts.total()
            for word, freq in counts.items():
                self.postings[word][path] = freq, first_line[word]
        self.n = len(self.files)
        self.mean = sum(self.files.values()) / max(1, self.n) or 1

    def search(self, query, k=10):
        """Rank on whole files. A line anchor points to the earliest matched term."""
        if k <= 0:
            raise ValueError("k must be positive")
        scores = Counter()
        matches = defaultdict(dict)
        for term in sorted(set(terms(query))):
            posting = self.postings.get(term, {})
            hits = len(posting)
            weight = math.log1p((self.n - hits + 0.5) / (hits + 0.5))
            for path, (freq, line) in posting.items():
                norm = 1.2 * (0.25 + 0.75 * self.files[path] / self.mean)
                scores[path] += weight * 2.2 * freq / (freq + norm)
                matches[path][term] = line
        paths = sorted(scores, key=lambda name: (-scores[name], name))[:k]
        return [Hit(p, scores[p], list(matches[p]), min(matches[p].values())) for p in paths]

    def rank(self, query, k=10):
        return [hit.path for hit in self.search(query, k)]


def report(index, cases, k=10):
    if not isinstance(cases, list) or not cases:
        raise ValueError("Provide a nonempty JSON array of labelled questions")
    rows = []
    for i, case in enumerate(cases, 1):
        if not isinstance(case, dict):
            raise ValueError(f"Expected an object at question {i}")
        query, labels = case.get("query"), case.get("relevant")
        if not isinstance(query, str) or not terms(query):
            raise ValueError(f"Invalid query at question {i}")
        if not isinstance(labels, list) or not labels or not all(isinstance(x, str) for x in labels):
            raise ValueError(f"Invalid relevance labels at question {i}")
        expected = set(labels)
        unknown = expected.difference(index.files)
        if unknown:
            raise ValueError(f"Unindexed relevance labels at question {i}: {sorted(unknown)}")
        hits = index.search(query, k)
        missing = expected.difference(hit.path for hit in hits)
        first = next((1 / rank for rank, h in enumerate(hits, 1) if h.path in expected), 0)
        rows.append(dict(query=query, relevant=sorted(expected), hits=[asdict(h) for h in hits],
                         missed=sorted(missing), recall=(len(expected) - len(missing)) / len(expected),
                         reciprocal_rank=first))
    return dict(files=index.n, k=k, queries=rows,
                recall=sum(r["recall"] for r in rows) / len(rows),
                mrr=sum(r["reciprocal_rank"] for r in rows) / len(rows))


def evaluate(index, cases, k=10):
    summary = report(index, cases, k)
    return summary["recall"], summary["mrr"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("labels", nargs="?", type=Path, help="JSON relevance labels")
    mode.add_argument("--query", help="Show the top matching paths")
    parser.add_argument("-k", type=int, default=10)
    parser.add_argument("--json", action="store_true", help="Include evidence for each result")
    args = parser.parse_args()
    if not args.root.is_dir() or args.k <= 0:
        parser.error("Choose an existing source directory and a positive k")
    try:
        idx = Index(read_tree(args.root))
        if args.query is not None:
            results = idx.search(args.query, args.k)
            if args.json:
                print(json.dumps([asdict(h) for h in results], indent=2))
            elif results:
                for hit in results:
                    print(f"{hit.path}:{hit.line}  {hit.score:.3f}  {', '.join(hit.matched)}")
            else:
                print("No matching files")
        else:
            data = report(idx, json.loads(args.labels.read_text(encoding="utf-8")), args.k)
            if args.json:
                print(json.dumps(data, indent=2))
            else:
                print(f"{idx.n} files | {len(data['queries'])} queries | "
                      f"Recall@{args.k} {data['recall']:.3f} | MRR@{args.k} {data['mrr']:.3f}")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
