import unittest

import mistune

from content_rendering import extract_key_term_markers, render_marked_markdown, strip_key_term_markers


class ContentRenderingTests(unittest.TestCase):
    def test_strips_key_term_wrappers_and_keeps_the_term(self):
        source = 'A <mark class="key-term" data-vocab-id="vocab-1">El Niño</mark> event.'
        self.assertEqual(strip_key_term_markers(source), "A El Niño event.")

    def test_extracts_exact_surface_forms_and_decodes_apostrophe(self):
        source = 'The <mark class="key-term" data-vocab-id="vocab-1">Purchasing Managers&#x27; Index</mark> rose.'
        self.assertEqual(extract_key_term_markers(source), ["Purchasing Managers' Index"])
        self.assertEqual(strip_key_term_markers(source), "The Purchasing Managers' Index rose.")

    def test_decodes_other_escaped_characters_inside_marker(self):
        source = 'A <mark class="key-term">AT&amp;T</mark> report.'
        self.assertEqual(extract_key_term_markers(source), ["AT&T"])
        self.assertEqual(strip_key_term_markers(source), "A AT&T report.")

    def test_positional_mark_elements_survive_markdown_conversion(self):
        source = 'South Korea uses <mark class="key-term" data-vocab-id="vocab-1">AI models</mark> in its services.'
        rendered = render_marked_markdown(mistune.create_markdown(), source)
        self.assertIn('<mark class="key-term" data-vocab-id="vocab-1">AI models</mark>', rendered)
        self.assertIn('&lt;script&gt;', render_marked_markdown(
            mistune.create_markdown(), '<script>alert(1)</script>'
        ))


    def test_news_story_renderer_never_searches_for_vocabulary_text(self):
        from pathlib import Path

        template = Path(__file__).resolve().parents[1] / "templates" / "index.html"
        source = template.read_text(encoding="utf-8")
        start = source.index("function enhanceStory(")
        end = source.index("return root.innerHTML;", start)
        news_renderer = source[start:end]
        self.assertNotIn("highlightTopicFirstOccurrence(", news_renderer)
        self.assertNotIn("highlightTopicVocabulary(", news_renderer)
        self.assertIn("News vocabulary marks are already anchored", news_renderer)

    def test_text_search_highlighter_is_explicitly_topic_only(self):
        from pathlib import Path

        template = Path(__file__).resolve().parents[1] / "templates" / "index.html"
        source = template.read_text(encoding="utf-8")
        self.assertIn("function highlightTopicFirstOccurrence", source)
        self.assertIn("function highlightTopicVocabulary", source)
        self.assertIn("highlightTopicVocabulary(root, terms, 'topic-vocab-highlight'", source)

    def test_does_not_strip_other_opening_html_tags(self):
        source = '<span class="note">Keep this</span> <mark class="key-term">Drought</mark>'
        self.assertEqual(
            strip_key_term_markers(source),
            '<span class="note">Keep this</span> Drought'
        )


if __name__ == "__main__":
    unittest.main()
