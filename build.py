import json, re, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def links(text):
    return re.findall(r'url([^]+)(https?://[^]+)', text)

def clean(text):
    text = re.sub(r'```svg[\s\S]*?```', '', text)
    text = re.sub(r'[\s\S]*?', '', text)
    text = re.sub(r'\*\*|^#{1,6} |^---$', '', text, flags=re.M)
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def build():
    events = json.loads((ROOT / 'events.json').read_text(encoding='utf-8'))
    # Stable event IDs keep repeated updates idempotent; different events may share a news index URL.
    unique = {e['id']: e for e in events}
    events = sorted(unique.values(), key=lambda e: (e['date'], e['id']), reverse=True)
    sections, nav = [], []
    for date in sorted({e['date'] for e in events}, reverse=True):
        nav.append(f'<a href="#d{date}">{date[5:].replace("-", " / ")}</a>')
        cards = []
        for e in [e for e in events if e['date'] == date]:
            sources = ''.join(f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(label)}</a>' for label, url in dict.fromkeys(links(e['body'])))
            body = clean(e['body'])
            paragraphs = body.split('\n\n')
            lead = next((p for p in paragraphs[1:] if len(p) > 45 and not p.startswith(('#', '```', '|'))), paragraphs[0])
            cards.append(f'''<article data-report="{e['reportDate']}" id="{e['id']}"><p class="meta">收录于 {e['reportDate']} 日报</p><h3>{html.escape(e['title'])}</h3><p class="lead">{html.escape(lead)}</p><p class="basis">日期依据：{html.escape(e['dateBasis'])}</p><details><summary>阅读技术解读与验证局限</summary><div class="body">{html.escape(body)}</div></details><div class="sources">{sources}</div></article>''')
        sections.append(f'<section id="d{date}" class="day"><h2><time datetime="{date}">{date[5:].replace("-", " / ")}</time><small>2026</small></h2><div>{"".join(cards)}</div></section>')
    template = (ROOT / 'template.html').read_text(encoding='utf-8')
    output = template.replace('{{NAV}}', ''.join(nav)).replace('{{CONTENT}}', ''.join(sections)).replace('{{COUNT}}', str(len(events)))
    (ROOT / 'index.html').write_text(output, encoding='utf-8')
    print(f'Built {len(events)} events into index.html')

if __name__ == '__main__':
    build()
