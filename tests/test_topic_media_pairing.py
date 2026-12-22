import json
from html.parser import HTMLParser
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PairStructureParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.pairs = []
        self.figures = 0
        self.visible_figures = 0
        self.unwrapped_figures = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set((attrs.get('class') or '').split())
        if tag == 'div' and 'topic-media-pair' in classes:
            self.pairs.append({
                'layout': attrs.get('data-layout'),
                'size': attrs.get('data-image-size'),
                'hidden': attrs.get('data-image-hidden') == 'true',
                'paragraphs': 0,
                'figures': 0,
                'children': [],
                'depth': len(self.stack),
            })
        elif tag == 'figure' and 'topic-figure' in classes:
            self.figures += 1
            pair = next((p for p in reversed(self.pairs) if len(self.stack) == p['depth'] + 1), None)
            if pair is None:
                self.unwrapped_figures += 1
            else:
                pair['figures'] += 1
                pair['children'].append('figure')
                if not pair['hidden']:
                    self.visible_figures += 1
        elif tag == 'p':
            pair = next((p for p in reversed(self.pairs) if len(self.stack) == p['depth'] + 1), None)
            if pair is not None:
                pair['paragraphs'] += 1
                pair['children'].append('p')
        if tag not in {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index] == tag:
                del self.stack[index:]
                break


class TopicMediaPairingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.topics = json.loads((ROOT / 'topics/topics.json').read_text(encoding='utf-8'))['topics']
        cls.template = (ROOT / 'templates/index.html').read_text(encoding='utf-8')
        cls.css = (ROOT / 'topics.css').read_text(encoding='utf-8')
        cls.shared_css = (ROOT / 'styles.css').read_text(encoding='utf-8')

    def test_all_topic_sprite_assets_exist(self):
        for topic in self.topics:
            sprite = topic.get('sprite')
            self.assertTrue(sprite, f"{topic['slug']} has no sprite path")
            self.assertTrue((ROOT / sprite).is_file(), f"{topic['slug']} sprite asset is missing: {sprite}")

    def test_every_topic_variant_has_explicit_valid_figure_pairs(self):
        total_figures = 0
        for topic in self.topics:
            for field in ('html', 'html7'):
                parser = PairStructureParser()
                parser.feed(topic[field])
                parser.close()
                total_figures += parser.visible_figures
                self.assertGreater(parser.figures, 0, f"{topic['slug']}/{field} has no figures")
                self.assertEqual(parser.unwrapped_figures, 0, f"{topic['slug']}/{field} has an unwrapped figure")
                for pair in parser.pairs:
                    self.assertIn(pair['layout'], {'text-left', 'image-left', 'standalone'})
                    self.assertIn(pair['size'], {'small', 'medium', 'large'})
                    self.assertEqual(pair['figures'], 1)
                    self.assertEqual(pair['paragraphs'], 0 if pair['layout'] == 'standalone' else 1)
        self.assertEqual(total_figures, 18)
        expected_per_variant = {
            'how-does-chatgpt-work': 2,
            'how-does-a-firework-make-a-flower': 3,
            'generative-ai-helpful-tool': 4,
        }
        for topic in self.topics:
            for field in ('html', 'html7'):
                parser = PairStructureParser()
                parser.feed(topic[field])
                parser.close()
                self.assertEqual(parser.visible_figures, expected_per_variant[topic['slug']], f"{topic['slug']}/{field}")
                self.assertTrue(all(pair['hidden'] or pair['layout'] in {'text-left', 'standalone'} for pair in parser.pairs))

    def test_runtime_does_not_infer_or_move_figure_pairs(self):
        start = self.template.index('function enhanceTopicStory(')
        end = self.template.index('\n  function renderTopics(', start)
        enhancement = self.template[start:end]
        self.assertIn("pair.classList.contains('topic-media-pair')", enhancement)
        self.assertNotIn('figure.nextElementSibling', enhancement)
        self.assertNotIn('figure.previousElementSibling', enhancement)
        self.assertNotIn('row.append(figure, paragraph)', enhancement)
        self.assertNotIn('row.append(paragraph, figure)', enhancement)

    def test_topics_list_opens_without_decorative_hero(self):
        start = self.template.index('function renderTopics(')
        end = self.template.index('\n  function setContentMode(', start)
        renderer = self.template[start:end]
        self.assertIn('Explore Topics', renderer)
        self.assertIn('class="topic-list"', renderer)
        self.assertNotIn('topics-hero', renderer)
        self.assertNotIn('Big questions.', renderer)
        self.assertNotIn('topic-update-button', renderer)


    def test_header_separates_shared_controls_from_news_archive(self):
        header = self.template.split('<header class="masthead">', 1)[1].split('</header>', 1)[0]
        self.assertIn('class="masthead-primary"', header)
        self.assertIn('class="masthead-secondary"', header)
        self.assertIn('data-content-mode="news"', header)
        self.assertIn('data-content-mode="topics"', header)
        self.assertIn('id="archive-picker"', header)
        self.assertIn('id="reading-style-label"', header)
        self.assertIn('id="reading-count"', header)
        self.assertIn("classList.toggle('is-topics',activeMode==='topics')", self.template)
        self.assertLess(header.index('class="content-mode-switch"'), header.index('class="masthead-actions"'))
        self.assertLess(header.index('id="reading-style-label"'), header.index('id="archive-picker"'))
        self.assertLess(header.index('id="reading-style-label"'), header.index('id="reading-count"'))

    def test_header_layout_has_tablet_and_mobile_breakpoints(self):
        self.assertIn('.masthead-primary', self.shared_css)
        self.assertIn('.masthead-secondary', self.shared_css)
        self.assertIn('@media (max-width: 820px)', self.shared_css)
        self.assertIn('@media (max-width: 620px)', self.shared_css)
        self.assertIn('grid-template-areas: "level archive" "progress progress"', self.shared_css)


    def test_topic_media_uses_a_bounded_editorial_grid(self):
        self.assertIn('grid-template-columns: minmax(0, 1fr) var(--topic-figure-track);', self.css)
        self.assertIn('--topic-figure-track: clamp(132px, 30%, 220px);', self.css)
        self.assertIn('.topic-media-pair[data-layout="image-left"]', self.css)
        self.assertIn('.topic-media-pair[data-layout="standalone"]', self.css)
        self.assertIn('@media (max-width: 600px)', self.css)
        self.assertNotIn('float:', self.css)
        self.assertNotIn('min-width: 190px', self.css)
        self.assertNotIn('min-width: 160px', self.css)
        self.assertNotIn('width: min(100%, 180px);\\n        max-width: 180px;', self.css)
        for topic in self.topics:
            for field in ('html', 'html7'):
                parser = PairStructureParser()
                parser.feed(topic[field])
                parser.close()
                self.assertTrue(all(pair['hidden'] or pair['layout'] in {'text-left', 'standalone'} for pair in parser.pairs))
                for pair in parser.pairs:
                    if not pair['hidden'] and pair['layout'] == 'text-left':
                        self.assertEqual(pair['children'], ['figure', 'p'], f"{topic['slug']}/{field} figure/pair markup changed")
                    elif not pair['hidden'] and pair['layout'] == 'standalone':
                        self.assertEqual(pair['children'], ['figure'], f"{topic['slug']}/{field} standalone figure must not create an empty text column")

    def test_stylesheets_have_no_known_cascade_contradictions(self):
        self.assertNotIn('min-width: 190px', self.css)
        self.assertNotIn('min-width: 160px', self.css)
        self.assertNotIn('float: right', self.css)
        self.assertNotIn('flow-root', self.css)
        self.assertEqual(self.shared_css.count('.level-row { grid-area: level; }'), 1)
        self.assertNotIn('float: left', self.css)
        self.assertEqual(self.css.count('@media (max-width: 600px)'), 1)
        self.assertNotIn('.mode-option{', self.shared_css)
        self.assertNotIn('.level-row { grid-area: level; }\\n      .archive-picker { grid-area: archive; }\\n      .level-row { grid-area: level; }', self.shared_css)

    def test_layout_variants_are_shared_and_responsive(self):
        self.assertIn('.topic-media-pair > figure', self.css)
        self.assertIn('.topic-media-pair[data-layout="image-left"]', self.css)
        self.assertIn('.topic-media-pair[data-image-hidden="true"][data-layout="standalone"] { display: none; }', self.css)
        self.assertIn('@media (max-width: 720px)', self.css)
        self.assertNotIn('.topic-figure-row', self.css)


if __name__ == '__main__':
    unittest.main()
