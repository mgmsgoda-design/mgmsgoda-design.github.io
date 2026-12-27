#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تركيب دفعة المكتبة القانونية على جذر الموقع.

التشغيل من جذر الموقع بعد فك الأرشيف فيه:
    python3 apply.py

يقوم بأربعة أشياء:
1) يتأكد أن ملفات الدفعة في مكانها.
2) يحدّث قائمة «المكتبة القانونية» في القائمة الجانبية لكل صفحات الموقع (العدد + الروابط).
3) يضيف روابط الصفحات الجديدة إلى sitemap.xml من غير تكرار.
4) يطبع ملخصاً بالأرقام.

آمن للتشغيل أكثر من مرة (idempotent).
"""
import os, re, sys, glob

COUNT = '٣٨٢ قانوناً'
ITEMS = [
 ('mawduat.html', 'حصر موضوعات القضايا'),
 ('qawanin-istisnaiya.html', 'القوانين الخاصة والاستثنائية'),
 ('qanun-madani.html', 'القانون المدني'),
 ('qanun-tijari.html', 'القانون التجاري'),
 ('qanun-oqobat.html', 'قانون العقوبات'),
 ('qanun-ijraat-jinaiya.html', 'الإجراءات الجنائية'),
 ('qanun-murafaat.html', 'المرافعات'),
 ('qanun-amal.html', 'قانون العمل'),
 ('qanun-shirkat.html', 'قانون الشركات'),
 ('qanun-ijar.html', 'إيجار الأماكن'),
 ('qanun-tahkim.html', 'التحكيم'),
 ('qanun-ithbat.html', 'الإثبات'),
 ('qanun-ahwal-1929.html', 'الأحوال الشخصية'),
 ('qanun-usra-2000.html', 'تقاضي الأحوال الشخصية'),
 ('qanun-taan-naqd.html', 'الطعن بالنقض'),
 ('qanun-muhamah.html', 'المحاماة'),
 ('qanun-sulta-qadaiya.html', 'السلطة القضائية'),
 ('qanun-majlis-dawla.html', 'مجلس الدولة'),
]

NAV_RE = re.compile(
    r'(<a class="snav-a[^"]*" href="qawanin\.html">المكتبة القانونية<span class="snav-n">)([^<]*)(</span></a>.*?)(<ul class="snav-sub">)(.*?)(</ul>)',
    re.S)

def patch_nav(html_text):
    m = NAV_RE.search(html_text)
    if not m:
        return html_text, False
    items = ''.join(f'<li><a class="snav-l" href="{h}">{t}</a></li>' for h, t in ITEMS)
    new = html_text[:m.start(2)] + COUNT + html_text[m.end(2):m.start(5)] + items + html_text[m.end(5):]
    return new, True

DOCX_PAGES = [
 ('qanun-madani.html', 'القانون المدني'),
 ('qanun-tijari.html', 'القانون التجاري'),
 ('qanun-oqobat.html', 'قانون العقوبات'),
 ('qanun-ijraat-jinaiya.html', 'قانون الإجراءات الجنائية'),
 ('qanun-murafaat.html', 'قانون المرافعات المدنية والتجارية'),
]

def add_downloads(root):
    done = 0
    for page, name in DOCX_PAGES:
        fp = os.path.join(root, page)
        if not os.path.exists(fp):
            continue
        t = open(fp, encoding='utf-8').read()
        slug = page[len('qanun-'):-len('.html')]
        changed = False
        if f'files/qanun-{slug}.docx' not in t:
            btn = (f'<p class="lib-src-line"><a class="lib-dl" href="files/qanun-{slug}.docx" download>'
                   f'تحميل {name} بصيغة وورد</a></p>')
            if '<h2 class="lib-h2">المحتوى</h2>' in t:
                t = t.replace('<h2 class="lib-h2">المحتوى</h2>', btn + '<h2 class="lib-h2">المحتوى</h2>', 1)
                changed = True
        if 'lib-extra.css' not in t:
            t = t.replace('<link rel="stylesheet" href="assets/library.css">',
                          '<link rel="stylesheet" href="assets/library.css">' + chr(10) +
                          '<link rel="stylesheet" href="assets/lib-extra.css">')
            changed = True
        if changed:
            open(fp, 'w', encoding='utf-8').write(t)
            done += 1
    print(f'أزرار التحميل: أضيفت إلى {done} صفحة قانون')

def main():
    root = os.getcwd()
    # 1) الملفات
    must = ['qawanin.html', 'qawanin-istisnaiya.html', 'mawduat.html'] + [h for h, _ in ITEMS]
    missing = [f for f in must if not os.path.exists(os.path.join(root, f))]
    if missing:
        print('ناقص:', ', '.join(missing[:10]))
        sys.exit(1)

    # 2) القائمة الجانبية
    patched = failed = 0
    for f in glob.glob(os.path.join(root, '*.html')):
        t = open(f, encoding='utf-8').read()
        if 'qawanin.html' not in t:
            continue
        new, ok = patch_nav(t)
        if ok:
            if new != t:
                open(f, 'w', encoding='utf-8').write(new)
                patched += 1
        else:
            failed += 1
    print(f'قائمة المكتبة: تحدّثت في {patched} صفحة، تعذّر التعديل في {failed}')

    # 2ب) أزرار تحميل الوورد في صفحات القوانين الخمسة السابقة
    add_downloads(root)

    # 3) sitemap
    sm = os.path.join(root, 'sitemap.xml')
    new_urls = sorted(set(os.path.basename(p) for p in glob.glob(os.path.join(root, 'qanun-*.html')))
                      | set(os.path.basename(p) for p in glob.glob(os.path.join(root, 'mawdu-*.html')))
                      | {'qawanin.html', 'qawanin-istisnaiya.html', 'mawduat.html'})
    if os.path.exists(sm):
        s = open(sm, encoding='utf-8').read()
        have = set(re.findall(r'<loc>[^<]*/([^<]+)</loc>', s))
        add = [u for u in new_urls if u not in have]
        block = ''.join(
            f'<url><loc>https://mgmsgoda-design.github.io/{u}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>' + chr(10)
            for u in add)
        if add:
            s = s.replace('</urlset>', block + '</urlset>')
            open(sm, 'w', encoding='utf-8').write(s)
        print(f'sitemap: أضيف {len(add)} رابطاً، الإجمالي {len(have) + len(add)}')
    else:
        print('sitemap.xml غير موجود — تخطّي')

    # 4) ملخص
    pages = len(glob.glob(os.path.join(root, 'qanun-*.html')))
    docx = len(glob.glob(os.path.join(root, 'files', '*.docx')))
    print(f'صفحات القوانين في الجذر: {pages} | ملفات وورد: {docx}')

if __name__ == '__main__':
    main()
