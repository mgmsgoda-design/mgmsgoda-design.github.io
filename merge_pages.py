# -*- coding: utf-8 -*-
"""يدمج دفعات المحتوى (رجال القانون، أحكام، تاريخ، اتفاقيات، أدب) في الموقع بالشكل الموحّد."""
import json, os, re, glob, html

SITE = 'https://mgmsgoda-design.github.io'
REPO = '/workspace/mirror/gh'


def esc(s):
    return html.escape(s or '', quote=True)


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


def wrap(meta, body):
    title = meta.get('title') or ''
    desc = meta.get('description') or ''
    path = meta['path']
    canon = SITE + path
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
              "inLanguage": "ar", "mainEntityOfPage": {"@type": "WebPage", "@id": canon},
              "publisher": {"@type": "Organization", "name": "محمد جوده للمحاماة", "url": SITE + "/"},
              "url": canon}
    if meta.get('image'):
        schema['image'] = meta['image']
    if meta.get('source'):
        schema['isBasedOn'] = meta['source']
    head = ('<!DOCTYPE html>\n<html lang="ar" dir="rtl">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n'
            '<meta name="theme-color" content="#17335c">\n'
            '<meta property="og:type" content="article"><meta property="og:locale" content="ar_EG">'
            '<meta property="og:site_name" content="محمد جوده">\n'
            f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:url" content="{canon}"><meta property="og:image" content="{esc(meta.get("image") or SITE + "/assets/logo.png")}">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<link rel="canonical" href="{canon}">\n{CSS}\n'
            f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>\n'
            '</head>\n<body>\n' + HEAD_NAV + '\n<main>\n')
    crumb = ''
    if meta.get('section_page') and meta.get('section'):
        crumb = f'<p class="lib-crumb"><a href="{meta["section_page"]}">{esc(meta["section"])}</a></p>'
    out = head + crumb + body + '\n</main>\n' + FOOT + SCRIPTS + '\n</body>\n</html>\n'
    return out


def main():
    urls = []
    written = 0
    for mf in sorted(glob.glob('/tmp/merge/*/*/manifest.json')):
        base = os.path.dirname(mf)
        M = json.load(open(mf, encoding='utf-8'))
        for p in M.get('pages', []):
            src = os.path.join(base, p['file'])
            if not os.path.exists(src):
                print('MISSING', src)
                continue
            frag = open(src, encoding='utf-8').read()
            m = re.search(r'<main[^>]*>(.*?)</main>', frag, re.S)
            body = m.group(1).strip() if m else frag
            # شيل بلوك «شارك الصفحة» لو موجود
            body = re.sub(r'<section[^>]*>\s*<h2[^>]*>شارك الصفحة.*?</section>', '', body, flags=re.S)
            body = re.sub(r'<div[^>]*>\s*<h2[^>]*>شارك الصفحة.*?</div>\s*</section>', '', body, flags=re.S)
            page = wrap(p, body)
            dest = os.path.join(REPO, p['path'].lstrip('/'))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, 'w', encoding='utf-8').write(page)
            urls.append(SITE + p['path'])
            written += 1
        print(os.path.basename(base), len(M.get('pages', [])))
    print('pages written:', written)
    json.dump(urls, open('/tmp/merge_urls.json', 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
