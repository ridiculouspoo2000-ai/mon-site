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

  /* casque : quand la vidéo arrive en haut de l'écran, elle reste fixée, s'agrandit jusqu'à occuper tout l'écran et se lit
     en entier. Le défilement ne la met jamais en pause et ne fait jamais bouger la page ; à la fin, elle reprend sa place. */
  var visor = $('[data-se-visor]'), vid = visor && $('.se-visor-vid', visor), replay = visor && $('.se-visor-replay', visor);
  var pin = visor && $('.se-visor-pin', visor);
  var vW = 0, vH = 0;
  function layoutVisor(force) {
    if (!visor || reduce) return;
    var W = pin.clientWidth, H = pin.clientHeight;
    /* la barre de Safari qui apparaît ou disparaît ne doit rien recalculer (sinon la page saute) */
    if (!force && W === vW && Math.abs(H - vH) < 120) return;
    vW = W; vH = H;
    var phone = W <= 760, land = W / H >= 1.2;
    var fw = land ? Math.max(W, H * 16 / 9) : W, fh = fw * 9 / 16;     /* plein écran : toute la page en paysage, vidéo entière en portrait */
    var sw = phone ? W - 24 : Math.min(1400, W - 40), sh = sw * 9 / 16; /* petite : la largeur du texte */
    var s0 = sw / fw, top = phone ? 12 : (H - sh) / 2, dy = top + sh / 2 - H / 2, R = phone ? 22 : 28;
    var st = visor.style;
    st.setProperty('--vw', fw.toFixed(1) + 'px'); st.setProperty('--vh', fh.toFixed(1) + 'px');
    st.setProperty('--s0', s0.toFixed(4)); st.setProperty('--dy', dy.toFixed(1) + 'px'); st.setProperty('--r0', (R / s0).toFixed(1) + 'px');
    st.setProperty('--ux', ((W - sw) / 2).toFixed(1) + 'px'); st.setProperty('--uy', top.toFixed(1) + 'px');
    st.setProperty('--uw', sw.toFixed(1) + 'px'); st.setProperty('--uh', sh.toFixed(1) + 'px'); st.setProperty('--ur', R + 'px');
  }
  if (visor && vid) {
    var vPlayed = false;
    var setReplay = function (label) {
      if (!replay) return; replay.hidden = false; replay.textContent = '';
      replay.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4"/></svg>' + label);
    };
    var go = function () {
      vPlayed = true;
      visor.classList.add('on'); visor.classList.remove('fin'); if (replay) replay.hidden = true;
      if (!reduce) visor.classList.add('full');
      root.classList.add('se-playing');
      try { vid.currentTime = 0; } catch (e) {}
      var pr = vid.play();
      if (pr && pr.catch) pr.catch(function () { visor.classList.remove('on', 'full'); root.classList.remove('se-playing'); setReplay('Mettre le casque'); });
    };
    vid.addEventListener('ended', function () { visor.classList.remove('full'); root.classList.remove('se-playing'); visor.classList.add('fin'); setReplay('Revoir'); });
    if (replay) replay.addEventListener('click', go);
    if (reduce) setReplay('Mettre le casque');
    else {
      layoutVisor(true);
      /* lancement : la vidéo est arrivée en haut de l'écran (elle y reste fixée pendant la lecture) */
      var watch = function () {
        if (vPlayed) return;
        var r = visor.getBoundingClientRect(), vh = innerHeight || 800;
        if (r.top <= vh * 0.1 && r.bottom > vh * 0.6) { removeEventListener('scroll', onVis); go(); }
      };
      var vt = false, onVis = function () { if (!vt) { vt = true; requestAnimationFrame(function () { vt = false; watch(); }); } };
      addEventListener('scroll', onVis, { passive: true });
      watch();
    }
  }
  var last = {};
  var morph = $('[data-se-morph]');
  var hs = $('[data-se-hs]'), hsTrack = hs && $('.se-hs-track', hs), hsBar = hs && $('.se-hs-bar i', hs);
  var steps = $('[data-se-steps]'), stepItems = steps ? $$('li', steps) : [];
  var phone = $('[data-se-float]');
  var hsOn = false, hsMax = 0;

  var hsW = 0, hsH = 0;
  function layoutHs(force) {
    if (!hs) return;
    if (!force && innerWidth === hsW && Math.abs(innerHeight - hsH) < 120) return; /* barre de Safari : rien ne bouge */
    hsW = innerWidth; hsH = innerHeight;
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
  addEventListener('load', function () { layoutVisor(true); layoutHs(true); frame(); });
  layoutHs(true); frame();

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
