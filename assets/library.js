/* بحث فوري داخل مواد الصفحة — بدون أي مكتبات */
(function(){
  var box=document.getElementById('libq');
  if(!box) return;
  var out=document.getElementById('libcount');
  var arts=[].slice.call(document.querySelectorAll('.lib-art'));
  var heads=[].slice.call(document.querySelectorAll('.lib-ch'));
  function norm(s){
    return (s||'').replace(/[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]/g,'')
      .replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه')
      .replace(/ؤ/g,'و').replace(/ئ/g,'ي')
      .replace(/[\u0660-\u0669]/g,function(d){return String(d.charCodeAt(0)-0x0660);})
      .replace(/\s+/g,' ').trim().toLowerCase();
  }
  var cache=arts.map(function(a){return norm(a.textContent);});
  var t=null;
  function run(){
    var q=norm(box.value);
    if(!q){
      arts.forEach(function(a){a.hidden=false;});
      heads.forEach(function(h){h.hidden=false;});
      if(out){out.textContent='';}
      return;
    }
    var hits=0;
    arts.forEach(function(a,i){
      var hit=cache[i].indexOf(q)>-1;
      a.hidden=!hit;
      if(hit) hits++;
    });
    heads.forEach(function(h){h.hidden=hits>0;});
    if(out){out.textContent=hits?('نتائج: '+hits+' مادة'):'مفيش مادة في الصفحة دي فيها الكلمة دي.';}
  }
  box.addEventListener('input',function(){
    if(t) clearTimeout(t);
    t=setTimeout(run,140);
  });
})();

