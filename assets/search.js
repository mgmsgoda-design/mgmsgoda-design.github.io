/* بحث موحّد في الموقع — بلا سيرفر: فهرس JSON + تطبيع عربي + مترادفات + مسارات */
(function () {
  var IDX = null, LOADING = null, PATH = 'legal';
  var PATHS = {
    legal: ['المكتبة', 'أحكام النقض', 'حصر الموضوعات', 'شرح المواد', 'رجال القانون', 'المنطق والعلوم',
            'فلسفة القانون', 'أبحاث', 'أدلة عملية', 'أخبار', 'فيديو', 'مقال مقارن', 'الموقع'],
    history: ['التاريخ والقانون', 'الاتفاقيات الدولية'],
    adab: ['أدب الجريمة'],
    all: null
  };
  var SYN = {
    'ايجار': ['اخلاء', 'طرد', 'مستاجر', 'مؤجر', 'امتداد'],
    'اخلاء': ['ايجار', 'طرد'],
    'طرد': ['اخلاء', 'ايجار'],
    'تعويض': ['ضرر', 'مسئوليه', 'خطا'],
    'ضرر': ['تعويض', 'مسئوليه'],
    'فوائد': ['فايده', 'تاخير', 'مطالبه'],
    'نفقه': ['طلاق', 'حضانه', 'مطلقه'],
    'حيازه': ['وضع اليد', 'تقادم', 'كسب الملكيه'],
    'بطلان': ['فسخ', 'عدم نفاذ'],
    'فسخ': ['بطلان', 'انهاء'],
    'طلاق': ['خلع', 'تطليق', 'ضرر'],
    'خلع': ['طلاق', 'تطليق'],
    'ميراث': ['ترکه', 'وصيه', 'ارث'],
    'شيك': ['رصيد', 'خيانه الامانه', 'نصب'],
    'سرقه': ['عقوبات', 'جنحه'],
    'نصب': ['عقوبات', 'احتيال'],
    'عمل': ['عامل', 'اجور', 'فصل تعسفي', 'اجازه'],
    'اجور': ['عمل', 'راتب'],
    'شركه': ['تجاري', 'شهر', 'تصفيه'],
    'تحكيم': ['حكم', 'بطلان'],
    'طعن': ['نقض', 'ميعاد', 'مخاصمه'],
    'نقض': ['طعن', 'ميعاد'],
    'ميعاد': ['تقادم', 'طعن', 'مواعيد'],
    'تقادم': ['ميعاد', 'سقوط'],
    'عقد': ['التزام', 'بند', 'تعاقد'],
    'رهن': ['تامين', 'ضمان'],
    'وصيه': ['ميراث', 'ترکه'],
    'حضانه': ['طلاق', 'صغير', 'مسكن']
  };

  function norm(s) {
    if (!s) return '';
    s = String(s).toLowerCase();
    s = s.replace(/[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]/g, '');
    s = s.replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي');
    s = s.replace(/[^\u0621-\u064A0-9a-z ]/g, ' ');
    return s.split(/\s+/).filter(Boolean).map(function (w) {
      if (w.length > 4 && w.indexOf('ال') === 0) w = w.slice(2);
      return w;
    }).join(' ');
  }

  function allowed(sec) {
    var list = PATHS[PATH];
    return !list || list.indexOf(sec) > -1;
  }

  function load() {
    if (IDX) return Promise.resolve(IDX);
    if (LOADING) return LOADING;
    LOADING = fetch('/assets/search-index.json').then(function (r) { return r.json(); })
      .then(function (j) {
        IDX = j.map(function (e) {
          return { u: e.u, t: e.t, h: e.h, d: e.d, s: e.s,
                   n: norm(e.t + ' ' + e.h + ' ' + e.k + ' ' + e.d) };
        });
        return IDX;
      });
    return LOADING;
  }

  function expand(tokens) {
    var out = {};
    tokens.forEach(function (t) {
      out[t] = 3;
      (SYN[t] || []).forEach(function (s) {
        norm(s).split(' ').forEach(function (w) { if (w && !out[w]) out[w] = 1.5; });
      });
    });
    return out;
  }

  function search(q, limit) {
    var tokens = norm(q).split(' ').filter(function (t) { return t.length > 1; });
    if (!tokens.length) return { hits: [], elsewhere: 0 };
    var weights = expand(tokens);
    var keys = Object.keys(weights);
    var res = [], elsewhere = 0;
    IDX.forEach(function (e) {
      var score = 0, hit = 0;
      keys.forEach(function (k) {
        if (!k || e.n.indexOf(k) === -1) return;
        hit += weights[k];
        score += weights[k] * (e.t && norm(e.t).indexOf(k) > -1 ? 6 : 1);
        score += weights[k] * (e.h && norm(e.h).indexOf(k) > -1 ? 4 : 0);
        score += weights[k] * (e.d && norm(e.d).indexOf(k) > -1 ? 1.5 : 0);
      });
      if (!hit) return;
      var all = tokens.every(function (t) { return e.n.indexOf(t) > -1; });
      if (!all) score *= 0.45;
      if (!allowed(e.s)) { elsewhere++; return; }
      res.push({ e: e, score: score + (all ? 3 : 0) });
    });
    res.sort(function (a, b) { return b.score - a.score; });
    return { hits: res.slice(0, limit || 60).map(function (r) { return r.e; }), elsewhere: elsewhere };
  }

  function render(box, out, q) {
    if (!q) { box.innerHTML = ''; return; }
    var results = out.hits;
    if (!results.length) {
      var msg = '<p class="srch-empty">مفيش نتائج لـ«' + q + '» في المسار المختار.';
      if (out.elsewhere) msg += ' فيه ' + out.elsewhere + ' نتيجة في أقسام تانية — جرّب تبديل المسار.';
      box.innerHTML = msg + '</p>';
      return;
    }
    var bySec = {};
    results.forEach(function (e) { (bySec[e.s] = bySec[e.s] || []).push(e); });
    var html = '<p class="srch-count">' + results.length + ' نتيجة</p>';
    Object.keys(bySec).forEach(function (sec) {
      html += '<h3 class="srch-sec">' + sec + ' <span>' + bySec[sec].length + '</span></h3><div class="srch-list">';
      bySec[sec].forEach(function (e) {
        html += '<a class="srch-item" href="' + e.u + '"><b>' + (e.h || e.t) + '</b>' +
                (e.d ? '<span>' + e.d + '</span>' : '') + '</a>';
      });
      html += '</div>';
    });
    if (out.elsewhere) html += '<p class="srch-hint">فيه ' + out.elsewhere + ' نتيجة في أقسام خارج المسار المختار.</p>';
    box.innerHTML = html;
  }

  window.InstinctSearch = { load: load, search: search, render: render, norm: norm };

  document.addEventListener('DOMContentLoaded', function () {
    var input = document.getElementById('srchInput');
    if (!input) return;
    var box = document.getElementById('srchResults');
    var sel = document.getElementById('srchPath');
    var t = null;
    function run() {
      var q = input.value.trim();
      if (!q) { box.innerHTML = ''; return; }
      load().then(function () { render(box, search(q, 60), q); });
    }
    input.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 180); });
    if (sel) {
      sel.addEventListener('change', function () {
        PATH = sel.value;
        var u = new URL(location.href); u.searchParams.set('p', PATH); history.replaceState(null, '', u);
        run();
      });
    }
    var params = new URLSearchParams(location.search);
    if (params.get('p') && PATHS[params.get('p')]) { PATH = params.get('p'); if (sel) sel.value = PATH; }
    if (params.get('q')) { input.value = params.get('q'); run(); }
    input.focus();
  });
})();
