# Working on DevBrain

[First task](START_HERE.md) · [Design](ARCHITECTURE.md) · [Roadmap](ROADMAP.md)

## Report a case

Can a search rank the test above the implementation and still get a perfect reciprocal rank? Give the smallest source tree, query, expected paths and cutoff that expose the behavior.

## Reproduce the baseline

Use Python 3.10 or newer from the repository root. The example runs offline.

```sh
python3 -m unittest -v
python3 demo.py
python3 retrieval.py . checkout.json -k 3 --json
```

## Review the change

Extend the [retrieval tests](test_retrieval.py) with a case that fails before the change. Check a tie, a miss and a stale label. Include before and after recall, reciprocal rank and one changed ranking. Keep timing separate from relevance. Document the subject revision, evaluator revision and files excluded.

Use synthetic files or permitted public checkouts. Keep private code, repository paths, raw questions and machine-specific reports out of the diff.

## Participation

No open-source license has been selected. For now, please use issues for fictional reproductions and design feedback. Discuss reuse terms before submitting code.
