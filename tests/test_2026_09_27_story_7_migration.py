import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class September27Story7MigrationTests(unittest.TestCase):
    def test_story_7_prepare_render_and_published_output_match(self):
        root = Path(__file__).resolve().parents[1]
        fixture = root / "tests" / "fixtures" / "malaysian-palm-oil-story.md"
        editorial_file = root / "tests" / "fixtures" / "malaysian-palm-oil-editorial.json"
        edition_file = root / "editions" / "2026-09-27.md"
        original_fixture = fixture.read_text(encoding="utf-8")
        editorial = json.loads(editorial_file.read_text(encoding="utf-8"))

        with tempfile.TemporaryDirectory() as temp:
            prepared = Path(temp) / "story.index.json"
            rendered = Path(temp) / "story.processed.md"
            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "prepare",
                 "--article", str(fixture), "--output", str(prepared)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            index = json.loads(prepared.read_text(encoding="utf-8"))
            for level in ("ib", "da"):
                version = index["versions"][level]
                authored = editorial["versions"][level]
                self.assertEqual(version["body_sha256"], authored["body_sha256"])
                body = version["body"]
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    start = words[term["start_word_index"]]["start"]
                    end = words[term["end_word_index"]]["end"]
                    self.assertEqual(body[start:end], term["surface_form"])
                    self.assertEqual(
                        (paragraph["id"], term["start_word_index"], term["end_word_index"]),
                        next(
                            (
                                (p["id"], ix, ix + len(term["surface_form"].split()) - 1)
                                for p in version["paragraphs"]
                                for ix in range(len(p["words"]) - len(term["surface_form"].split()) + 1)
                                if " ".join(
                                    w["text"] for w in p["words"][ix:ix + len(term["surface_form"].split())]
                                ).casefold() == term["surface_form"].casefold()
                            ),
                            None,
                        ),
                        f"{level}: {term['term']} is not anchored to its first exact occurrence",
                    )

            subprocess.run(
                [sys.executable, "scripts/vocabulary_pipeline.py", "render-article",
                 "--article", str(fixture), "--editorial", str(editorial_file),
                 "--output", str(rendered)],
                cwd=root, capture_output=True, text=True, check=True,
            )
            result = rendered.read_text(encoding="utf-8")
            edition = edition_file.read_text(encoding="utf-8")
            start = edition.index("### 7. Malaysian Palm Oil Prices Fall to a Seven-Week Low")
            end = edition.index("\n------------------------------------------------------------------------", start)
            published = edition[start:end].strip()
            self.assertEqual(published, result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### TERM CARD"), 2)
            self.assertEqual(result.count("#### Questions"), 1)
            self.assertEqual(result.count("#### Answers"), 1)
            self.assertIn("4,673 ringgit", result)
            self.assertIn("2.07%", result)
            self.assertIn("3 August", result)
            self.assertIn("3.1 million metric tons", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original_fixture)


if __name__ == "__main__":
    unittest.main()
