# -*- coding: utf-8 -*-
"""فهرس كامل لأحكام النقض مع ترقيم صفحات ثابت على GitHub Pages."""
import os, re, glob, json, html

ROOT = '/workspace/mirror/gh'
SRC = os.path.join(ROOT, 'naqd.html')
BASE = 'https://mgmsgoda-design.github.io'
PER = 50

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

src = open(SRC, encoding='utf-8').read()
i_main = src.find('<main')
i_foot = src.find('<footer')
HEAD = src[:i_main]
MAIN_HEAD = src[i_main:i_main + src[i_main:].find('</section>') + len('</section>')]
FOOT = src[i_foot:]

# --- جمع الأحكام ---
items = []
for p in glob.glob(os.path.join(ROOT, 'naqd', '*.html')):
    fn = os.path.basename(p)
    if re.match(r'^(p\d+|sana-|fihris)', fn):
        continue
    h = open(p, encoding='utf-8').read()
    SKIP_BAD = True
    _m = re.search(r'<article class="art lib-art" id="p1".*?</article>', h, re.S)
    _t = re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', _m.group(0))).strip() if _m else ''
    if len(_t) < 60 or 'غير متاح حاليًا' in h:
        continue
    m = re.search(r'<meta name="description" content="([^"]*)"', h)
    desc = html.unescape(m.group(1)) if m else ''
    m1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    h1 = re.sub('<[^>]+>', '', m1.group(1)).strip() if m1 else ''
    title = desc.split(' — ')[0].strip() or h1
    mm = re.match(r'w(\d+)-(\d+)-(\d{8})\.html$', fn)
    if mm:
        appeal, year, date = mm.group(1), int(mm.group(2)), mm.group(3)
        y = date[:4]
    else:
        appeal, year, y = '', 0, '0'
        md = re.search(r'سنة\s*([٠-٩0-9]+)', desc)
        if md:
            year = int(md.group(1).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')))
        my = re.search(r'جلسة\s*([٠-٩0-9]{4})', desc)
        if my:
            y = my.group(1).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
    items.append({'u': '/naqd/' + fn, 't': title, 'd': desc, 'y': y, 'yr': year})

items.sort(key=lambda x: (x['y'], x['yr'], x['u']), reverse=True)
print('total', len(items))

def card(it):
    return ('<a class="lib-card" href="%s"><b>%s</b><span>%s</span></a>'
            % (it['u'], it['t'], it['d']))

def pager(page, pages, prefix, suffix='.html'):
    """prefix مثل '/naqd/p' → /naqd/p1.html"""
    def url(n):
        return '/naqd/p%d.html' % n if prefix == '/naqd/p' else '/naqd/%s-p%d.html' % (prefix, n)
    out = ['<nav class="pager" aria-label="ترقيم الصفحات">']
    if page > 1:
        out.append('<a class="pg-nav" href="%s" rel="prev">السابق</a>' % url(page - 1))
    nums = sorted(set([1, pages] + list(range(max(1, page - 2), min(pages, page + 2) + 1))))
    prev = 0
    for n in nums:
        if prev and n - prev > 1:
            out.append('<span class="pg-dot">…</span>')
        if n == page:
            out.append('<span class="pg-on" aria-current="page">%s</span>' % ar(n))
        else:
            out.append('<a href="%s">%s</a>' % (url(n), ar(n)))
        prev = n
    if page < pages:
        out.append('<a class="pg-nav" href="%s" rel="next">التالي</a>' % url(page + 1))
    out.append('</nav><p class="pg-info">صفحة %s من %s</p>' % (ar(page), ar(pages)))
    return ''.join(out)

PAGER_CSS = ('<style>.pager{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;align-items:center;margin:26px 0 8px}'
             '.pager a,.pager span{min-width:38px;text-align:center;padding:8px 11px;border:1px solid var(--line,#e3e0d8);'
             'border-radius:10px;text-decoration:none;font-size:15px;color:var(--navy,#17335c);background:#fff}'
             '.pager a:hover{border-color:#c9b98f}.pager .pg-on{background:var(--navy,#17335c);color:#fff;border-color:var(--navy,#17335c)}'
             '.pager .pg-dot{border:0;background:none}.pager .pg-nav{font-weight:700}'
             '.pg-info{text-align:center;color:var(--muted,#6b7280);font-size:13.5px;margin:0 0 26px}'
             '.lib-card{display:block;background:#fff;border:1px solid var(--line,#e3e0d8);border-radius:12px;padding:12px 16px;margin-bottom:8px;text-decoration:none}'
             '.lib-card b{display:block;color:var(--navy,#17335c);font-size:15.5px;margin-bottom:3px}'
             '.lib-card span{color:var(--muted,#6b7280);font-size:13.5px;line-height:1.8}'
             '.idx-h2{font-size:20px;color:var(--navy,#17335c);margin:22px 0 10px}</style>')

def page_html(title, desc, canonical, body, extra_head=''):
    head = HEAD.replace('<title>', '', 0)
    # title + canonical + description
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s">' % desc.replace('"', '&quot;'), head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">',
                  '<link rel="canonical" href="%s">' % canonical, head, count=1)
    if 'rel="canonical"' not in head:
        head = head.replace('</head>', '<link rel="canonical" href="%s"></head>' % canonical)
    head = re.sub(r'(href|src)="(assets/[^"]*)"', lambda m: '%s="/%s"' % (m.group(1), m.group(2)), head)
    return head + PAGER_CSS + extra_head + '\n<main>\n' + MAIN_HEAD + body + '\n</main>\n' + FOOT

