# -*- coding: utf-8 -*-
"""بناء فهرس البحث على دفعات (shards) لتجنّب تجاوز الوقت."""
import glob, json, os, re, html, sys

REPO = '/workspace/mirror/gh'

SECTION_RULES = [
    ('qanun/', 'المكتبة'), ('qawanin', 'المكتبة'), ('naqd', 'أحكام النقض'),
    ('mawdu', 'حصر الموضوعات'), ('mawad', 'شرح المواد'),
    ('rijalu-qanun', 'رجال القانون'), ('rajul-', 'رجال القانون'),
    ('tarikh', 'التاريخ والقانون'), ('itifaqiyat', 'الاتفاقيات الدولية'),
    ('adab', 'أدب الجريمة'), ('mantiq', 'المنطق والعلوم'), ('falsafa', 'فلسفة القانون'),
    ('abhath', 'أبحاث'), ('dalil', 'أدلة عملية'), ('akhbar', 'أخبار'), ('videos', 'فيديو'),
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


files = sorted(glob.glob(os.path.join(REPO, '*.html')) +
               glob.glob(os.path.join(REPO, 'qanun', '*', '*.html')) +
               glob.glob(os.path.join(REPO, 'naqd', '*.html')))
shard = int(sys.argv[1]) if len(sys.argv) > 1 else 0
size = int(sys.argv[2]) if len(sys.argv) > 2 else 900
chunk = files[shard * size:(shard + 1) * size]
entries = []
for p in chunk:
    rel = os.path.relpath(p, REPO)
    try:
        fh = open(p, encoding='utf-8', errors='ignore')
        h = fh.read(9000)
        fh.close()
    except Exception:
        continue
    title = txt((re.search(r'<title>(.*?)</title>', h, re.S) or [None, ''])[1])
    desc = (re.search(r'<meta name="description" content="(.*?)"', h, re.S) or [None, ''])[1]
    h1 = txt((re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S) or [None, ''])[1])
    if not title and not h1:
        continue
    h2s = [txt(x) for x in re.findall(r'<h2[^>]*>(.*?)</h2>', h, re.S)][:5]
    words = set()
    for s in [h1] + h2s:
        for w in re.findall(r'[\u0621-\u064A]{3,}', s):
            words.add(w)
    entries.append({'u': '/' + rel.replace(os.sep, '/'), 't': title or h1, 'h': h1,
                    'd': txt(desc)[:170], 'k': ' '.join(sorted(words))[:200], 's': section_of(rel)})
json.dump(entries, open('/tmp/idx_shard_%d.json' % shard, 'w', encoding='utf-8'), ensure_ascii=False)
print('shard', shard, 'files', len(chunk), 'entries', len(entries), 'total', len(files))
