import unittest

import mistune

from content_rendering import render_marked_markdown, strip_key_term_markers


class ContentRenderingTests(unittest.TestCase):
    def test_strips_key_term_wrappers_and_keeps_the_term(self):
        source = 'A <mark class="key-term" data-vocab-id="vocab-1">El Niño</mark> event.'
        self.assertEqual(strip_key_term_markers(source), "A El Niño event.")

    def test_positional_mark_elements_survive_markdown_conversion(self):
        source = 'South Korea uses <mark class="key-term" data-vocab-id="vocab-1">AI models</mark> in its services.'
        rendered = render_marked_markdown(mistune.create_markdown(), source)
        self.assertIn('<mark class="key-term" data-vocab-id="vocab-1">AI models</mark>', rendered)
        safe = render_marked_markdown(mistune.create_markdown(), '<script>alert(1)</script>')
        self.assertIn('&lt;script&gt;', safe)
        ordinary_mark = render_marked_markdown(
            mistune.create_markdown(), '<mark class="other">not a key term</mark>'
        )
        self.assertIn('&lt;mark', ordinary_mark)
        self.assertIn('&lt;/mark&gt;', ordinary_mark)

    def test_does_not_strip_other_opening_html_tags(self):
        source = '<span class="note">Keep this</span> <mark class="key-term">Drought</mark>'
        self.assertEqual(
            strip_key_term_markers(source),
            '<span class="note">Keep this</span> Drought'
        )


if __name__ == "__main__":
    unittest.main()
