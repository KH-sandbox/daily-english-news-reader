from pathlib import Path
from datetime import datetime
import json, re, shutil, hashlib, html
import xml.etree.ElementTree as ET
import mistune
from content_rendering import render_marked_markdown, strip_key_term_markers
from vocabulary_pipeline import (
    VOCABULARY_PROFILES, validate_topic_editorial, render_topic_html,
)

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ROOT / 'editions'
OUT = ROOT / '_site'
OUT.mkdir(exist_ok=True)
markdown = mistune.create_markdown(plugins=['table'])


class TopicMediaPairValidator(__import__('html.parser', fromlist=['HTMLParser']).HTMLParser):
    """Validate explicit HTML-authored Topic illustration/paragraph relationships."""

    VOID_TAGS = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.pair = None
        self.figure_count = 0
        self.pair_count = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = set((attrs.get('class') or '').split())
        if tag == 'div' and 'topic-media-pair' in classes:
            if self.pair is not None:
                raise ValueError('Topic media pairs must not be nested.')
            self.pair = {
                'layout': attrs.get('data-layout'),
                'size': attrs.get('data-image-size'),
                'paragraphs': 0,
                'figures': 0,
                'depth': len(self.stack),
            }
            self.pair_count += 1
        elif tag == 'figure' and 'topic-figure' in classes:
            self.figure_count += 1
            if self.pair is None:
                raise ValueError('Every Topic illustration must have an authored topic-media-pair wrapper.')
            if len(self.stack) == self.pair['depth'] + 1:
                self.pair['figures'] += 1
        elif tag == 'p' and self.pair is not None and len(self.stack) == self.pair['depth'] + 1:
            self.pair['paragraphs'] += 1

        if tag not in self.VOID_TAGS:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.pair is not None and tag == 'div' and len(self.stack) == self.pair['depth'] + 1:
            pair = self.pair
            if pair['layout'] not in {'text-left', 'image-left', 'standalone'}:
                raise ValueError('Topic media pair has an unsupported data-layout.')
            if pair['size'] not in {'small', 'medium', 'large'}:
                raise ValueError('Topic media pair has an unsupported data-image-size.')
            expected_paragraphs = 0 if pair['layout'] == 'standalone' else 1
            if pair['figures'] != 1 or pair['paragraphs'] != expected_paragraphs:
                raise ValueError('Topic media pair must contain one illustration and exactly the paragraph required by its layout.')
            self.pair = None

        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index] == tag:
                del self.stack[index:]
                break


def validate_topic_media_pairs(source_html, slug, level):
    parser = TopicMediaPairValidator()
    parser.feed(source_html)
    parser.close()
    if parser.pair is not None:
        raise ValueError(f'Topic {slug}/{level} contains an unclosed media pair.')
    if parser.figure_count != parser.pair_count:
        raise ValueError(f'Topic {slug}/{level} has an unpaired illustration.')


