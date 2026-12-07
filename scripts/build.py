from pathlib import Path
from datetime import datetime
import json, re, html, shutil
import mistune

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ROOT / 'editions'
OUT = ROOT / '_site'
OUT.mkdir(exist_ok=True)
markdown = mistune.create_markdown(plugins=['table'])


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
            first_paragraph = re.split(r'\n\s*\n', body_md, maxsplit=1)[0]
            teaser = re.sub(r'\s+', ' ', re.sub(r'[*\x60#]', '', first_paragraph)).strip()
            story_html = markdown(body_md)
            term_section = re.search(r'^#### TERM CARD\s*$([\s\S]*?)(?=^#### |\Z)', body_md, re.M)
            term_count = len(re.findall(r'^\*\*(.+?)\*\*\s*$', term_section.group(1), re.M)) if term_section else 0
            stories.append({
                'number': int(sm.group(1)),
                'title': sm.group(2).strip(),
                'teaser': teaser,
                'termCount': term_count,
                'html': story_html,
                'searchText': re.sub(r'<[^>]+>', ' ', story_html).lower(),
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

# Use a standalone template so visual changes do not require editing the content parser.
template_path = ROOT / 'templates' / 'index.html'
index = template_path.read_text(encoding='utf-8')
(OUT / 'index.html').write_text(index, encoding='utf-8')
# Keep the repository root copy aligned for direct static hosting and local preview.
(ROOT / 'index.html').write_text(index, encoding='utf-8')

# Copy the PWA manifest, service worker and icons to the deployed site root.
PWA = ROOT / 'pwa'
for filename in ('manifest.webmanifest', 'sw.js', 'apple-touch-icon.png'):
    shutil.copy2(PWA / filename, OUT / filename)
shutil.copytree(PWA / 'icons', OUT / 'icons', dirs_exist_ok=True)

# Include article artwork sprites in the deployed static site.
IMAGE_ASSETS = ROOT / 'images'
if IMAGE_ASSETS.exists():
    shutil.copytree(IMAGE_ASSETS, OUT / 'images', dirs_exist_ok=True)
