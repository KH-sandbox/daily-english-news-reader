import json
import tempfile
import unittest
from pathlib import Path

from vocabulary_pipeline import (
    build_paragraph_index, digest, extract_story, render_article, validate_editorial,
)


class VocabularyPipelineTests(unittest.TestCase):
    def setUp(self):
        self.story = """### A Sample Story

#### 7-YEAR-OLD VERSION

<!-- title: A Simple Story -->

A galaxy contains many stars. Our galaxy is very large.

#### TERM CARD

**Old term**

Old explanation.

#### Questions

1. What is a galaxy?

#### Answers

1. A group of stars.

#### Source

- **Publisher:** Example

#### 10-YEAR-OLD VERSION

A galaxy is a huge system of stars, gas and dust. Our galaxy contains the Solar System.

#### Source

- **Publisher:** Example

#### TERM CARD

**Old term**

Old explanation.

#### Questions

1. What is a galaxy?
2. What does it contain?
3. Where is our Solar System?

#### Answers

1. A huge system of stars.
2. Stars, gas and dust.
3. Inside our galaxy.
"""

    def test_paragraph_index_keeps_wrapped_lines_together(self):
        paragraphs = build_paragraph_index("A transient\nischemic attack can be serious.\n\nAnother paragraph.")
        self.assertEqual(len(paragraphs), 2)
        self.assertEqual([w["text"] for w in paragraphs[0]["words"]],
                         ["A", "transient", "ischemic", "attack", "can", "be", "serious"])

    def test_extract_story_handles_different_section_orders(self):
        versions = extract_story(self.story)
        self.assertEqual(versions["ib"]["body"], "A galaxy contains many stars. Our galaxy is very large.")
        self.assertEqual(versions["da"]["body"],
                         "A galaxy is a huge system of stars, gas and dust. Our galaxy contains the Solar System.")
        self.assertEqual(versions["ib"]["title"], "<!-- title: A Simple Story -->")

    def test_span_is_resolved_from_selected_indices_not_searched(self):
        body = "A galaxy contains many stars. Our galaxy is very large."
        editorial = {"body_sha256": digest(body), "terms": [{
            "term": "Galaxy", "surface_form": "galaxy", "paragraph_id": "P001",
            "start_word_index": 1, "end_word_index": 1, "rationale": "Reusable astronomy concept.",
            "definition": "A galaxy is a huge family of stars and other material held together by gravity."
        }]}
        terms, spans = validate_editorial(body, "ib", editorial)
        start, end, _ = spans[0]
        self.assertEqual(body[start:end], "galaxy")
        self.assertEqual(terms[0]["term"], "Galaxy")

    def test_render_article_preserves_sections_and_marks_one_saved_span(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            article, editorial_path, output = root / "story.md", root / "editorial.json", root / "processed.md"
            article.write_text(self.story, encoding="utf-8")
            versions = extract_story(self.story)
            editorial = {"schema_version": 1, "versions": {}}
            for level in ("ib", "da"):
                body = versions[level]["body"]
                words = build_paragraph_index(body)[0]["words"]
                idx = next(i for i, word in enumerate(words) if word["text"].casefold() == "galaxy")
                editorial["versions"][level] = {
                    "body_sha256": digest(body),
                    "terms": [{
                        "term": "Galaxy", "surface_form": words[idx]["text"],
                        "paragraph_id": "P001", "start_word_index": idx, "end_word_index": idx,
                        "rationale": "Reusable astronomy concept.",
                        "definition": "A galaxy is a large system of stars, gas and dust held together by gravity."
                    }]
                }
            editorial_path.write_text(json.dumps(editorial), encoding="utf-8")
            class Args:
                pass
            args = Args()
            args.article, args.editorial, args.output = article, editorial_path, output
            render_article(args)
            result = output.read_text(encoding="utf-8")
            self.assertEqual(result.count('class="key-term"'), 2)
            self.assertIn("#### Source", result)
            self.assertIn("#### Questions", result)
            self.assertIn("#### Answers", result)
            self.assertIn("<!-- title: A Simple Story -->", result)
            self.assertNotIn("Old explanation.", result)
            self.assertEqual(result.count("A galaxy is a large system"), 2)
            self.assertIn("Our galaxy", result)

    def test_mismatched_source_slice_fails_without_search_fallback(self):
        body = "A galaxy contains stars."
        data = {"body_sha256": digest(body), "terms": [{
            "term": "Galaxy", "surface_form": "Galaxy", "paragraph_id": "P001",
            "start_word_index": 0, "end_word_index": 0, "rationale": "Reason.",
            "definition": "Explanation."
        }]}
        with self.assertRaisesRegex(ValueError, "no fallback search"):
            validate_editorial(body, "ib", data)

    def test_stale_body_hash_fails(self):
        with self.assertRaisesRegex(ValueError, "body hash mismatch"):
            validate_editorial("Changed text.", "ib", {"body_sha256": digest("Old text."), "terms": []})

    def test_more_than_three_cards_fails(self):
        body = "One two three four."
        terms = [{"term": str(i), "surface_form": "One", "paragraph_id": "P001",
                  "start_word_index": 0, "end_word_index": 0, "rationale": "R", "definition": "D"}
                 for i in range(4)]
        with self.assertRaisesRegex(ValueError, "zero to three"):
            validate_editorial(body, "ib", {"body_sha256": digest(body), "terms": terms})

    def test_overlapping_spans_fail(self):
        body = "A galaxy cluster."
        terms = [
            {"term": "Galaxy", "surface_form": "galaxy", "paragraph_id": "P001",
             "start_word_index": 1, "end_word_index": 1, "rationale": "R", "definition": "D"},
            {"term": "Galaxy cluster", "surface_form": "galaxy cluster", "paragraph_id": "P001",
             "start_word_index": 1, "end_word_index": 2, "rationale": "R", "definition": "D"},
        ]
        with self.assertRaisesRegex(ValueError, "overlap"):
            validate_editorial(body, "ib", {"body_sha256": digest(body), "terms": terms})

    def test_source_article_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            article, editorial = root / "story.md", root / "editorial.json"
            article.write_text(self.story, encoding="utf-8")
            editorial.write_text(json.dumps({"schema_version": 1, "versions": {
                "ib": {"body_sha256": "bad", "terms": []},
                "da": {"body_sha256": "bad", "terms": []}}}), encoding="utf-8")
            class Args:
                pass
            args = Args()
            args.article, args.editorial, args.output = article, editorial, article
            from vocabulary_pipeline import render_article
            with self.assertRaisesRegex(ValueError, "source files are never overwritten"):
                render_article(args)
            self.assertEqual(article.read_text(encoding="utf-8"), self.story)


if __name__ == "__main__":
    unittest.main()
