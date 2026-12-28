# -*- coding: utf-8 -*-
import re, io, sys

PARSER = '''
U = {'الأولى': 1, 'الأول': 1, 'الثانية': 2, 'الثالثة': 3, 'الرابعة': 4, 'الخامسة': 5, 'السادسة': 6,
     'السابعة': 7, 'الثامنة': 8, 'التاسعة': 9, 'العاشرة': 10, 'الحادية': 1, 'الحادي': 1}
T = {'العشرون': 20, 'العشرين': 20, 'الثلاثون': 30, 'الثلاثين': 30, 'الأربعون': 40, 'الأربعين': 40,
     'الخمسون': 50, 'الخمسين': 50, 'الستون': 60, 'الستين': 60, 'السبعون': 70, 'السبعين': 70,
     'الثمانون': 80, 'الثمانين': 80, 'التسعون': 90, 'التسعين': 90}
H = {'المائة': 100, 'مائة': 100, 'المائتان': 200, 'مائتان': 200, 'الثلاثمائة': 300, 'ثلاثمائة': 300}


def parse_label(s):
    if not s:
        return None
    m = re.search(r'[0-9\\u0660-\\u0669]+', s)
    if m:
        d = ''.join(str('٠١٢٣٤٥٦٧٨٩'.index(c)) if c in '٠١٢٣٤٥٦٧٨٩' else c for c in m.group(0))
        try:
            return int(d)
        except ValueError:
            return None
    w = re.sub(r'^\\s*المادة\\s*', '', s).replace('ـ', '').replace('و', ' ')
    toks = [t for t in re.split(r'\\s+', w) if t]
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

'''

src = open('gen_pages.py', encoding='utf-8').read()
if 'def parse_label' not in src:
    src = src.replace("SITE = 'https://mgmsgoda-design.github.io'",
                      "SITE = 'https://mgmsgoda-design.github.io'\n" + PARSER, 1)
src = src.replace("            n = int(m.group(1))", "            raw = int(m.group(1))", 1)
anchor = "            no = re.search(r'class=\"art-no\">(.*?)</span>', body, re.S)"
assert anchor in src, 'anchor missing'
src = src.replace(anchor, anchor + """
            label = clean(no.group(1)) if no else ''
            n = parse_label(label)
            if n is None:
                n = raw + 1""", 1)
src = src.replace("if not paras or n == 0:", "if not paras:", 1)
src = src.replace("'no': clean(no.group(1)) if no else 'المادة ' + ar(n),",
                  "'no': label or 'المادة ' + ar(n),", 1)
open('gen_pages.py', 'w', encoding='utf-8').write(src)
print('patched', 'parse_label' in src, 'raw' in src)
