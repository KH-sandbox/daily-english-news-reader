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
                'depth': len(self.stack),
            })
        elif tag == 'figure' and 'topic-figure' in classes:
            self.figures += 1
            pair = next((p for p in reversed(self.pairs) if len(self.stack) == p['depth'] + 1), None)
            if pair is None:
                self.unwrapped_figures += 1
            else:
                pair['figures'] += 1
                if not next((p for p in reversed(self.pairs) if len(self.stack) == p['depth'] + 1), {}).get('hidden', False):
                    self.visible_figures += 1
        elif tag == 'p':
            pair = next((p for p in reversed(self.pairs) if len(self.stack) == p['depth'] + 1), None)
            if pair is not None:
                pair['paragraphs'] += 1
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
        self.assertEqual(total_figures, 16)
        expected_per_variant = {
            'how-does-chatgpt-work': 2,
            'how-does-a-firework-make-a-flower': 2,
            'generative-ai-helpful-tool': 4,
        }
        for topic in self.topics:
            for field in ('html', 'html7'):
                parser = PairStructureParser()
                parser.feed(topic[field])
                parser.close()
                self.assertEqual(parser.visible_figures, expected_per_variant[topic['slug']], f"{topic['slug']}/{field}")
                self.assertTrue(all(pair['hidden'] or pair['layout'] == 'text-left' for pair in parser.pairs))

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


    def test_topic_media_uses_full_width_prose_and_separate_figure_rows(self):
        media_rules = self.css.split('/* Topic vocabulary cards */', 1)[0]
        self.assertIn('display: flow-root;', media_rules)
        self.assertIn('.topic-media-pair > p {', media_rules)
        self.assertIn('width: 100%;', media_rules)
        self.assertIn('.topic-media-pair[data-layout="text-left"] > figure { margin-left: auto;', media_rules)
        self.assertIn('max-width', media_rules) if 'max-width' in media_rules else self.assertIn('--topic-figure-max', media_rules)
        self.assertNotIn('grid-template-columns: minmax(0,1fr) minmax(', media_rules)
        self.assertNotIn('grid-column: 2', media_rules)
        self.assertIn('@media (max-width:720px)', self.css)
        self.assertIn('.topic-figure { width: min(94%, var(--topic-figure-max, 400px))', self.css)
        for topic in self.topics:
            for field in ('html', 'html7'):
                parser = PairStructureParser()
                parser.feed(topic[field])
                parser.close()
                self.assertTrue(all(pair['hidden'] or pair['layout'] == 'text-left' for pair in parser.pairs))

    def test_layout_variants_are_shared_and_responsive(self):
        self.assertIn('.topic-media-pair[data-layout="text-left"]', self.css)
        self.assertIn('.topic-media-pair[data-layout="image-left"]', self.css)
        self.assertIn('.topic-media-pair[data-image-hidden="true"][data-layout="standalone"] { display: none; }', self.css)
        self.assertIn('@media (max-width:720px)', self.css)
        self.assertNotIn('.topic-figure-row', self.css)


if __name__ == '__main__':
    unittest.main()
