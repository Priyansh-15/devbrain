# Can someone reproduce a search miss?

[DevBrain](README.md) · [Architecture](ARCHITECTURE.md) · [Experiment sequence](ROADMAP.md)

**Next change** — Turn a one-off search into a reproducible experiment. Give a reviewer ten questions, the exact source revision they were asked against and enough information to explain every missed file.

## Establish the control

From the repository root with Python 3.10 or newer, run

```sh
python3 -m unittest -v
python3 demo.py
python3 retrieval.py . checkout.json -k 1 --json
python3 retrieval.py . checkout.json -k 3
```

The demo deliberately misses *time since launch*. The checkout asks a different question. For *reciprocal rank*, a single result can be relevant while half of the expected files are missing. Inspect `hits` and `missed` in the JSON before changing the ranker.

## First pull request

1. **Freeze the input.** Use [this baseline revision](https://github.com/Priyansh-15/devbrain/tree/b67243f69cc5bbeb2c115a5f9b14aee3f2132b38) as a small public test subject. Resolve its full commit ID, create a detached worktree outside the evaluator and record the ID in a new `evaluation/manifest.json`. Pin the evaluator revision separately. A dirty subject or unexpected revision stops the run.
2. **Label before tuning.** Extend [the checkout questions](checkout.json) to ten in `evaluation/questions.json`. Cover identifier, behavior, vocabulary mismatch and implementation-plus-test questions. Record the relevant paths and a one-sentence justification per path. Keep a separate no-answer set.
3. **Measure.** Write `evaluation/run.py` around [read_tree, Index and report](retrieval.py). Store machine details, corpus file count, cutoff, skipped paths, build time and individual query times. Keep timing separate from deterministic rankings. Write raw results under `.local/`.
4. **Review.** Add `test_evaluation.py`. Independently recompute recall and reciprocal rank from returned paths. Include a small result table and one miss with the cause in the review.

## Acceptance cases

| Change to input | Expected evidence |
| --- | --- |
| Reverse directory enumeration | Identical paths, ranks, scores and line anchors |
| Rename an expected file without updating its label | A visible invalid-label error and no published score |
| Only one of two expected paths appears at rank one | Recall 0.5 and reciprocal rank 1 |
| No terms overlap a valid answer | Both metrics zero and the expected path appears under missed |
| Rerun the same snapshot | Equal rankings and scores after removing run metadata |

**Stop here** when another person can reproduce all ten per-query decisions from a clean checkout. Keep the evaluation fixture separate from the files being indexed. Save embeddings, syntax trees and cross-repository graphs for the [next experiment](ROADMAP.md).
