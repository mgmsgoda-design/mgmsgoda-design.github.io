# -*- coding: utf-8 -*-
"""يبني كروت صفحة الفيديوهات من assets/videos.json.

إضافة حلقة جديدة = سطر واحد (كائن JSON) في أول القائمة في assets/videos.json،
ثم:  python3 build_videos.py
الترتيب: من الأحدث للأقدم = ترتيب القائمة نفسه (الأحدث فوق).
"""
import json, re, html, os
ROOT = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(ROOT, 'assets/videos.json'), encoding='utf-8'))

def card(v):
    t = html.escape(v['title']); d = html.escape(v['desc']); tag = html.escape(v.get('tag',''))
    yt = html.escape(v.get('youtube') or '', quote=True)
    sh = v.get('short','')
    rel = v.get('related','')
    ep = v.get('episode','')
    if ep:
        # صفحة الحلقة هي الوجهة الأساسية، ويوتيوب جنبها
        links = f'<a class="vid-main" href="{html.escape(ep,quote=True)}">صفحة الحلقة — النص والشرح</a>'
        if v.get('youtube'):
            links += f' <a class="vid-alt" href="{yt}" target="_blank" rel="noopener">يوتيوب ↗</a>'
        if sh:
            links += f' <a class="vid-alt" href="{html.escape(sh,quote=True)}" target="_blank" rel="noopener">شورت</a>'
    else:
        links = f'<a class="vid-main" href="{yt}" target="_blank" rel="noopener">شاهد الحلقة على يوتيوب ↗</a>'
        if sh:
            links += f' <a class="vid-alt" href="{html.escape(sh,quote=True)}" target="_blank" rel="noopener">شورت</a>'
        if rel:
            links += f' <a class="vid-alt" href="{html.escape(rel,quote=True)}">التفاصيل المكتوبة</a>'
    return (f'<article class="card vid-card">'
            + (f'<span class="n">{tag}</span>' if tag else '')
            + f'<h3>{t}</h3><p>{d}</p><p class="vid-links">{links}</p></article>')

block = '<div class="cards" style="grid-template-columns:1fr">\n' + '\n'.join(card(v) for v in data) + '\n</div>'
p = os.path.join(ROOT, 'videos.html')
s = open(p, encoding='utf-8').read()
s2, n = re.subn(r'(<!-- videos:start -->).*?(<!-- videos:end -->)',
                lambda m: m.group(1) + '\n' + block + '\n' + m.group(2), s, flags=re.S)
if n != 1:
    raise SystemExit('markers not found')
open(p, 'w', encoding='utf-8').write(s2)
print('episodes:', len(data), '| page updated')
