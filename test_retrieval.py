import unittest
from retrieval import Index, evaluate, terms


class RetrievalTest(unittest.TestCase):
    def test_identifiers(self):
        self.assertEqual(terms("retryCount lease_id"), ["retry", "count", "lease", "id"])

    def test_tie_break_and_absent_query(self):
        idx = Index({"b": "retry", "a": "retry"})
        self.assertEqual(idx.rank("retry"), ["a", "b"])
        self.assertEqual(idx.rank("unknown"), [])

    def test_recall_and_reciprocal_rank_differ(self):
        idx = Index({"a": "retry", "b": "retry", "c": "sleep"})
        cases = [dict(query="retry", relevant=["b", "c"]), dict(query="sleep", relevant=["c"])]
        self.assertEqual(evaluate(idx, cases, 1), (0.5, 0.5))
        self.assertEqual(evaluate(idx, cases, 2), (0.75, 0.75))
        self.assertEqual(evaluate(idx, [dict(query="retry", relevant=["a", "b"])], 1), (0.5, 1))

    def test_bad_labels(self):
        with self.assertRaises(ValueError):
            evaluate(Index({}), [dict(query="lease", relevant=["missing"])])

    def test_miss_is_auditable(self):
        from retrieval import report
        idx = Index({"lib.py": "HEADER\nretryHTTPClient()", "other.py": "pass"})
        row = report(idx, [{"query": "http retry", "relevant": ["lib.py", "other.py"]}])["queries"][0]
        self.assertEqual(row["missed"], ["other.py"])
        self.assertEqual(row["hits"][0]["line"], 2)
        self.assertEqual(row["hits"][0]["matched"], ["http", "retry"])
        self.assertEqual((row["recall"], row["reciprocal_rank"]), (0.5, 1))

    def test_repeated_terms_do_not_inflate_score(self):
        idx = Index({"x": "retry", "y": "retry with unrelated words"})
        self.assertEqual(idx.search("retry retry"), idx.search("retry"))
        self.assertEqual(idx.rank("retry"), ["x", "y"])

    def test_malformed_dataset(self):
        for labels in ([], {}, [42], [{}], [dict(query="x", relevant="a")]):
            with self.subTest(labels=labels), self.assertRaises(ValueError):
                evaluate(Index({"a": "x"}), labels)

    def test_checkout_filter(self):
        from pathlib import Path
        import tempfile
        from retrieval import read_tree
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("src/x.java", ".env.py", "build/x.py", ".git/x.ts", "src/notes.txt"):
                target = root / name
                target.parent.mkdir(exist_ok=True)
                target.write_text("example")
            (root / "large.py").write_text("z" * 256001)
            self.assertEqual(read_tree(root), {"src/x.java": "example"})

    def test_ranking_evidence_is_independent_of_input_order(self):
        from retrieval import report
        docs = {"b.py": "submit", "a.py": "submit", "c.py": "finish"}
        cases = [{"query": "submit", "relevant": ["a.py", "c.py"]}]
        forward = report(Index(docs), cases, k=1)
        backward = report(Index(dict(reversed(list(docs.items())))), cases, k=1)
        self.assertEqual(forward, backward)
        self.assertEqual(forward["queries"][0]["missed"], ["c.py"])
        self.assertEqual((forward["recall"], forward["mrr"]), (0.5, 1.0))
