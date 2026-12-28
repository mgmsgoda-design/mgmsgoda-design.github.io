# -*- coding: utf-8 -*-
"""ترقيم صفحات للقوائم الكبيرة: شرح المواد، رجال القانون، أدب الجريمة."""
import re, os, json

R = '/workspace/mirror/gh'
PER = 50

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

CSS = ('<style>.pager{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:24px 0 8px}'
       '.pager a,.pager span{min-width:38px;text-align:center;padding:8px 11px;border:1px solid var(--line,#e3e0d8);'
       'border-radius:10px;text-decoration:none;font-size:15px;color:var(--navy,#17335c);background:#fff}'
       '.pager .pg-on{background:var(--navy,#17335c);color:#fff;border-color:var(--navy,#17335c)}'
       '.pager .pg-dot{border:0;background:none}.pager .pg-nav{font-weight:700}'
       '.pg-info{text-align:center;color:var(--muted,#6b7280);font-size:13.5px;margin:0 0 24px}</style>')

def pager(page, pages, folder):
    def url(n):
        return '/%s/p%d.html' % (folder, n)
    o = ['<nav class="pager" aria-label="ترقيم الصفحات">']
    if page > 1:
        o.append('<a class="pg-nav" href="%s" rel="prev">السابق</a>' % url(page - 1))
    nums = sorted(set([1, pages] + list(range(max(1, page - 2), min(pages, page + 2) + 1))))
    prev = 0
    for n in nums:
        if prev and n - prev > 1:
            o.append('<span class="pg-dot">…</span>')
        if n == page:
            o.append('<span class="pg-on" aria-current="page">%s</span>' % ar(n))
        else:
            o.append('<a href="%s">%s</a>' % (url(n), ar(n)))
        prev = n
    if page < pages:
        o.append('<a class="pg-nav" href="%s" rel="next">التالي</a>' % url(page + 1))
    o.append('</nav><p class="pg-info">صفحة %s من %s</p>' % (ar(page), ar(pages)))
    return ''.join(o)

JOBS = [('mawad.html', r'<article class="art".*?</article>', 'mawad', 'شرح المواد'),
        ('rijalu-qanun.html', r'<article class="person".*?</article>', 'rijalu-qanun', 'رجال القانون'),
        ('adab.html', r'<article class="book".*?</article>', 'adab', 'أدب الجريمة والقانون')]

report = {}
for page, pat, folder, label in JOBS:
    p = os.path.join(R, page)
    h = open(p, encoding='utf-8').read()
    if 'class="pager"' in h:
        print('skip already paginated', page); continue
    ms = list(re.finditer(pat, h, re.S))
    if len(ms) <= PER:
        print('small, skip', page, len(ms)); continue
    arts = [m.group(0) for m in ms]
    shell_before = h[:ms[0].start()]
    shell_after = h[ms[-1].end():]
    pages = (len(arts) + PER - 1) // PER
    os.makedirs(os.path.join(R, folder), exist_ok=True)

    def build(n):
        chunk = arts[(n - 1) * PER: n * PER]
        body = ''.join(chunk)
        hh = shell_before + body + pager(n, pages, folder) + shell_after
        ttl = '%s — صفحة %s من %s | محمد جوده' % (label, ar(n), ar(pages))
        hh = re.sub(r'<title>.*?</title>', '<title>%s</title>' % ttl, hh, count=1, flags=re.S)
        can = 'https://mgmsgoda-design.github.io/%s/p%d.html' % (folder, n)
        hh = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % can, hh, count=1)
        hh = re.sub(r'(href|src)="(assets/[^"]*)"', lambda m: '%s="/%s"' % (m.group(1), m.group(2)), hh)
        return hh

    # الصفحة الأولى: نفس المسار، أول ٥٠
    open(p, 'w', encoding='utf-8').write(build(1))
    for n in range(2, pages + 1):
        open(os.path.join(R, folder, 'p%d.html' % n), 'w', encoding='utf-8').write(build(n))
    report[page] = {'pages': pages, 'items': len(arts), 'urls': ['/%s/p%d.html' % (folder, n) for n in range(1, pages + 1)]}
    print(page, len(arts), 'items ->', pages, 'pages')

# الخريطة
s = open(os.path.join(R, 'sitemap.xml'), encoding='utf-8').read()
adds = []
for page, d in report.items():
    for u in d['urls']:
        full = 'https://mgmsgoda-design.github.io' + u
        if full not in s:
            adds.append(full)
ent = ''.join('<url><loc>%s</loc><lastmod>2026-12-28</lastmod></url>' % u for u in adds)
open(os.path.join(R, 'sitemap.xml'), 'w', encoding='utf-8').write(s.replace('</urlset>', ent + '</urlset>'))
print('sitemap +', len(adds))
json.dump(report, open('/tmp/pag_report.json', 'w'), ensure_ascii=False)
