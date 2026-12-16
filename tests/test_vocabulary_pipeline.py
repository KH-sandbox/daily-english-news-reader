import json
import tempfile
import unittest
from pathlib import Path
from vocabulary_pipeline import build_paragraph_index, digest, load_selection, render, resolve_selected_span, split_version_block

class Tests(unittest.TestCase):
    def test_resolves_model_selected_token_indices_without_term_search(self):
        article = "A galaxy. Our galaxy is bright."
        paragraphs = build_paragraph_index(article)
        by_id = {p["id"]: p for p in paragraphs}
        selected = {"term": "Galaxy", "paragraph_id": "P001",
                    "start_word_index": 1, "end_word_index": 1, "surface_form": "galaxy"}
        span = resolve_selected_span(by_id, selected)
        self.assertEqual((span["start"], span["end"]), (2, 8))
        self.assertEqual(article[span["start"]:span["end"]], "galaxy")

    def test_first_occurrence_is_the_selected_span_and_later_copy_is_not_marked(self):
        article = "A galaxy. Our galaxy."
        paragraphs = build_paragraph_index(article)
        by_id = {p["id"]: p for p in paragraphs}
        span = resolve_selected_span(by_id, {"term": "Galaxy", "paragraph_id": "P001",
            "start_word_index": 1, "end_word_index": 1, "surface_form": "galaxy"})
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); article_path, selection, cards, output = [root / n for n in
                ("article.md", "selection.json", "cards.json", "rendered.md")]
            article_path.write_text(article, encoding="utf-8")
            selection.write_text(json.dumps({"schema_version": 2, "level": "ib",
                "article_sha256": digest(article), "terms": [{"id": "vocab-1", "term": "Galaxy",
                "surface_form": "galaxy", "occurrence": {k: span[k] for k in
                ("start", "end", "paragraph_id", "start_word_index", "end_word_index")}}]}), encoding="utf-8")
            cards.write_text(json.dumps({"level": "ib", "article_sha256": digest(article),
                "cards": [{"id": "vocab-1", "term": "Galaxy", "definition": "A system of stars."}]}), encoding="utf-8")
            class Args: pass
            args = Args(); args.article = article_path; args.selection = selection; args.cards = cards; args.output = output
            render(args); result = output.read_text(encoding="utf-8")
            self.assertEqual(result.count('class="key-term"'), 1)
            self.assertIn('<mark class="key-term" data-vocab-id="vocab-1">galaxy</mark>', result)
            self.assertIn("Our galaxy.", result)

    def test_invalid_span_is_rejected_without_fallback(self):
        by_id = {"P001": {"id": "P001", "start": 0, "text": "A galaxy", "words": [
            {"start": 0, "end": 1, "text": "A"}, {"start": 2, "end": 8, "text": "galaxy"}]}}
        with self.assertRaisesRegex(ValueError, "does not exactly equal"):
            resolve_selected_span(by_id, {"term": "Galaxy", "paragraph_id": "P001",
                "start_word_index": 0, "end_word_index": 0, "surface_form": "galaxy"})



    def test_wrapped_lines_share_one_paragraph_token_index(self):
        article = "A transient\\nischemic attack can be serious.\\n\\nAnother paragraph."
        paragraphs = build_paragraph_index(article)
        self.assertEqual(len(paragraphs), 2)
        by_id = {p["id"]: p for p in paragraphs}
        span = resolve_selected_span(by_id, {"term": "TIA", "paragraph_id": "P001",
            "start_word_index": 1, "end_word_index": 3,
            "surface_form": "transient\\nischemic attack"})
        self.assertEqual(article[span["start"]:span["end"]], "transient\\nischemic attack")

    def test_story_split_keeps_source_and_quiz_out_of_selection_body(self):
        block = """\n<!-- title: Simple title -->\n\nA galaxy is a group of stars.\n\n#### Source\n\n- **Publisher:** Example\n\n#### TERM CARD\n\n**Old term**\n\nOld definition.\n\n#### Questions\n\n1. What is a galaxy?\n\n#### Answers\n\n1. A group of stars.\n"""
        parts = split_version_block(block, "Ib")
        self.assertEqual(parts["body"], "A galaxy is a group of stars.")
        self.assertEqual(parts["title"], "<!-- title: Simple title -->")
        self.assertIn("Publisher", parts["source"])
        self.assertIn("Questions", parts["after"])
        self.assertNotIn("Old term", parts["body"])

    def test_stale_hash_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); manifest = root / "selection.json"
            manifest.write_text(json.dumps({"schema_version": 2,
                "article_sha256": digest("A galaxy."), "terms": []}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Article changed"):
                load_selection("A galaxy now.", manifest)

if __name__ == "__main__":
    unittest.main()
