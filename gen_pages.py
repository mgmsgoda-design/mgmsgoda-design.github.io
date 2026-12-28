# -*- coding: utf-8 -*-
"""مولّد صفحات المواد وصفحات أحكام النقض — بدون أي شرح قانوني من عندنا."""
import re, json, html, glob, os

SITE = 'https://mgmsgoda-design.github.io'

U = {'الأولى': 1, 'الأول': 1, 'الثانية': 2, 'الثالثة': 3, 'الرابعة': 4, 'الخامسة': 5, 'السادسة': 6,
     'السابعة': 7, 'الثامنة': 8, 'التاسعة': 9, 'العاشرة': 10, 'الحادية': 1, 'الحادي': 1}
T = {'العشرون': 20, 'العشرين': 20, 'الثلاثون': 30, 'الثلاثين': 30, 'الأربعون': 40, 'الأربعين': 40,
     'الخمسون': 50, 'الخمسين': 50, 'الستون': 60, 'الستين': 60, 'السبعون': 70, 'السبعين': 70,
     'الثمانون': 80, 'الثمانين': 80, 'التسعون': 90, 'التسعين': 90}
H = {'المائة': 100, 'مائة': 100, 'المائتان': 200, 'مائتان': 200, 'الثلاثمائة': 300, 'ثلاثمائة': 300}


def parse_label(s):
    if not s:
        return None
    m = re.search(r'[0-9\u0660-\u0669]+', s)
    if m:
        d = ''.join(str('٠١٢٣٤٥٦٧٨٩'.index(c)) if c in '٠١٢٣٤٥٦٧٨٩' else c for c in m.group(0))
        try:
            return int(d)
        except ValueError:
            return None
    w = re.sub(r'^\s*المادة\s*', '', s).replace('ـ', '').replace('و', ' ')
    toks = [t for t in re.split(r'\s+', w) if t]
    val = 0
    found = False
    for t in toks:
        if t in U:
            val += U[t]
            found = True
        elif t in T:
            val += T[t]
            found = True
        elif t in H:
            val += H[t]
            found = True
    return val if found else None




def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def esc(s):
    return html.escape(s or '', quote=True)


def clean(x):
    x = re.sub(r'<[^>]+>', ' ', x or '')
    return re.sub(r'[ \t]+', ' ', html.unescape(x)).strip()


# ---------- سجل القوانين ----------
parts_of = {}
hubs = {}
for f in sorted(glob.glob('qanun-*.html')):
    h = open(f, encoding='utf-8').read()
    if 'class="art lib-art"' in h:
        parts_of.setdefault(re.sub(r'-\d+\.html$', '.html', f), []).append(f)
    else:
        def g(p):
            m = re.search(p, h, re.S)
            return clean(m.group(1)) if m else ''
        hubs[f] = {'name': g(r'<h1>(.*?)</h1>'),
                   'num': g(r'<dt>رقم القانون</dt><dd>(.*?)</dd>'),
                   'gaz': g(r'<dt>الجريدة الرسمية</dt><dd>(.*?)</dd>'),
                   'upd': g(r'<dt>آخر تحديث للنص</dt><dd>(.*?)</dd>')}

laws = {}
for base, ps in parts_of.items():
    hub = hubs.get(base)
    if not hub:
        continue
    laws[base] = dict(hub, hub=base, parts=sorted(ps))
part2base = {p: b for b, v in laws.items() for p in v['parts']}


def slug(b):
    return b.replace('qanun-', '').replace('.html', '')


arts = []
by_law = {}
for base, info in laws.items():
    for p in info['parts']:
        h = open(p, encoding='utf-8').read()
        for m in re.finditer(r'<article class="art lib-art" id="m(\d+)">(.*?)</article>', h, re.S):
            raw = int(m.group(1))
            body = m.group(2)
            no = re.search(r'class="art-no">(.*?)</span>', body, re.S)
            label = clean(no.group(1)) if no else ''
            n = parse_label(label)
            if n is None:
                n = raw + 1
            tx = re.search(r'<blockquote class="art-text">(.*?)</blockquote>', body, re.S)
            paras = [clean(x) for x in re.findall(r'<p>(.*?)</p>', tx.group(1) if tx else body, re.S)]
            paras = [x for x in paras if x]
            if not paras or n==0:
                continue
            a = {'law': base, 'slug': slug(base), 'n': n,
                 'no': label or 'المادة ' + ar(n),
                 'part': p, 'paras': paras}
            arts.append(a)
            by_law.setdefault(base, {})[n] = a

