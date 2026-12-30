# -*- coding: utf-8 -*-
"""يبني كروت أحدث ٦ أحكام نقض في naqd.html بين <!-- naqd:start --> و <!-- naqd:end -->"""
import re, glob, os, html
os.chdir(os.path.dirname(os.path.abspath(__file__)))

MONTHS = {'يناير':1,'فبراير':2,'مارس':3,'أبريل':4,'ابريل':4,'مايو':5,'يونيو':6,'يوليو':7,
          'أغسطس':8,'اغسطس':8,'سبتمبر':9,'أكتوبر':10,'اكتوبر':10,'نوفمبر':11,'ديسمبر':12}
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def parse_date(t):
    t = t.translate(AR2EN)
    m = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', t)
    if m: return (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.search(r'(\d+)\s*([^\s\d]+)\s*(\d{4})', t)
    if not m: return (0,0,0)
    return (int(m.group(3)), MONTHS.get(m.group(2), 0), int(m.group(1)))

def field(s, tag):
    m = re.search(r'<dt>%s</dt><dd>([^<]*)</dd>' % tag, s)
    return m.group(1).strip() if m else ''

rows = []
for f in glob.glob('naqd/*.html'):
    s = open(f, encoding='utf-8').read()
    h1 = re.search(r'<h1>([^<]*)</h1>', s)
    lede = re.search(r'<p class="lede">([^<]*)</p>', s)
    if not h1 or not lede: continue
    dm = re.search(r'جلسة\s*([^<·]+)', lede.group(1))
    date = dm.group(1).strip() if dm else ''
    dept = field(s, 'الدائرة') or field(s, 'المحكمة')
    dept = re.sub(r'^محكمة النقض\s*[-—]\s*', '', dept).strip()
    pr = re.search(r'<article class="art lib-art"[^>]*><blockquote class="art-text"><p>(.*?)</p>', s, re.S)
    principle = re.sub(r'<[^>]+>', '', pr.group(1)).strip() if pr else ''
    first = re.split(r'(?<=[.؟])\s', principle)[0]
    if len(first) > 150: first = first[:150].rsplit(' ',1)[0] + '…'
    rows.append(dict(href='/naqd/' + os.path.basename(f), title=h1.group(1).strip(),
                     date=date, dept=dept, desc=first, key=parse_date(date)))

rows.sort(key=lambda r: r['key'], reverse=True)
top = rows[:6]
cards = '\n'.join(
    '<a class="card" href="%s"><span class="n">%s · جلسة %s</span><h3>%s</h3><p>%s</p></a>'
    % (r['href'], html.escape(r['dept']), html.escape(r['date']), html.escape(r['title']), html.escape(r['desc']))
    for r in top)
block = '<!-- naqd:start -->\n<div class="cards">\n' + cards + '\n</div>\n<!-- naqd:end -->'

s = open('naqd.html', encoding='utf-8').read()
if '<!-- naqd:start -->' in s:
    s = re.sub(r'<!-- naqd:start -->.*?<!-- naqd:end -->', lambda m: block, s, flags=re.S)
else:
    anchor = '</section>\n<section class="wrap sec"><div class="prose">'
    assert anchor in s, 'anchor not found'
    s = s.replace(anchor, '</section>\n<section class="wrap sec"><h2 class="lib-h2">أحدث الأحكام</h2>\n' + block + '\n</section>\n<section class="wrap sec"><div class="prose">', 1)
open('naqd.html','w',encoding='utf-8').write(s)
for r in top: print(r['key'], r['dept'], r['date'], r['title'][:60])
