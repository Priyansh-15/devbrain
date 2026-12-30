# Choosing context for a code change

[Overview](README.md) · [Roadmap](ROADMAP.md)

## A question worth answering

A client retries a timed-out request. Where is it safe to do that, and where is the duplicate detected? The right reading list might span a client, an API handler, a storage constraint and a test. A plausible answer with the wrong service revision can waste more time than a manual search.

## Baseline

Each file is a document. Compute BM25 over lowercased identifier fragments with k1 = 1.2 and b = 0.75. Count each distinct query term once. Rank positive matches by score, then by relative path. An in-memory inverted index stores term frequency and the first matching line per file. The line is a navigation hint. The score covers the whole file. For a query touching P postings and M distinct matches, scoring and sorting cost O(P + M log M) after tokenization, excluding the initial index build.

- **Recall@K** measures the fraction of labelled files found in the first K results, averaged across questions.
- **MRR@K** averages the reciprocal rank of the first relevant file. A miss scores zero.
- For chunk-based methods, collapse repeated paths before computing file metrics. Count every returned passage against the context budget.

## From a question to a reviewable change

The [self-evaluation labels](checkout.json) make the difference between finding the test and finding the implementation visible. In the proposed multi-repository version, a result would include the defining symbol, the relevant contract and its consumers, the nearest behavior test and any confirmed decision that constrains the change. Every item should explain why it was selected. A matching name alone cannot establish a caller relationship.

Keep a read-only investigation separate from editing. A developer reviews the evidence, confirms a change plan, then chooses which implementation and verification steps to run. An assistant should be able to consume the same evidence through MCP without tying the index to an editor or model provider.

## Proposed retrieval path

1. Take a snapshot identified by repository and commit. Apply path and visibility rules before indexing. Record skipped files and invalid labels.
2. Parse definitions, imports and callers with a language-aware parser. Preserve a text fallback and stable line ranges. Mark unresolved symbols rather than inventing edges.
3. Retrieve lexical and semantic candidates independently. Compare rank fusion with the lexical baseline. Expand one dependency hop only where it contributes relevant evidence.
4. Pack passages into a fixed token budget. Return revision-bound citations, matching signals and omitted context. Refuse stale citations after a revision switch.
5. Offer the same read-only search through a CLI and eventually an MCP tool. Treat comments in indexed code as untrusted text. Keep external embedding calls opt-in.

## What would change the design?

Start with local files. Add a vector index only if semantic retrieval helps on held-out queries. Add graph storage only if multi-hop questions justify its maintenance. Invalidate changed paths, removed files and dependent symbols. Compare each incremental update against a clean rebuild.

## Evaluation protocol

Use permitted public snapshots. Separate tuning and test questions by repository or task family. Have a second reader review ambiguous labels. Include renames, similar symbols, missing answers and changes that cross services. Save model versions, tokenizer, machine, revision, cold and warm latency, raw rankings and per-query differences. Score abstention on a separate no-answer set.