# ---------- أسانيد النقض المرتبطة بكل مادة ----------
sanad_of = {}
topic_of = {}
for f in sorted(glob.glob('mawdu-*.html')):
    h = open(f, encoding='utf-8').read()
    js = re.findall(r'href="naqd\.html#(j\d+)"', h)
    if not js:
        continue
    for page, aid in re.findall(r'href="(qanun-[^"#]+)#m(\d+)"', h):
        base = part2base.get(page)
        if not base:
            continue
        k = (base, int(aid))
        sanad_of.setdefault(k, set()).update(js)

idx = json.load(open('assets/naqd-index.json', encoding='utf-8'))

CSS = ('<link rel="icon" href="/assets/favicon.png" sizes="32x32" type="image/png">\n'
       '<link rel="preload" href="/assets/fonts/changa-ar.woff2" as="font" type="font/woff2" crossorigin>\n'
       '<link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/library.css">'
       '<link rel="stylesheet" href="/assets/lib-extra.css">')

HEAD_NAV = ('<header class="site-head"><div class="wrap head-in">'
            '<a class="brand" href="/index.html" aria-label="محمد جوده — الصفحة الرئيسية">'
            '<img src="/assets/logo.png" alt="شعار محمد جوده" class="brand-logo" width="240" height="190"></a>'
            '<div class="head-act"><a class="head-wa" href="https://wa.me/201148261900" target="_blank" rel="noopener">واتساب</a>'
            '<a class="head-wa" href="/bahth.html">بحث كامل</a></div></div></header>')

FOOT = ('<footer class="site-foot"><div class="wrap foot-in"><div class="foot-name">محمد جوده<span>محامٍ</span></div>\n'
        '<nav class="foot-nav" aria-label="روابط"><a href="/index.html">الرئيسية</a><a href="/qawanin.html">المكتبة</a>'
        '<a href="/mawduat.html">حصر الموضوعات</a><a href="/mawad.html">شرح المواد</a><a href="/naqd.html">أحكام النقض</a>'
        '<a href="/bahth.html">بحث كامل</a><a href="/manhaj.html">منهج التحقق</a></nav>\n'
        '<p class="foot-disc">المحتوى هنا معلومات قانونية عامة وليس رأياً قانونياً؛ وعلى القارئ التحقق من كل سند من أصله قبل استخدامه في مذكرة.</p>\n'
        '<p class="foot-note">هذا الموقع للتعريف والتوعية القانونية، ولا يُعد إعلاناً أو وعداً بنتيجة، ولا استشارة لحالة بعينها. النصوص المنشورة منقولة من مصادرها المذكورة مع كل مادة وكل حكم، والشرح اجتهاد توضيحي.</p>\n'
        '</div></footer>')

SCRIPTS = '<script src="/assets/library.js" defer></script><script src="/assets/nav.js" defer></script>'


def page_head(title, desc, canon, schema):
    return ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            '<meta name="theme-color" content="#17335c">\n'
            '<meta property="og:type" content="article"><meta property="og:locale" content="ar_EG">'
            '<meta property="og:site_name" content="محمد جوده">\n'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}/assets/logo.png">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<link rel="canonical" href="{canon}">\n{CSS}\n'
            f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>\n'
            '</head>\n<body>\n' + HEAD_NAV + '\n<main>')


