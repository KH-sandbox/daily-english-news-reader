import unittest

import mistune

from content_rendering import render_marked_markdown, strip_key_term_markers


class ContentRenderingTests(unittest.TestCase):
    def setUp(self):
        self.renderer = mistune.create_markdown()

    def test_strips_key_term_wrappers_and_keeps_the_term(self):
        source = 'A <mark class="key-term" data-vocab-id="vocab-1">El Niño</mark> event.'
        self.assertEqual(strip_key_term_markers(source), "A El Niño event.")

    def test_restores_only_balanced_positional_key_term_tags(self):
        source = (
            'First <mark class="key-term" data-vocab-id="vocab-1">AI models</mark>; '
            'then <mark data-vocab-id="vocab-2" class="key-term">robotics</mark>.'
        )
        rendered = render_marked_markdown(self.renderer, source)
        self.assertIn(
            '<mark class="key-term" data-vocab-id="vocab-1">AI models</mark>',
            rendered,
        )
        self.assertIn(
            '<mark data-vocab-id="vocab-2" class="key-term">robotics</mark>',
            rendered,
        )

    def test_escapes_unrelated_mark_opening_and_closing_tags(self):
        source = '<mark class="other">not a key term</mark>'
        rendered = render_marked_markdown(self.renderer, source)
        self.assertIn('&lt;mark class="other"&gt;', rendered)
        self.assertIn('&lt;/mark&gt;', rendered)
        self.assertNotIn('<mark class="other">', rendered)

    def test_escapes_unmatched_closing_mark(self):
        rendered = render_marked_markdown(self.renderer, 'text </mark> after')
        self.assertIn('&lt;/mark&gt;', rendered)

    def test_rejects_unclosed_positional_marker(self):
        source = 'A <mark class="key-term">unfinished marker'
        with self.assertRaisesRegex(ValueError, "Unclosed positional key-term marker"):
            render_marked_markdown(self.renderer, source)

    def test_pairs_positional_marker_around_nested_unrelated_mark(self):
        source = (
            '<mark class="key-term">outer '
            '<mark class="other">inner</mark> text</mark>'
        )
        rendered = render_marked_markdown(self.renderer, source)
        self.assertIn('<mark class="key-term">', rendered)
        self.assertIn('</mark>', rendered)
        self.assertIn('&lt;mark class="other"&gt;', rendered)
        self.assertIn('&lt;/mark&gt;', rendered)
        self.assertNotIn('<mark class="other">', rendered)

    def test_unclosed_unrelated_mark_does_not_restore_any_raw_mark_tag(self):
        rendered = render_marked_markdown(
            self.renderer,
            '<mark class="other">ordinary raw HTML',
        )
        self.assertIn('&lt;mark class="other"&gt;', rendered)
        self.assertNotIn('<mark class="other">', rendered)

    def test_ordinary_raw_html_and_script_remain_escaped(self):
        source = '<span class="note">Keep this</span> <script>alert(1)</script>'
        rendered = render_marked_markdown(self.renderer, source)
        self.assertIn('&lt;span class="note"&gt;', rendered)
        self.assertIn('&lt;/span&gt;', rendered)
        self.assertIn('&lt;script&gt;', rendered)
        self.assertIn('&lt;/script&gt;', rendered)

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


if __name__ == "__main__":
    unittest.main()
