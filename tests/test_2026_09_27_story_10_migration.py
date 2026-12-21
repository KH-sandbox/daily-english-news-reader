import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class September27Story10MigrationTests(unittest.TestCase):
    def test_story_10_prepare_render_and_published_output_match(self):
        root = Path(__file__).resolve().parents[1]
        fixture = root / "tests" / "fixtures" / "northeast-noreaster-story.md"
        editorial_file = root / "tests" / "fixtures" / "northeast-noreaster-editorial.json"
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
                for term in authored["terms"]:
                    paragraph = version["paragraphs"][int(term["paragraph_id"][1:]) - 1]
                    words = paragraph["words"]
                    start = words[term["start_word_index"]]["start"]
                    end = words[term["end_word_index"]]["end"]
                    self.assertEqual(version["body"][start:end], term["surface_form"])
                    exact_words = term["surface_form"].split()
                    first = None
                    for p in version["paragraphs"]:
                        for offset in range(len(p["words"]) - len(exact_words) + 1):
                            candidate = p["words"][offset:offset + len(exact_words)]
                            if [w["text"].casefold() for w in candidate] == [w.casefold() for w in exact_words]:
                                first = (p["id"], offset, offset + len(exact_words) - 1)
                                break
                        if first:
                            break
                    self.assertEqual(
                        first,
                        (paragraph["id"], term["start_word_index"], term["end_word_index"]),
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
            start = edition.index("### 10. A Powerful Coastal Storm Hits the U.S. Northeast")
            end = edition.find("\n------------------------------------------------------------------------", start)
            if end < 0:
                end = len(edition)
            published = edition[start:end].strip()
            self.assertEqual(published, result.strip())
            self.assertEqual(result.count('class="key-term"'), 6)
            self.assertEqual(result.count("#### Source"), 2)
            self.assertEqual(result.count("#### TERM CARD"), 2)
            self.assertEqual(result.count("#### Questions"), 1)
            self.assertEqual(result.count("#### Answers"), 1)
            self.assertIn("445 flights", result)
            self.assertIn("73,000", result)
            self.assertIn("coastal flooding", result)
            self.assertEqual(fixture.read_text(encoding="utf-8"), original_fixture)


if __name__ == "__main__":
    unittest.main()
