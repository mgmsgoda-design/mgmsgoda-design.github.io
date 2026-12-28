# -*- coding: utf-8 -*-
"""مولّد صفحات المواد وصفحات أحكام النقض — بدون أي شرح قانوني من عندنا."""
import glob, re, json, html, os, unicodedata

SITE='https://mgmsgoda-design.github.io'
def clean(x):
    x=re.sub(r'<[^>]+>',' ',x or '')
    return re.sub(r'[ \t]+',' ',html.unescape(x)).strip()
def ar(n):
    return str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))

# ---------- 1) سجل القوانين ----------
parts_of={}
hubs={}
for f in sorted(glob.glob('qanun-*.html')):
    h=open(f,encoding='utf-8').read()
    if 'class="art lib-art"' in h:
        base=re.sub(r'-\d+\.html$','.html',f)
        parts_of.setdefault(base,[]).append(f)
    else:
        name=re.search(r'<h1>(.*?)</h1>',h,re.S)
        num=re.search(r'<dt>رقم القانون</dt><dd>(.*?)</dd>',h,re.S)
        gaz=re.search(r'<dt>الجريدة الرسمية</dt><dd>(.*?)</dd>',h,re.S)
        upd=re.search(r'<dt>آخر تحديث للنص</dt><dd>(.*?)</dd>',h,re.S)
        hubs[f]={'name':clean(name.group(1)) if name else '','num':clean(num.group(1)) if num else '',
                 'gaz':clean(gaz.group(1)) if gaz else '','upd':clean(upd.group(1)) if upd else ''}
laws={}
for base,ps in parts_of.items():
    hub=hubs.get(base)
    if not hub: continue
    laws[base]={'hub':base,'name':hub['name'],'num':hub['num'],'gaz':hub['gaz'],'upd':hub['upd'],'parts':sorted(ps)}
print('laws with parts:',len(laws))

# ---------- 2) المواد ----------
def slug(base):
    s=base.replace('qanun-','').replace('.html','')
    return s
arts=[]   # dict
for base,info in laws.items():
    for p in info['parts']:
        h=open(p,encoding='utf-8').read()
        for m in re.finditer(r'<article class="art lib-art" id="m(\d+)">(.*?)</article>', h, re.S):
            n=int(m.group(1)); body=m.group(2)
            no=re.search(r'class="art-no">(.*?)</span>', body, re.S)
            tx=re.search(r'<blockquote class="art-text">(.*?)</blockquote>', body, re.S)
            paras=[clean(x) for x in re.findall(r'<p>(.*?)</p>', tx.group(1) if tx else body, re.S)]
            paras=[x for x in paras if x]
            if not paras: continue
            arts.append({'law':base,'slug':slug(base),'n':n,'no':clean(no.group(1)) if no else 'المادة '+ar(n),
                         'part':p,'paras':paras})
print('articles:',len(arts))
by_law={}
for a in arts: by_law.setdefault(a['law'],{})[a['n']]=a

# ---------- 3) أسانيد النقض المرتبطة ----------
sanad_of={}
for f in sorted(glob.glob('mawdu-*.html')):
    h=open(f,encoding='utf-8').read()
    js=re.findall(r'href="naqd\.html#(j\d+)"', h)
    if not js: continue
    for href in re.findall(r'href="(qanun-[^"#]+#m\d+)"', h):
        page,aid=href.split('#')
        if page not in laws: continue
        n=int(aid[1:])
        sanad_of.setdefault((page,n),set()).update(js)
print('mapped article->sanads:',len(sanad_of))
idx=json.load(open('assets/naqd-index.json',encoding='utf-8'))
json.dump({'laws':{k:{kk:vv for kk,vv in v.items()} for k,v in laws.items()},
           'sanad_of':{f'{k[0]}|{k[1]}':sorted(v) for k,v in sanad_of.items()}},
          open('/tmp/registry.json','w',encoding='utf-8'), ensure_ascii=False)
json.dump([{k:v for k,v in a.items() if k!='paras'} for a in arts], open('/tmp/arts.json','w',encoding='utf-8'), ensure_ascii=False)
print('registry written')
