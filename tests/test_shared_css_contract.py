import unittest
from pathlib import Path


class SharedCssContractTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.css = (self.root / "styles.css").read_text(encoding="utf-8")
        self.template = (self.root / "templates" / "index.html").read_text(encoding="utf-8")

    def test_story_illustration_uses_one_shared_frame_ratio(self):
        self.assertIn(".story-illustration {", self.css)
        self.assertIn("aspect-ratio: 2.55;", self.css)
        self.assertIn(".story-illustration--sprite-5x2 { aspect-ratio: 1 / 1; background-size: 500% 200%; }", self.css)
        modifier = self.css.split(".story-illustration--sprite-5x2", 1)[1].split("}", 1)[0]
        self.assertIn("aspect-ratio: 1 / 1;", modifier)

    def test_sprite_layout_is_data_driven_and_not_edition_styled(self):
        self.assertIn("columns: 5, rows: 2", self.template)
        self.assertIn("story-illustration--sprite-5x2", self.template)
        self.assertNotIn("story-illustration-5x2", self.template)
        self.assertNotRegex(self.css, r"2026-\\d{2}-\\d{2}")

    def test_key_term_marker_has_one_shared_selector_without_important(self):
        self.assertIn(".story-copy mark.key-term {", self.css)
        self.assertNotIn(".topic-article .story-copy mark.key-term", self.css)
        marker_rule = self.css.split(".story-copy mark.key-term {", 1)[1].split("}", 1)[0]
        self.assertNotIn("!important", marker_rule)


if __name__ == "__main__":
    unittest.main()
