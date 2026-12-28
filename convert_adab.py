# -*- coding: utf-8 -*-
"""يحوّل بطاقات أدب الجريمة الجديدة لصيغة .book المستخدمة في adab.html ويدخلها."""
import glob, re, shutil

shutil.copy('/tmp/adab.bak', '/workspace/mirror/gh/adab.html')
p = '/workspace/mirror/gh/adab.html'
h = open(p, encoding='utf-8').read()

cards = []
for f in sorted(glob.glob('/tmp/merge/adab-batch-*/adab-batch-*/inserts/*.html')):
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<article class="person">(.*?)</article>', s, re.S):
        inner = m.group(1)
        inner = re.sub(r'<div class="mono"[^>]*>.*?</div>', '', inner, flags=re.S)
        inner = inner.replace('class="pyears"', 'class="byear"')
        cards.append('<article class="book">' + inner.strip() + '</article>')

print('converted cards:', len(cards))
if cards:
    idxs = [m.end() for m in re.finditer(r'</article>', h)]
    pos = idxs[-1]
    h = h[:pos] + '\n' + '\n'.join(cards) + '\n' + h[pos:]
    open(p, 'w', encoding='utf-8').write(h)
print('book cards now:', len(re.findall(r'<article class="book">', h)))
