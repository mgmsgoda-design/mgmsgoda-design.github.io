(function(){
  var panel=document.getElementById('side-nav');
  if(!panel) return;
  var veil=document.querySelector('.sidenav-veil');
  var openBtn=document.querySelector('.nav-open');
  var closeBtn=panel.querySelector('.sidenav-close');
  var input=document.getElementById('navSearch');
  var countEl=document.getElementById('navCount');
  var root=panel.querySelector('.snav-root');

  function isMobile(){return window.matchMedia('(max-width:1023px)').matches;}

  function openPanel(){
    panel.classList.add('is-open');
    if(veil){veil.hidden=false;requestAnimationFrame(function(){veil.classList.add('is-on');});}
    if(openBtn){openBtn.setAttribute('aria-expanded','true');}
    document.body.classList.add('nav-locked');
    if(input&&isMobile()) setTimeout(function(){input.focus();},260);
  }
  function closePanel(){
    panel.classList.remove('is-open');
    if(veil){veil.classList.remove('is-on');setTimeout(function(){if(!panel.classList.contains('is-open'))veil.hidden=true;},220);}
    if(openBtn){openBtn.setAttribute('aria-expanded','false');}
    document.body.classList.remove('nav-locked');
  }
  if(openBtn) openBtn.addEventListener('click',openPanel);
  if(closeBtn) closeBtn.addEventListener('click',closePanel);
  if(veil) veil.addEventListener('click',closePanel);
  document.addEventListener('keydown',function(e){if(e.key==='Escape') closePanel();});
  panel.addEventListener('click',function(e){
    var a=e.target.closest('a');
    if(a&&isMobile()) closePanel();
  });
  window.addEventListener('resize',function(){if(!isMobile()){document.body.classList.remove('nav-locked');if(veil)veil.hidden=true;panel.classList.remove('is-open');}});

  // فتح/غلق الأقسام
  root.addEventListener('click',function(e){
    var t=e.target.closest('.snav-tog');
    if(!t) return;
    var li=t.closest('.snav-grp');
    var open=li.classList.toggle('is-open');
    t.setAttribute('aria-expanded',open?'true':'false');
  });

  // بحث فوري في العناوين
  function norm(s){
    return (s||'').replace(/[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]/g,'')
      .replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه')
      .replace(/ؤ/g,'و').replace(/ئ/g,'ي').replace(/\s+/g,' ').trim().toLowerCase();
  }
  var items=[];
  function collect(){
    items=[];
    root.querySelectorAll('li').forEach(function(li){
      var a=li.querySelector(':scope > .snav-row > .snav-a')||li.querySelector(':scope > a');
      if(!a) return;
      var label=a.textContent.replace(/\s+/g,' ').trim();
      items.push({li:li,a:a,t:norm(label),grp:li.classList.contains('snav-grp')});
    });
  }
  collect();
  var emptyEl=null;
  function clearSearch(){
    root.classList.remove('searching');
    items.forEach(function(it){it.li.classList.remove('is-hidden');});
    root.querySelectorAll('.snav-grp').forEach(function(g){
      var on=g.dataset.wasOpen==='1';
      g.classList.toggle('is-open',on);
      var b=g.querySelector(':scope > .snav-row > .snav-tog');
      if(b) b.setAttribute('aria-expanded',on?'true':'false');
    });
    if(countEl){countEl.hidden=true;countEl.textContent='';}
    if(emptyEl){emptyEl.remove();emptyEl=null;}
  }
  function search(q){
    q=norm(q);
    if(!q){clearSearch();return;}
    root.classList.add('searching');
    // احفظ حالة الفتح قبل البحث
    root.querySelectorAll('.snav-grp').forEach(function(g){
      if(!g.dataset.wasOpen) g.dataset.wasOpen=g.classList.contains('is-open')?'1':'0';
    });
    var hits=0;
    items.forEach(function(it){
      var hit=it.t.indexOf(q)>-1;
      if(hit&&!it.grp) hits++;
      if(hit&&it.grp) hits++;
      it.li.classList.toggle('is-hidden',!hit);
    });
    // أظهر الآباء وافتحهم لو فيهم نتيجة
    items.slice().reverse().forEach(function(it){
      if(!it.grp) return;
      var vis=it.li.querySelectorAll('li:not(.is-hidden)').length>0;
      if(vis){it.li.classList.remove('is-hidden');it.li.classList.add('is-open');
        var b=it.li.querySelector(':scope > .snav-row > .snav-tog');if(b)b.setAttribute('aria-expanded','true');}
    });
    // أخفِ الأقسام الفاضية
    items.forEach(function(it){
      if(!it.grp) return;
      var vis=it.li.querySelectorAll('li:not(.is-hidden)').length>0;
      if(!vis){it.li.classList.add('is-hidden');it.li.classList.remove('is-open');}
    });
    if(countEl){countEl.hidden=false;countEl.textContent=hits?(hits+' نتيجة'):'لا نتائج';}
    if(!hits&&!emptyEl){
      emptyEl=document.createElement('p');
      emptyEl.className='snav-empty';
      emptyEl.textContent='مفيش نتيجة بالكلمة دي. جرّب كلمة أقصر.';
      root.appendChild(emptyEl);
    }
    if(hits&&emptyEl){emptyEl.remove();emptyEl=null;}
  }
  if(input){
    input.addEventListener('input',function(){search(input.value);});
    input.addEventListener('search',function(){search(input.value);});
  }
  // وصول مباشر بفتح اللوحة (للمعاينة وللروابط المباشرة)
  if(/[?&]nav=open/.test(location.search)){document.documentElement.classList.add('no-anim');openPanel();}
  // قرّب العنصر الحالي في اللوحة
  var act=panel.querySelector('.snav-l.on, .snav-a.on');
  if(act){
    var grp=act.closest('.snav-grp');
    while(grp){grp.classList.add('is-open');var b=grp.querySelector(':scope > .snav-row > .snav-tog');if(b)b.setAttribute('aria-expanded','true');grp=grp.parentElement.closest('.snav-grp');}
    if(isMobile()||window.innerWidth>=1024){setTimeout(function(){
      var top=act.getBoundingClientRect().top-panel.getBoundingClientRect().top;
      if(top<120||top>window.innerHeight-140) act.scrollIntoView({block:'center'});
    },60);}
  }
  var qp=new URLSearchParams(location.search).get('q');
  if(qp&&input){input.value=qp;search(qp);}
})();

