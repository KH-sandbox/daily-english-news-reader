import unittest

from content_rendering import strip_key_term_markers


class ContentRenderingTests(unittest.TestCase):
    def test_strips_key_term_wrappers_and_keeps_the_term(self):
        source = 'A <mark class="key-term" data-vocab-id="vocab-1">El Niño</mark> event.'
        self.assertEqual(strip_key_term_markers(source), "A El Niño event.")

    def test_does_not_strip_other_opening_html_tags(self):
        source = '<span class="note">Keep this</span> <mark class="key-term">Drought</mark>'
        self.assertEqual(
            strip_key_term_markers(source),
            '<span class="note">Keep this</span> Drought'
        )


if __name__ == "__main__":
    unittest.main()