def parse_edition(path: Path):
    source = path.read_text(encoding='utf-8')
    date_match = re.search(r'^\*\*(\d{1,2} [A-Za-z]+ \d{4})\*\*\s*$', source, re.M)
    if not date_match:
        raise ValueError(f'Missing bold edition date in {path.name}')
    date_label = date_match.group(1)
    date_obj = datetime.strptime(date_label, '%d %B %Y')
    section_matches = list(re.finditer(r'^## (SCIENCE & TECHNOLOGY|ECONOMY|WORLD)\s*$', source, re.M))
    sections = []
    for i, match in enumerate(section_matches):
        end = section_matches[i+1].start() if i+1 < len(section_matches) else len(source)
        chunk = source[match.end():end]
        story_matches = list(re.finditer(r'^### (\d+)\. (.+?)\s*$', chunk, re.M))
        stories = []
        for j, sm in enumerate(story_matches):
            story_end = story_matches[j+1].start() if j+1 < len(story_matches) else len(chunk)
            body_md = chunk[sm.end():story_end].strip()
            body_md = re.sub(r'\n-{8,}\s*$', '', body_md).strip()

            age7_match = re.search(
                r'^#### 7-YEAR-OLD VERSION\s*$([\s\S]*?)^#### 10-YEAR-OLD VERSION\s*$',
                body_md, re.M
            )
            if not age7_match:
                raise ValueError(f'{path.name}: story {sm.group(1)} is missing its 7-year-old version')
            age7_md = age7_match.group(1).strip()
            age10_md = body_md[age7_match.end():].strip()

            title7_match = re.match(r'<!-- title: (.+?) -->\s*', age7_md)
            title7 = title7_match.group(1).strip() if title7_match else sm.group(2).strip()
            if title7_match:
                age7_md = age7_md[title7_match.end():].strip()

            age7_article_md = re.split(r'^#### TERM CARD\s*$', age7_md, maxsplit=1, flags=re.M)[0].strip()
            # Inline HTML markers are presentation metadata, not reader-visible vocabulary.
            age7_count_text = re.sub(r'<[^>]+>', '', re.sub(r'[*_]', '', age7_article_md))
            age7_word_count = len(re.findall(r"\b[\w'-]+\b", age7_count_text))
            if not 75 <= age7_word_count <= 175:
                raise ValueError(
                    f'{path.name}: story {sm.group(1)} 7-year-old article has {age7_word_count} words; '
                    'expected 75–175'
                )
            age7_questions = re.search(
                r'^#### Questions\s*$([\s\S]*?)(?=^#### |\Z)', age7_md, re.M
            )
            age7_answers = re.search(
                r'^#### Answers\s*$([\s\S]*?)(?=^#### |\Z)', age7_md, re.M
            )
            age7_question_count = len(re.findall(r'^\d+\.\s+', age7_questions.group(1), re.M)) if age7_questions else 0
            age7_answer_count = len(re.findall(r'^\d+\.\s+', age7_answers.group(1), re.M)) if age7_answers else 0
            if age7_question_count not in (0, 2) or age7_answer_count != age7_question_count:
                raise ValueError(
                    f'{path.name}: story {sm.group(1)} Ib version must have either no quiz '
                    'or exactly 2 questions with 2 matching answers'
                )

            age7_term_section = re.search(
                r'^#### TERM CARD\s*$([\s\S]*?)(?=^#### |\Z)', age7_md, re.M
            )
            age7_term_count = len(re.findall(
                r'^\*\*(.+?)\*\*\s*$', age7_term_section.group(1), re.M
            )) if age7_term_section else 0
            if age7_term_count > VOCABULARY_PROFILES['news']['max_cards']:
                raise ValueError(
                    f'{path.name}: story {sm.group(1)} 7-year-old version may contain at most 3 word cards'
                )

            age10_article_md = re.split(r'^#### TERM CARD\s*$', age10_md, maxsplit=1, flags=re.M)[0].strip()
            question_section = re.search(
                r'^#### Questions\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M
            )
            question_count = len(re.findall(r'^\d+\.\s+', question_section.group(1), re.M)) if question_section else 0
            first_paragraph = re.split(r'\n\s*\n', age10_article_md, maxsplit=1)[0]
            teaser = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', strip_key_term_markers(first_paragraph))).strip()
            first_paragraph7 = re.split(r'\n\s*\n', age7_article_md, maxsplit=1)[0]
            teaser7 = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', strip_key_term_markers(first_paragraph7))).strip()
            # Preserve the positional <mark> elements emitted by vocabulary_pipeline.py.
            # Never strip them and reconstruct highlights by searching for card labels.
            story_html = render_marked_markdown(markdown, age10_md)
            story_html7 = render_marked_markdown(markdown, age7_md)
            term_section = re.search(r'^#### TERM CARD\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M)
            term_count = len(re.findall(r'^\*\*(.+?)\*\*\s*$', term_section.group(1), re.M)) if term_section else 0
            if term_count > VOCABULARY_PROFILES['news']['max_cards']:
                raise ValueError(
                    f'{path.name}: story {sm.group(1)} 10-year-old version may contain at most 3 word cards'
                )
            stories.append({
                'number': int(sm.group(1)),
                'title': sm.group(2).strip(),
                'title7': title7,
                'teaser': teaser,
                'teaser7': teaser7,
                'termCount': term_count,
                'termCount7': age7_term_count,
                'questionCount': question_count,
                'questionCount7': age7_question_count,
                'html': story_html,
                'html7': story_html7,
                'searchText': re.sub(r'<[^>]+>', ' ', story_html).lower(),
                'searchText7': re.sub(r'<[^>]+>', ' ', story_html7).lower(),
            })
        sections.append({'name': match.group(1), 'stories': stories})
    count = sum(len(s['stories']) for s in sections)
    if count != 10:
        raise ValueError(f'{path.name}: expected 10 stories, found {count}')

    expected_sections = [
        ('SCIENCE & TECHNOLOGY', 4),
        ('ECONOMY', 4),
        ('WORLD', 2),
    ]
    actual_sections = [(section['name'], len(section['stories'])) for section in sections]
    if actual_sections != expected_sections:
        raise ValueError(
            f'{path.name}: expected section layout {expected_sections}, '
            f'found {actual_sections}'
        )
    return {
        'slug': date_obj.strftime('%Y-%m-%d'),
        'date': date_label,
        'isoDate': date_obj.strftime('%Y-%m-%d'),
        'sections': sections,
        'storyCount': count,
    }


editions = [parse_edition(p) for p in sorted(EDITIONS.glob('*.md'), reverse=True)]
if not editions:
    raise SystemExit('No edition Markdown files found in editions/')
payload = json.dumps(editions, ensure_ascii=False)
(OUT / 'editions.json').write_text(payload, encoding='utf-8')
(ROOT / 'editions.json').write_text(payload, encoding='utf-8')

TOPICS_SOURCE = ROOT / 'topics' / 'topics.json'
TOPICS_EDITORIAL = ROOT / 'topics' / 'vocabulary.json'
topics_data = json.loads(TOPICS_SOURCE.read_text(encoding='utf-8'))
editorial_data = json.loads(TOPICS_EDITORIAL.read_text(encoding='utf-8'))
if not isinstance(topics_data.get('topics'), list) or not topics_data['topics']:
    raise ValueError('topics/topics.json must contain a non-empty topics array')
if editorial_data.get('schema_version') != 1 or not isinstance(editorial_data.get('topics'), dict):
    raise ValueError('topics/vocabulary.json must use schema_version 1 and contain a topics object')

topic_profile = VOCABULARY_PROFILES['topics']
for topic in topics_data['topics']:
    slug = topic.get('slug', '(unknown)')
    for field in ('slug', 'title', 'title7', 'teaser', 'teaser7', 'html', 'html7'):
        if not isinstance(topic.get(field), str) or not topic[field].strip():
            raise ValueError(f"Topic {slug} is missing {field}")
    topic_editorial = editorial_data['topics'].get(slug)
    if not isinstance(topic_editorial, dict):
        raise ValueError(f"Topic {slug} is missing saved vocabulary editorial data")

    for level, field in (('da', 'html'), ('ib', 'html7')):
        source_html = topic[field]
        card_heading = re.search(
            r'<h[1-6]>(?:Words to remember|Word cards)</h[1-6]>', source_html, re.I
        )
        question_heading = re.search(
            r'<h[1-6]>(?:Detective questions|Sky-show questions|Check your understanding)</h[1-6]>',
            source_html, re.I
        )
        if not card_heading or not question_heading or card_heading.start() >= question_heading.start():
            raise ValueError(f"Topic {slug}/{level} is missing ordered vocabulary and question sections")

        body_html = source_html[:card_heading.start()].rstrip()
        validate_topic_media_pairs(body_html, slug, level)
        questions_html = source_html[question_heading.start():].strip()
        _, terms, spans = validate_topic_editorial(
            body_html,
            level,
            topic_editorial.get(level),
            max_cards=topic_profile['max_cards'],
            min_cards=topic_profile['minimum_cards'],
        )
        marked_body = render_topic_html(body_html, spans)
        card_items = []
        for item in terms:
            card_items.append(
                f"<dt>{html.escape(item['term'])}</dt>"
                f"<dd>{html.escape(item['definition'])}</dd>"
            )
        vocabulary_html = (
            '<h2>Words to remember</h2><dl class="topic-vocab">'
            + ''.join(card_items)
            + '</dl>'
        )
        topic[field] = marked_body + '\n' + vocabulary_html + '\n' + questions_html

topics_payload = json.dumps(topics_data, ensure_ascii=False)
(OUT / 'topics.json').write_text(topics_payload, encoding='utf-8')
(ROOT / 'topics.json').write_text(topics_payload, encoding='utf-8')

template_path = ROOT / 'templates' / 'index.html'
index = template_path.read_text(encoding='utf-8')
(OUT / 'index.html').write_text(index, encoding='utf-8')
(ROOT / 'index.html').write_text(index, encoding='utf-8')

# Copy external stylesheets into the deployment directory.
for stylesheet in ('styles.css', 'topics.css'):
    shutil.copy2(ROOT / stylesheet, OUT / stylesheet)

PWA = ROOT / 'pwa'
for filename in ('manifest.webmanifest', 'apple-touch-icon.png'):
    shutil.copy2(PWA / filename, OUT / filename)

# Make every published app-shell change visible to the Service Worker update algorithm.
sw_source = (PWA / 'sw.js').read_text(encoding='utf-8')
topic_image_files = sorted(
    (path for path in (ROOT / 'images').glob('topic-*') if path.is_file()),
    key=lambda path: path.name,
)
topic_image_paths = [path.relative_to(ROOT).as_posix() for path in topic_image_files]
# Include every published image in the build fingerprint. News sprites are
# fetched lazily (not precached), but changing one must still rotate the
# Service Worker cache so an installed PWA cannot keep a stale image.
all_image_files = sorted(
    (path for path in (ROOT / 'images').glob('*') if path.is_file()),
    key=lambda path: path.name,
) if (ROOT / 'images').exists() else []
# Reject malformed SVG files during the build instead of silently deploying
# images that browsers cannot decode (for example, unescaped XML ampersands).
for image_path in all_image_files:
    if image_path.suffix.lower() == '.svg':
        ET.parse(image_path)
image_fingerprint = ''.join(
    path.relative_to(ROOT).as_posix() + ':' + hashlib.sha256(path.read_bytes()).hexdigest()
    for path in all_image_files
)
stylesheet_fingerprint = ''.join(
    name + ':' + hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    for name in ('styles.css', 'topics.css')
)
build_id = hashlib.sha256((index + payload + topics_payload + stylesheet_fingerprint + image_fingerprint + sw_source).encode('utf-8')).hexdigest()[:12]
if '__APP_BUILD_ID__' not in sw_source:
    raise ValueError('Missing Service Worker build ID placeholder')
sw_output = sw_source.replace('__APP_BUILD_ID__', build_id).replace(
    '__TOPIC_IMAGE_ASSETS__', json.dumps(topic_image_paths)
)
(OUT / 'sw.js').write_text(sw_output, encoding='utf-8')
(ROOT / 'sw.js').write_text(sw_output, encoding='utf-8')

shutil.copytree(PWA / 'icons', OUT / 'icons', dirs_exist_ok=True)

IMAGE_ASSETS = ROOT / 'images'
if IMAGE_ASSETS.exists():
    shutil.copytree(IMAGE_ASSETS, OUT / 'images', dirs_exist_ok=True)
