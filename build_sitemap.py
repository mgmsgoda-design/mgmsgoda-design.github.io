# -*- coding: utf-8 -*-
"""يبني sitemap index + ملفات فرعية حسب القسم، بـlastmod حقيقي من تاريخ آخر كوميت.

الاستخدام:  python3 build_sitemap.py [--no-live-check]
المخرجات:  /sitemap.xml (index) + /sitemaps/sitemap-<قسم>[-n].xml
قواعد: لينك واحد لكل صفحة، absolute https، canonical ذاتي، مفيش noindex، مفيش redirect،
مفيش priority ولا changefreq، و٥٠٠ لينك كحد أقصى للملف.
"""
import os, re, subprocess, sys, glob, json

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
BASE = 'https://mgmsgoda-design.github.io'
MAX = 500
SKIP_DIRS = {'.git', 'assets', 'files', 'node_modules', 'sitemaps'}
SKIP_FILES = re.compile(r'^(google[0-9a-f]+\.html|404\.html)$')

def git_dates():
    """خريطة ملف -> تاريخ آخر كوميت حقيقي للملف.

    الكوميتات اللي بتمس أكتر من نص ملفات الموقع بتتحسب «دهان شامل» (زي تغيير اسم
    على كل الصفحات) وبتتجاهل، عشان lastmod يفضل يعبّر عن تغيّر الصفحة نفسها مش عن
    تاريخ بناء الموقع. لو ملف مالوش غير كوميتات شاملة، بناخد أحدثها.
    """
    out = subprocess.run(['git', 'log', '--format=C%x09%H%x09%cI', '--name-only'],
                         capture_output=True, text=True).stdout
    commits, cur, files = [], None, []
    for line in out.splitlines():
        if line.startswith('C\t'):
            if cur:
                commits.append((cur, files))
            _, h, d = line.split('\t')
            cur, files = (h, d), []
        elif line.strip():
            files.append(line.strip())
    if cur:
        commits.append((cur, files))
    all_html = {f for _, fs in commits for f in fs if f.endswith('.html')}
    total = max(len(all_html), 1)
    dates, fallback = {}, {}
    for (h, d), fs in commits:                      # git log = الأحدث الأول
        sweep = sum(1 for f in fs if f.endswith('.html')) > 0.5 * total
        for f in fs:
            if f in dates:
                continue
            if sweep:
                fallback.setdefault(f, d)
            else:
                dates[f] = d
    for f, d in fallback.items():
        dates.setdefault(f, d)
    return dates

def pages():
    """كل صفحة HTML قابلة للفهرسة: canonical ذاتي، مفيش noindex، مش ملف تحقق."""
    found = []
    for root, dirs, fs in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in fs:
            if not fn.endswith('.html') or SKIP_FILES.match(fn):
                continue
            p = os.path.relpath(os.path.join(root, fn), '.').replace(os.sep, '/')
            s = open(p, encoding='utf-8', errors='ignore').read(30000)
            if re.search(r'<meta[^>]+name="robots"[^>]+noindex', s, re.I):
                continue
            m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
            if not m:
                continue
            canon = m.group(1).strip()
            url = BASE + '/' + ('' if p == 'index.html' else p)
            if canon.rstrip('/') != url.rstrip('/'):
                continue          # صفحة تحويل أو canonical مختلف
            found.append((url, p))
    return found

def section(url, path):
    if path.startswith('naqd/') or path in ('naqd.html', 'naqd-fihris.html'):
        return 'naqd'
    if path.startswith('qanun/'):
        return 'qanun-articles'
    if path.startswith('qanun-') or path == 'qawanin.html':
        return 'qanun'
    if path.startswith('mawad') or path in ('mustalahat.html', 'mawaid.html', 'namadhij.html', 'asila.html'):
        return 'mawad'
    if path.startswith('rijalu-qanun') or path.startswith('rajul-'):
        return 'rijalu'
    if path.startswith('adab') :
        return 'adab'
    return 'pages'

def main():
    dates = git_dates()
    items = pages()
    groups = {}
    for url, p in items:
        groups.setdefault(section(url, p), []).append((url, dates.get(p, '')))

    os.makedirs('sitemaps', exist_ok=True)
    for old in glob.glob('sitemaps/*.xml'):
        os.remove(old)

    index_entries, written = [], []
    for name in sorted(groups):
        urls = sorted(groups[name])
        chunks = [urls[i:i + MAX] for i in range(0, len(urls), MAX)]
        for i, chunk in enumerate(chunks, 1):
            fname = 'sitemap-%s%s.xml' % (name, '' if len(chunks) == 1 else '-%d' % i)
            body = ['<?xml version="1.0" encoding="UTF-8"?>',
                    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
            last = ''
            for url, lm in chunk:
                body.append('<url><loc>%s</loc>%s</url>' % (
                    url, ('<lastmod>%s</lastmod>' % lm) if lm else ''))
                if lm and lm > last:
                    last = lm
            body.append('</urlset>')
            open('sitemaps/' + fname, 'w', encoding='utf-8').write('\n'.join(body) + '\n')
            index_entries.append((BASE + '/sitemaps/' + fname, last))
            written.append((fname, len(chunk), last))

    body = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lm in index_entries:
        body.append('<sitemap><loc>%s</loc>%s</sitemap>' % (loc, ('<lastmod>%s</lastmod>' % lm) if lm else ''))
    body.append('</sitemapindex>')
    open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(body) + '\n')

    print(json.dumps({'files': written, 'total_urls': sum(w[1] for w in written)}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
