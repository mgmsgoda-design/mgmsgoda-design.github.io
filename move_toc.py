# -*- coding: utf-8 -*-
"""يرفع قائمة الصفحات في قسمي التاريخ والاتفاقيات لتظهر فوق المقدمة الطويلة."""
import re

for p in ['/workspace/mirror/gh/tarikh-qanun.html', '/workspace/mirror/gh/itifaqiyat.html']:
    h = open(p, encoding='utf-8').read()
    m = re.search(r'<ul class="lib-toc">.*?</ul>', h, re.S)
    if not m:
        print('no toc in', p)
        continue
    toc = m.group(0)
    h = h[:m.start()] + h[m.end():]
    # أول </section> بعد الهيدر
    i = h.find('</section>')
    if i == -1:
        print('no section in', p)
        continue
    insert_at = i + len('</section>')
    block = ('\n<section class="wrap"><h2 class="lib-h2">صفحات القسم</h2>' + toc + '</section>')
    h = h[:insert_at] + block + h[insert_at:]
    open(p, 'w', encoding='utf-8').write(h)
    print('moved toc to top in', p.split('/')[-1], 'links', toc.count('<li>'))
