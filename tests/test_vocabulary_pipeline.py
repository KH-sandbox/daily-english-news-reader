import json
import tempfile
import unittest
from pathlib import Path
from vocabulary_pipeline import digest, find_occurrences, load_selection, render

class Tests(unittest.TestCase):
    def test_exact_occurrences(self):
        self.assertEqual(find_occurrences("A galaxy. Our galaxy.", "galaxy"),
                         [{"start": 2, "end": 8}, {"start": 15, "end": 21}])
    def test_no_partial_word_match(self):
        self.assertEqual(find_occurrences("rainfall and rain", "rain"), [{"start": 13, "end": 17}])
    def test_stale_hash_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); manifest = root / "selection.json"
            manifest.write_text(json.dumps({"schema_version": 1,
                "article_sha256": digest("A galaxy."), "terms": []}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Article changed"):
                load_selection("A galaxy now.", manifest)
    def test_render_marks_every_occurrence_and_appends_card(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); text = "A galaxy. Our galaxy."
            article, selection, cards, output = [root / n for n in
                ("article.md", "selection.json", "cards.json", "rendered.md")]
            article.write_text(text, encoding="utf-8")
            selection.write_text(json.dumps({"schema_version": 1, "level": "ib",
                "article_sha256": digest(text), "terms": [{"id": "vocab-1", "term": "Galaxy",
                "surface_form": "galaxy", "occurrences": find_occurrences(text, "galaxy")}]}), encoding="utf-8")
            cards.write_text(json.dumps({"level": "ib", "article_sha256": digest(text),
                "cards": [{"id": "vocab-1", "term": "Galaxy", "definition": "A system of stars."}]}), encoding="utf-8")
            class Args: pass
            args = Args(); args.article = article; args.selection = selection; args.cards = cards; args.output = output
            render(args); result = output.read_text(encoding="utf-8")
            self.assertEqual(result.count('class="key-term"'), 2)
            self.assertIn("#### TERM CARD", result)
            self.assertIn("A system of stars.", result)

if __name__ == "__main__":
    unittest.main()
