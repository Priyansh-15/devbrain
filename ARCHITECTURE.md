# From repository snapshot to reading list

[Overview](README.md) · [First experiment](START_HERE.md) · [Retrieval design](BLUEPRINT.md)

A useful answer to “where is retry safety enforced?” may need both a client policy and a server constraint. A top result can be correct and still leave a developer without the second half of the answer.

## Current execution path

```mermaid
flowchart TD
  A["Allowed local tree"] --> B["File reader"]
  B --> C["Identifier tokens"]
  C --> D["Inverted index"]
  Q["Question"] --> E["BM25 ranking"]
  D --> E
  E --> F["Paths and line hints"]
  L["Labelled paths"] --> G["Evaluation"]
  F --> G
  G --> H["Misses and metrics"]
```

[retrieval.py](retrieval.py) runs in one process. The reader skips hidden paths, symlinks, selected build folders and files above 256,000 bytes. A Git ignore rule alone does **not** exclude a source file from indexing. Use an isolated checkout. Only the evaluator sees labels. A line number points to the first matched term, while the score covers the file.

## Boundaries for the next implementation

| Boundary | Data it owns | Why this choice |
| --- | --- | --- |
| Subject | Repository, full revision, allowed roots, file hashes and omissions | A working directory alone cannot reproduce a result |
| Candidate generator | Query, file or passage IDs, score, terms and line range | A Python interface lets a second ranker use the same evaluator |
| Evidence packer | Ordered passages and total token count | Overlapping chunks can make a larger result appear better |
| Evaluator | Frozen labels, file-level ranks, missing paths and timings | Independent scoring exposes regressions hidden by averages |

Keep Python and the in-memory index while a clean rebuild is cheap. Measure cold builds before adding a persistent store. Add a parser when definitions and call sites matter. Compare semantic candidates only under an equal token budget. A later MCP interface should expose the same read-only evidence, reject old revisions and remove revoked roots from search.

## What would justify a change?

These are proposed gates. The three-question demo tests the arithmetic.

- **Reproducibility** — Recompute all ten query scores exactly from ordered paths. Fail on any invalid label. Track no-answer false positives separately.
- **Cost** — On one named machine, report ten cold builds and 30 warm runs per query. Measure build time, p50 and p95 query latency, peak memory and indexed bytes. Investigate a warm p95 regression above 20% against the frozen baseline on the same host.
- **Quality** — Hold out at least 100 questions across three public projects. Seek 10 percentage points more Recall@10 without lower MRR@10, or equal recall at 25% lower context cost. Report both outcomes and per-project misses.
- **Freshness** — After a branch switch or deletion, compare incremental results with a clean rebuild. Any stale citation blocks incremental mode.

See [the experiment plan](ROADMAP.md) for sequencing and [contribution guidance](CONTRIBUTING.md) for the evidence to include.
