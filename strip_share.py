# -*- coding: utf-8 -*-
"""يشيل بلوك «شارك الصفحة» من الصفحات الجديدة ويعيد بناء قائمة الرفع."""
import json, re, os

urls = json.load(open('/tmp/merge_urls.json', encoding='utf-8'))
REPO = '/workspace/mirror/gh'
files = []
changed = 0
for u in urls:
    p = os.path.join(REPO, u.replace('https://mgmsgoda-design.github.io/', ''))
    if not os.path.exists(p):
        print('missing', p)
        continue
    h = open(p, encoding='utf-8').read()
    before = h
    # <div class="share" ...> ... </div>  (مع احتمال وجود span/links جواه)
    h = re.sub(r'<div class="share"[^>]*>.*?</div>\s*', '', h, flags=re.S)
    h = re.sub(r'<section[^>]*class="[^"]*share[^"]*"[^>]*>.*?</section>\s*', '', h, flags=re.S)
    if h != before:
        open(p, 'w', encoding='utf-8').write(h)
        changed += 1
    files.append(u.replace('https://mgmsgoda-design.github.io/', ''))

open('/tmp/push_list.txt', 'w').write('\n'.join(files))
print('pages', len(files), 'changed', changed)
