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

  var visor = $('[data-se-visor]');
  var vPin = visor && $('.se-visor-pin', visor);
  var lenses = visor ? $$('.se-visor-lens', visor) : [];
  var vHold = visor && $('.se-visor-hold', visor), vDark = visor && $('.se-hold-dark', visor);
  var vHint = visor && $('.se-visor-hint', visor), vCap = visor && $('.se-visor-cap', visor), vDim = visor && $('.se-visor-dim', visor);
  var lensMid = 0;
  /* photo du casque (1800 × 1200) : centre des lentilles et rayon des optiques */
  var HMD = { w: 1800, h: 1200, lens: [[642, 590], [1154, 590]], r: 168 };
  var HOLD_Z = 1, lensPts = [], NS = 'http://www.w3.org/2000/svg';
  function layoutLenses() {
    if (!vPin || !lenses.length) return;
    var W = vPin.clientWidth, H = vPin.clientHeight;
    var k = Math.max(W / HMD.w, H / HMD.h), ox = (W - HMD.w * k) / 2, oy = (H - HMD.h * k) / 2;
    var L = HMD.lens.map(function (l) { return [ox + l[0] * k, oy + l[1] * k]; });
    /* on approche le casque jusqu'à ce que les deux optiques occupent l'écran (centres à 30 % et 70 % de la largeur) */
    HOLD_Z = Math.max(1.15, (0.4 * W) / (L[1][0] - L[0][0]));
    var Mx = W / 2, My = H * 0.49;
    lensPts = L.map(function (p) { return [Mx + (p[0] - Mx) * HOLD_Z, My + (p[1] - My) * HOLD_Z]; });
    var mid = W / 2, R = Math.max(HMD.r * k * HOLD_Z * 1.04, Math.abs(mid - lensPts[0][0]) + W * 0.035);
    lensMid = mid;
    var gap = Math.max(3, W * 0.004);
    lenses.forEach(function (el, i) {
      var P = lensPts[i], id = 'se-l' + i;
      el.innerHTML = '<svg xmlns="' + NS + '" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '">' +
        '<defs><radialGradient id="' + id + 'g"><stop offset=".86" stop-opacity="1"/><stop offset="1" stop-opacity="0"/></radialGradient>' +
        '<mask id="' + id + 'm"><rect width="' + W + '" height="' + H + '" fill="#fff"/><circle cx="' + P[0].toFixed(1) + '" cy="' + P[1].toFixed(1) + '" r="' + R.toFixed(1) + '" fill="url(#' + id + 'g)"/></mask></defs>' +
        '<rect width="' + W + '" height="' + H + '" fill="#04070c" mask="url(#' + id + 'm)"/></svg>';
      var c = i ? 'inset(0 0 0 ' + (mid + gap).toFixed(1) + 'px)' : 'inset(0 ' + (W - mid + gap).toFixed(1) + 'px 0 0)';
      el.style.clipPath = c; el.style.webkitClipPath = c;
      el.style.transformOrigin = P[0].toFixed(1) + 'px ' + P[1].toFixed(1) + 'px';
    });
  }
  var inlineMq = window.matchMedia && matchMedia('(max-width: 760px), (max-width: 1199px) and (orientation: portrait)');
  var visorInline = false, visorAbs = 0, visorH = 0, visorBH = 0, last = {};
  function layoutVisor() {
    if (!visor) return;
    visorInline = !reduce && !!(inlineMq && inlineMq.matches);
    visor.classList.toggle('se-inline', visorInline);
    if (visorInline) {
      visorBH = Math.round(Math.min(1100, (document.documentElement.clientWidth || innerWidth) - 24) * 1094 / 2000);
      visor.style.setProperty('--se-bh', visorBH + 'px');
    } else visor.style.removeProperty('--se-bh');
    visorAbs = visor.getBoundingClientRect().top + (window.scrollY || pageYOffset || 0);
    visorH = visor.offsetHeight;
    layoutLenses();
    last = {};
  }
  /* n'écrit dans la page que si la valeur change : moins de travail pour le navigateur */
  function put(el, key, prop, val) { if (el && last[key] !== val) { last[key] = val; el.style[prop] = val; } }
  function visorFrame(y, vh) {
    var s0, s1;
    if (visorInline) { s0 = visorAbs - (vh - visorBH) / 2; s1 = s0 + (visorH - visorBH); }
    else { s0 = visorAbs; s1 = visorAbs + visorH - vh; }
    if (y < s0 - vh * 1.2 || y > s1 + vh * 1.2) return;     // hors écran : rien à faire
    var p = clamp((y - s0) / Math.max(1, s1 - s0));
    /* 1. on approche le casque : à travers les optiques, le quartier est flou ; le casque assombrit la vue en arrivant sur le visage */
    var near = ease(clamp((p - 0.06) / 0.42));
    put(vHold, 'ht', 'transform', 'translate3d(0,0,0) scale(' + (1 + (HOLD_Z - 1) * near).toFixed(4) + ')');
    put(vDark, 'dk', 'opacity', (0.94 * Math.pow(clamp((p - 0.3) / 0.18), 1.6)).toFixed(3));
    put(vHold, 'ho', 'opacity', (1 - clamp((p - 0.48) / 0.03)).toFixed(3));
    /* 2. le casque est mis : les deux optiques s'ouvrent presque d'un coup sur l'image nette */
    var op = ease(clamp((p - 0.5) / 0.1));
    lenses.forEach(function (el, i) {
      /* chaque moitié s'écarte : le centre s'ouvre tout de suite sur le quartier, les optiques grandissent et sortent de l'écran */
      var sc = 1 + op * 2.4, P = lensPts[i] || [0, 0], d = op * lensMid * 1.25;
      put(el, 'lt' + i, 'transform', 'translate3d(' + ((i ? 1 : -1) * d).toFixed(1) + 'px,0,0) scale(' + sc.toFixed(3) + ')');
      put(el, 'lo' + i, 'opacity', (1 - clamp((p - 0.57) / 0.04)).toFixed(3));
    });
    put(vHint, 'hi', 'opacity', clamp(1 - p / 0.08).toFixed(3));
    var cap = clamp((p - 0.8) / 0.15);
    put(vCap, 'co', 'opacity', cap.toFixed(3));
    put(vCap, 'ct', 'transform', 'translate3d(0,' + ((1 - cap) * 16).toFixed(1) + 'px,0)');
    if (vDim && visorInline) {
      var dim = Math.min(clamp((y - (s0 - vh * 0.3)) / (vh * 0.3)), clamp((s1 + vh * 0.25 - y) / (vh * 0.25)));
      put(vDim, 'do', 'opacity', dim.toFixed(3));
    }
  }
  layoutVisor();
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
    if (visor && !reduce) visorFrame(window.scrollY || pageYOffset || 0, vh);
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
