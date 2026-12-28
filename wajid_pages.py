# -*- coding: utf-8 -*-
"""توليد صفحة لكل حكم من أحكام واجد (١١٩٦ حكماً) + فهارسها."""
import json, os, re, html

SITE = 'https://mgmsgoda-design.github.io'
D = json.load(open('/tmp/wajid.json', encoding='utf-8'))
RUL = D['rulings']
TOPICS = D['topics']
MAP = D['mapping']


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def esc(s):
    return html.escape(s or '', quote=True)


def ardate(iso):
    m = re.match(r'(\d{4})-(\d{2})-(\d{2})', iso or '')
    if not m:
        return iso or ''
    y, mo, d = m.groups()
    return f"{ar(int(d))}/{ar(int(mo))}/{ar(y)}"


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
        '<p class="foot-note">هذا الموقع للتعريف والتوعية القانونية، ولا يُعد إعلاناً أو وعداً بنتيجة، ولا استشارة لحالة بعينها. '
        'النصوص المنشورة منقولة من مصادرها المذكورة مع كل مادة وكل حكم، والشرح اجتهاد توضيحي.</p>\n'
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


def slug_for(r, used):
    a = re.sub(r'[^\d]', '', r['appeal']) or 'x'
    y = re.sub(r'[^\d]', '', r['year']) or '0'
    d = re.sub(r'\D', '', r['date'])[:8] or '0'
    base = f"w{a}-{y}-{d}"
    s = base
    i = 2
    while s in used:
        s = f"{base}-{i}"
        i += 1
    used.add(s)
    return s


def build():
    os.makedirs('naqd', exist_ok=True)
    used = set()
    for f in os.listdir('naqd'):
        used.add(f[:-5])
    out = []
    by_topic = {}
    for r in RUL:
        s = slug_for(r, used)
        r['slug'] = s
        for t in r['topics']:
            by_topic.setdefault(t, []).append(r)
    for r in RUL:
        t0 = TOPICS.get(r['topics'][0], {}) if r['topics'] else {}
        topic_name = t0.get('topic', '')
        title = f"طعن رقم {ar(r['appeal']) if r['appeal'].isdigit() else r['appeal']} لسنة {ar(r['year']) if r['year'].isdigit() else r['year']} ق" + (f": {topic_name}" if topic_name else '')
        url = f"{SITE}/naqd/{r['slug']}.html"
        desc = (topic_name + ' — ' if topic_name else '') + f"مبدأ محكمة النقض في طعن رقم {r['appeal']} لسنة {r['year']}" + \
               (f"، جلسة {ardate(r['date'])}" if r['date'] else '')
        schema = {"@context": "https://schema.org", "@type": "Article", "headline": title, "inLanguage": "ar",
                  "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "articleBody": r['principle'],
                  "publisher": {"@type": "Organization", "name": "محمد جوده للمحاماة", "url": SITE + "/"}, "url": url}
        b = [page_head(title, desc, url, schema)]
        crumb = '<a href="/naqd.html">أحكام محكمة النقض</a>'
        if t0 and t0.get('branch'):
            crumb += ' ← ' + esc(t0['branch'])
        b.append(f'<section class="wrap page-head"><p class="lib-crumb">{crumb} ← طعن رقم {esc(r["appeal"])}</p>'
                 f'<h1>{esc(title)}</h1><p class="lede">{esc(r["court"])}'
                 f'{" · جلسة " + ardate(r["date"]) if r["date"] else ""}</p></section>')
        b.append('<section class="wrap"><dl class="lib-meta">')
        b.append(f'<div><dt>المحكمة</dt><dd>{esc(r["court"])}</dd></div>')
        b.append(f'<div><dt>رقم الطعن</dt><dd>{esc(r["appeal"])}</dd></div>')
        b.append(f'<div><dt>السنة القضائية</dt><dd>{esc(r["year"])}</dd></div>')
        if r['date']:
            b.append(f'<div><dt>تاريخ الجلسة</dt><dd>{ardate(r["date"])}</dd></div>')
        if topic_name:
            b.append(f'<div><dt>الموضوع</dt><dd>{esc(topic_name)}</dd></div>')
        b.append('</dl>')
        b.append('<h2 class="lib-h2">المبدأ</h2>'
                 f'<article class="art lib-art" id="p1" data-no="المبدأ" data-copy-label="انسخ الحكم" '
                 f'data-law="{esc(r["court"])}" data-lawno="طعن رقم {esc(r["appeal"])} لسنة {esc(r["year"])}">'
                 f'<blockquote class="art-text"><p>{esc(r["principle"])}</p></blockquote></article>')
        # موضوعات الحكم + لينكات
        if r['topics']:
            b.append('<h2 class="lib-h2">الموضوع على الموقع</h2><ul class="lib-toc">')
            for t in r['topics']:
                f = MAP.get(t)
                if f:
                    b.append(f'<li><a href="/{f}">{esc(TOPICS[t]["topic"])}<span>صفحة الموضوع</span></a></li>')
            b.append('</ul>')
        # أحكام أخرى في نفس الموضوع
        others = [x for x in by_topic.get(r['topics'][0], []) if x['slug'] != r['slug']][:4] if r['topics'] else []
        if others:
            b.append('<h2 class="lib-h2">أحكام أخرى في الموضوع نفسه</h2><ul class="lib-toc">')
            for o in others:
                b.append(f'<li><a href="/naqd/{o["slug"]}.html">طعن رقم {esc(o["appeal"])} لسنة {esc(o["year"])} ق'
                         f'<span>{ardate(o["date"])}</span></a></li>')
            b.append('</ul>')
        if r['src']:
            b.append(f'<p class="lib-src-line">المصدر: <a href="{esc(r["src"])}" target="_blank" rel="noopener">'
                     'واجد — موسوعة واجد (فتح البحث في واجد برقم الطعن) ↗</a></p>')
        b.append('<div class="src-note" style="margin-top:18px"><b>قاعدة:</b> نص المبدأ منقول كما ورد في المصدر، '
                 'والرجوع إلى الحكم الأصلي هو المرجع.</div></section>')
        b.append('</main>' + FOOT + SCRIPTS + '</body></html>')
        open(f"naqd/{r['slug']}.html", 'w', encoding='utf-8').write('\n'.join(b))
        out.append(url)
    json.dump({r['slug']: {'appeal': r['appeal'], 'year': r['year'], 'date': r['date'], 'court': r['court'],
                           'topics': r['topics'], 'principle': r['principle'][:400]}
               for r in RUL}, open('/tmp/wajid_slugs.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('ruling pages:', len(out))
    return out, by_topic


if __name__ == '__main__':
    urls, by_topic = build()
    print('sample', urls[0])
    print('topics with rulings:', len(by_topic), 'counts sample:', [len(v) for v in list(by_topic.values())[:5]])
