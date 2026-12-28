# -*- coding: utf-8 -*-
"""يحط أسانيد واجد الحقيقية في صفحات الموضوعات بدل النص المؤقت، ويعرض عدد الأحكام."""
import json, re, html

D = json.load(open('/tmp/wajid.json', encoding='utf-8'))
SL = json.load(open('/tmp/wajid_slugs.json', encoding='utf-8'))
TOPICS = D['topics']
MAP = D['mapping']

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def ardate(iso):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', iso or '')
    if not m:
        return iso or ''
    y, mo, d = m.groups()
    return f"{ar(int(d))}/{ar(int(mo))}/{ar(y)}"

# تجميع الأحكام لكل موضوع
by_topic = {}
for slug, r in SL.items():
    for t in r['topics']:
        by_topic.setdefault(t, []).append((slug, r))

changed = 0
for tid, fname in MAP.items():
    path = fname if fname.startswith('/') else fname
    h = open(path, encoding='utf-8').read()
    rows = sorted(by_topic.get(tid, []), key=lambda x: (x[1]['year'], x[1]['appeal']))
    if not rows:
        continue
    items = []
    for slug, r in rows:
        label = f"طعن رقم {r['appeal']} لسنة {r['year']} ق"
        meta = ardate(r['date'])
        items.append(f'<li><a href="/naqd/{slug}.html">{html.escape(label)}<span>{meta}</span></a></li>')
    block = (f'<p class="lib-meta-note" style="margin:6px 0 10px">عدد الأحكام المنشورة في هذا الموضوع: {ar(len(rows))} حكماً — '
             'المبادئ منقولة من مصادرها، والرجوع إلى الحكم الأصلي هو المرجع.</p>'
             f'<ul class="lib-toc">{"".join(items)}</ul>')
    # استبدال محتوى قسم الأسانيد
    pat = re.compile(r'(<h2 class="lib-h2">الأسانيد من أحكام النقض</h2>)(.*?)(<div class="src-note")', re.S)
    m = pat.search(h)
    if not m:
        print('section not found in', path)
        continue
    h = h[:m.start(2)] + block + h[m.end(2):]
    open(path, 'w', encoding='utf-8').write(h)
    changed += 1

print('topic pages updated:', changed)
