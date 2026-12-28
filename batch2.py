# -*- coding: utf-8 -*-
"""الدفعة الثانية: العقوبات، الإجراءات الجنائية، المدني، الأحوال الشخصية — مع إعادة توليد صفحات الأحكام."""
import glob, json, os, re, sys

import gen_pages as G

os.makedirs('/tmp/batch2', exist_ok=True)
published = set(glob.glob('qanun/*/*.html')) | set(glob.glob('naqd/*.html'))
print('already published files:', len(published))

prio = ['oqobat', 'ijraat-jinaiya', 'madani', 'ahwal-1929', 'usra-2000', 'murafaat', 'taan-naqd']
by = {}
for a in G.arts:
    by.setdefault(a['slug'], []).append(a)
for k in by:
    by[k].sort(key=lambda x: x['n'])

BATCH = 400
chosen = []
for s in prio:
    for a in by.get(s, []):
        if len(chosen) >= BATCH:
            break
        path = f"qanun/{a['slug']}/{a['n']}.html"
        if path in published:
            continue
        chosen.append(a)
    if len(chosen) >= BATCH:
        break
print('batch2 articles:', len(chosen))
from collections import Counter
print(Counter(a['slug'] for a in chosen))

urls = []
for a in chosen:
    law = G.laws[a['law']]
    url, page = G.art_page(a, law, G.sanad_of.get((a['law'], a['n'])))
    p = f"qanun/{a['slug']}/{a['n']}.html"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(page)
    urls.append(url)

# إعادة توليد صفحات الأحكام بالزرار الصح
for j, rec in sorted(G.idx.items(), key=lambda kv: int(kv[0][1:])):
    url, page = G.ruling_page(j, rec)
    p = f"naqd/{j}.html"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(page)
    urls.append(url)

files = [f"qanun/{a['slug']}/{a['n']}.html" for a in chosen] + sorted(glob.glob('naqd/*.html'))

# الخريطة
sm = open('sitemap.xml', encoding='utf-8').read()
have = set(re.findall(r'<loc>(.*?)</loc>', sm))
new = [u for u in urls if u not in have]
add = ''.join('<url><loc>%s</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n' % u for u in new)
sm = sm.replace('</urlset>', add + '</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('sitemap locs:', len(re.findall(r'<loc>', sm)), 'added:', len(new))

files.append('sitemap.xml')
open('/tmp/push_list.txt', 'w').write('\n'.join(files))
print('files to push:', len(files))
