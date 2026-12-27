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

  /* casque : même effet que la vidéo du Collectif jeunes (l'agrandissement au défilement est fait par fx.js).
     Ici, seulement la lecture : elle démarre quand la vidéo arrive à l'écran, se lit en entier, et le défilement
     ne la met jamais en pause ; à la fin, « Vous y êtes » et « Revoir ». */
  var visor = $('[data-se-visor]'), vid = visor && $('.se-visor-vid', visor), replay = visor && $('.se-visor-replay', visor);
  var vpin = visor && $('.fx-zoom-pin', visor);
  if (visor && vid) {
    var vPlayed = false, shown = false, guard = 0;
    var setReplay = function (label) {
      if (!replay) return; replay.hidden = false; replay.textContent = '';
      replay.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.4-5.7M4 4v4h4"/></svg>' + label);
    };
    /* la vidéo n'est montrée que quand une vraie image est affichée (sinon Safari sur iPhone peut laisser un écran noir) */
    var onFrame = function () { if (!shown && vid.currentTime > 0.04) { shown = true; visor.classList.add('live'); clearTimeout(guard); } };
    vid.addEventListener('timeupdate', onFrame);
    vid.addEventListener('playing', function () { if (vid.requestVideoFrameCallback) vid.requestVideoFrameCallback(onFrame); });
    var fail = function () {   // lecture automatique refusée (mode économie d'énergie…) : un bouton, et l'image d'attente reste
      clearTimeout(guard); try { vid.pause(); } catch (e) {}
      visor.classList.remove('on', 'live'); shown = false; root.classList.remove('se-playing'); setReplay('Lancer la vidéo');
    };
    var go = function (fromTap) {
      vPlayed = true;
      visor.classList.add('on'); visor.classList.remove('fin'); if (replay) replay.hidden = true;
      root.classList.add('se-playing');
      if (vid.ended || vid.currentTime > 0.04) { try { vid.currentTime = 0; } catch (e) {} }
      var pr = vid.play();
      if (pr && pr.catch) pr.catch(function () { if (!fromTap) fail(); });
      clearTimeout(guard); guard = setTimeout(function () { if (!shown && vid.paused) fail(); }, 6000);
    };
    vid.addEventListener('ended', function () {
      root.classList.remove('se-playing');
      if (!shown) { fail(); return; }   // « fin » sans aucune image affichée : on propose de la lancer, pas de la revoir
      visor.classList.add('fin'); setReplay('Revoir');
    });
    if (replay) replay.addEventListener('click', function () { go(true); });
    if (reduce) setReplay('Lancer la vidéo');
    else {
      var watch = function () {
        if (vPlayed) return;
        var vh = innerHeight || 800, ok;
        if (vpin && getComputedStyle(vpin).position === 'sticky') { var r = visor.getBoundingClientRect(); ok = r.top <= vh * 0.15 && r.bottom > vh; }
        else { var b = vid.getBoundingClientRect(); ok = b.height > 0 && b.top >= -b.height * 0.3 && b.bottom <= vh + b.height * 0.3; }
        if (ok) { removeEventListener('scroll', onVis); go(false); }
      };
      var vt = false, onVis = function () { if (!vt) { vt = true; requestAnimationFrame(function () { vt = false; watch(); }); } };
      addEventListener('scroll', onVis, { passive: true });
      addEventListener('load', watch);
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
  addEventListener('resize', function () { layoutHs(); onScroll(); });
  addEventListener('load', function () { layoutHs(true); frame(); });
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
