# DevBrain experiments

[Overview](README.md) · [Design](BLUEPRINT.md)

## 0 · Local baseline

- [x] Rank files by BM25, split identifiers and make ties reproducible.
- [x] Exercise a vocabulary mismatch and validate relevance labels.

## 1 · Make every miss inspectable

- [ ] Start with ten questions on one pinned public checkout. Record the reason each path matters.
- [x] Export ranked paths, scores, matched terms, line anchors and missed labels per question as JSON.
- [ ] Measure index construction separately from per-query elapsed time.
- [ ] Test a rename, a stale label and multiple relevant files. Reproduce the summary scores from the export.

## 2 · Spend the same context budget

- [ ] Compare text windows, syntax-aware chunks and a lexical plus semantic ranker with a common tokenizer and budget.
- [ ] Freeze a held-out set of 100 questions across at least three public projects. Publish misses and score changes by query type.
- [ ] Aim for a 10 percentage point Recall@10 improvement without a drop in MRR@10. Separately test whether the same recall is possible with 25% fewer tokens. These are hypotheses.

## 3 · Work across repositories

Add revision-aware dependency edges, local incremental indexing and a read-only tool interface. A branch switch, deleted symbol or revoked repository must never return stale passages. Compare index updates to full rebuilds before optimizing latency.

## 4 · Remember a decision across sessions

Store a confirmed design decision against the relevant symbols and revisions. Mark it for review when the contract changes. Given an API diff, show the likely consumers, tests and unresolved links with citations. Compare the impact report with reviewed changes, including callers the tool missed. Keep the same context accessible to different assistants.
