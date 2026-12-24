from pathlib import Path
import json
import re
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / "editions" / "2026-12-23.md"
SPRITE = ROOT / "images" / "news-2026-12-23.svg"
ANCHORS = ROOT / "editions" / "2026-12-23.anchors.json"
TEMPLATE = ROOT / "templates" / "index.html"


class December23EditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = EDITION.read_text(encoding="utf-8")

    def test_edition_has_ten_stories_in_4_4_2_categories(self):
        self.assertRegex(self.source, r"(?m)^\*\*23 December 2026\*\*$")
        self.assertEqual(len(re.findall(r"(?m)^### \d+\.", self.source)), 10)
        self.assertEqual(
            re.findall(r"(?m)^## (.+)$", self.source),
            ["SCIENCE & TECHNOLOGY", "ECONOMY", "WORLD"],
        )
        sections = re.split(r"(?m)^## (.+)$", self.source)
        self.assertEqual(len(re.findall(r"(?m)^### \d+\.", sections[2])), 4)
        self.assertEqual(len(re.findall(r"(?m)^### \d+\.", sections[4])), 4)
        self.assertEqual(len(re.findall(r"(?m)^### \d+\.", sections[6])), 2)

    def test_each_story_has_both_versions_sources_and_card_marker_parity(self):
        blocks = re.split(r"(?m)^### \d+\. ", self.source)[1:]
        self.assertEqual(len(blocks), 10)
        for number, block in enumerate(blocks, 1):
            ib, da = re.split(r"(?m)^#### 10-YEAR-OLD VERSION\s*$", block, maxsplit=1)
            self.assertEqual(len(re.findall(r"(?m)^#### Source$", ib)), 1, number)
            self.assertEqual(len(re.findall(r"(?m)^#### Source$", da)), 1, number)
            for version, expected_questions in ((ib, 2), (da, 3)):
                card = re.search(r"(?ms)^#### TERM CARD\s*\n(.*?)(?=^#### Questions$)", version)
                self.assertIsNotNone(card, number)
                card_count = len(re.findall(r"(?m)^\*\*.+\*\*$", card.group(1)))
                marker_count = len(re.findall(r'<mark class="key-term" data-vocab-id="vocab-\d+">', version))
                self.assertEqual(card_count, 3, (number, card_count))
                self.assertEqual(marker_count, card_count, (number, marker_count))
                questions = re.search(r"(?ms)^#### Questions\s*\n(.*?)(?=^#### Answers$)", version)
                self.assertIsNotNone(questions, number)
                self.assertEqual(len(re.findall(r"(?m)^\d+\. ", questions.group(1))), expected_questions, number)

    def test_every_marker_covers_the_exact_saved_surface_form(self):
        anchors = json.loads(ANCHORS.read_text(encoding="utf-8"))["stories"]
        blocks = re.split(r"(?m)^### \d+\. ", self.source)[1:]
        self.assertEqual(len(blocks), 10)
        for number, block in enumerate(blocks, 1):
            ib, da = re.split(r"(?m)^#### 10-YEAR-OLD VERSION\s*$", block, maxsplit=1)
            for level, version in (("ib", ib), ("da", da)):
                marker_pairs = re.findall(
                    r'<mark class="key-term" data-vocab-id="vocab-(\d+)">([^<]+)</mark>',
                    version,
                )
                expected = anchors[f"story_{number:02d}"][level]["terms"]
                self.assertEqual(len(marker_pairs), 3, (number, level))
                for marker_id, marker_text in marker_pairs:
                    term = expected[int(marker_id) - 1]
                    self.assertEqual(marker_text, term["surface_form"], (number, level, term["term"]))

    def test_sprite_is_valid_and_registered_for_this_edition(self):
        root = ET.parse(SPRITE).getroot()
        self.assertEqual(root.attrib.get("viewBox"), "0 0 1600 360")
        namespace = {"svg": "http://www.w3.org/2000/svg"}
        self.assertEqual(len(root.findall(".//svg:rect[@class='panel']", namespace)), 10)
        template = TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("'2026-12-23': { file: 'news-2026-12-23.svg', columns: 5, rows: 2 }", template)

    def test_all_sources_are_explicit_and_recent(self):
        self.assertEqual(len(re.findall(r"(?m)^- \*\*Article:\*\* \[.+\]\(https://", self.source)), 20)
        self.assertIn("**Published:** 23 December 2026", self.source)
        self.assertIn("**Published:** 22 December 2026", self.source)
        self.assertIn("**Published:** 18 December 2026", self.source)


if __name__ == "__main__":
    unittest.main()
