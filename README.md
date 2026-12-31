# DevBrain

[![DevBrain checks](https://github.com/Priyansh-15/devbrain/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/Priyansh-15/devbrain/actions/workflows/test.yml)

[Start here](START_HERE.md) · [Architecture](ARCHITECTURE.md) · [Requirements and roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

**Which files should a coding assistant read first?**

A retry policy might live in a client, a service and a test. I want to know which of those files a search found, which it missed and whether a different retrieval method actually helped.

DevBrain starts with a **local BM25 search engine and an evaluation CLI**. It runs offline with Python 3.10+ and the standard library. No keys, models or indexing service are required.

> **Working now** · Local BM25 search and evaluation
>
> **Next build** · [Reproduce a miss on a pinned checkout](START_HERE.md)

![The lexical baseline finds retry.py and lease.py first. It misses timer.py.](retrieval.svg)

[Search code](retrieval.py) · [Retrieval design](BLUEPRINT.md) · [Tests](test_retrieval.py)

## Reproduce a deliberate miss

Run these commands from the checkout.

```sh
python3 demo.py
python3 -m unittest -v
```

The [fixture](demo.py) contains three functions. Two questions share identifiers with the answer. “Time since launch” shares no terms with `elapsed(start, now)`, so the ranker returns no files.

| Data | Recall@10 | MRR@10 |
| --- | ---: | ---: |
| [Three labelled questions](queries.json) against three in-memory files | 0.667 | 0.667 |

This is a check on the scoring logic. It cannot estimate quality on a production codebase. A future semantic ranker has a concrete challenge here. Recover the third file while keeping the other two at rank one.

## Inspect the evidence on this repository

```sh
python3 retrieval.py . --query "reciprocal rank"
python3 retrieval.py . checkout.json -k 1 --json
python3 retrieval.py . checkout.json -k 3
```

Each search hit includes a path, the first line with any matching term, the file score and the matched terms. The JSON report lists missed paths for each question. Compare the first result with the top three. Finding one relevant file can give perfect reciprocal rank and still leave another relevant file out.

To evaluate your own checkout, copy [checkout.json](checkout.json) and label paths relative to your source root. A stale or skipped label stops the run. JSON reports include your question text and paths. Keep private reports local.

## Scope

The [indexer](retrieval.py) tokenizes supported source files, including comments, skips hidden paths, symlinks, common build folders and files above 256,000 bytes, and breaks ties by path. It rebuilds in memory for each invocation. It does not apply Git ignore rules. Point it only at source trees you have permission to inspect.

Next I want to compare syntax-aware passages and semantic search under the same context budget, then carry revision-bound evidence across repositories and coding sessions.
