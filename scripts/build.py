from pathlib import Path
from datetime import datetime
import json, re, shutil, hashlib
import mistune

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ROOT / 'editions'
OUT = ROOT / '_site'
OUT.mkdir(exist_ok=True)
markdown = mistune.create_markdown(plugins=['table'])


def annotate_story_vocabulary(article_md: str, source_name: str):
    """Build-time pilot: mark exact vocabulary occurrences in article prose.

    TERM CARD remains the source list during this migration stage. The browser
    no longer searches the rendered DOM; the build places the marker directly
    into the article HTML before publication.
    """
    term_section = re.search(r'^#### TERM CARD\\s*$([\\s\\S]*?)(?=^#### |\\Z)', article_md, re.M)
    if not term_section:
        return article_md, 0
    article_body = article_md[:term_section.start()]
    card_terms = re.findall(r'^\\*\\*(.+?)\\*\\*\\s*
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
            age7_word_count = len(re.findall(r"\b[\w'-]+\b", re.sub(r'[*_]', '', age7_article_md)))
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
            if age7_term_count != 3:
                raise ValueError(
                    f'{path.name}: story {sm.group(1)} 7-year-old version needs exactly 3 word cards'
                )

            question_section = re.search(
                r'^#### Questions\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M
            )
            question_count = len(re.findall(r'^\d+\.\s+', question_section.group(1), re.M)) if question_section else 0
            first_paragraph = re.split(r'\n\s*\n', age10_md, maxsplit=1)[0]
            teaser = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', first_paragraph)).strip()
            first_paragraph7 = re.split(r'\n\s*\n', age7_article_md, maxsplit=1)[0]
            teaser7 = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', first_paragraph7)).strip()
            # Vocabulary is marked at build time, before HTML rendering.
            # During migration, unmatched legacy cards are counted for follow-up.
            age10_marked_md, marked10 = annotate_story_vocabulary(age10_md, f'{path.name} story {sm.group(1)} / 10yo')
            age7_marked_md, marked7 = annotate_story_vocabulary(age7_md, f'{path.name} story {sm.group(1)} / 7yo')
            story_html = markdown(age10_marked_md)
            story_html7 = markdown(age7_marked_md)
            term_section = re.search(r'^#### TERM CARD\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M)
            term_count = len(re.findall(r'^\*\*(.+?)\*\*\s*$', term_section.group(1), re.M)) if term_section else 0
            stories.append({
                'number': int(sm.group(1)),
                'title': sm.group(2).strip(),
                'title7': title7,
                'teaser': teaser,
                'teaser7': teaser7,
                'termCount': term_count,
                'termCount7': age7_term_count,
                'markedTermCount': marked10,
                'markedTermCount7': marked7,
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
topics_payload = TOPICS_SOURCE.read_text(encoding='utf-8')
topics_data = json.loads(topics_payload)
if not isinstance(topics_data.get('topics'), list) or not topics_data['topics']:
    raise ValueError('topics/topics.json must contain a non-empty topics array')
for topic in topics_data['topics']:
    for field in ('slug', 'title', 'title7', 'teaser', 'teaser7', 'html', 'html7'):
        if not isinstance(topic.get(field), str) or not topic[field].strip():
            raise ValueError(f"Topic {topic.get('slug', '(unknown)')} is missing {field}")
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
topic_image_fingerprint = ''.join(
    path.relative_to(ROOT).as_posix() + ':' + hashlib.sha256(path.read_bytes()).hexdigest()
    for path in topic_image_files
)
stylesheet_fingerprint = ''.join(
    name + ':' + hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    for name in ('styles.css', 'topics.css')
)
build_id = hashlib.sha256((index + payload + topics_payload + stylesheet_fingerprint + topic_image_fingerprint + sw_source).encode('utf-8')).hexdigest()[:12]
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
, term_section.group(1), re.M)
    marked_count = 0
    for term in sorted(card_terms, key=len, reverse=True):
        words = [re.escape(word) for word in term.split()]
        pattern = re.compile(r'(?<![A-Za-z0-9])' + r'\\s+'.join(words) + r'(?![A-Za-z0-9])', re.I)
        # Match prose only: never headings, card definitions, questions or answers.
        prose_end = re.search(r'^#### (?:Questions|Answers|TERM CARD)\\s*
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
            age7_word_count = len(re.findall(r"\b[\w'-]+\b", re.sub(r'[*_]', '', age7_article_md)))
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
            if age7_term_count != 3:
                raise ValueError(
                    f'{path.name}: story {sm.group(1)} 7-year-old version needs exactly 3 word cards'
                )

            question_section = re.search(
                r'^#### Questions\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M
            )
            question_count = len(re.findall(r'^\d+\.\s+', question_section.group(1), re.M)) if question_section else 0
            first_paragraph = re.split(r'\n\s*\n', age10_md, maxsplit=1)[0]
            teaser = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', first_paragraph)).strip()
            first_paragraph7 = re.split(r'\n\s*\n', age7_article_md, maxsplit=1)[0]
            teaser7 = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', first_paragraph7)).strip()
            story_html = markdown(age10_md)
            story_html7 = markdown(age7_md)
            term_section = re.search(r'^#### TERM CARD\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M)
            term_count = len(re.findall(r'^\*\*(.+?)\*\*\s*$', term_section.group(1), re.M)) if term_section else 0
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
topics_payload = TOPICS_SOURCE.read_text(encoding='utf-8')
topics_data = json.loads(topics_payload)
if not isinstance(topics_data.get('topics'), list) or not topics_data['topics']:
    raise ValueError('topics/topics.json must contain a non-empty topics array')
for topic in topics_data['topics']:
    for field in ('slug', 'title', 'title7', 'teaser', 'teaser7', 'html', 'html7'):
        if not isinstance(topic.get(field), str) or not topic[field].strip():
            raise ValueError(f"Topic {topic.get('slug', '(unknown)')} is missing {field}")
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
topic_image_fingerprint = ''.join(
    path.relative_to(ROOT).as_posix() + ':' + hashlib.sha256(path.read_bytes()).hexdigest()
    for path in topic_image_files
)
stylesheet_fingerprint = ''.join(
    name + ':' + hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    for name in ('styles.css', 'topics.css')
)
build_id = hashlib.sha256((index + payload + topics_payload + stylesheet_fingerprint + topic_image_fingerprint + sw_source).encode('utf-8')).hexdigest()[:12]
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
, article_body, re.M)
        prose = article_body[:prose_end.start()] if prose_end else article_body
        match = pattern.search(prose)
        if not match:
            continue  # Legacy cards are migrated in subsequent batches.
        literal = match.group(0)
        marked = '<mark class="key-term" data-vocab-term="' + term.replace('&', '&amp;').replace('"', '&quot;') + '">' + literal + '</mark>'
        article_body = prose[:match.start()] + marked + prose[match.end():] + article_body[len(prose):]
        marked_count += 1
    return article_body + article_md[term_section.start():], marked_count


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
            age7_word_count = len(re.findall(r"\b[\w'-]+\b", re.sub(r'[*_]', '', age7_article_md)))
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
            if age7_term_count != 3:
                raise ValueError(
                    f'{path.name}: story {sm.group(1)} 7-year-old version needs exactly 3 word cards'
                )

            question_section = re.search(
                r'^#### Questions\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M
            )
            question_count = len(re.findall(r'^\d+\.\s+', question_section.group(1), re.M)) if question_section else 0
            first_paragraph = re.split(r'\n\s*\n', age10_md, maxsplit=1)[0]
            teaser = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', first_paragraph)).strip()
            first_paragraph7 = re.split(r'\n\s*\n', age7_article_md, maxsplit=1)[0]
            teaser7 = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', first_paragraph7)).strip()
            story_html = markdown(age10_md)
            story_html7 = markdown(age7_md)
            term_section = re.search(r'^#### TERM CARD\s*$([\s\S]*?)(?=^#### |\Z)', age10_md, re.M)
            term_count = len(re.findall(r'^\*\*(.+?)\*\*\s*$', term_section.group(1), re.M)) if term_section else 0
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
topics_payload = TOPICS_SOURCE.read_text(encoding='utf-8')
topics_data = json.loads(topics_payload)
if not isinstance(topics_data.get('topics'), list) or not topics_data['topics']:
    raise ValueError('topics/topics.json must contain a non-empty topics array')
for topic in topics_data['topics']:
    for field in ('slug', 'title', 'title7', 'teaser', 'teaser7', 'html', 'html7'):
        if not isinstance(topic.get(field), str) or not topic[field].strip():
            raise ValueError(f"Topic {topic.get('slug', '(unknown)')} is missing {field}")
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
topic_image_fingerprint = ''.join(
    path.relative_to(ROOT).as_posix() + ':' + hashlib.sha256(path.read_bytes()).hexdigest()
    for path in topic_image_files
)
stylesheet_fingerprint = ''.join(
    name + ':' + hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    for name in ('styles.css', 'topics.css')
)
build_id = hashlib.sha256((index + payload + topics_payload + stylesheet_fingerprint + topic_image_fingerprint + sw_source).encode('utf-8')).hexdigest()[:12]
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
