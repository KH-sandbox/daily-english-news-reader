import json
import tempfile
import unittest
import re
from pathlib import Path

from vocabulary_pipeline import (
    build_paragraph_index, build_topic_html_index, digest, extract_story, first_surface_occurrence,
    render_article, render_body, render_topic_html, validate_editorial, validate_topic_editorial,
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


    def test_selection_must_use_first_exact_occurrence(self):
        body = "A galaxy is visible. Another galaxy is far away."
        paragraphs = build_paragraph_index(body)
        first_words = paragraphs[0]["words"]
        first_index = next(i for i, word in enumerate(first_words)
                           if word["text"].casefold() == "galaxy")
        editorial = {
            "body_sha256": digest(body),
            "terms": [{
                "term": "Galaxy", "surface_form": "galaxy", "paragraph_id": "P001",
                "start_word_index": first_index, "end_word_index": first_index,
                "rationale": "Reusable astronomy concept.", "definition": "A large system of stars."
            }]
        }
        terms, spans = validate_editorial(body, "ib", editorial)
        self.assertEqual(body[spans[0][0]:spans[0][1]], "galaxy")

    def test_selection_rejects_later_occurrence_even_when_span_is_exact(self):
        body = "A galaxy is visible. Another galaxy is far away."
        paragraphs = build_paragraph_index(body)
        words = paragraphs[0]["words"]
        second_index = next(i for i, word in enumerate(words[5:], start=5)
                            if word["text"].casefold() == "galaxy")
        editorial = {
            "body_sha256": digest(body),
            "terms": [{
                "term": "Galaxy", "surface_form": "galaxy", "paragraph_id": "P001",
                "start_word_index": second_index, "end_word_index": second_index,
                "rationale": "Reusable astronomy concept.", "definition": "A large system of stars."
            }]
        }
        with self.assertRaisesRegex(ValueError, "not its first exact occurrence"):
            validate_editorial(body, "ib", editorial)

    def test_render_body_uses_the_supplied_saved_offset_without_searching(self):
        body = "A galaxy is visible. Another galaxy is far away."
        paragraphs = build_paragraph_index(body)
        words = paragraphs[0]["words"]
        second_galaxy = next(word for word in words[5:] if word["text"] == "galaxy")
        rendered = render_body(body, [
            (second_galaxy["start"], second_galaxy["end"], "vocab-1")
        ])
        self.assertEqual(
            rendered,
            'A galaxy is visible. Another <mark class="key-term" data-vocab-id="vocab-1">galaxy</mark> is far away.'
        )
        self.assertEqual(rendered.count('class="key-term"'), 1)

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
        with self.assertRaisesRegex(ValueError, "zero to 3"):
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




    def test_gaia_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "gaia-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "gaia-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared = Path(temp) / "gaia.index.json"
            rendered = Path(temp) / "gaia.processed.md"

            prepare_result = subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            self.assertIn("Prepared Ib and Da", prepare_result.stdout)
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version = index["versions"][level]
                authored = editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph_number = int(term["paragraph_id"][1:]) - 1
                    paragraph = version["paragraphs"][paragraph_number]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                   words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    absolute_start = words[term["start_word_index"]]["start"]
                    self.assertEqual(
                        body.casefold().find(term["surface_form"].casefold()), absolute_start
                    )

            render_result = subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            self.assertIn("6 vocabulary card(s)", render_result.stdout)
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            story_start = edition.index("### 1. Gaia Releases a Huge New Map of the Milky Way")
            story_end = edition.index("\n### 2. How Do Tardigrades Survive Without Water?", story_start)
            published_story = edition[story_start:story_end].strip()
            self.assertEqual(published_story, result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            for expected in (
                '<mark class="key-term" data-vocab-id="vocab-1">telescope</mark>',
                '<mark class="key-term" data-vocab-id="vocab-2">galaxy</mark>',
                '<mark class="key-term" data-vocab-id="vocab-3">observations</mark>',
                '<mark class="key-term" data-vocab-id="vocab-1">observations</mark>',
                '<mark class="key-term" data-vocab-id="vocab-2">Data Release</mark>',
                '<mark class="key-term" data-vocab-id="vocab-3">dormant black holes</mark>',
            ):
                self.assertIn(expected, result)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("<!-- title: Gaia Shares a Huge Map of Our Galaxy -->", result)
            self.assertNotIn("Old explanation.", result)
            self.assertIn("A telescope is an instrument", result)
            self.assertIn("A data release is the publication", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_el_nino_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "el-nino-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "el-nino-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared = Path(temp) / "el-nino.index.json"
            rendered = Path(temp) / "el-nino.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version = index["versions"][level]
                authored = editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph_number = int(term["paragraph_id"][1:]) - 1
                    paragraph = version["paragraphs"][paragraph_number]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    absolute_start = words[term["start_word_index"]]["start"]
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     absolute_start)
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-16.md").read_text(encoding="utf-8")
            story_start = edition.index("### 2. Japan's El Niño Sets a New Record")
            story_end = edition.index("\n### 3.", story_start)
            published_story = edition[story_start:story_end].strip()
            self.assertEqual(published_story, result.strip())
            self.assertEqual(result.count('class="key-term"'), 5)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("A drought is a long time", result)
            self.assertIn("Sea-surface temperature measures", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)



    def test_tokyo_metro_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "tokyo-metro-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "tokyo-metro-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared = Path(temp) / "tokyo-metro.index.json"
            rendered = Path(temp) / "tokyo-metro.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version = index["versions"][level]
                authored = editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph_number = int(term["paragraph_id"][1:]) - 1
                    paragraph = version["paragraphs"][paragraph_number]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    absolute_start = words[term["start_word_index"]]["start"]
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     absolute_start)
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-16.md").read_text(encoding="utf-8")
            story_start = edition.index("### 3. Tokyo Metro Demonstrates the Next Step in Automatic Train Operation")
            story_end = edition.index("\n### 4.", story_start)
            published_story = edition[story_start:story_end].strip()
            self.assertEqual(published_story, result.strip())
            self.assertEqual(result.count('class="key-term"'), 4)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertEqual(result.count("**Emergency battery**"), 2)
            self.assertIn("Automatic train operation uses a computer system", result)
            self.assertIn("An emergency stop is a stop made quickly", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_tardigrade_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "tardigrade-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "tardigrade-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "tardigrade.index.json", Path(temp) / "tardigrade.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 2. How Do Tardigrades Survive Without Water?")
            end = edition.index("\n### 3. Seabirds Help Scientists Find Ships Missing from Tracking Maps", start)
            published = edition[start:end].strip()
            self.assertEqual(published, result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("Anhydrobiosis is a reversible survival state", result)
            self.assertIn("A glass-like state is a solid-looking condition", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_seabirds_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "seabirds-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "seabirds-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "seabirds.index.json", Path(temp) / "seabirds.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 3. Seabirds Help Scientists Find Ships Missing from Tracking Maps")
            end = edition.index("\n### 4.", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("AIS is a system", result)
            self.assertIn("Acoustic detection means identifying", result)
            self.assertIn("Bycatch is the accidental capture", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_squid_brain_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "baby-squid-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "baby-squid-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "baby-squid.index.json", Path(temp) / "baby-squid.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 4. Baby Squid Grow Brain Cells in a Surprising Place")
            end = edition.index("\n------------------------------------------------------------------------", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("The researchers called these organs neural fountains", result)
            self.assertIn("The central nervous system is", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_japan_food_sea_transport_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "japan-food-sea-transport-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "japan-food-sea-transport-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "food-transport.index.json", Path(temp) / "food-transport.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 5. Could Japanese Food Travel Farther by Ship?")
            end = edition.index("\n### 6. Mercedes-Benz Makes a Deal to Keep Its German Factories", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("A cold chain is a system", result)
            self.assertIn("Logistics is the planning", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_mercedes_germany_sites_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "mercedes-germany-sites-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "mercedes-germany-sites-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "mercedes.index.json", Path(temp) / "mercedes.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 6. Mercedes-Benz Makes a Deal to Keep Its German Factories")
            end = edition.index("\n### 7.", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("Collective bargaining is a process", result)
            self.assertIn("The company commits to major", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_oecd_global_growth_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "oecd-global-growth-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "oecd-global-growth-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "oecd.index.json", Path(temp) / "oecd.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 7. OECD Says the World Economy Is Still Growing")
            end = edition.index("\n### 8. Britain Approves 16 Projects to Store Electricity", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("Gross domestic product (GDP) is", result)
            self.assertIn("Inflation is a general increase", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_britain_electricity_storage_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "britain-electricity-storage-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "britain-electricity-storage-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "electricity.index.json", Path(temp) / "electricity.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 8. Britain Approves 16 Projects to Store Electricity")
            end = edition.index("\n------------------------------------------------------------------------", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("Long-duration electricity storage (LDES) refers", result)
            self.assertIn("Pumped-storage hydropower stores energy", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_namibia_trachoma_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "namibia-trachoma-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "namibia-trachoma-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "namibia.index.json", Path(temp) / "namibia.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 9. Namibia Reaches a Milestone Against an Eye Disease")
            end = edition.index("\n### 10. More People in Indonesia Are Receiving HIV Treatment", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("A disease is eliminated as a public health problem", result)
            self.assertIn("Disease surveillance is the ongoing collection", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_indonesia_hiv_treatment_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "indonesia-hiv-treatment-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "indonesia-hiv-treatment-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "hiv-treatment.index.json", Path(temp) / "hiv-treatment.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 10. More People in Indonesia Are Receiving HIV Treatment")
            self.assertEqual(edition[start:].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("Treatment coverage is the proportion", result)
            self.assertIn("Stigma is unfair negative judgement", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_pakistani_astronaut_tiangong_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "pakistani-astronaut-tiangong-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "pakistani-astronaut-tiangong-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "astronaut.index.json", Path(temp) / "astronaut.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-11-25.md").read_text(encoding="utf-8")
            start = edition.index("### 1. A Pakistani Astronaut Travels to China's Space Station")
            end = edition.index("\n### 2.", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("Muhammad Zeeshan Ali", result)
            self.assertIn("returned to Earth on 30 November", result)
            self.assertIn("The Shenzhou-23 spacecraft brought him back", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_ai_exoplanet_search_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "ai-exoplanet-search-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "ai-exoplanet-search-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "exoplanet.index.json", Path(temp) / "exoplanet.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-11-25.md").read_text(encoding="utf-8")
            start = edition.index("### 2. Amateur Astronomers Use AI to Search for Distant Planets")
            end = edition.index("\n### 3.", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 5)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("A transit occurs when a planet", result)
            self.assertIn("A false positive is a result", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_superconductor_light_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "superconductor-light-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "superconductor-light-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "superconductor.index.json", Path(temp) / "superconductor.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-11-25.md").read_text(encoding="utf-8")
            start = edition.index("### 3. Special Light Transfers Rotational Motion to a Superconductor")
            end = edition.index("\n### 4.", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 5)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("Orbital angular momentum is", result)
            self.assertIn("The rotation was in the pattern", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_meta_muse_uk_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "meta-muse-uk-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "meta-muse-uk-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared, rendered = Path(temp) / "muse.index.json", Path(temp) / "muse.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-11-25.md").read_text(encoding="utf-8")
            start = edition.index("### 4. Meta Brings Its AI Assistant Muse to the United Kingdom")
            end = edition.index("\n## ECONOMY", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("A connector is a link", result)
            self.assertIn("Permissions are rules", result)
            self.assertIn("not shared with Meta's advertising systems", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


    def test_baby_squid_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "baby-squid-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "baby-squid-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared = Path(temp) / "baby-squid.index.json"
            rendered = Path(temp) / "baby-squid.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version = index["versions"][level]
                authored = editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-12-07.md").read_text(encoding="utf-8")
            start = edition.index("### 4. Baby Squid Grow Brain Cells in a Surprising Place")
            end = edition.index("\n------------------------------------------------------------------------", start)
            published = edition[start:end].strip()
            self.assertEqual(published, result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 2)
            self.assertEqual(result.count("#### Answers"), 2)
            self.assertIn("The researchers called these organs neural fountains", result)
            self.assertIn("The central nervous system is", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)



    def test_australia_inflation_story_prepare_and_render_end_to_end(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parent.parent
        fixture = root / "tests" / "fixtures" / "australia-inflation-story.md"
        editorial_fixture = root / "tests" / "fixtures" / "australia-inflation-editorial.json"
        original = fixture.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            prepared = Path(temp) / "australia.index.json"
            rendered = Path(temp) / "australia.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            editorial = json.loads(editorial_fixture.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version, authored = index["versions"][level], editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    actual = body[words[term["start_word_index"]]["start"]:
                                  words[term["end_word_index"]]["end"]]
                    self.assertEqual(actual, term["surface_form"])
                    self.assertEqual(body.casefold().find(term["surface_form"].casefold()),
                                     words[term["start_word_index"]]["start"])
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_fixture),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = (root / "editions" / "2026-11-25.md").read_text(encoding="utf-8")
            start = edition.index("### 5. Australia's Monthly Inflation Measure Rises to 4.9%")
            end = edition.index("\n### 6.", start)
            self.assertEqual(edition[start:end].strip(), result.strip())
            self.assertEqual(result.count('class="key-term"'), 5)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### Questions"), 1)
            self.assertEqual(result.count("#### Answers"), 1)
            self.assertIn("price measure", result)
            self.assertIn("trimmed mean inflation", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original)


if __name__ == "__main__":
    unittest.main()


class TopicHTMLVocabularyTests(unittest.TestCase):
    def test_html_index_maps_visible_text_across_inline_markup_and_entities(self):
        source = '<p>ChatGPT uses a <strong>large language</strong> model &amp; predicts text.</p>'
        body, paragraphs = build_topic_html_index(source)
        self.assertEqual(body, 'ChatGPT uses a large language model & predicts text.')
        self.assertEqual(paragraphs[0]['id'], 'P001')
        words = paragraphs[0]['words']
        editorial = {
            'body_sha256': digest(body),
            'terms': [{
                'term': 'Large language model',
                'surface_form': 'large language model',
                'paragraph_id': 'P001',
                'start_word_index': 3,
                'end_word_index': 5,
                'rationale': 'A central language-model concept.',
                'definition': 'A model designed to work with language.',
            }],
        }
        _, _, spans = validate_topic_editorial(
            source, 'da', editorial, max_cards=1, min_cards=1
        )
        rendered = render_topic_html(source, spans)
        self.assertIn(
            '<mark class="key-term" data-vocab-id="vocab-1">'
            '<strong>large language</strong> model</mark>',
            rendered,
        )
        self.assertIn('&amp;', rendered)

    def test_topic_editorial_validates_first_occurrence_and_profile_minimum(self):
        source = '<p>A <strong>language model</strong> predicts text.</p><p>A language model learns.</p>'
        body, paragraphs = build_topic_html_index(source)
        words = paragraphs[0]['words']
        start = next(i for i, word in enumerate(words) if word['text'] == 'language')
        editorial = {
            'body_sha256': digest(body),
            'terms': [{
                'term': 'Language model',
                'surface_form': 'language model',
                'paragraph_id': 'P001',
                'start_word_index': start,
                'end_word_index': start + 1,
                'rationale': 'A central concept in the topic.',
                'definition': 'A model designed to work with language.',
            }],
        }
        _, terms, spans = validate_topic_editorial(
            source, 'ib', editorial, max_cards=2, min_cards=1
        )
        self.assertEqual(len(terms), 1)
        self.assertEqual(source[spans[0][0]:spans[0][1]], '<strong>language model</strong>')
        with self.assertRaisesRegex(ValueError, 'requires 2 to 2'):
            validate_topic_editorial(source, 'ib', editorial, max_cards=2, min_cards=2)



    def test_media_pair_keeps_copy_before_caption_in_vocabulary_reading_order(self):
        source = (
            '<div class="topic-media-pair" data-vocab-order="copy-first">'
            '<figure><div class="topic-figure-image"></div>'
            '<figcaption>A small shell carries bright stars.</figcaption></figure>'
            '<p>The shell opens high in the sky.</p>'
            '</div>'
        )
        body, paragraphs = build_topic_html_index(source)
        self.assertEqual(
            body,
            'The shell opens high in the sky.\n\nA small shell carries bright stars.'
        )
        self.assertEqual(paragraphs[0]['id'], 'P001')
        self.assertEqual(paragraphs[0]['text'], 'The shell opens high in the sky.')
        self.assertEqual(paragraphs[1]['text'], 'A small shell carries bright stars.')

    def test_image_left_media_pair_keeps_caption_before_copy(self):
        source = (
            '<div class="topic-media-pair" data-layout="image-left">'
            '<figure><div class="topic-figure-image"></div>'
            '<figcaption>A small shell carries bright stars.</figcaption></figure>'
            '<p>The shell opens high in the sky.</p>'
            '</div>'
        )
        body, paragraphs = build_topic_html_index(source)
        self.assertEqual(
            body,
            'A small shell carries bright stars.\n\nThe shell opens high in the sky.'
        )
        self.assertEqual(paragraphs[0]['text'], 'A small shell carries bright stars.')
        self.assertEqual(paragraphs[1]['text'], 'The shell opens high in the sky.')

    def test_first_occurrence_in_figure_caption_precedes_body_paragraph(self):
        source = (
            '<h2>Firework parts</h2>'
            '<figure><figcaption>A shell carries bright stars.</figcaption></figure>'
            '<p>The shell opens high in the sky.</p>'
        )
        body, paragraphs = build_topic_html_index(source)
        self.assertEqual(paragraphs[0]['text'], 'Firework parts')
        self.assertEqual(paragraphs[1]['text'], 'A shell carries bright stars.')
        editorial = {
            'body_sha256': digest(body),
            'terms': [{
                'term': 'Shell', 'surface_form': 'shell',
                'paragraph_id': 'P002', 'start_word_index': 1, 'end_word_index': 1,
                'rationale': 'A core component of an aerial firework.',
                'definition': 'The container that carries the stars into the sky.',
            }],
        }
        _, terms, spans = validate_topic_editorial(
            source, 'ib', editorial, max_cards=1, min_cards=1
        )
        self.assertEqual(terms[0]['occurrence']['paragraph_id'], 'P002')
        rendered = render_topic_html(source, spans)
        self.assertIn('<figcaption>A <mark class="key-term"', rendered)

    def test_topic_editorial_rejects_stale_hash_and_excess_cards(self):
        source = '<p>Language models predict tokens.</p>'
        body, paragraphs = build_topic_html_index(source)
        words = paragraphs[0]['words']
        item = {
            'term': 'Language', 'surface_form': 'Language',
            'paragraph_id': 'P001', 'start_word_index': 0, 'end_word_index': 0,
            'rationale': 'A core concept.', 'definition': 'A language is a system of communication.',
        }
        with self.assertRaisesRegex(ValueError, 'body hash mismatch'):
            validate_topic_editorial(source, 'da', {'body_sha256': digest('stale'), 'terms': [item]},
                                     max_cards=2, min_cards=1)
        with self.assertRaisesRegex(ValueError, 'zero to 1 items'):
            validate_topic_editorial(source, 'da', {'body_sha256': digest(body), 'terms': [item, item]},
                                     max_cards=1, min_cards=1)


class TopicsMigrationRegressionTests(unittest.TestCase):
    def test_all_topics_have_valid_saved_positions_and_one_marker_per_card(self):
        root = Path(__file__).resolve().parents[1]
        topics = json.loads((root / 'topics' / 'topics.json').read_text(encoding='utf-8'))['topics']
        editorial = json.loads((root / 'topics' / 'vocabulary.json').read_text(encoding='utf-8'))
        self.assertEqual(len(topics), 3)
        for topic in topics:
            self.assertIn(topic['slug'], editorial['topics'])
            for level, field in (('da', 'html'), ('ib', 'html7')):
                source = topic[field]
                card_heading = re.search(
                    r'<h[1-6]>(?:Words to remember|Word cards)</h[1-6]>', source, re.I
                )
                question_heading = re.search(
                    r'<h[1-6]>(?:Detective questions|Sky-show questions|Check your understanding)</h[1-6]>',
                    source, re.I
                )
                self.assertIsNotNone(card_heading, topic['slug'])
                self.assertIsNotNone(question_heading, topic['slug'])
                body = source[:card_heading.start()].rstrip()
                indexed_body, _ = build_topic_html_index(body)
                saved = editorial['topics'][topic['slug']][level]['body_sha256']
                self.assertEqual(
                    digest(indexed_body), saved,
                    f"{topic['slug']}/{level}: indexed body differs; first paragraphs="
                    f"{[p['text'][:180] for p in build_topic_html_index(body)[1][:8]]!r}"
                )
                _, terms, spans = validate_topic_editorial(
                    body, level, editorial['topics'][topic['slug']][level],
                    max_cards=8, min_cards=6
                )
                marked = render_topic_html(body, spans)
                self.assertEqual(marked.count('class="key-term"'), len(terms))
                self.assertEqual(len(terms), len(spans))
                for item in terms:
                    self.assertIn(item['surface_form'], body)
                self.assertGreaterEqual(len(terms), 6)
                self.assertLessEqual(len(terms), 8)

    def test_topics_build_emits_migrated_html_and_preserves_questions(self):
        import subprocess
        import sys

        root = Path(__file__).resolve().parents[1]
        subprocess.run(
            [sys.executable, 'scripts/build.py'],
            cwd=root, capture_output=True, text=True, check=True,
        )
        built = json.loads((root / 'topics.json').read_text(encoding='utf-8'))['topics']
        self.assertEqual(len(built), 3)
        for topic in built:
            for field in ('html', 'html7'):
                rendered = topic[field]
                self.assertIn('<dl class="topic-vocab">', rendered)
                self.assertEqual(rendered.count('class="key-term"'), rendered.count('<dt>'))
                self.assertIn('data-vocab-id="vocab-', rendered)
                self.assertTrue(
                    'Detective questions' in rendered
                    or 'Sky-show questions' in rendered
                    or 'Check your understanding' in rendered
                )
