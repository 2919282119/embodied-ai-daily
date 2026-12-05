import json, unittest, re
from pathlib import Path
from build import build, links

ROOT = Path(__file__).resolve().parent

class TimelineTests(unittest.TestCase):
    def test_coverage_dates_and_sources(self):
        events = json.loads((ROOT / 'events.json').read_text(encoding='utf-8'))
        self.assertGreaterEqual(len(events), 24)
        self.assertEqual(len({e['id'] for e in events}), len(events))
        self.assertEqual([sum(e['reportDate'] == f'2026-12-{d:02}' for e in events) for d in range(1,5)], [7,7,5,5])
        build()
        page = (ROOT / 'index.html').read_text(encoding='utf-8')
        dates = re.findall(r'<time datetime="([^"]+)"', page)
        self.assertEqual(dates, sorted(dates, reverse=True))
        for e in events:
            self.assertTrue(links(e['body']), e['title'])
            for _, url in links(e['body']):
                self.assertIn(url.replace('&', '&amp;'), page)
        self.assertIn('2026-11-30', next(e for e in events if '逐际' in e['title'])['date'])
        self.assertIn('仿真验证', page)
        self.assertIn('尚未举行', page)
        self.assertIn('并不是已经正式生效', page)
    def test_idempotent_build(self):
        build()
        before = (ROOT / 'index.html').read_bytes()
        build()
        self.assertEqual(before, (ROOT / 'index.html').read_bytes())

if __name__ == '__main__':
    unittest.main()
