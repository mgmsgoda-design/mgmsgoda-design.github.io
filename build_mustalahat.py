# -*- coding: utf-8 -*-
"""موسوعة المصطلحات القانونية — مبنية من شرح المواد المنشور نفسه (بمصادره)."""
import re, html as H, json

R = '/workspace/mirror/gh'
src = open(R + '/mawad.html', encoding='utf-8').read() + open(R + '/mawad/p2.html', encoding='utf-8').read()

# استخراج بطاقات المواد
arts = re.findall(r'<article class="art" id="([^"]+)".*?</article>', src, re.S)
blocks = re.findall(r'(<article class="art" id="[^"]+".*?</article>)', src, re.S)
terms = []
for b in blocks:
    aid = re.search(r'id="([^"]+)"', b).group(1)
    title = re.search(r'<h3 class="art-title">(.*?)</h3>', b, re.S)
    title = re.sub('<[^>]+>', '', title.group(1)).strip() if title else ''
    law = re.search(r'<span class="tag">([^<]+)</span>', b)
    law = law.group(1).strip() if law else ''
    artno = re.search(r'<span class="art-no">([^<]+)</span>', b)
    artno = artno.group(1).strip() if artno else ''
    text = re.search(r'<blockquote class="art-text">(.*?)</blockquote>', b, re.S)
    text = text.group(1) if text else ''
    dd = re.search(r'<dt>ما تعطيه لك المادة</dt><dd>(.*?)</dd>', b, re.S)
    give = re.sub('<[^>]+>', '', dd.group(1)).strip() if dd else ''
    why = re.search(r'<dt>أي مشكلة تحل</dt><dd>(.*?)</dd>', b, re.S)
    why = re.sub('<[^>]+>', '', why.group(1)).strip() if why else ''
    terms.append({'id': aid, 't': title, 'law': law, 'no': artno, 'text': text,
                  'give': give, 'why': why})

print('terms', len(terms))

def short(s, n=180):
    s = re.sub(r'\s+', ' ', s).strip()
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'

cards = []
for t in terms:
    cards.append(
        '<article class="term" data-k="%s">'
        '<div class="term-head"><h3>%s</h3><span class="term-law">%s · %s</span></div>'
        '<p class="term-def"><b>التعريف:</b> %s</p>'
        '<blockquote class="term-text">%s</blockquote>'
        '<p class="term-why"><b>المشكلة التي تحلها:</b> %s</p>'
        '<a class="read-j" href="/mawad.html#%s">اقرأ المادة كاملة</a>'
        '</article>'
        % (H.escape(t['t'] + ' ' + t['law'] + ' ' + re.sub('<[^>]+>', ' ', t['text'])),
           H.escape(t['t']), H.escape(t['law']), H.escape(t['no']),
           H.escape(short(t['give'], 240)), t['text'], H.escape(short(t['why'], 200)), t['id']))

tpl = open(R + '/mawad.html', encoding='utf-8').read()
head = tpl[:tpl.find('<main')]
foot = tpl[tpl.rfind('</main>') + len('</main>'):]

head = re.sub(r'<title>.*?</title>', '<title>موسوعة المصطلحات القانونية — محمد جوده</title>', head, count=1, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*">',
              '<meta name="description" content="موسوعة مصطلحات قانونية عربية: تعريف المصطلح، ونص المادة الحرفي، والمشكلة التي تحلها، ورابط المادة كاملة — كل مصطلح بمصدره.">',
              head, count=1)
head = re.sub(r'<link rel="canonical" href="[^"]*">',
              '<link rel="canonical" href="https://mgmsgoda-design.github.io/mustalahat.html">', head, count=1)

CSS = '''<style>
.mst-wrap{max-width:900px;margin:0 auto;padding:0 18px}
.mst-search{display:flex;gap:10px;margin:20px 0 6px}
.mst-search input{flex:1;border:1px solid var(--line);border-radius:14px;padding:14px 18px;font-family:inherit;font-size:16.5px;background:#fff;color:var(--ink)}
.mst-search input:focus{outline:2px solid rgba(23,51,92,.25);border-color:var(--navy)}
.mst-count{color:var(--muted);font-size:13.5px;margin:6px 0 18px}
.term{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:0 0 12px}
.term-head{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline;justify-content:space-between;border-bottom:1px solid #ece9e0;padding-bottom:8px;margin-bottom:10px}
.term-head h3{margin:0;font-size:19px;color:var(--navy)}
.term-law{font-size:12.5px;color:var(--muted)}
.term-def{margin:0 0 10px;line-height:1.95;font-size:15px}
.term-text{margin:0 0 10px;background:#f6f1e3;border:1px solid #e6dcc0;border-inline-start:4px solid #b08d3f;border-radius:10px;padding:12px 16px;font-size:15px;line-height:2}
.term-text p{margin:0 0 8px}
.term-why{margin:0 0 12px;font-size:14.5px;line-height:1.95;color:#3f4a5a}
.term.hide{display:none}
</style>'''

body = '''
<main>
<section class="wrap page-head">
<h1>موسوعة المصطلحات القانونية</h1>
<p class="lede">%d مصطلحاً قانونياً، كل واحد بتعريفه، ونص المادة الحرفي كما نُشر، والمشكلة التي تحلها المادة، ورابط المادة كاملة. المصطلح هنا مأخوذ من نص القانون نفسه، ومفيش تعريف من عندنا.</p>
</section>
<div class="mst-wrap">
<div class="mst-search"><input id="mstQ" type="search" placeholder="ابحث عن مصطلح: عربون، خلع، تقادم، حيازة…" aria-label="ابحث في المصطلحات" autocomplete="off"></div>
<p class="mst-count" id="mstC">%d مصطلحاً</p>
%s
</div>
</main>
<script>
(function(){
  var q=document.getElementById('mstQ'), c=document.getElementById('mstC');
  var items=[].slice.call(document.querySelectorAll('.term'));
  function norm(s){return (s||'').toLowerCase().replace(/[\\u064B-\\u0652\\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه');}
  function run(){
    var v=norm(q.value.trim()), n=0;
    items.forEach(function(el){
      var ok=!v||norm(el.getAttribute('data-k')).indexOf(v)>-1;
      el.classList.toggle('hide',!ok); if(ok)n++;
    });
    c.textContent=n+' من '+items.length+' مصطلحاً';
  }
  q.addEventListener('input',run); run();
})();
</script>
''' % (len(terms), len(terms), '\n'.join(cards))

out = head + CSS + body + foot
open(R + '/mustalahat.html', 'w', encoding='utf-8').write(out)
print('written', len(out))

# sitemap
s = open(R + '/sitemap.xml', encoding='utf-8').read()
u = 'https://mgmsgoda-design.github.io/mustalahat.html'
if u not in s:
    s = s.replace('</urlset>', '<url><loc>%s</loc><lastmod>2026-12-28</lastmod></url></urlset>' % u)
    open(R + '/sitemap.xml', 'w', encoding='utf-8').write(s)
    print('sitemap +1')
