/* Sans étiquette · animations de la page (image qui s'ouvre, mots qui s'allument, points de vue, parcours, compteurs) */
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };

  /* 1. mots du titre « Pourquoi » : préparation */
  var words = $('[data-se-words]');
  var wordEls = [];
  if (words) {
    var txt = words.textContent.trim().split(/\s+/);
    words.setAttribute('aria-label', words.textContent.trim());
    words.textContent = '';
    txt.forEach(function (w, i) {
      var s = document.createElement('span');
      s.className = 'w' + (i >= txt.length - 3 ? ' g' : '');
      s.setAttribute('aria-hidden', 'true');
      s.textContent = w;
      words.appendChild(s);
      if (i < txt.length - 1) words.appendChild(document.createTextNode(' '));
      wordEls.push(s);
    });
    if (reduce) wordEls.forEach(function (s) { s.classList.add('on'); });
  }

  var zoom = $('[data-se-zoom]');
  var steps = $('[data-se-steps]');
  var stepItems = steps ? $$('li', steps) : [];
  var phone = $('[data-se-float]');

  function frame() {
    var vh = window.innerHeight || 800;
    if (zoom && !reduce) {
      var r = zoom.getBoundingClientRect();
      zoom.style.setProperty('--p', clamp((vh - r.top) / (vh * 0.9)).toFixed(3));
    }
    if (words && !reduce) {
      var w = words.getBoundingClientRect();
      var k = clamp((vh * 0.85 - w.top) / (vh * 0.45));
      var n = Math.round(k * wordEls.length);
      wordEls.forEach(function (s, i) { s.classList.toggle('on', i < n); });
    }
    if (steps) {
      var sr = steps.getBoundingClientRect();
      var f = reduce ? 1 : clamp((vh * 0.75 - sr.top) / (sr.height + vh * 0.15));
      steps.style.setProperty('--fill', f.toFixed(3));
      var lit = Math.ceil(f * stepItems.length - 0.15);
      stepItems.forEach(function (li, i) { li.classList.toggle('on', i < lit); });
    }
    if (phone && !reduce) {
      var pr = phone.getBoundingClientRect();
      var c = (pr.top + pr.height / 2 - vh / 2) / vh;
      phone.style.setProperty('--fy', (c * -40).toFixed(1) + 'px');
    }
  }
  var ticking = false;
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; frame(); }); } }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', onScroll);
  frame();

  /* 2. points de vue : la scène / le ressenti */
  var sw = $('[data-se-switch]');
  if (sw) {
    var tabs = $$('[role="tab"]', sw), seg = $('.se-seg', sw), auto = null, touched = false;
    var show = function (i) {
      tabs.forEach(function (t, j) {
        t.setAttribute('aria-selected', String(i === j));
        t.tabIndex = i === j ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).classList.toggle('on', i === j);
      });
      seg.classList.toggle('r', i === 1);
    };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { touched = true; clearInterval(auto); show(i); });
      t.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { var k = (i + 1) % 2; tabs[k].focus(); touched = true; clearInterval(auto); show(k); }
      });
    });
    show(0);
    if (!reduce && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          clearInterval(auto);
          if (e.isIntersecting && !touched) {
            var cur = 0;
            auto = setInterval(function () { cur = 1 - cur; show(cur); }, 4200);
          }
        });
      }, { threshold: 0.5 }).observe(sw);
    }
  }

  /* 3. compteurs */
  var counts = $$('[data-se-count]');
  if (counts.length && !reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        var el = e.target, end = +el.getAttribute('data-se-count'), t0 = performance.now();
        if (end < 2) return;
        (function tick(t) {
          var p = clamp((t - t0) / 1200), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
          el.textContent = v;
          if (p < 1) requestAnimationFrame(tick);
        })(t0);
      });
    }, { threshold: 0.6 });
    counts.forEach(function (c) { io.observe(c); });
  }
})();
