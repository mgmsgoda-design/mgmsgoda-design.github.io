# -*- coding: utf-8 -*-
"""يحسب أرقام أقسام الموقع من الملفات نفسها ويكتبها في:
   1) assets/nav.js  (SITE_COUNTS — العدادات اللي بتظهر في القايمة)
   2) الـ<span class="snav-n"> في كل صفحات HTML
   3) كروت الأقسام في الصفحة الرئيسية
التشغيل:  python3 build_counts.py
"""
import re, glob, json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))

def count_articles(paths):
    n = 0
    for p in paths:
        if os.path.exists(p):
            n += len(re.findall(r'<article\b', open(p, encoding='utf-8').read()))
    return n

def law_pages():
    n = 0
    for f in glob.glob('qanun-*.html'):
        s = open(f, encoding='utf-8', errors='ignore').read()
        if '<dt>رقم القانون</dt>' in s:
            n += 1
    return n

mawad_pages = sorted(glob.glob('mawad.html')) + sorted(glob.glob('mawad/p*.html'))
cards = 0
for f in ['rijalu-qanun.html', 'rijalu-qanun/p2.html', 'rijalu-qanun/p3.html']:
    if os.path.exists(f):
        cards += len(re.findall(r'<article class="person">', open(f, encoding='utf-8').read()))

def n_faq():
    return len(re.findall(r'<details class="faq"', open('asila.html', encoding='utf-8').read()))

def n_nam():
    return len(re.findall(r'class="nm-card"', open('namadhij.html', encoding='utf-8').read()))

def vlabel():
    n = len(json.load(open('assets/videos.json', encoding='utf-8')))
    return f"{ar(n)} حلقة" if n == 1 else (f"{ar(n)} حلقات" if n else '٠ حلقات')

C = {
    'أدلة عملية': f"{ar(len(glob.glob('dalil-*.html')))} أدلة",
    'شرح المواد': f"{ar(count_articles(mawad_pages))} مادة",
    'فلسفة القانون': f"{ar(len(glob.glob('falsafa-*.html')))} نصاً",
    'المنطق والعلوم': f"{ar(len(glob.glob('mantiq-*.html')))} مقالاً",
    'أدب الجريمة والقانون': f"{ar(len(glob.glob('adab-*.html')))} عملاً",
    'أبحاث': f"{ar(len(glob.glob('abhath-*.html')))} أبحاث",
    'أسئلة شائعة': f"{ar(n_faq())} سؤالاً",
    'رجال القانون': f"{ar(cards)} شخصية",
    'أحكام محكمة النقض': f"{ar(len(glob.glob('naqd/*.html')))} حكماً",
    'المصطلحات القانونية': f"{ar(count_articles(['mustalahat.html']))} مصطلحاً",
    'المكتبة القانونية': f"{ar(law_pages())} قانوناً",
    'المواعيد والإجراءات': f"{ar(len(re.findall(r'<tr', open('mawaid.html', encoding='utf-8').read()))-1)} مواعيد",
    'نماذج وصيغ': f"{ar(n_nam())} نماذج",
    'قاموس مبادئ النقض': 'قيد البناء',
    'التاريخ والقانون': f"{ar(len(glob.glob('tarikh-*.html')))} حقب",
    'الاتفاقيات الدولية': f"{ar(len(glob.glob('itifaq-*.html')))} اتفاقية",
    'أخبار قانونية': f"{ar(count_articles(['akhbar.html']))} أخبار",
    'فيديو': vlabel(),
}

# 1ب) أرقام مكتوبة في نصوص الصفحات (lede) — تتزامن مع العدّ الفعلي
TEXT = {
    'asila.html':     ('سؤالاً', C['أسئلة شائعة'].split()[0]),
    'namadhij.html':  ('نماذج',  C['نماذج وصيغ'].split()[0]),
    'mustalahat.html':('مصطلحاً', C['المصطلحات القانونية'].split()[0]),
    'mawaid.html':    ('ميعاداً', C['المواعيد والإجراءات'].split()[0]),
    'naqd.html':      ('حكماً منشوراً', C['أحكام محكمة النقض'].split()[0]),
    'naqd-fihris.html':('حكماً منشوراً', C['أحكام محكمة النقض'].split()[0]),
    'qawanin.html':   ('قانوناً', C['المكتبة القانونية'].split()[0]),
}
for f, (word, num) in TEXT.items():
    s = open(f, encoding='utf-8').read(); o = s
    s = re.sub(r'[٠-٩0-9]+(\s*)' + re.escape(word), num + r'\1' + word, s)
    if f == 'naqd-fihris.html':
        s = re.sub(r'[٠-٩0-9]+(\s*)حكماً(\s*)←', C['أحكام محكمة النقض'].split()[0] + r'\1حكماً\2←', s)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)

# 1) nav.js
p = 'assets/nav.js'; s = open(p, encoding='utf-8').read()
js = json.dumps(C, ensure_ascii=False)
s2, n = re.subn(r'var SITE_COUNTS=\{.*?\};', 'var SITE_COUNTS=' + js + ';', s, count=1, flags=re.S)
assert n == 1, 'SITE_COUNTS not found'
open(p, 'w', encoding='utf-8').write(s2)

# 2) spans in every page
RX = re.compile(r'([^<>]{2,30})<span class="snav-n">[^<]*</span>')
def fix_spans(m):
    lab = m.group(1).strip()
    if lab in C:
        return lab + f'<span class="snav-n">{C[lab]}</span>'
    return m.group(0)
changed = 0
for f in glob.glob('*.html') + glob.glob('*/*.html') + glob.glob('*/*/*.html'):
    s = open(f, encoding='utf-8', errors='ignore').read(); o = s
    s = RX.sub(fix_spans, s)
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); changed += 1

# 3) home cards  (span.n carries the whole label)
s = open('index.html', encoding='utf-8').read(); o = s
for href, label in [('mawad.html', 'شرح المواد'), ('naqd.html', 'أحكام محكمة النقض'),
                    ('rijalu-qanun.html', 'رجال القانون'), ('adab.html', 'أدب الجريمة والقانون'),
                    ('falsafa.html', 'فلسفة القانون'), ('abhath.html', 'أبحاث'),
                    ('akhbar.html', 'أخبار قانونية'), ('videos.html', 'فيديو')]:
    s = re.sub(r'(<a class="card" href="' + re.escape(href) + r'"><span class="n">)[^<]*(</span>)',
               lambda m: m.group(1) + C[label] + m.group(2), s)
if s != o:
    open('index.html', 'w', encoding='utf-8').write(s)
    print('home cards updated')

print(json.dumps(C, ensure_ascii=False, indent=1))
print('pages changed:', changed)
