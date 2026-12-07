from pathlib import Path
from datetime import datetime
import json, re, html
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
            teaser = re.sub(r'\s+', ' ', re.sub(r'[*`#]', '', first_paragraph)).strip()
            story_html = markdown(body_md)
            stories.append({
                'number': int(sm.group(1)),
                'title': sm.group(2).strip(),
                'teaser': teaser,
                'html': story_html,
                'searchText': re.sub(r'<[^>]+>', ' ', story_html).lower(),
            })
        sections.append({'name': match.group(1), 'stories': stories})
    count = sum(len(s['stories']) for s in sections)
    if count != 10:
        raise ValueError(f'{path.name}: expected 10 stories, found {count}')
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

# Generate the same entry page in the repository root for direct static hosting.
index = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <meta name="googlebot" content="noindex, nofollow">
  <meta name="description" content="A clear, carefully explained daily news reader for young English readers.">
  <meta name="theme-color" content="#f5f4ef">
  <title>Daily English News Reader</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap" rel="stylesheet">
  <style>
    :root{--paper:#f5f4ef;--ink:#172b2a;--muted:#65716d;--line:#dcded6;--green:#1f6256;--mint:#e4eee8;--orange:#d36d4e;--white:#fffefa;--shadow:0 12px 36px rgba(24,45,39,.07)}
    *{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font-family:'DM Sans',sans-serif;line-height:1.65}a{color:var(--green);text-decoration-thickness:1px;text-underline-offset:3px}button,select,input{font:inherit}.shell{width:min(1120px,calc(100% - 40px));margin:auto}.topline{border-bottom:1px solid var(--line);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}.topline .shell{height:42px;display:flex;align-items:center;justify-content:space-between}.masthead{padding:45px 0 34px;border-bottom:1px solid var(--line)}.brandline{display:flex;align-items:center;gap:13px}.mark{width:42px;height:42px;border-radius:13px;background:var(--green);color:#fff;display:grid;place-items:center;font-family:Newsreader,serif;font-size:25px}.brand{font-size:12px;font-weight:700;letter-spacing:.15em;text-transform:uppercase}.hero{display:grid;grid-template-columns:1.2fr .8fr;gap:40px;align-items:end;padding-top:35px}.eyebrow{font-size:11px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--orange)}h1,h2,h3{font-family:Newsreader,Georgia,serif;font-weight:500;line-height:1.08}h1{font-size:clamp(42px,6vw,70px);letter-spacing:-.035em;margin:12px 0 16px;max-width:680px}.hero-copy{font-size:16px;color:var(--muted);max-width:540px;margin:0}.edition-panel{border-left:1px solid var(--line);padding:5px 0 5px 28px}.edition-panel label{display:block;font-size:10px;text-transform:uppercase;letter-spacing:.15em;font-weight:700;color:var(--muted);margin-bottom:8px}.edition-panel select{width:100%;background:var(--white);border:1px solid var(--line);border-radius:10px;padding:12px;color:var(--ink)}.edition-meta{font-size:12px;color:var(--muted);margin-top:10px}.stats{display:flex;gap:10px;flex-wrap:wrap;margin-top:25px}.stat{border:1px solid var(--line);border-radius:999px;padding:7px 12px;font-size:11px;color:var(--muted);background:rgba(255,255,255,.35)}.stat b{color:var(--ink);margin-right:4px}.toolbar{padding:26px 0 22px;display:flex;gap:14px;align-items:center;justify-content:space-between;border-bottom:1px solid var(--line)}.search{position:relative;flex:1;max-width:390px}.search input{width:100%;border:1px solid var(--line);background:var(--white);border-radius:10px;padding:12px 14px 12px 40px;outline:none}.search input:focus{border-color:var(--green);box-shadow:0 0 0 3px rgba(31,98,86,.1)}.search:before{content:'⌕';position:absolute;left:14px;top:7px;font-size:23px;color:var(--muted)}.filters{display:flex;gap:7px;flex-wrap:wrap}.filter{border:1px solid var(--line);border-radius:999px;padding:8px 13px;background:transparent;color:var(--muted);font-size:11px;cursor:pointer}.filter[aria-pressed=true]{background:var(--green);border-color:var(--green);color:white}.section{padding:35px 0 8px}.section-head{display:flex;align-items:baseline;justify-content:space-between;margin-bottom:17px}.section-head h2{font-size:29px;margin:0}.section-head span{font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}.story-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.story{background:var(--white);border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:0 2px 9px rgba(24,45,39,.025);transition:box-shadow .2s,border-color .2s}.story[open]{grid-column:1/-1;box-shadow:var(--shadow);border-color:#b9c9bf}.story summary{list-style:none;cursor:pointer;padding:20px 21px;display:grid;grid-template-columns:38px 1fr auto;gap:14px;align-items:start}.story summary::-webkit-details-marker{display:none}.story summary:hover .story-title{color:var(--green)}.story-number{width:34px;height:34px;border-radius:10px;background:var(--mint);color:var(--green);display:grid;place-items:center;font-size:12px;font-weight:700}.story-title{font-family:Newsreader,Georgia,serif;font-size:23px;line-height:1.16;margin:0 0 7px;transition:color .2s}.story-teaser{font-size:12px;line-height:1.55;color:var(--muted);margin:0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.story-action{font-size:10px;text-transform:uppercase;letter-spacing:.1em;color:var(--green);white-space:nowrap;padding-top:7px}.story[open] .story-action{font-size:0}.story[open] .story-action:after{content:'Close';font-size:10px}.story-content{border-top:1px solid var(--line);padding:25px clamp(20px,5vw,58px) 34px;max-width:860px;margin:auto}.story-content p{font-family:Newsreader,Georgia,serif;font-size:18px;line-height:1.72;color:#273b37;margin:0 0 17px}.story-content h4{font-family:'DM Sans',sans-serif;font-size:10px;letter-spacing:.16em;text-transform:uppercase;color:var(--orange);margin:30px 0 12px}.story-content ul,.story-content ol{padding-left:22px;margin:8px 0 18px}.story-content li{padding-left:4px;margin:7px 0;color:#344541}.story-content li p{font-family:'DM Sans',sans-serif;font-size:14px;line-height:1.6;margin:0}.story-content strong{font-weight:700}.story-content em{font-style:italic}.story-content h4+ul{background:#f0f4ef;border:1px solid #dce7df;border-radius:12px;padding:16px 22px 16px 38px}.story-content h4+ul li{font-size:13px}.story-content h4+ol{background:#f8f1e9;border:1px solid #eddfd1;border-radius:12px;padding:16px 22px 16px 38px}.story-content h4+ol li{font-size:13px}.story-content h4+ul a{overflow-wrap:anywhere}.story-content a{font-family:'DM Sans',sans-serif;font-size:13px}.empty{display:none;padding:50px;text-align:center;color:var(--muted);background:var(--white);border:1px dashed var(--line);border-radius:14px}.footer{margin-top:55px;border-top:1px solid var(--line);padding:25px 0 45px;color:var(--muted);font-size:11px;display:flex;justify-content:space-between;gap:20px}.footer strong{color:var(--ink)}.noscript{padding:20px;background:#fff1e9;color:#813d27}
    @media(max-width:720px){.shell{width:min(100% - 28px,600px)}.topline .shell{height:36px}.masthead{padding:30px 0 24px}.hero{grid-template-columns:1fr;gap:25px;padding-top:25px}.edition-panel{border-left:0;border-top:1px solid var(--line);padding:17px 0 0}.toolbar{align-items:stretch;flex-direction:column}.search{max-width:none}.filters{gap:6px}.filter{flex:1;padding:8px 7px}.story-grid{grid-template-columns:1fr}.story[open]{grid-column:auto}.story summary{padding:17px 15px;grid-template-columns:34px 1fr;gap:11px}.story-action{grid-column:2;padding-top:0}.story-title{font-size:21px}.story-content{padding:22px 18px 28px}.story-content p{font-size:17px}.footer{flex-direction:column}}
    @media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
  </style>
</head>
<body>
  <div class="topline"><div class="shell"><span>Independent learning edition</span><span>Read · Learn · Understand</span></div></div>
  <header class="masthead"><div class="shell">
    <div class="brandline"><div class="mark">N</div><div class="brand">Daily English<br>News Reader</div></div>
    <div class="hero">
      <div><div class="eyebrow">The world, in clear English</div><h1>Understand the news.<br>One story at a time.</h1><p class="hero-copy">Ten carefully selected stories, explained in clear English for young readers. Explore the facts, learn useful words and check what you understood.</p><div class="stats" id="stats"></div></div>
      <div class="edition-panel"><label for="edition-select">Choose an edition</label><select id="edition-select" aria-label="Choose a news edition"></select><div class="edition-meta" id="edition-meta"></div></div>
    </div>
  </div></header>
  <main class="shell">
    <div class="toolbar"><div class="search"><input id="search" type="search" placeholder="Search stories or topics…" aria-label="Search stories"></div><div class="filters" role="group" aria-label="Filter by category"><button class="filter" data-filter="ALL" aria-pressed="true">All stories</button><button class="filter" data-filter="SCIENCE & TECHNOLOGY" aria-pressed="false">Science & Tech</button><button class="filter" data-filter="ECONOMY" aria-pressed="false">Economy</button><button class="filter" data-filter="WORLD" aria-pressed="false">World</button></div></div>
    <div id="edition-content" aria-live="polite"></div><div class="empty" id="empty">No stories match your search. Try another word or category.</div>
  </main>
  <footer class="shell footer"><div><strong>Daily English News Reader</strong><br>Clear explanations. Reliable sources. Curious minds.</div><div>For learning and discussion · Sources are credited in each story</div></footer>
  <noscript><div class="shell noscript">Please enable JavaScript to read this edition.</div></noscript>
<script>
(async function(){
  const select=document.getElementById('edition-select'), content=document.getElementById('edition-content'), search=document.getElementById('search'), empty=document.getElementById('empty'), stats=document.getElementById('stats'), meta=document.getElementById('edition-meta');
  let editions=[]; let activeFilter='ALL'; let activeEdition=null;
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function renderEdition(ed){
    activeEdition=ed; select.value=ed.slug; meta.textContent=ed.storyCount+' stories · '+ed.sections.length+' sections';
    const counts=Object.fromEntries(ed.sections.map(s=>[s.name,s.stories.length]));
    stats.innerHTML=`<span class="stat"><b>${ed.storyCount}</b> stories</span><span class="stat"><b>${counts['SCIENCE & TECHNOLOGY']||0}</b> science & technology</span><span class="stat"><b>${counts.ECONOMY||0}</b> economy</span><span class="stat"><b>${counts.WORLD||0}</b> world</span>`;
    content.innerHTML=ed.sections.map(section=>`<section class="section" data-section="${esc(section.name)}"><div class="section-head"><h2>${esc(section.name==='SCIENCE & TECHNOLOGY'?'Science & Technology':section.name[0]+section.name.slice(1).toLowerCase())}</h2><span>${section.stories.length} stories</span></div><div class="story-grid">${section.stories.map(story=>`<details class="story" data-category="${esc(section.name)}" data-search="${esc((story.title+' '+story.teaser+' '+story.searchText).toLowerCase())}"><summary><div class="story-number">${String(story.number).padStart(2,'0')}</div><div><h3 class="story-title">${esc(story.title)}</h3><p class="story-teaser">${esc(story.teaser)}</p></div><span class="story-action">Read story ↓</span></summary><div class="story-content">${story.html}</div></details>`).join('')}</div></section>`).join('');
    applyFilters();
  }
  function applyFilters(){
    const q=search.value.trim().toLowerCase(); let visible=0;
    content.querySelectorAll('.story').forEach(card=>{const show=(activeFilter==='ALL'||card.dataset.category===activeFilter)&&(!q||card.dataset.search.includes(q));card.hidden=!show;if(show)visible++;});
    content.querySelectorAll('.section').forEach(section=>{section.hidden=!Array.from(section.querySelectorAll('.story')).some(c=>!c.hidden)});
    empty.style.display=visible?'none':'block';
  }
  document.querySelectorAll('.filter').forEach(btn=>btn.addEventListener('click',()=>{activeFilter=btn.dataset.filter;document.querySelectorAll('.filter').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));applyFilters()}));
  search.addEventListener('input',applyFilters);
  select.addEventListener('change',()=>{const ed=editions.find(x=>x.slug===select.value);if(ed)renderEdition(ed);});
  try{const res=await fetch('editions.json');if(!res.ok)throw new Error('Could not load editions');editions=await res.json();select.innerHTML=editions.map(ed=>`<option value="${esc(ed.slug)}">${esc(ed.date)}</option>`).join('');renderEdition(editions[0]);}
  catch(e){content.innerHTML='<p class="noscript">The edition could not be loaded. Please refresh the page.</p>';}
})();
</script>
</body>
</html>'''
(OUT / 'index.html').write_text(index, encoding='utf-8')
# Root index is convenient for a direct preview and static hosting from repository root.
(ROOT / 'index.html').write_text(index, encoding='utf-8')
