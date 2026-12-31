# DevBrain experiments

[Overview](README.md) · [Design](BLUEPRINT.md) · [Start here](START_HERE.md) · [Architecture and targets](ARCHITECTURE.md)

## Requirements and acceptance criteria

| User need | What must be true | Evidence or next check |
| --- | --- | --- |
| DB1 · Explain a result | Query a local tree without an account. Return a file, first matched line, terms and score. Empty evidence gives no hit. | [Search and tie tests](test_retrieval.py) |
| DB2 · Audit misses | A question with two relevant files and one at the top must distinguish full reciprocal rank from half recall. Reject unindexed labels. | [Per-question report](retrieval.py) and tests |
| DB3 · Reproduce | Pin a checkout, review ten labels and independently rebuild the reported averages. | Next · [experiment brief](START_HERE.md) |
| DB4 · Compare | Give every candidate the same token budget. Publish the held-out results and individual regressions. | Planned · [evaluation criteria](ARCHITECTURE.md) |
| DB5 · Trust revisions | Switch a contract branch or remove an allowed root. Old evidence must disappear, including cached decisions. | Planned · compare incremental and full rebuilds |

## Build order

### 0 · Local baseline

- [x] Rank files by BM25, split identifiers and make ties reproducible.
- [x] Exercise a vocabulary mismatch and validate relevance labels.

### 1 · Make every miss inspectable

- [ ] Start with ten questions on one pinned public checkout. Record the reason each path matters.
- [x] Export ranked paths, scores, matched terms, line anchors and missed labels per question as JSON.
- [ ] Measure index construction separately from per-query elapsed time.
- [ ] Reproduce summary scores from the export and test a rename on the pinned checkout. The local suite already checks stale labels and multiple relevant files.

### 2 · Spend the same context budget

- [ ] Compare text windows, syntax-aware chunks and a lexical plus semantic ranker with a common tokenizer and budget.
- [ ] Freeze a held-out set of 100 questions across at least three public projects. Publish misses and score changes by query type.
- [ ] Aim for a 10 percentage point Recall@10 improvement without a drop in MRR@10. Separately test whether the same recall is possible with 25% fewer tokens. These are hypotheses.

### 3 · Work across repositories

Add revision-aware dependency edges, local incremental indexing and a read-only tool interface. A branch switch, deleted symbol or revoked repository must never return stale passages. Compare index updates to full rebuilds before optimizing latency.

### 4 · Remember a decision across sessions

Store a confirmed design decision against the relevant symbols and revisions. Mark it for review when the contract changes. Given an API diff, show the likely consumers, tests and unresolved links with citations. Compare the impact report with reviewed changes, including callers the tool missed. Keep the same context accessible to different assistants.
