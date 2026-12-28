# -*- coding: utf-8 -*-
"""يدخل بطاقات الدفعات الجديدة في صفحات الأقسام من غير تكرار."""
import glob, json, os, re

REPO = '/workspace/mirror/gh'


def read(p):
    return open(p, encoding='utf-8').read()


def write(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def cards_of(batch_glob):
    """يرجّع (مصر، العالم) من ملفات البطاقات."""
    egypt, world = [], []
    for f in sorted(glob.glob(batch_glob)):
        s = read(f)
        parts = re.split(r'<!--\s*==\s*من (مصر|العالم)\s*==\s*-->', s)
        # parts: [pre, 'مصر', chunk, 'العالم', chunk]
        for i in range(1, len(parts) - 1, 2):
            label = parts[i]
            chunk = parts[i + 1]
            chunk = re.sub(r'<!--.*?-->', '', chunk, flags=re.S).strip()
            if not chunk:
                continue
            (egypt if label == 'مصر' else world).append(chunk)
    return '\n'.join(egypt), '\n'.join(world)


def insert_after_last_article(h, start, end, new_cards, cls=None):
    """يحط البطاقات بعد آخر </article> داخل المقطع."""
    seg = h[start:end]
    idxs = [m.end() for m in re.finditer(r'</article>', seg)]
    if not idxs:
        return h, 0
    pos = start + idxs[-1]
    return h[:pos] + '\n' + new_cards + '\n' + h[pos:], new_cards.count('<article')


# ---------- رجال القانون ----------
p = os.path.join(REPO, 'rijalu-qanun.html')
h = read(p)
egypt, world = cards_of('/tmp/merge/rajul-batch-*/rajul-batch-*/inserts/rijalu-qanun-cards.html')
m1 = re.search(r'<h2>من مصر</h2>', h)
m2 = re.search(r'<h2>من العالم</h2>', h)
if m1 and m2:
    # العالم أولاً حتى لا تتغير المواضع
    h, nw = insert_after_last_article(h, m2.end(), len(h), world)
    h, ne = insert_after_last_article(h, m1.end(), m2.start(), egypt)
    write(p, h)
    print('rijalu: egypt cards', ne, 'world cards', nw)

# ---------- أدب الجريمة ----------
p = os.path.join(REPO, 'adab.html')
h = read(p)
adab_cards = []
for f in sorted(glob.glob('/tmp/merge/adab-batch-*/adab-batch-*/inserts/*.html')):
    s = read(f)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S).strip()
    if s:
        adab_cards.append(s)
new = '\n'.join(adab_cards)
if new:
    idxs = [m.end() for m in re.finditer(r'</article>', h)]
    if idxs:
        pos = idxs[-1]
        h = h[:pos] + '\n' + new + '\n' + h[pos:]
        write(p, h)
        print('adab cards added:', new.count('<article'))

# ---------- أحكام النقض ----------
p = os.path.join(REPO, 'naqd.html')
h = read(p)
files = sorted(glob.glob('/tmp/merge/naqd-batch-*/naqd-batch/inserts/*.html'))
new = ''
for f in files:
    s = read(f)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S).strip()
    new += '\n' + s
if new.strip():
    idxs = [m.end() for m in re.finditer(r'</article>', h)]
    if idxs:
        pos = idxs[-1]
        h = h[:pos] + '\n' + new + '\n' + h[pos:]
        write(p, h)
        print('naqd cards added:', new.count('<article'))