def art_page(a, law, sanads):
    name = law['name']
    num = law['num']
    title = f"نص المادة {ar(a['n'])} من {name}"
    url = f"{SITE}/qanun/{a['slug']}/{a['n']}.html"
    desc = f"نص المادة {ar(a['n'])} من {name}" + (f" ({num})" if num else "") + \
           " كما ورد في المصدر، مع المواد المرتبطة وأسانيد النقض."
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": title, "inLanguage": "ar",
              "mainEntityOfPage": {"@type": "WebPage", "@id": url},
              "articleBody": "\n".join(a['paras']),
              "isPartOf": {"@type": "Legislation", "name": name, "legislationIdentifier": num or name},
              "publisher": {"@type": "Organization", "name": "محمد جوده للمحاماة", "url": SITE + "/"},
              "url": url}
    out = [page_head(title, desc, url, schema)]
    out.append(f'<section class="wrap page-head"><p class="lib-crumb"><a href="/qawanin.html">المكتبة</a> ← '
               f'<a href="/{law["hub"]}">{esc(name)}</a> ← المادة {ar(a["n"])}</p><h1>{esc(title)}</h1>'
               f'<p class="lede">{esc(name)}{" · " + esc(num) if num else ""} · النص كما ورد في المصدر.</p></section>')
    out.append('<section class="wrap">')
    out.append(f'<article class="art lib-art" id="m{a["n"]}" data-no="المادة {ar(a["n"])}" '
               f'data-law="{esc(name)}" data-lawno="{esc(num)}"><div class="art-head">'
               f'<span class="art-no">المادة {ar(a["n"])}</span></div>'
               f'<blockquote class="art-text">{"".join("<p>" + esc(p) + "</p>" for p in a["paras"])}</blockquote></article>')
    sibs = sorted(by_law[a['law']].values(), key=lambda x: x['n'])
    pos = [i for i, x in enumerate(sibs) if x['n'] == a['n']][0]
    rel = []
    if pos > 0:
        rel.append(sibs[pos - 1])
    if pos + 1 < len(sibs):
        rel.append(sibs[pos + 1])
    out.append('<h2 class="lib-h2">المواد المرتبطة</h2><ul class="lib-toc">')
    for r in rel:
        out.append(f'<li><a href="/qanun/{r["slug"]}/{r["n"]}.html">{esc(r["no"])}<span>{esc(name)}</span></a></li>')
    out.append('</ul>')
    if sanads:
        out.append('<h2 class="lib-h2">أسانيد النقض</h2><ul class="lib-toc">')
        for j in sorted(sanads, key=lambda x: int(x[1:])):
            rec = idx.get(j, {})
            t = rec.get('title') or 'حكم نقض'
            out.append(f'<li><a href="/naqd/{j}.html">{esc(t)}<span>حكم نقض</span></a></li>')
        out.append('</ul>')
    src = f'<p class="lib-src-line">المصدر: <a href="/{law["hub"]}">{esc(name)} — النص الكامل</a>'
    if law['gaz'] and law['gaz'] not in ('—', ''):
        src += f" · {esc(law['gaz'])}"
    if law['upd'] and law['upd'] not in ('—', ''):
        src += f" · آخر تحديث للنص: {esc(law['upd'])}"
    out.append(src + '</p>')
    out.append('<div class="src-note" style="margin-top:18px"><b>قاعدة:</b> النص الرسمي هو المرجع، '
               'وهذه الصفحة تنقل النص كما ورد في المصدر.</div></section>')
    out.append('</main>' + FOOT + SCRIPTS + '</body></html>')
    return url, '\n'.join(out)