pages = (len(items) + PER - 1) // PER
written = []
for p in range(1, pages + 1):
    chunk = items[(p - 1) * PER: p * PER]
    title = ('فهرس أحكام النقض — صفحة %s من %s | محمد جوده' % (ar(p), ar(pages)) if p > 1
             else 'فهرس أحكام النقض الكامل (١٢٤١ حكماً) | محمد جوده')
    desc = 'فهرس كل أحكام محكمة النقض المنشورة على الموقع، مرتبة من الأحدث: صفحة %s من %s.' % (ar(p), ar(pages))
    canonical = '%s/naqd/p%d.html' % (BASE, p)
    body = ('<section class="wrap"><h2 class="idx-h2">الفهرس الكامل — %s حكماً</h2>'
            '<p class="lede">مرتب من الأحدث. الصفحة %s من %s.</p>'
            % (ar(len(items)), ar(p), ar(pages)))
    body += ''.join(card(it) for it in chunk)
    body += pager(p, pages, '/naqd/p') + '</section>'
    fn = os.path.join(ROOT, 'naqd', 'p%d.html' % p)
    open(fn, 'w', encoding='utf-8').write(page_html(title, desc, canonical, body))
    written.append('/naqd/p%d.html' % p)
print('index pages', len(written))

# --- فهارس بالسنة ---
years = {}
for it in items:
    if it['y'] != '0':
        years.setdefault(it['y'], []).append(it)
sana = []
for y in sorted(years, reverse=True):
    lst = years[y]
    title = 'أحكام النقض سنة %s — %s حكماً | محمد جوده' % (y, ar(len(lst)))
    desc = 'كل أحكام محكمة النقض المنشورة على الموقع من سنة %s، مرتبة من الأحدث (%s حكماً).' % (y, ar(len(lst)))
    canonical = '%s/naqd/sana-%s.html' % (BASE, y)
    body = ('<section class="wrap"><h2 class="idx-h2">أحكام سنة %s — %s حكماً</h2>' % (y, ar(len(lst))))
    body += ''.join(card(it) for it in lst)
    body += '<p class="pg-info"><a href="/naqd/p1.html">الفهرس الكامل</a></p></section>'
    open(os.path.join(ROOT, 'naqd', 'sana-%s.html' % y), 'w', encoding='utf-8').write(
        page_html(title, desc, canonical, body))
    sana.append(('/naqd/sana-%s.html' % y, y, len(lst)))
print('year pages', len(sana), 'years', len(years))

json.dump({'pages': pages, 'total': len(items), 'sana': sana}, open('/tmp/naqd_idx.json', 'w'), ensure_ascii=False)