/* ===== أزرار «انسخ للمذكرة» ===== */
(function(){
  var idx=null, req=null;
  function loadIndex(){
    if(idx) return Promise.resolve(idx);
    if(req) return req;
    req=fetch('assets/naqd-index.json').then(function(r){return r.json();}).then(function(j){idx=j||{};return idx;}).catch(function(){idx={};return idx;});
    return req;
  }
  function abs(h){ try{ return new URL(h, location.href).href; }catch(e){ return h; } }
  function attr(el,n){ return (el&&el.getAttribute&&el.getAttribute('data-'+n)||'').trim(); }
  function ar(n){ return String(n).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[d];}); }
  function clean(s){ return (s||'').replace(/[ \t]+/g,' ').replace(/\n{3,}/g,'\n\n').trim(); }
  function fbBox(text){
    var old=document.getElementById('memo-fb'); if(old) old.parentNode.removeChild(old);
    var w=document.createElement('div'); w.id='memo-fb'; w.className='memo-fb';
    w.innerHTML='<div class="memo-fb-in"><p>المتصفح منع النسخ التلقائي. النص جاهز تحت — اضغط «حدد الكل» وبعدين انسخ.</p><textarea readonly rows="12"></textarea><div class="memo-fb-act"><button type="button" class="memo-btn" data-act="sel">حدد الكل</button><button type="button" class="memo-btn memo-x" data-act="close">إغلاق</button></div></div>';
    document.body.appendChild(w);
    var ta=w.querySelector('textarea'); ta.value=text;
    w.querySelector('[data-act=sel]').addEventListener('click',function(){ ta.focus(); ta.select(); });
    w.querySelector('[data-act=close]').addEventListener('click',function(){ w.parentNode.removeChild(w); });
    w.addEventListener('click',function(e){ if(e.target===w) w.parentNode.removeChild(w); });
    ta.focus(); ta.select();
  }
  function copy(text,btn){
    function ok(){
      if(!btn) return;
      if(!btn.getAttribute('data-label')) btn.setAttribute('data-label',btn.textContent);
      btn.textContent='اتنسخ ✓'; btn.classList.add('is-copied');
      setTimeout(function(){ btn.textContent=btn.getAttribute('data-label'); btn.classList.remove('is-copied'); },2400);
    }
    function legacy(){
      try{
        var ta=document.createElement('textarea'); ta.value=text; ta.setAttribute('readonly','');
        ta.style.position='fixed'; ta.style.top='-1000px'; ta.style.opacity='0';
        document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0,text.length);
        var done=document.execCommand('copy'); document.body.removeChild(ta);
        if(done){ ok(); return true; }
      }catch(e){}
      return false;
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(ok,function(){ if(!legacy()) fbBox(text); });
    } else if(!legacy()) fbBox(text);
  }
  function mkBtn(label){
    var b=document.createElement('button'); b.type='button'; b.className='memo-btn'; b.textContent=label; return b;
  }
  function sanadData(link){
    return loadIndex().then(function(map){
      var id=(link.getAttribute('href')||'').split('#')[1]||'';
      var rec=map[id]||{};
      var li=link.closest('li')||link;
      var d={};
      d.court = attr(li,'court') || (rec.dept ? 'محكمة النقض — '+rec.dept : 'محكمة النقض');
      d.caseNo = attr(li,'case') || rec.caseNo || '';
      d.year = attr(li,'year') || rec.year || '';
      d.date = attr(li,'date') || rec.date || '';
      d.principle = attr(li,'principle') || rec.principle || '';
      d.title = attr(li,'title') || rec.title || clean(link.textContent);
      d.url = attr(li,'url') || abs(link.getAttribute('href'));
      return d;
    });
  }
  function sanadBlock(d){
    var L=[];
    if(d.court) L.push('المحكمة: '+d.court);
    if(d.caseNo) L.push('رقم الطعن: '+d.caseNo);
    if(d.year) L.push('السنة القضائية: '+d.year);
    if(d.date) L.push('تاريخ الجلسة: '+d.date);
    if(d.title) L.push('موضوع الحكم: '+d.title);
    if(d.principle) L.push('المبدأ:', d.principle);
    L.push('الرابط: '+d.url);
    return L.join('\n');
  }
  function lawMeta(){
    var lede=document.querySelector('.page-head .lede');
    var t=lede?clean(lede.textContent):'';
    var parts=t.split('·').map(function(s){return s.trim();}).filter(Boolean);
    var name=parts[0]||'';
    var num=parts[1]||'';
    if(!name){ var c=document.querySelector('.lib-crumb a:last-of-type'); name=c?clean(c.textContent):''; }
    return {name:name,num:num};
  }

  var pageCache={};
  function fetchPage(u){
    if(pageCache[u]) return pageCache[u];
    pageCache[u]=fetch(u).then(function(r){return r.text();}).then(function(h){return new DOMParser().parseFromString(h,'text/html');}).catch(function(){return null;});
    return pageCache[u];
  }
  function artText(doc,id){
    var art=doc.getElementById(id); if(!art) return '';
    var box=art.querySelector('.art-text')||art;
    var ps=[].slice.call(box.querySelectorAll('p')).map(function(p){return clean(p.textContent);}).filter(Boolean);
    return ps.length?ps.join('\n'):clean(box.textContent);
  }
  function enrichArticles(){
    var links=[].slice.call(document.querySelectorAll('.lib-meta dd a[href*="#"]'));
    links.forEach(function(a){
      var href=a.getAttribute('href')||'', page=href.split('#')[0], id=href.split('#')[1];
      if(!page||!id) return;
      fetchPage(page).then(function(doc){
        if(!doc) return;
        var full=artText(doc,id); if(!full) return;
        a.setAttribute('data-memo-text',full);
        var card=a.closest('div'); if(!card) return;
        if(card.querySelector('.memo-art-snip')) return;
        var first=full.split('\n')[0];
        var snip=document.createElement('p'); snip.className='memo-art-snip';
        snip.textContent=first.length>260?first.slice(0,260)+'…':first;
        card.appendChild(snip);
        var more=document.createElement('a'); more.className='memo-art-more'; more.href=href; more.textContent='اقرأ المادة كاملة ←';
        card.appendChild(more);
      });
    });
  }

  function initTopic(){
    var links=[].slice.call(document.querySelectorAll('main a[href^="naqd.html#j"]'));
    var lawsN=document.querySelectorAll('.lib-meta > div dd a').length;
    if(!links.length && !lawsN) return;
    links.forEach(function(a){
      var b=mkBtn('انسخ للمذكرة');
      b.addEventListener('click',function(){
        sanadData(a).then(function(d){ copy(sanadBlock(d),b); });
      });
      (a.closest('li')||a).appendChild(b);
    });
    var head=document.querySelector('.page-head');
    if(!head) return;
    var wrap=document.createElement('p'); wrap.className='memo-top';
    var all=mkBtn('انسخ الموضوع كله للمذكرة');
    wrap.appendChild(all);
    head.appendChild(wrap);
    all.addEventListener('click',function(){
      loadIndex().then(function(){
        var L=[];
        var h1=document.querySelector('main h1')||document.querySelector('h1');
        L.push('عنوان الموضوع: '+(h1?clean(h1.textContent):document.title));
        L.push('المصدر: '+location.href);
        L.push('');
        var laws=[].slice.call(document.querySelectorAll('.lib-meta > div'));
        if(laws.length){
          L.push('١) المواد المنظمة');
          laws.forEach(function(d){
            var dt=d.querySelector('dt'), nm=dt?clean(dt.textContent):'';
            var as=[].slice.call(d.querySelectorAll('dd a'));
            if(!as.length && nm){ L.push('- '+nm); }
            as.forEach(function(a){
              L.push('- '+(nm?nm+' — ':'')+clean(a.textContent));
              var t=a.getAttribute('data-memo-text');
              if(t){ t.split('\n').forEach(function(ln){ L.push('  '+ln); }); }
              L.push('  '+abs(a.getAttribute('href')));
            });
          });
          L.push('');
        }
        var links2=[].slice.call(document.querySelectorAll('main a[href^="naqd.html#j"]'));
        if(links2.length){
          L.push(laws.length?'٢) الأسانيد من أحكام النقض':'١) الأسانيد من أحكام النقض');
          var jobs=links2.map(function(a){ return sanadData(a); });
          return Promise.all(jobs).then(function(recs){
            recs.forEach(function(d,i){
              var body=sanadBlock(d).split('\n').map(function(s){return '   '+s;}).join('\n');
              L.push(ar(i+1)+'. '+d.title);
              L.push(body);
              L.push('');
            });
            copy(clean(L.join('\n')),all);
          });
        }
        copy(clean(L.join('\n')),all);
      });
    });
  }
  function initArticles(){
    var arts=[].slice.call(document.querySelectorAll('article.lib-art'));
    if(!arts.length) return;
    var lm=lawMeta();
    arts.forEach(function(art){
      var head=art.querySelector('.art-head')||art;
      var b=mkBtn(attr(art,'copy-label')||'انسخ المادة');
      b.addEventListener('click',function(){
        var no=attr(art,'no') || (art.querySelector('.art-no')?clean(art.querySelector('.art-no').textContent):'');
        var law=attr(art,'law') || lm.name;
        var lawNo=attr(art,'lawno') || lm.num;
        var body=attr(art,'text');
        if(!body){
          var ps=[].slice.call(art.querySelectorAll('.art-text p'));
          body=ps.length? ps.map(function(p){return clean(p.textContent);}).join('\n') : clean((art.querySelector('.art-text')||art).textContent);
        }
        var L=[];
        if(no) L.push(no);
        if(law) L.push(law+(lawNo?' — '+lawNo:''));
        L.push('');
        L.push(body);
        L.push('');
        L.push('الرابط: '+location.href.split('#')[0]+'#'+art.id);
        copy(clean(L.join('\n')),b);
      });
      head.appendChild(b);
    });
  }
  function init(){
    try{ initTopic(); }catch(e){}
    try{ enrichArticles(); }catch(e){}
    try{ initArticles(); }catch(e){}
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init); else init();
})();
