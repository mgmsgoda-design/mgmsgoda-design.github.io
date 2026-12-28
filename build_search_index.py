# -*- coding: utf-8 -*-
"""يبني فهرس بحث JSON لكل صفحات الموقع."""
import glob, json, os, re, html

REPO = '/workspace/mirror/gh'
SITE = 'https://mgmsgoda-design.github.io'

SECTION_RULES = [
    ('qanun/', 'المكتبة'), ('qawanin', 'المكتبة'),
    ('naqd', 'أحكام النقض'),
    ('mawdu', 'حصر الموضوعات'),
    ('mawad', 'شرح المواد'),
    ('rijalu-qanun', 'رجال القانون'), ('rajul-', 'رجال القانون'),
    ('tarikh', 'التاريخ والقانون'),
    ('itifaqiyat', 'الاتفاقيات الدولية'),
    ('adab', 'أدب الجريمة'),
    ('mantiq', 'المنطق والعلوم'),
    ('falsafa', 'فلسفة القانون'),
    ('abhath', 'أبحاث'),
    ('dalil', 'أدلة عملية'),
    ('akhbar', 'أخبار'),
    ('videos', 'فيديو'),
    ('muqaran', 'مقال مقارن'),
]


def section_of(path):
    for k, v in SECTION_RULES:
        if path.startswith(k) or os.path.basename(path).startswith(k):
            return v
    return 'الموقع'


def txt(s):
    s = re.sub(r'<[^>]+>', ' ', s or '')
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


entries = []
for p in glob.glob(os.path.join(REPO, '**', '*.html'), recursive=True):
    rel = os.path.relpath(p, REPO)
    if rel.startswith('.git') or rel.startswith('assets'):
        continue
    fh = open(p, encoding='utf-8', errors='ignore'); h = fh.read(9000); fh.close()
    title = txt((re.search(r'<title>(.*?)</title>', h, re.S) or [None, ''])[1])
    desc = (re.search(r'<meta name="description" content="(.*?)"', h, re.S) or [None, ''])[1]
    h1 = txt((re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S) or [None, ''])[1])
    h2s = [txt(x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>', h, re.S)][:6]
    if not title and not h1:
        continue
    words = set()
    for s in [h1] + h2s:
        for w in re.findall(r'[\u0621-\u064A]{3,}', s):
            words.add(w)
    entries.append({
        'u': '/' + rel.replace(os.sep, '/'),
        't': title or h1,
        'h': h1,
        'd': txt(desc)[:180],
        'k': ' '.join(sorted(words))[:220],
        's': section_of(rel),
    })

entries.sort(key=lambda e: (e['s'], e['u']))
out = os.path.join(REPO, 'assets', 'search-index.json')
json.dump(entries, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('entries', len(entries), 'bytes', os.path.getsize(out))