def ruling_page(j, rec):
    title = f"طعن رقم {rec['caseNo']}" + (f": {rec['title']}" if rec.get('title') else '')
    url = f"{SITE}/naqd/{j}.html"
    desc = (rec.get('title') or 'حكم نقض') + f" — طعن رقم {rec['caseNo']}" + \
           (f"، جلسة {rec['date']}" if rec.get('date') else '')
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": title, "inLanguage": "ar",
              "mainEntityOfPage": {"@type": "WebPage", "@id": url},
              "articleBody": rec.get('principle') or rec.get('ruling', ''),
              "publisher": {"@type": "Organization", "name": "محمد جوده للمحاماة", "url": SITE + "/"},
              "url": url}
    out = [page_head(title, desc, url, schema)]
    out.append(f'<section class="wrap page-head"><p class="lib-crumb"><a href="/naqd.html">أحكام محكمة النقض</a> ← '
               f'طعن رقم {esc(rec["caseNo"])}</p><h1>{esc(title)}</h1>'
               f'<p class="lede">محكمة النقض — {esc(rec.get("dept") or "")}'
               f'{" · جلسة " + esc(rec["date"]) if rec.get("date") else ""}</p></section>')
    out.append('<section class="wrap"><dl class="lib-meta">')
    out.append(f'<div><dt>رقم الطعن</dt><dd>{esc(rec["caseNo"])}</dd></div>')
    if rec.get('year'):
        out.append(f'<div><dt>السنة القضائية</dt><dd>{esc(rec["year"])}</dd></div>')
    if rec.get('date'):
        out.append(f'<div><dt>تاريخ الجلسة</dt><dd>{esc(rec["date"])}</dd></div>')
    if rec.get('dept'):
        out.append(f'<div><dt>الدائرة</dt><dd>{esc(rec["dept"])}</dd></div>')
    out.append('</dl>')
    if rec.get('principle'):
        out.append('<h2 class="lib-h2">المبدأ</h2><article class="art lib-art" id="p1" data-no="المبدأ" data-copy-label="انسخ الحكم" '
                   f'data-law="محكمة النقض" data-lawno="طعن رقم {esc(rec["caseNo"])}">'
                   f'<blockquote class="art-text"><p>{esc(rec["principle"])}</p></blockquote></article>')
    if rec.get('ruling'):
        out.append('<h2 class="lib-h2">نص الحكم</h2><blockquote class="art-text" '
                   'style="background:#f7f4ec;border-radius:12px;padding:14px 18px">' + esc(rec['ruling']) + '</blockquote>')
    if rec.get('source'):
        out.append(f'<p class="lib-src-line">المصدر: <a href="{esc(rec["source"])}" target="_blank" rel="noopener">'
                   'المكتبة القانونية — معالم القانون (نقلًا عن المكتب الفني) ↗</a></p>')
    out.append('<div class="src-note" style="margin-top:18px"><b>قاعدة:</b> النص منقول كما ورد في المصدر، '
               'والرجوع إلى الحكم الأصلي هو المرجع.</div></section>')
    out.append('</main>' + FOOT + SCRIPTS + '</body></html>')
    return url, '\n'.join(out)


def build(batch=400, outdir='.'):
    """يبني الدفعة ويكتب الملفات، ويرجع قائمة الروابط الجديدة."""
    prio = ['oqobat', 'ijraat-jinaiya', 'ithbat', 'amal', 'madani', 'ahwal-1929', 'usra-2000',
            'murafaat', 'tijari', 'taan-naqd', 'shirkat', 'ijar', 'tahkim', 'muhamah',
            'sulta-qadaiya', 'majlis-dawla']
    chosen = []
    seen = set()
    # 1) المواد اللي ليها أسانيد نقض على الموقع
    for (base, n), js in sorted(sanad_of.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        a = by_law.get(base, {}).get(n)
        if a and (base, n) not in seen:
            chosen.append(a)
            seen.add((base, n))
    # 2) مواد القوانين ذات الأولوية
    for s in prio:
        for a in arts:
            if len(chosen) >= batch:
                break
            if a['slug'] == s and (a['law'], a['n']) not in seen:
                chosen.append(a)
                seen.add((a['law'], a['n']))
        if len(chosen) >= batch:
            break
    chosen = chosen[:batch]
    urls = []
    for a in chosen:
        law = laws[a['law']]
        url, page = art_page(a, law, sanad_of.get((a['law'], a['n'])))
        p = f"{outdir}/qanun/{a['slug']}/{a['n']}.html"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(page)
        urls.append(url)
    for j, rec in sorted(idx.items(), key=lambda kv: int(kv[0][1:])):
        url, page = ruling_page(j, rec)
        p = f"{outdir}/naqd/{j}.html"
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(page)
        urls.append(url)
    return urls, len(chosen)


if __name__ == '__main__':
    import sys
    urls, n = build(batch=int(sys.argv[1]) if len(sys.argv) > 1 else 400)
    print('article pages:', n, 'total new urls:', len(urls))
    with open('/tmp/new_urls.json', 'w', encoding='utf-8') as fh:
        json.dump(urls, fh, ensure_ascii=False)
    print('sample:', urls[0] if urls else None)