/* سطر إخلاء المسؤولية الثابت في الفوتر */
(function(){
  function add(){
    var foot=document.querySelector('footer.site-foot .foot-in')||document.querySelector('footer.site-foot')||document.querySelector('footer');
    if(!foot||document.querySelector('.foot-disc')) return;
    var p=document.createElement('p');
    p.className='foot-disc';
    p.textContent='المحتوى هنا معلومات قانونية عامة وليس رأياً قانونياً؛ وعلى القارئ التحقق من كل سند من أصله قبل استخدامه في مذكرة.';
    var note=foot.querySelector('.foot-note');
    if(note&&note.parentNode) note.parentNode.insertBefore(p,note); else foot.appendChild(p);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',add); else add();
})();

/* Google Analytics 4 — تثبيت مشترك لكل الصفحات */
(function(){
  var ID='G-8JW0EFRM12';
  if(window.__ga4Loaded) return; window.__ga4Loaded=1;
  window.dataLayer=window.dataLayer||[];
  function gtag(){window.dataLayer.push(arguments);}
  window.gtag=gtag;
  gtag('js', new Date());
  gtag('config', ID, {anonymize_ip:true});
  var s=document.createElement('script');
  s.async=true; s.src='https://www.googletagmanager.com/gtag/js?id='+ID;
  document.head.appendChild(s);
})();

/* تحديث عدادات القائمة وإضافة الأقسام الجديدة */
(function(){
  function fix(){
    var map={'١٦ شخصية':'١١٦ شخصية','١٠٠ شخصية':'١١٦ شخصية','٣٥ حكماً':'٢٦٨ حكماً','١٢٤١ حكماً':'٢٦٨ حكماً','١١٣٨ حكماً':'٢٦٨ حكماً','٢٤ عملاً':'٧٢ عملاً','٤٤ مادة':'٥٨٠ مادة','٧٤ مادة':'٥٨٠ مادة','١٠٩٧ مبدأً':'قيد البناء','٧ مواعيد':'٩ مواعيد'};
    [].forEach.call(document.querySelectorAll('.snav-n'),function(s){
      var t=(s.textContent||'').trim();
      if(map[t]) s.textContent=map[t];
    });
    /* عدّاد لأي بند لسه بلا رقم — الأرقام محسوبة من صفحات الموقع نفسها */
    var extra={'/akhbar.html':'٧ أخبار','/tarikh-qanun.html':'٧ حقب','/itifaqiyat.html':'١١ اتفاقية','/mustalahat.html':'٧٤ مصطلحاً'};
    Object.keys(extra).forEach(function(href){
      var a=document.querySelector('.snav-root a[href="'+href+'"]')||document.querySelector('.snav-root a[href="'+href.replace(/^\//,'')+'"]');
      if(!a||a.querySelector('.snav-n')) return;
      var s=document.createElement('span'); s.className='snav-n'; s.textContent=extra[href];
      a.appendChild(s);
    });
    var nav=document.querySelector('.snav-root');
    if(!nav||nav.querySelector('a[href="/tarikh-qanun.html"]')) return;
    var sep=nav.querySelector('.snav-sep');
    function item(href,label,count){
      var li=document.createElement('li');
      var a=document.createElement('a'); a.className='snav-a'; a.href=href; a.textContent=label;
      if(count){ var s=document.createElement('span'); s.className='snav-n'; s.textContent=count; a.appendChild(s); }
      li.appendChild(a); return li;
    }
    var must=item('/mustalahat.html','المصطلحات القانونية','٧٤ مصطلحاً');
    var maw=nav.querySelector('a[href="mawad.html"]');
    if(maw&&maw.closest('li')) maw.closest('li').parentNode.insertBefore(must,maw.closest('li').nextSibling);
    else if(sep) nav.insertBefore(must,sep); else nav.appendChild(must);
    var qam=item('/qamus-naqd.html','قاموس مبادئ النقض','قيد البناء');
    var mwd=item('/mawaid.html','المواعيد والإجراءات','٩ مواعيد');
    var nmz=item('/namadhij.html','نماذج وصيغ','٥ نماذج');
    var asl=item('/asila.html','أسئلة شائعة','٧٤ سؤالاً');
    var nq=nav.querySelector('a[href="naqd.html"]');
    if(nq&&nq.closest('li')){ nq.closest('li').parentNode.insertBefore(qam,nq.closest('li').nextSibling);
      qam.parentNode.insertBefore(mwd,qam.nextSibling);
      mwd.parentNode.insertBefore(nmz,mwd.nextSibling);
      nmz.parentNode.insertBefore(asl,nmz.nextSibling); }
    else if(sep) nav.insertBefore(qam,sep); else nav.appendChild(qam);
    var t=item('/tarikh-qanun.html','التاريخ والقانون','٧ حقب');
    var i=item('/itifaqiyat.html','الاتفاقيات الدولية','١١ اتفاقية');
    if(sep){ nav.insertBefore(t,sep); nav.insertBefore(i,sep); }
    else { nav.appendChild(t); nav.appendChild(i); }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',fix); else fix();
})();

/* شريط البحث الموحّد في الهيدر — على كل صفحة */
(function(){
  function add(){
    var head=document.querySelector('.site-head .head-in');
    if(!head||head.querySelector('.head-search')) return;
    var f=document.createElement('form');
    f.className='head-search'; f.action='/search.html'; f.method='get'; f.setAttribute('role','search');
    f.innerHTML='<input type="search" name="q" placeholder="ابحث في الموقع…" aria-label="ابحث في الموقع" autocomplete="off"><button type="submit" aria-label="بحث">بحث</button>';
    var act=head.querySelector('.head-act');
    if(act) head.insertBefore(f,act); else head.appendChild(f);
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',add); else add();
})();

/* تحديد نوع الصفحة لقالبها الخاص */
(function(){
  var u=location.pathname, t='page';
  if(/^\/naqd\//.test(u)) t='ruling';
  else if(/^\/qanun\//.test(u)) t='article';
  else if(/^\/adab-/.test(u)) t='book';
  else if(/^\/itifaq-/.test(u)) t='treaty';
  else if(/^\/tarikh-/.test(u)) t='era';
  else if(/^\/(mawdu|mawduat)/.test(u)) t='topic';
  else if(/^\/rijalu-/.test(u)) t='person';
  else if(/^\/falsafa-/.test(u)) t='philosophy';
  else if(/^\/mantiq-/.test(u)) t='logic';
  else if(/^\/manhaj/.test(u)) t='method';
  else if(/^\/dalil-/.test(u)) t='guide';
  else if(/^\/abhath-/.test(u)) t='research';
  document.documentElement.setAttribute('data-type',t);
})();

/* روابط الأقسام الجديدة في الفوتر */
(function(){
  function add(){
    var f=document.querySelector('.foot-nav'); if(!f||f.querySelector('a[href="/mustalahat.html"]')) return;
    [['/mustalahat.html','المصطلحات'],['/qamus-naqd.html','قاموس المبادئ'],['/mawaid.html','المواعيد'],['/namadhij.html','نماذج وصيغ'],['/asila.html','أسئلة شائعة']].forEach(function(p){
      var a=document.createElement('a'); a.href=p[0]; a.textContent=p[1]; f.appendChild(a);
    });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',add); else add();
})();
