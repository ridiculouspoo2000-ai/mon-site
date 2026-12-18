/* Sans étiquette · animations de la page
 * casque qui s'ouvre, apparitions en douceur, mots qui s'allument, points de vue, section sombre qui s'étend,
 * galerie qui défile avec la page, parcours, anneaux de résultats, compteurs, cartes qui suivent le pointeur. */
(function () {
  var root = document.documentElement;
  var reduce = (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) || root.classList.contains('ap-reduced');
  var lite = root.classList.contains('perf-lite');
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var clamp = function (v, a, b) { a = a == null ? 0 : a; b = b == null ? 1 : b; return v < a ? a : v > b ? b : v; };
  var ease = function (t) { return 1 - Math.pow(1 - t, 3); };
  root.classList.add('se-js');
  if (reduce) root.classList.add('se-still');

  /* apparitions en douceur */
  var rev = $$('[data-se-r]');
  if (!reduce && 'IntersectionObserver' in window) {
    var ro = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('se-in'); ro.unobserve(e.target); } });
    }, { threshold: 0.18, rootMargin: '0px 0px -8% 0px' });
    rev.forEach(function (x) { ro.observe(x); });
  } else rev.forEach(function (x) { x.classList.add('se-in'); });

  /* mots du titre « Pourquoi » */
  var words = $('[data-se-words]'), wordEls = [];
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

  /* casque : la vidéo se lance quand elle arrive au milieu de l'écran, une seule fois ; « Revoir » la relance */
  var visor = $('[data-se-visor]'), vid = visor && $('.se-visor-vid', visor), replay = visor && $('.se-visor-replay', visor);
  var inlineMq = window.matchMedia && matchMedia('(max-width: 760px), (max-width: 1199px) and (orientation: portrait)');
  function layoutVisor() { if (visor) visor.classList.toggle('se-inline', !!(inlineMq && inlineMq.matches)); }
  if (visor && vid) {
    layoutVisor();
    var played = false;
    var go = function () {
      visor.classList.add('on'); visor.classList.remove('fin'); if (replay) replay.hidden = true;
      try { vid.currentTime = 0; } catch (e) {}
      var pr = vid.play(); if (pr && pr.catch) pr.catch(function () { visor.classList.remove('on'); if (replay) { replay.hidden = false; replay.lastChild.textContent = 'Mettre le casque'; } });
    };
    vid.addEventListener('ended', function () { visor.classList.add('fin'); if (replay) { replay.hidden = false; replay.textContent = ''; replay.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4"/></svg>Revoir'); } });
    if (replay) replay.addEventListener('click', go);
    if (reduce || !('IntersectionObserver' in window)) {
      /* mouvement réduit : pas de lecture automatique, un bouton pour lancer la vidéo */
      if (replay) { replay.hidden = false; replay.lastChild.textContent = 'Mettre le casque'; }
    } else {
      /* on charge la vidéo un peu avant qu'elle n'arrive à l'écran */
      new IntersectionObserver(function (en, ob) { if (en[0].isIntersecting) { vid.preload = 'auto'; ob.disconnect(); } }, { rootMargin: '600px 0px' }).observe(visor);
      new IntersectionObserver(function (en) {
        var e = en[0];
        if (e.intersectionRatio >= 0.7 && !played) { played = true; go(); }
        else if (e.intersectionRatio < 0.2 && !vid.paused) { vid.pause(); visor.classList.add('fin'); if (replay) replay.hidden = false; }
      }, { threshold: [0, 0.2, 0.7, 1] }).observe($('.se-visor-box', visor));
    }
  }
  var last = {};
  var morph = $('[data-se-morph]');
  var hs = $('[data-se-hs]'), hsTrack = hs && $('.se-hs-track', hs), hsBar = hs && $('.se-hs-bar i', hs);
  var steps = $('[data-se-steps]'), stepItems = steps ? $$('li', steps) : [];
  var phone = $('[data-se-float]');
  var hsOn = false, hsMax = 0;

  function layoutHs() {
    if (!hs) return;
    hsOn = !reduce && innerWidth > 900;
    hs.classList.toggle('se-hs-on', hsOn);
    if (!hsOn) { hs.style.height = ''; hsTrack.style.transform = ''; return; }
    hsMax = Math.max(0, hsTrack.scrollWidth - hsTrack.parentNode.clientWidth + 40);
    hs.style.height = (innerHeight + hsMax) + 'px';
  }

  function frame() {
    var vh = innerHeight || 800;
    /* lectures d'abord (positions), écritures ensuite : évite de recalculer la page plusieurs fois par image */
    var R = {
      m: morph && !reduce && !lite ? morph.getBoundingClientRect() : null,
      w: words && !reduce ? words.getBoundingClientRect() : null,
      h: hsOn ? hs.getBoundingClientRect() : null,
      s: steps ? steps.getBoundingClientRect() : null,
      p: phone && !reduce ? phone.getBoundingClientRect() : null
    };
    if (morph && !reduce && !lite) {
      var m = R.m;
      var k = ease(clamp((vh - m.top) / (vh * 0.8)));
      var out = clamp((m.bottom - vh * 0.2) / (vh * 0.6));
      var mv = Math.min(k, out).toFixed(3);
      if (last.m !== mv) { last.m = mv; morph.style.setProperty('--m', mv); }
    }
    if (words && !reduce) {
      var w = R.w;
      var n = Math.round(clamp((vh * 0.85 - w.top) / (vh * 0.45)) * wordEls.length);
      wordEls.forEach(function (s, i) { s.classList.toggle('on', i < n); });
    }
    if (hsOn) {
      var h = R.h;
      var q = clamp(-h.top / Math.max(1, h.height - vh));
      hsTrack.style.transform = 'translate3d(' + (-q * hsMax).toFixed(1) + 'px,0,0)';
      if (hsBar) hsBar.style.transform = 'scaleX(' + q.toFixed(3) + ')';
    }
    if (steps) {
      var sr = R.s;
      var f = reduce ? 1 : clamp((vh * 0.75 - sr.top) / (sr.height + vh * 0.15));
      if (last.fill !== f.toFixed(3)) { last.fill = f.toFixed(3); steps.style.setProperty('--fill', last.fill); }
      var lit = Math.ceil(f * stepItems.length - 0.15);
      stepItems.forEach(function (li, i) { li.classList.toggle('on', i < lit); });
    }
    if (phone && !reduce && R.p.bottom > -200 && R.p.top < vh + 200) {
      var pr = R.p;
      phone.style.setProperty('--fy', (((pr.top + pr.height / 2 - vh / 2) / vh) * -40).toFixed(1) + 'px');
    }
  }
  var ticking = false;
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; frame(); }); } }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', function () { layoutVisor(); layoutHs(); onScroll(); });
  addEventListener('load', function () { layoutVisor(); layoutHs(); frame(); });
  layoutHs(); frame();

  /* points de vue : la scène / le ressenti */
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
          if (e.isIntersecting && !touched) { var cur = 0; auto = setInterval(function () { cur = 1 - cur; show(cur); }, 4200); }
        });
      }, { threshold: 0.5 }).observe(sw);
    }
  }

  /* anneaux de résultats : avant / après */
  var rb = $('[data-se-rings]');
  if (rb) {
    var btns = $$('button', rb), segBA = $('.se-seg', rb), played = false;
    var setV = function (v) {
      rb.classList.toggle('se-after', v === 1);
      segBA.classList.toggle('r', v === 1);
      btns.forEach(function (b) { b.setAttribute('aria-pressed', String(+b.dataset.v === v)); });
    };
    btns.forEach(function (b) { b.addEventListener('click', function () { played = true; setV(+b.dataset.v); }); });
    if (reduce || !('IntersectionObserver' in window)) setV(1);
    else {
      setV(0);
      var rio = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting && !played) { played = true; rio.disconnect(); setTimeout(function () { setV(1); }, 650); }
        });
      }, { threshold: 0.45 });
      rio.observe(rb);
    }
  }

  /* compteurs */
  var counts = $$('[data-se-count]');
  if (counts.length && !reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        var el = e.target, end = +el.getAttribute('data-se-count'), t0 = performance.now();
        if (end < 2) return;
        (function tick(t) {
          var p = clamp((t - t0) / 1400), v = Math.round(end * ease(p));
          el.textContent = v;
          if (p < 1) requestAnimationFrame(tick);
        })(t0);
      });
    }, { threshold: 0.6 });
    counts.forEach(function (c) { if (+c.getAttribute('data-se-count') >= 2) c.textContent = '0'; io.observe(c); });
  }

  /* cartes qui suivent le pointeur (souris uniquement) */
  if (!reduce && !lite && matchMedia('(hover: hover) and (pointer: fine)').matches) {
    $$('.se-pill-grid li, .se-goal-grid li, .se-two article, .se-big li').forEach(function (c) {
      c.classList.add('se-tilt');
      c.addEventListener('pointermove', function (e) {
        var b = c.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height;
        c.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
        c.style.setProperty('--my', (y * 100).toFixed(1) + '%');
        c.style.transform = 'perspective(900px) rotateX(' + ((0.5 - y) * 6).toFixed(2) + 'deg) rotateY(' + ((x - 0.5) * 8).toFixed(2) + 'deg) translateY(-4px)';
      });
      c.addEventListener('pointerleave', function () { c.style.transform = ''; });
    });
  }
})();
