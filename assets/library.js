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
