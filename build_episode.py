# -*- coding: utf-8 -*-
"""يبني صفحة حلقة من episode_template.html + episodes/<slug>.json
ويضيفها في sitemap.xml وفي assets/search-index.json
التشغيل: python3 build_episode.py episodes/m336-nasb.json
"""
import json, os, re, sys, html

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
BASE = 'https://mgmsgoda-design.github.io'

def esc(s):
    return html.escape(s, quote=False)

def absolutize(doc):
    """صفحة داخل مجلد: تحويل كل الروابط النسبية إلى جذرية /..."""
    def fix_attr(m):
        attr, val = m.group(1), m.group(2)
        if re.match(r'^(https?:|//|/|#|mailto:|tel:|javascript:|data:)', val):
            return m.group(0)
        return '%s="/%s"' % (attr, val)
    doc = re.sub(r'(href|src)="([^"]+)"', fix_attr, doc)
    def fix_srcset(m):
        parts = []
        for item in m.group(1).split(','):
            u = item.strip().split(' ')
            if u and not re.match(r'^(https?:|//|/|data:)', u[0]):
                u[0] = '/' + u[0]
            parts.append(' '.join(u))
        return 'srcset="%s"' % ', '.join(parts)
    return re.sub(r'srcset="([^"]+)"', fix_srcset, doc)

def render(data):
    tpl = open('episode_template.html', encoding='utf-8').read()
    slug = data['slug']
    url = f"{BASE}/episodes/{slug}.html"

    yt = data.get('yt_main') or ''
    short = data.get('yt_short') or ''
    if yt:
        top = ('<p class="lib-src-line"><a class="lib-dl" href="%s" target="_blank" rel="noopener">'
               'شاهد الحلقة على يوتيوب ↗</a>%s</p>') % (
            yt, (' <a class="lib-dl" href="%s" target="_blank" rel="noopener">شورت</a>' % short) if short else '')
        bottom = ('<p class="lib-src-line"><a class="lib-dl" href="%s" target="_blank" rel="noopener">'
                  'شاهد الحلقة على يوتيوب ↗</a>%s</p>') % (
            yt, (' <a class="lib-dl" href="%s" target="_blank" rel="noopener">شورت</a>' % short) if short else '')
    else:
        top = ('<p class="lib-src-line"><span class="lib-dl">الحلقة في الإنتاج — '
               'رابط يوتيوب هيُضاف هنا عند النشر</span></p>')
        bottom = top

    case = '\n'.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), esc(v)) for k, v in data.get('case', []))
    def one_source(x):
        if x.get('href'):
            return '<li><a href="%s" target="_blank" rel="noopener">%s ↗</a></li>' % (x['href'], esc(x['label']))
        return '<li>%s</li>' % esc(x['label'])
    srcs = '\n'.join(one_source(x) for x in data.get('sources', []))
    rel = ' · '.join('<a href="%s">%s</a>' % (r['href'], esc(r['label'])) for r in data.get('related', []))
    art_src = ''
    for a in (data.get('article_src') or []):
        art_src += ('<a class="art-src" href="%s" target="_blank" rel="noopener">%s ↗</a> '
                    % (a['href'], esc(a['label'])))
    case_src = ''
    if data.get('case_src'):
        c = data['case_src']
        case_src = ('<p class="lib-src-line"><a class="lib-dl" href="%s" target="_blank" rel="noopener">%s ↗</a></p>'
                    % (c['href'], esc(c['label'])))

    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Article", "headline": data['h1'], "description": data['meta_desc'],
             "inLanguage": "ar", "url": url,
             "mainEntityOfPage": url,
             "about": {"@type": "Legislation", "name": data['article_law'], "legislationIdentifier": data['article_no']},
             "publisher": {"@type": "Person", "name": "محمد جوده", "url": BASE + "/index.html"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "فيديو", "item": BASE + "/videos.html"},
                {"@type": "ListItem", "position": 2, "name": data['crumb'], "item": url}]},
        ]}
    if yt:
        ld["@graph"].append({"@type": "VideoObject", "name": data['h1'], "description": data['meta_desc'],
                             "embedUrl": yt, "contentUrl": yt})

    out = tpl
    vals = {
        'TITLE': esc(data['title']), 'META_DESC': esc(data['meta_desc']),
        'OG_TITLE': esc(data.get('og_title') or data['h1']), 'OG_DESC': esc(data['meta_desc']),
        'CANONICAL': url, 'JSONLD': json.dumps(ld, ensure_ascii=False),
        'CRUMB': esc(data['crumb']), 'H1': esc(data['h1']), 'LEDE': esc(data['lede']),
        'VIDEO_TOP': top, 'VIDEO_BOTTOM': bottom,
        'ANCHOR': data.get('anchor', slug), 'ARTICLE_NO': esc(data['article_no']),
        'ARTICLE_LAW': esc(data['article_law']), 'ARTICLE_TITLE': esc(data['article_title']),
        'ARTICLE_TEXT': esc(data['article_text']), 'ARTICLE_SRC': art_src,
        'EXPLAIN': data['explain_html'], 'PRINCIPLE': esc(data['principle']),
        'CASE': case, 'CASE_SRC': case_src,
        'CASE_NOTE': ('<p class="lib-src-line">%s</p>' % data['case_note']) if data.get('case_note') else '', 'SOURCES': srcs, 'RELATED': rel,
    }
    for k, v in vals.items():
        out = out.replace('{{%s}}' % k, v)
    out = absolutize(out)
    left = re.findall(r'\{\{(\w+)\}\}', out)
    assert not left, 'unfilled tokens: %s' % left
    open('episodes/%s.html' % slug, 'w', encoding='utf-8').write(out)

    # sitemap
    sm = open('sitemap.xml', encoding='utf-8').read()
    loc = '<url><loc>%s</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>' % url
    if url not in sm:
        sm = sm.replace('</urlset>', loc + '\n</urlset>')
        open('sitemap.xml', 'w', encoding='utf-8').write(sm)

    # search index
    si = json.load(open('assets/search-index.json', encoding='utf-8'))
    si = [x for x in si if x.get('u') != '/episodes/%s.html' % slug]
    si.insert(0, {"u": "/episodes/%s.html" % slug, "t": data['title'], "h": data['h1'],
                  "d": data['meta_desc'], "k": data.get('keywords', ''), "s": "فيديو"})
    json.dump(si, open('assets/search-index.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('wrote episodes/%s.html (%d bytes), sitemap ok, search-index %d' % (
        slug, len(out), len(si)))

if __name__ == '__main__':
    render(json.load(open(sys.argv[1], encoding='utf-8')))
