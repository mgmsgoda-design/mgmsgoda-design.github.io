# -*- coding: utf-8 -*-
"""يقرا بيانات واجد، يوحّد الأحكام المكرّرة، ويطلع خريطة موضوعات واجد -> صفحات الموضوعات على الموقع."""
import csv, json, glob, re, html, collections

def clean(x):
    return re.sub(r'\s+', ' ', html.unescape(x or '')).strip()

rows = list(csv.DictReader(open('/downloads/wajid-rulings-48-5b55c14d.csv', encoding='utf-8')))
print('rows', len(rows))

J = json.load(open('/downloads/wajid-topics-48-6a0bd494.json', encoding='utf-8'))
topics = {}
for b in J['branches']:
    for t in b['topics']:
        topics[t['topic_id']] = {'topic': clean(t['topic']), 'branch': clean(b['branch']),
                                 'link': t.get('wajid_search_link', '')}
print('topics in json', len(topics))

# توحيد الأحكام
rulings = {}
order = []
for r in rows:
    court = clean(r['المحكمة'])
    appeal = clean(r['رقم الطعن'])
    year = clean(r['السنة القضائية'])
    date = clean(r['تاريخ الحكم'])
    key = (court, appeal, year, date)
    if key not in rulings:
        rulings[key] = {'court': court, 'appeal': appeal, 'year': year, 'date': date,
                        'principle': clean(r['المبدأ']), 'src': clean(r['رابط واجد']),
                        'topics': []}
        order.append(key)
    tid = clean(r['topic_id'])
    if tid not in rulings[key]['topics']:
        rulings[key]['topics'].append(tid)
print('unique rulings', len(rulings))

# مطابقة موضوعات واجد بصفحات الموضوعات على الموقع
site = {}
for f in sorted(glob.glob('/workspace/mirror/gh/mawdu-*.html')):
    h = open(f, encoding='utf-8').read()
    m = re.search(r'<h1>(.*?)</h1>', h, re.S)
    site[re.sub(r'\s+', ' ', html.unescape(m.group(1))).strip()] = f.split('/')[-1]

def norm(s):
    s = re.sub(r'[\u064B-\u0652]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^\w\s]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

site_norm = {norm(k): v for k, v in site.items()}
mapping = {}
unmatched = []
for tid, t in topics.items():
    n = norm(t['topic'])
    if n in site_norm:
        mapping[tid] = site_norm[n]
        continue
    # مطابقة تقريبية: أول كلمتين
    hit = None
    for sn, f in site_norm.items():
        if n.split(' ')[0] in sn and len(n.split(' ')[0]) > 3:
            hit = f
            break
    if hit:
        mapping[tid] = hit
    else:
        unmatched.append((tid, t['topic']))
print('mapped topics', len(mapping), 'unmatched', len(unmatched))
print('unmatched sample', unmatched[:6])

json.dump({'rulings': [dict(rulings[k], key=list(k)) for k in order], 'topics': topics, 'mapping': mapping},
          open('/tmp/wajid.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('written /tmp/wajid.json')
