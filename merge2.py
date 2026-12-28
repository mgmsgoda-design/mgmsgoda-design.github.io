# -*- coding: utf-8 -*-
"""إدماج النسخ النضيفة من رجال القانون + ٣٠ بطاقة مادة + نص صفحة رجال القانون + عدّاد المواد."""
import glob, json, os, re, shutil

REPO = '/workspace/mirror/gh'


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    open(p, 'w', encoding='utf-8').write(s)


# ---------- 1) بطاقات المواد الثلاثين ----------
p = os.path.join(REPO, 'mawad.html')
h = read(p)
cards = read('/tmp/merge/mawad-30-694ca980/mawad-30/inserts/mawad-cards.html')
cards = re.sub(r'<!--.*?-->', '', cards, flags=re.S).strip()
n_before = len(re.findall(r'<article class="art"', h))
if cards and 'acivil448' not in h:
    idxs = [m.end() for m in re.finditer(r'</article>', h)]
    pos = idxs[-1]
    h = h[:pos] + '\n' + cards + '\n' + h[pos:]
    write(p, h)
n_after = len(re.findall(r'<article class="art"', h))
print('mawad cards:', n_before, '->', n_after)

# ---------- 2) نص صفحة رجال القانون ----------
p = os.path.join(REPO, 'rijalu-qanun.html')
h = read(p)
new_lede = ('١١٦ شخصية صنعت القانون: تسعون من مصر، وستة وعشرون من العالم. كل بطاقة: سطر تعريفي، '
            'ونبذة، وأشهر أثر، وسطر «ما يهمك منه»، ومصدرها.')
m = re.search(r'<p class="lede">(.*?)</p>', h, re.S)
if m:
    h = h[:m.start(1)] + new_lede + h[m.end(1):]
    write(p, h)
    print('rijalu lede updated')
else:
    print('lede not found')

# ---------- 3) عدّاد المواد في السكربت المشترك ----------
p = os.path.join(REPO, 'assets/nav.js')
s = read(p)
if "'٤٤ مادة'" not in s:
    s = s.replace("'٢٤ عملاً':'٧٠ عملاً'", "'٢٤ عملاً':'٧٠ عملاً','٤٤ مادة':'٧٤ مادة'")
    write(p, s)
print('nav counter patched:', "'٤٤ مادة':'٧٤ مادة'" in s)
