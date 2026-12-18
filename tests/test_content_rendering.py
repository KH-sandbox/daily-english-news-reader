import unittest

from content_rendering import extract_key_term_markers, strip_key_term_markers


class ContentRenderingTests(unittest.TestCase):
    def test_strips_key_term_wrappers_and_keeps_the_term(self):
        source = 'A <mark class="key-term" data-vocab-id="vocab-1">El Niño</mark> event.'
        self.assertEqual(strip_key_term_markers(source), "A El Niño event.")

    def test_extracts_exact_surface_forms_and_decodes_entities(self):\n        source = 'The <mark class=\"key-term\" data-vocab-id=\"vocab-1\">Purchasing Managers&amp;#x27; Index</mark> rose.'\n        self.assertEqual(extract_key_term_markers(source), [\"Purchasing Managers&#x27; Index\"])\n        self.assertEqual(strip_key_term_markers(source), \"The Purchasing Managers&#x27; Index rose.\")\n\n    def test_decodes_escaped_apostrophe_inside_key_term(self):\n        source = 'The <mark class=\"key-term\">Purchasing Managers&#x27; Index</mark> rose.'\n        self.assertEqual(extract_key_term_markers(source), [\"Purchasing Managers' Index\"])\n        self.assertEqual(strip_key_term_markers(source), \"The Purchasing Managers' Index rose.\")\n\n    def test_does_not_strip_other_opening_html_tags(self):
        source = '<span class="note">Keep this</span> <mark class="key-term">Drought</mark>'
        self.assertEqual(
            strip_key_term_markers(source),
            '<span class="note">Keep this</span> Drought'
        )


if __name__ == "__main__":
    unittest.main()
