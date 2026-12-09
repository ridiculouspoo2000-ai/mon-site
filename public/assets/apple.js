/* Fourmi’Action — mouvements fluides (transform, opacity, filter uniquement)
   et petites interactions. Le contenu reste lisible sans JavaScript. */
(() => {
  'use strict';
  const root = document.documentElement;
  /* ---------- Fluidité : on adapte les effets à la puissance de l’appareil ----------
     Écran tactile, petit processeur, peu de mémoire ou économie de données : version « légère »
     (pas de loupe de verre, flous réduits, lumières de fond immobiles). Les animations restent,
     en transform/opacity, calculées par la carte graphique. */
  const nav_ = navigator, cores = nav_.hardwareConcurrency || 4, mem = nav_.deviceMemory || 8;
  const coarse = matchMedia('(pointer: coarse)').matches, saveData = !!(nav_.connection && nav_.connection.saveData);
  const lite = coarse || cores <= 4 || mem <= 4 || saveData;
  const strong = !coarse && cores >= 8 && mem >= 8 && !/Android/.test(nav_.userAgent);
  root.classList.toggle('perf-lite', lite);
  const systemReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  const KEY = 'fourmiaction-reduced-motion';
  let preference = null;
  try { preference = localStorage.getItem(KEY); } catch {}
  let reduced = false;

  /* ---------- Halos d’arrière-plan ---------- */
  const glow = document.createElement('div');
  glow.className = 'ap-glow';
  glow.setAttribute('aria-hidden', 'true');
  document.body.prepend(glow);

  /* ---------- Préférence d’animation (bouton en pied de page) ---------- */
  const footerCol = document.querySelector('.footer-grid > div:last-child');
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'motion-toggle';
  footerCol?.appendChild(toggle);

  function applyPreference() {
    reduced = preference === null ? systemReduce.matches : preference === 'true';
    root.classList.toggle('ap-motion', !reduced);
    root.classList.toggle('ap-reduced', reduced);
    root.classList.toggle('motion-enabled', !reduced);
    root.classList.toggle('reduce-motion', reduced);
    toggle.textContent = reduced ? 'Animations désactivées · activer' : 'Animations activées · désactiver';
    toggle.setAttribute('aria-pressed', String(!reduced));
    if (reduced) document.querySelectorAll('.ap-r').forEach(show);
  }
  toggle.addEventListener('click', () => {
    preference = String(!reduced);
    try { localStorage.setItem(KEY, preference); } catch {}
    applyPreference();
  });
  systemReduce.addEventListener?.('change', () => { if (preference === null) applyPreference(); });
  applyPreference();

  /* ---------- Apparitions au défilement ---------- */
  function show(el) {
    if (el.classList.contains('ap-in')) return;
    el.classList.add('ap-in');
    const done = () => { el.classList.add('ap-done'); el.removeEventListener('transitionend', done); };
    el.addEventListener('transitionend', done);
    setTimeout(done, 2400);
    el.dispatchEvent(new CustomEvent('ap:in'));
  }
  const groups = [
    '.page-intro > *', '.cj-hero > *', '.nw-hero-inner > *', '.hero-copy .lead', '.hero-copy .buttons', '.hero-visual',
    '.section-top', '.intro-grid > *', '.cards > article', '.spirit > div', '.spirit li',
    '.steps > article', '.bafa-resource-card', '.pillars > article', '.commitments > article',
    '.split > *', '.price-accordion', '.trainer-entry', '.download', '.bafa-banner', '.news-teaser',
    '.help > *', '.testimonials > article', '.gallery > a', '.blue-strip span',
    '.contact-info', '.contact-grid form', '.legal-notice', '.resources article', '#faq details',
    '.bafa-infographic', '.ap-join', '.ap-widget', '.ap-widget-intro > *', '[data-ap]', '[data-dg]', '.dg-venn-head > *', '.dg-teaser-copy > *', '.ap-stagger > *'
  ].join(',');
  const els = [...document.querySelectorAll(groups)].filter(el => !el.closest('header, footer, .ap-no-reveal, [data-scene], [data-words], [data-steps]') && !el.matches('[data-words], .bafa-banner, .split > div:last-child'));
  const pending = new Set();

  if (!reduced && 'IntersectionObserver' in window) {
    const vh = innerHeight;
    // Délai d’entrée pour les éléments visibles au chargement : effet d’ouverture.
    let introIndex = 0;
    els.forEach(el => {
      el.classList.add('ap-r');
      if (el.matches('.page-intro h1, .ap-hero-title') && !lite) el.classList.add('ap-blur-lg'); // flou animé : appareils puissants seulement
      const r = el.getBoundingClientRect();
      if (r.top < vh && r.bottom > 0) {
        el.style.setProperty('--ap-d', (0.06 + introIndex++ * 0.09).toFixed(2) + 's');
        requestAnimationFrame(() => requestAnimationFrame(() => show(el)));
      } else pending.add(el);
    });
    const io = new IntersectionObserver(entries => {
      // Décalage léger entre éléments qui entrent ensemble, de gauche à droite.
      const visible = entries.filter(e => e.isIntersecting).sort((a, b) =>
        (a.boundingClientRect.top - b.boundingClientRect.top) || (a.boundingClientRect.left - b.boundingClientRect.left));
      visible.forEach((e, i) => {
        io.unobserve(e.target);
        pending.delete(e.target);
        if (!e.target.style.getPropertyValue('--ap-d')) e.target.style.setProperty('--ap-d', Math.min(i * 0.08, 0.4).toFixed(2) + 's');
        show(e.target);
      });
    }, { threshold: 0, rootMargin: '0px 0px -25% 0px' }); // les apparitions démarrent au premier quart de l’écran, en partant du bas
    pending.forEach(el => io.observe(el));
    // Filet de sécurité : ce qui est déjà au-dessus de l’écran (ancre, rotation) apparaît.
    const sweep = () => pending.forEach(el => { if (el.getBoundingClientRect().top < innerHeight) { io.unobserve(el); pending.delete(el); show(el); } });
    addEventListener('resize', sweep, { passive: true });
    addEventListener('hashchange', () => setTimeout(sweep, 60));
    addEventListener('pageshow', e => { if (e.persisted) els.forEach(show); });
    document.addEventListener('focusin', e => { const p = e.target.closest('.ap-r'); if (p) show(p); });
    setTimeout(sweep, 400);
  } else els.forEach(el => el.classList.add('ap-in'));

  /* ---------- Compteurs (chiffres clés) ---------- */
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = parseFloat(el.dataset.count);
    const run = () => {
      if (reduced) { el.textContent = el.dataset.count; return; }
      const t0 = performance.now(), dur = 1100;
      const step = now => {
        const p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 4);
        el.textContent = Math.round(target * e);
        if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    const host = el.closest('.ap-r');
    if (host && !host.classList.contains('ap-in')) host.addEventListener('ap:in', run, { once: true });
    else run();
  });


  /* ---------- Scènes pilotées par le défilement : l'animation avance et recule avec la page,
     et s'arrête dès que le défilement s'arrête. Uniquement transform / opacity. ---------- */
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const seg = (p, a, b) => clamp((p - a) / (b - a));
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const lerp = (a, b, t) => a + (b - a) * t;
  const scenes = [];
  root.classList.toggle('ap-scenes', !reduced);
  const wideMq = matchMedia('(min-width: 901px)'); const wide = () => wideMq.matches; // largeur réelle de l’écran (insensible au zoom)
  /* Géométrie gardée en mémoire : la position de chaque élément dans la page, sans ses transformations.
     Pendant le défilement, plus aucune mesure de mise en page (le navigateur n’a rien à recalculer),
     et un élément animé ne se mesure jamais une fois déplacé par sa propre animation (sinon il oscille : la page « tremble »).
     Hauteur d’écran de référence stable : sur téléphone, la barre d’adresse qui apparaît ou disparaît ne fait plus sauter les animations. */
  const TOUCH_DEV = matchMedia('(hover: none)').matches;
  let VH = document.documentElement.clientHeight || innerHeight, VW = innerWidth;
  let geoGen = 0; const geoC = new WeakMap(), stuck = new WeakSet();
  const docTop = el => { let y = 0, n = el; while (n) { y += n.offsetTop || 0; n = n.offsetParent; } return y; };
  function G(el) {
    let g = geoC.get(el);
    if (!g || g.gen !== geoGen) {
      let top;
      if (stuck.has(el)) { const p = el.style.position; el.style.position = 'static'; top = docTop(el); el.style.position = p; }   // carte collante : sa place naturelle
      else top = docTop(el);
      g = { gen: geoGen, top, h: el.offsetHeight || 0 }; geoC.set(el, g);
    }
    return g;
  }
  const box = el => { const g = G(el), top = g.top - scrollY; return { top, bottom: top + g.h, height: g.h }; };
  let relaidRaf = 0;
  const relayout = () => { if (relaidRaf) return; relaidRaf = requestAnimationFrame(() => { relaidRaf = 0; geoGen++; if (typeof runScenes === 'function') runScenes(); if (typeof onScrollRange === 'function') onScrollRange(); }); };
  addEventListener('resize', () => {
    const w = innerWidth, h = document.documentElement.clientHeight || innerHeight;
    // téléphone : seule la largeur compte (rotation) ; ordinateur : toute taille de fenêtre
    if (!TOUCH_DEV || Math.abs(w - VW) > 30 || Math.abs(h - VH) > 160) { VW = w; VH = h; relayout(); }
  }, { passive: true });
  addEventListener('load', relayout);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  if ('ResizeObserver' in window) { let bh = 0; new ResizeObserver(() => { const h = document.body.offsetHeight; if (Math.abs(h - bh) > 1) { bh = h; relayout(); } }).observe(document.body); }
  function sceneProgress(el) { const r = box(el); const run = r.height - VH; return run > 0 ? clamp(-r.top / run) : (r.top < 0 ? 1 : 0); }

  // Héros de l'accueil, en trois temps (grand écran) :
  // 1. le titre, grand et centré, s'écrit (les mots colorés se remplissent) ;
  // 2. il glisse à sa place pendant que la photo s'ouvre en cercle (sans aucun agrandissement de l'image) ;
  // 3. le texte et les boutons arrivent, le chemin des fourmis se trace.
  const hero = document.querySelector('[data-scene="hero2"]');
  if (hero) {
    const h1 = hero.querySelector('h1'), photo = hero.querySelector('.h2-photo'), vis = hero.querySelector('.h2-visual');
    const after = [...hero.querySelectorAll('.h2-copy .lead, .h2-copy .buttons')];
    const ems = [...h1.querySelectorAll('em')], lines = [...h1.querySelectorAll('.hero-line')];
    const trail = hero.querySelector('.ant-trail');
    ems.forEach(e => e.classList.add('fx-fill'));
    let geo = null;
    const measure = () => {
      h1.style.transform = ''; const hr = h1.getBoundingClientRect(), pin = hero.querySelector('.sc-pin').getBoundingClientRect();
      const lw = Math.max(...lines.map(l => l.getBoundingClientRect().width), 10);
      const r = { left: hr.left, top: hr.top, width: lw, height: hr.height };
      const s0 = Math.min(1.32, (innerWidth * .82) / r.width);
      geo = { s0, dx: (pin.left + pin.width / 2) - (r.left + r.width * s0 / 2), dy: (pin.top + pin.height * .46) - (r.top + r.height * s0 / 2) };
    };
    addEventListener('resize', () => { geo = null; });
    // Les mesures du titre sont refaites une fois les polices et les images chargées : mesuré trop tôt (police pas encore
    // là), le grand titre pouvait se placer hors de l’écran, et l’accueil paraissait vide.
    addEventListener('load', () => { geo = null; });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { geo = null; });
    // L’accueil s’ouvre toujours en haut, sur le slogan (le navigateur ne remet pas la page là où on l’avait quittée).
    try { history.scrollRestoration = 'manual'; } catch {}
    if (!location.hash) scrollTo(0, 0);
    addEventListener('pageshow', e => { if (e.persisted && !location.hash) { scrollTo(0, 0); geo = null; } });
    // Téléphone : le titre s’écrit dès l’arrivée (lignes qui montent, mots colorés qui se remplissent),
    // puis le texte et les boutons arrivent ; la photo s’ouvre en cercle, puis suit le défilement.
    // (tablette tactile : même héros que sur téléphone, joué une fois à l’arrivée ; le grand titre qui rétrécit au défilement
    // obligeait Safari à redessiner le texte à chaque image, et le haut de l’accueil saccadait sur iPad)
    let intro = 0, open2 = 0, mobile = !wide() || TOUCH_DEV;
    if (mobile && !reduced) {
      hero.classList.add('h2-m');
      requestAnimationFrame(() => requestAnimationFrame(() => hero.classList.add('h2-go')));
      const t0 = performance.now() + 700;
      const tick = now => { intro = Math.max(0, Math.min(1, (now - t0) / 1300)); runScenes(); if (intro < 1) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    }
    scenes.push(() => {
      if (!wide() || TOUCH_DEV) {
        h1.style.transform = ''; after.forEach(e => { e.style.opacity = ''; e.style.transform = ''; e.style.pointerEvents = ''; });
        if (!hero.classList.contains('h2-m')) { photo.style.clipPath = ''; ems.forEach(e => e.style.setProperty('--f', '100%')); return; }
        ems.forEach(e => e.style.removeProperty('--f'));
        const r = box(photo);
        open2 = Math.max(open2, intro * .5, clamp((VH - r.top) / (VH * .55)));
        const o = ease(open2);
        if (o >= .999) hero.classList.add('h2-open');
        photo.style.clipPath = o >= .999 ? 'none' : `circle(${lerp(0, 76, o).toFixed(2)}% at 50% 45%)`; // « none » explicite : '' laissait revenir le cercle fermé du CSS
        vis.style.transform = o >= .999 ? '' : `translate3d(0,${lerp(48, 0, o).toFixed(1)}px,0)`;
        return;
      }
      if (!geo) measure();
      if (!hero.classList.contains('h2-ready')) requestAnimationFrame(() => hero.classList.add('h2-ready'));
      const p = sceneProgress(hero);
      // 1. les lignes du titre s'affirment une à une, les mots colorés se remplissent
      ems.forEach((e, i) => e.style.setProperty('--f', `${(seg(p, .01 + i * .07, .16 + i * .07) * 100).toFixed(1)}%`));
      // 2. déplacement vers la colonne de gauche
      const m = ease(seg(p, .22, .58));
      h1.style.transform = `translate3d(${(geo.dx * (1 - m)).toFixed(1)}px,${(geo.dy * (1 - m)).toFixed(1)}px,0) scale(${lerp(geo.s0, 1, m).toFixed(4)})`;
      const o = ease(seg(p, .3, .66));
      photo.style.clipPath = `circle(${lerp(0, 76, o).toFixed(2)}% at 50% 55%)`;
      vis.style.transform = `translate3d(0,${lerp(90, 0, o).toFixed(1)}px,0)`;
      // 3. texte et boutons
      after.forEach((e, i) => { const t = ease(seg(p, .56 + i * .07, .74 + i * .07)); e.style.opacity = t.toFixed(3); e.style.transform = `translate3d(0,${lerp(36, 0, t).toFixed(1)}px,0)`; e.style.pointerEvents = t > .6 ? '' : 'none'; });
      if (trail) { const t = ease(seg(p, .55, .85)); trail.style.opacity = t.toFixed(3); trail.style.transform = `translate3d(${lerp(-30, 0, t).toFixed(1)}px,${lerp(30, 0, t).toFixed(1)}px,0)`; }
    });
  }

  // Défilement horizontal des cartes « Nos actions » (grands écrans et téléphones).
  const hs = document.querySelector('[data-scene="hscroll"]');
  if (hs) {
    const track = hs.querySelector('.sc-track'), bar = hs.querySelector('.sc-progress i');
    let span = 0, stops = [], vhS = 0, flowA = 0, flowB = 1;
    const snaps = [], SNAP_P = [.14, .47, .69, .93];
    const TOUCH = matchMedia('(hover: none)').matches;
    const CSS_TL = !!(window.CSS && CSS.supports && CSS.supports('animation-timeline: view()') && CSS.supports('view-timeline-name: --a'));
    const size = () => {
      span = Math.max(0, track.scrollWidth - track.parentElement.clientWidth);
      const cards = [...track.children];
      // Téléphone : une carte à la fois (chaque carte s’arrête, puis la suivante arrive), comme sur ordinateur.
      stops = cards.map(c => Math.min(span, c.offsetLeft - cards[0].offsetLeft));
      const vh = vhS = document.documentElement.clientHeight;
      // (tablette tactile : deux fois plus de défilement pour le même trajet, les cartes glissent plus posément)
      hs.style.height = wide() ? `${innerHeight + span * (TOUCH ? 2.3 : 1.1)}px` : `${vh + Math.max(1, cards.length - 1) * vh * .85 + vh * .5}px`;
      // Écrans tactiles (iPhone…) : pas de grande zone figée en plein écran (Safari la fait trembler) ;
      // seule la bande des cartes reste collée sous la barre du haut pendant leur défilement.
      const flow = !wide() && TOUCH;
      hs.classList.remove('hs-css');
      hs.classList.toggle('hs-flow', flow);
      hs.classList.toggle('hs-tl', flow && CSS_TL);   // glissement confié au moteur de défilement (Safari 26+, Chrome)
      if (flow) {
        hs.style.height = ''; track.style.transform = ''; if (bar) bar.style.transform = ''; hs.style.setProperty('--span', span.toFixed(1) + 'px');
        // La bande des cartes reste collée sous la barre du haut (comme les cartes empilées plus bas, stables sur iPhone)
        // pendant une distance D de défilement : première carte, deux passages, dernière carte ; puis la page reprend.
        const head = document.querySelector('header'), hH = head ? head.offsetHeight : 60;
        const stick = Math.round(Math.max(hH + 14, (vh + hH - track.offsetHeight) / 2));   // bande centrée dans l’écran visible
        hs.classList.add('hs-measure');
        const tTop = track.getBoundingClientRect().top - hs.getBoundingClientRect().top;
        hs.classList.remove('hs-measure');
        const D = Math.round(vh * 1.9);
        hs.style.setProperty('--hs-stick', stick + 'px'); hs.style.setProperty('--hs-d', D + 'px');
        flowA = vh - stick + tTop; flowB = flowA + D;
        hs.style.setProperty('--hs-a', flowA.toFixed(0) + 'px'); hs.style.setProperty('--hs-b', flowB.toFixed(0) + 'px');
        stops.forEach((v, i) => hs.style.setProperty('--s' + i, v.toFixed(1) + 'px'));
        // Points d’arrêt : si l’on lâche pendant un passage, la page se cale en douceur sur la carte la plus proche
        // (jamais d’arrêt entre deux cartes). Un point au milieu de chaque pause.
        const pad = parseFloat(getComputedStyle(root).scrollPaddingTop) || 0;
        if (!snaps.length) SNAP_P.forEach(() => { const m = document.createElement('i'); m.className = 'hs-snap'; m.setAttribute('aria-hidden', 'true'); hs.append(m); snaps.push(m); });
        SNAP_P.forEach((q, i) => { snaps[i].style.top = (pad - vh + flowA + q * D).toFixed(0) + 'px'; });
      }
      root.classList.toggle('hs-snapping', flow);
      // Tablette tactile (iPad…) : le glissement des cartes est confié au moteur de défilement du navigateur
      // (animation liée au défilement) au lieu d’être recalculé par le script à chaque image : fluide pendant tout le geste.
      const wtl = wide() && TOUCH && CSS_TL;
      hs.classList.toggle('hs-wtl', wtl);
      if (wtl) { track.style.transform = ''; if (bar) bar.style.transform = ''; hs.style.setProperty('--span', span.toFixed(1) + 'px'); }
    };
    size();
    let hsW = innerWidth; addEventListener('resize', () => { if (wide() || Math.abs(innerWidth - hsW) > 30) { hsW = innerWidth; size(); } });
    // mesures refaites quand tout est chargé (polices, images) et au retour sur la page (cache du navigateur)
    addEventListener('load', size); addEventListener('pageshow', () => { size(); runScenes(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(size);
    hs.classList.toggle('sc-h', true);
    let hsRaf = 0;
    track.addEventListener('scroll', () => {
      if (wide() || hsRaf) return;
      hsRaf = requestAnimationFrame(() => { hsRaf = 0; const m = track.scrollWidth - track.clientWidth; if (bar) bar.style.transform = `scaleX(${m > 0 ? (track.scrollLeft / m).toFixed(4) : 0})`; });
    }, { passive: true });
    // Téléphone : la position visée est suivie en douceur à chaque image (aucun à-coup pendant l’élan du doigt),
    // et la hauteur d’écran de référence reste fixe (la barre d’adresse qui apparaît ou disparaît ne fait plus sauter les cartes).
    let cur = null, goal = 0, pGoal = 0, follow = 0, lastT = 0;
    const dpr = Math.max(1, devicePixelRatio || 1), snap = v => Math.round(v * dpr) / dpr;
    const paint = (x, p) => { track.style.transform = `translate3d(${(-snap(x)).toFixed(2)}px,0,0)`; if (bar) bar.style.transform = `scaleX(${p.toFixed(4)})`; };
    const glide = now => {
      const dt = lastT ? Math.min(64, now - lastT) : 16.7; lastT = now;
      cur += (goal - cur) * (1 - Math.pow(1 - .24, dt / 16.7));
      if (Math.abs(goal - cur) < .25) cur = goal;
      paint(cur, pGoal);
      follow = cur === goal ? 0 : requestAnimationFrame(glide);
      if (!follow) lastT = 0;
    };
    scenes.push(() => {
      if (!span || hs.classList.contains('hs-tl') || hs.classList.contains('hs-wtl')) return;
      let p, x;
      if (hs.classList.contains('hs-flow')) {   // repli (anciens iPhone) : position calculée directement, sans figer la section
        const r = box(hs);
        p = clamp(((vhS || VH) - r.top - flowA) / (flowB - flowA));
        // même rythme que la version CSS : première carte qui reste, deux passages rapides, dernière carte qui reste
        const K = [[0, 0], [.28, 0], [.42, 1], [.52, 1], [.64, 2], [.74, 2], [.86, 3], [1, 3]];
        let i = 0; while (i < K.length - 2 && p > K[i + 1][0]) i++;
        const [p0, a] = K[i], [p1, b] = K[i + 1], t = ease(clamp((p - p0) / (p1 - p0 || 1)));
        paint(lerp(stops[a] || 0, stops[b] || 0, t), p); return;
      }
      if (wide() || stops.length < 2) { p = ease(sceneProgress(hs)); x = span * p; paint(x, p); cur = x; return; }
      // petite pause au début et à la fin, puis chaque carte : un temps d’arrêt, un glissement
      const r = box(hs), run = r.height - (vhS || VH);
      p = clamp(((run > 0 ? clamp(-r.top / run) : (r.top < 0 ? 1 : 0)) - .1) / .8);
      const u = p * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(u)), t = ease(clamp((u - k - .22) / .78));
      x = lerp(stops[k], stops[k + 1], t);
      goal = x; pGoal = p;
      if (cur === null || Math.abs(goal - cur) > innerWidth * 2) { cur = goal; paint(cur, p); return; }
      if (!follow) follow = requestAnimationFrame(glide);
    });
  }

  // Cartes qui s'empilent : chaque carte reste collée en haut, la précédente recule et s'assombrit.
  const stack = [...document.querySelectorAll('.stack-card')];
  if (stack.length) {
    stack.forEach(c => stuck.add(c));
    let stickTop = [], stGen = -1, last = [];
    scenes.push(() => {
      if (stGen !== geoGen) { stGen = geoGen; stickTop = stack.map(c => parseFloat(getComputedStyle(c).top) || 0); }   // lu une fois par mise en page, pas à chaque image
      stack.forEach((card, i) => {
        const next = stack[i + 1];
        let t = 0;
        if (next) { const nt = Math.max(stickTop[i + 1], box(next).top); t = clamp(1 - (nt - stickTop[i + 1]) / (VH * .85)); }
        const k = t.toFixed(3); if (last[i] === k) return; last[i] = k;   // rien ne change : rien n’est réécrit
        card.style.transform = `scale(${(1 - .07 * ease(t)).toFixed(4)})`;
        card.style.setProperty('--dim', (t * .55).toFixed(3));
      });
    });
  }

  // Titres dont la partie colorée se remplit en avançant dans la page.
  document.querySelectorAll('main h2 em, main .cj-quote em, main .cj-pq em').forEach(em => {
    if (em.closest('[data-scene="hero2"], .page-intro, .nw-hero')) return;
    em.classList.add('fx-fill');
    let lastF = '';
    scenes.push(() => {
      const r = box(em); if (r.bottom < -50 || r.top > VH + 50) return;
      const t = clamp((VH * .75 - r.top) / (VH * .28));
      const f = `${(t * 100).toFixed(1)}%`; if (f === lastF) return; lastF = f;
      em.style.setProperty('--f', f);
    });
  });

  // Rideau : les images se dévoilent de bas en haut en entrant dans l'écran (aucun agrandissement).
  // Le rideau se lève d’un seul mouvement, à son propre rythme, dès que l’image entre dans l’écran :
  // il n’est plus recalculé à chaque image du défilement (un bord découpé qui suit le doigt tremble, surtout sur Safari).
  const curtains = [...document.querySelectorAll('.split .photo, .gallery a, .bafa-infographic, .competences-image, .cj-player, .nw-media, .nw-art, .ap-widget')];
  if (!reduced && curtains.length) {
    const lift = el => { if (el.classList.contains('fx-cur-in')) return; el.classList.add('fx-cur-in'); setTimeout(() => el.classList.add('fx-cur-done'), 1300); };
    curtains.forEach(el => el.classList.add('fx-curtain'));
    if ('IntersectionObserver' in window) {
      // On surveille le parent, pas l'élément : entièrement masqué au départ, l'élément lui-même n'est jamais « vu » entrer à l'écran.
      const watched = new Map();
      const cio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { cio.unobserve(e.target); (watched.get(e.target) || []).forEach(lift); } }), { rootMargin: '0px 0px -8% 0px' });
      curtains.forEach(el => { const r = el.getBoundingClientRect(); if (r.top < VH && r.bottom > 0) { requestAnimationFrame(() => lift(el)); return; }
        const host = el.parentElement || el; if (!watched.has(host)) { watched.set(host, []); cio.observe(host); } watched.get(host).push(el); });
      // filet de sécurité pendant le défilement : toute image dont le haut est déjà dans l'écran se dévoile
      let cq = 0; addEventListener('scroll', () => { if (cq) return; cq = requestAnimationFrame(() => { cq = 0; curtains.forEach(el => { if (!el.classList.contains('fx-cur-in')) { const g = box(el); if (g.top < VH * .92 && g.bottom > 0) lift(el); } }); }); }, { passive: true });
      addEventListener('pageshow', e => { if (e.persisted) curtains.forEach(lift); });
      setTimeout(() => curtains.forEach(el => { if (el.getBoundingClientRect().top < VH) lift(el); }), 600);   // filet de sécurité (ancre, retour en arrière)
    } else curtains.forEach(lift);
  }

  // Parallaxe douce : le texte à côté d'une photo glisse un peu moins vite qu'elle (ordinateur seulement :
  // sur écran tactile, un décalage calculé pendant l’élan du doigt suit toujours avec une image de retard).
  if (!TOUCH_DEV) document.querySelectorAll('.split > div:last-child').forEach(el => { let last = ''; scenes.push(() => {
    const r = box(el); if (r.bottom < 0 || r.top > VH) return;
    const d = (r.top + r.height / 2 - VH / 2) / VH;
    const v = (d * 46).toFixed(1); if (v === last) return; last = v;
    el.style.transform = `translate3d(0,${v}px,0)`;
  }); });

  // Lignes de progression qui se tracent le long des étapes.
  document.querySelectorAll('.process, .steps, .pillars, .commitments, .cj-steps, .di-steps, .testimonials').forEach(el => {
    const rail = document.createElement('span'); rail.className = 'fx-rail'; rail.setAttribute('aria-hidden', 'true'); rail.innerHTML = '<i></i>';
    el.classList.add('fx-rail-host'); el.prepend(rail);
    const bar = rail.firstChild, vert = el.classList.contains('process'); let last = '';
    scenes.push(() => {
      const r = box(el); if (r.bottom < -100 || r.top > VH + 100) return;
      const t = clamp((VH * .72 - r.top) / (r.height + VH * .2)).toFixed(4); if (t === last) return; last = t;
      bar.style.transform = vert ? `scaleY(${t})` : `scaleX(${t})`;
    });
  });

  // Numéros qui défilent jusqu'à leur valeur : une fois, en entrant dans l’écran (changer un texte à chaque image du défilement
  // oblige le navigateur à refaire la mise en page).
  const nums = [...document.querySelectorAll('.number')].filter(n => /^\d{1,3}$/.test(n.textContent.trim()));
  if (!reduced && nums.length && 'IntersectionObserver' in window) {
    const countUp = n => { const v = n.textContent.trim(), target = +v, pad = v.length, t0 = performance.now();
      const step = now => { const p = Math.min(1, (now - t0) / 900); n.textContent = String(Math.round(target * ease(p))).padStart(pad, '0'); if (p < 1) requestAnimationFrame(step); };
      n.textContent = '0'.padStart(pad, '0'); requestAnimationFrame(step); };
    const nio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { nio.unobserve(e.target); countUp(e.target); } }), { rootMargin: '0px 0px -20% 0px' });
    nums.forEach(n => nio.observe(n));
  }

  // Valeurs : deux bandeaux qui coulissent en sens inverse au rythme du défilement.
  document.querySelectorAll('.values').forEach(v => {
    const chips = [...v.children]; if (chips.length < 6) return;
    const half = Math.ceil(chips.length / 2);
    const mk = (list) => { const row = document.createElement('div'); row.className = 'fx-row'; list.forEach(c => row.append(c)); const dup = row.cloneNode(true); dup.setAttribute('aria-hidden', 'true'); const track = document.createElement('div'); track.className = 'fx-track'; track.append(row, dup); return track; };
    const t1 = mk(chips.slice(0, half)), t2 = mk(chips.slice(half));
    v.classList.add('fx-marquee'); v.append(t1, t2);
    scenes.push(() => {
      const r = box(v); if (r.bottom < -200 || r.top > VH + 200) return;
      const d = (VH - r.top) * .35;
      t1.style.transform = `translate3d(${(-d % (t1.scrollWidth / 2)).toFixed(1)}px,0,0)`;
      t2.style.transform = `translate3d(${(-(t2.scrollWidth / 2) + (d % (t2.scrollWidth / 2))).toFixed(1)}px,0,0)`;
    });
  });

  // Grandes phrases qui prennent toute leur place en arrivant au centre.
  document.querySelectorAll('.help h2, .cj-quote, .cj-pq, .di-hero h1').forEach(el => { let last = ''; scenes.push(() => {
    const r = box(el); if (r.bottom < 0 || r.top > VH) return;
    const t = ease(clamp((VH * .75 - r.top) / (VH * .3))), k = t.toFixed(3); if (k === last) return; last = k;
    el.style.transform = `scale(${lerp(.9, 1, t).toFixed(4)})`; el.style.opacity = lerp(.35, 1, t).toFixed(3);
  }); });

  // Mots ou éléments de liste qui s'allument au rythme du défilement.
  function splitWords(root) {
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = []; while (w.nextNode()) if (w.currentNode.nodeValue.trim()) nodes.push(w.currentNode);
    nodes.forEach(t => {
      const frag = document.createDocumentFragment();
      t.nodeValue.split(/(\s+)/).forEach(part => {
        if (!part) return;
        if (/^\s+$/.test(part)) frag.append(part); else { const s = document.createElement('span'); s.className = 'w'; s.textContent = part; frag.append(s); }
      });
      t.replaceWith(frag);
    });
    return [...root.querySelectorAll('.w')];
  }
  document.querySelectorAll('[data-words], [data-steps]').forEach(el => {
    const items = el.hasAttribute('data-steps') ? [...el.children] : splitWords(el);
    let lit = -1;
    scenes.push(() => {
      const r = box(el);
      const p = clamp((VH * .72 - r.top) / (r.height + VH * .25));
      const n = Math.round(p * items.length);
      if (n === lit) return;
      items.forEach((it, i) => it.classList.toggle('on', i < n));
      lit = n;
    });
  });

  // Titres d'en-tête qui s'effacent en remontant quand on descend, et reviennent quand on remonte.
  document.querySelectorAll('.page-intro, .cj-hero, .nw-hero-inner, .di-hero').forEach(el => {
    scenes.push(() => {
      const t = clamp(scrollY / (VH * .85));
      if (t >= 1 && el._done) return; el._done = t >= 1;
      el.style.opacity = (1 - t * .95).toFixed(3);
      el.style.transform = t ? `translate3d(0,${(-t * 70).toFixed(1)}px,0) scale(${(1 - t * .05).toFixed(4)})` : '';
    });
  });

  // Bannière BAFA qui grandit en arrivant.
  document.querySelectorAll('.bafa-banner').forEach(b => { let last = ''; scenes.push(() => {
    const r = box(b); if (r.bottom < 0 || r.top > VH) return;
    const t = ease(clamp((VH * .78 - r.top) / (VH * .32))), k = t.toFixed(3); if (k === last) return; last = k;
    b.style.transform = `scale(${lerp(.86, 1, t).toFixed(4)})`;
    b.style.opacity = lerp(.4, 1, t).toFixed(3);
  }); });

  let sceneTick = false;
  const runScenes = () => { sceneTick = false; for (const f of scenes) f(); };
  if (!reduced && scenes.length) {
    root.classList.add('ap-scenes');
    addEventListener('scroll', () => { if (!sceneTick) { sceneTick = true; requestAnimationFrame(runScenes); } }, { passive: true });
    addEventListener('resize', () => requestAnimationFrame(runScenes), { passive: true });
    runScenes();
  }

  /* ---------- Contact : choix du sujet en pastilles (synchronisées avec la liste) ---------- */
  const subj = document.getElementById('subject'), seg_ = document.querySelector('.ct-seg');
  if (subj && seg_) {
    const sync = () => seg_.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.v === subj.value)));
    seg_.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; subj.value = b.dataset.v; subj.dispatchEvent(new Event('change')); sync(); });
    subj.addEventListener('change', sync); setTimeout(sync, 0);
  }

  /* ---------- Verre liquide : réfraction et grossissement (lentille) ----------
     Carte de déplacement calculée pour chaque surface : bord bombé (profil « squircle »),
     léger grossissement au centre ; appliquée en backdrop-filter via un filtre SVG.
     Navigateurs Chromium uniquement ; ailleurs, verre dépoli classique. */
  const Lens = (() => {
    const ua = navigator.userAgent;
    const ok = /Chrome\/\d+/.test(ua) && !/CriOS|FxiOS|EdgiOS|SamsungBrowser\/[0-9]\./.test(ua) && !/iPhone|iPad|iPod/.test(ua) && CSS.supports('backdrop-filter', 'blur(1px)') && !root.classList.contains('ap-reduced') && strong; // ordinateurs puissants seulement (recalculé à chaque image du défilement) ; effet de loupe : moteur Chrome (ordinateur et Android) ; Safari ne sait pas déformer l’arrière-plan
    if (!ok) return { on() {}, off() {} };
    const NS = 'http://www.w3.org/2000/svg';
    const defs = document.createElementNS(NS, 'svg');
    defs.setAttribute('aria-hidden', 'true'); defs.setAttribute('width', '0'); defs.setAttribute('height', '0');
    defs.style.cssText = 'position:absolute;width:0;height:0;overflow:hidden';
    document.body.appendChild(defs);
    const items = new Map(); let uid = 0;
    const squircle = t => Math.pow(1 - Math.pow(1 - t, 4), .25);
    function build(el, o) {
      const r = el.getBoundingClientRect(); const W = Math.max(2, Math.round(r.width)), H = Math.max(2, Math.round(r.height));
      const it = items.get(el); if (it.w === W && it.h === H) return; it.w = W; it.h = H;
      const rad = Math.min(parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0, W / 2, H / 2);
      const bez = Math.min(o.bezel, W / 2, H / 2), cx = W / 2, cy = H / 2;
      const dx = new Float32Array(W * H), dy = new Float32Array(W * H); let max = 0.001;
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
        const px = x + .5 - cx, py = y + .5 - cy;
        const qx = Math.abs(px) - (cx - rad), qy = Math.abs(py) - (cy - rad);
        const ox = Math.max(qx, 0), oy = Math.max(qy, 0), ol = Math.hypot(ox, oy);
        const sd = ol + Math.min(Math.max(qx, qy), 0) - rad; // distance signée au bord (négative à l'intérieur)
        let nx, ny; if (qx > 0 && qy > 0) { nx = ox / ol; ny = oy / ol; } else if (qx > qy) { nx = 1; ny = 0; } else { nx = 0; ny = 1; }
        nx *= Math.sign(px) || 1; ny *= Math.sign(py) || 1;
        const d = -sd; let m = 0;
        if (d >= 0 && d < bez) m = 1 - squircle(Math.max(d / bez, .001));
        const i = y * W + x;
        dx[i] = -nx * m * o.edge - px * o.mag; dy[i] = -ny * m * o.edge - py * o.mag;
        max = Math.max(max, Math.abs(dx[i]), Math.abs(dy[i]));
      }
      const c = document.createElement('canvas'); c.width = W; c.height = H;
      const g = c.getContext('2d'); const img = g.createImageData(W, H);
      for (let i = 0; i < W * H; i++) { img.data[i * 4] = 128 + dx[i] / max * 127; img.data[i * 4 + 1] = 128 + dy[i] / max * 127; img.data[i * 4 + 2] = 128; img.data[i * 4 + 3] = 255; }
      g.putImageData(img, 0, 0);
      it.f.innerHTML = `<feImage href="${c.toDataURL()}" x="0" y="0" width="${W}" height="${H}" preserveAspectRatio="none" result="map"/>` +
        `<feDisplacementMap in="SourceGraphic" in2="map" scale="${(max * 2).toFixed(1)}" xChannelSelector="R" yChannelSelector="G"/>`;
      it.f.setAttribute('width', W); it.f.setAttribute('height', H);
      el.style.setProperty('backdrop-filter', `url(#${it.id}) ${o.after}`);
    }
    const ro = new ResizeObserver(es => es.forEach(e => { const o = items.get(e.target); if (o) { clearTimeout(o.t); o.t = setTimeout(() => build(e.target, o.opt), 120); } }));
    return {
      on(sel, opt) {
        document.querySelectorAll(sel).forEach(el => {
          if (items.has(el)) return;
          const id = 'lg-lens-' + (++uid), f = document.createElementNS(NS, 'filter');
          f.setAttribute('id', id); f.setAttribute('x', '0'); f.setAttribute('y', '0'); f.setAttribute('filterUnits', 'userSpaceOnUse');
          f.setAttribute('color-interpolation-filters', 'sRGB'); defs.appendChild(f);
          const o = { bezel: 22, edge: 26, mag: .06, after: 'blur(2px) saturate(180%) brightness(1.06)', ...opt };
          items.set(el, { id, f, w: 0, h: 0, opt: o }); el.classList.add('lg-lens'); build(el, o); ro.observe(el);
        });
      },
      off() { items.forEach((o, el) => { ro.unobserve(el); o.f.remove(); el.style.removeProperty('backdrop-filter'); el.classList.remove('lg-lens'); }); items.clear(); }
    };
  })();
  const lensOn = () => {
    Lens.on('header', { bezel: 20, edge: 22, mag: .07 });
  };

  /* ---------- Galerie : visionneuse ---------- */
  const galLinks = [...document.querySelectorAll('.gallery a')];
  if (galLinks.length) {
    const ic = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
    let lb = null, idx = 0, opener = null;
    const show = i => {
      idx = (i + galLinks.length) % galLinks.length; const a = galLinks[idx], im = a.querySelector('img');
      lb.querySelector('img').src = a.href; lb.querySelector('img').alt = im.alt;
      lb.querySelector('.lb-t').textContent = im.alt; lb.querySelector('.lb-c').textContent = `${idx + 1} / ${galLinks.length}`;
    };
    const close = () => { if (!lb) return; const l = lb; lb = null; l.classList.remove('on'); setTimeout(() => l.remove(), 450); document.removeEventListener('keydown', key); opener?.focus(); };
    const key = e => { if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') show(idx + 1); else if (e.key === 'ArrowLeft') show(idx - 1); };
    galLinks.forEach((a, i) => a.addEventListener('click', e => {
      e.preventDefault(); opener = a;
      lb = document.createElement('div'); lb.className = 'ap-lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Galerie photo');
      lb.innerHTML = `<figure><img alt=""><figcaption><span class="lb-t"></span> <span class="lb-c"></span></figcaption></figure>` +
        `<button type="button" class="lb-x" aria-label="Fermer">${ic('M6 6l12 12M18 6L6 18')}</button>` +
        `<button type="button" class="lb-p" aria-label="Photo précédente">${ic('M15 5l-7 7 7 7')}</button>` +
        `<button type="button" class="lb-n" aria-label="Photo suivante">${ic('M9 5l7 7-7 7')}</button>`;
      document.body.appendChild(lb); show(i);
      lb.addEventListener('click', ev => { if (ev.target === lb || ev.target.closest('.lb-x')) close(); else if (ev.target.closest('.lb-p')) show(idx - 1); else if (ev.target.closest('.lb-n')) show(idx + 1); });
      let sx = 0; lb.addEventListener('touchstart', ev => { sx = ev.touches[0].clientX; }, { passive: true });
      lb.addEventListener('touchend', ev => { const dx = ev.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) show(idx + (dx < 0 ? 1 : -1)); });
      document.addEventListener('keydown', key);
      requestAnimationFrame(() => lb.classList.add('on')); lb.querySelector('.lb-x').focus();
    }));
  }

  /* ---------- Verre liquide : lumières de fond mobiles ---------- */
  const orbs = document.createElement('div'); orbs.className = 'lg-orbs'; orbs.setAttribute('aria-hidden', 'true');
  orbs.innerHTML = '<i></i>';
  document.body.prepend(orbs);
  // Les lumières dérivent lentement et suivent un peu la souris.
  let px = 0, py = 0, tx = 0, ty = 0, drift = 0, lastScroll = 0, lastT = 0, speed = 1;
  document.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; tx = (e.clientX / innerWidth - .5) * 50; ty = (e.clientY / innerHeight - .5) * 34; }, { passive: true });
  addEventListener('scroll', () => { lastScroll = performance.now(); }, { passive: true });
  const vmax = () => Math.max(innerWidth, innerHeight) / 100;
  const orbTick = now => {
    requestAnimationFrame(orbTick);
    if (!root.classList.contains('theme-verre') || root.classList.contains('ap-reduced') || document.hidden) return;
    // À chaque image de l’écran (60, 90 ou 120 par seconde) ; pendant le défilement, les lumières ralentissent en douceur au lieu de s’arrêter net.
    const dt = Math.min(64, now - lastT) / 1000; lastT = now;
    speed += ((now - lastScroll < 260 ? .25 : 1) - speed) * Math.min(1, dt * 4);
    drift += dt * speed;
    const k = 1 - Math.pow(.92, dt * 60); px += (tx - px) * k; py += (ty - py) * k;
    // Lumières bien visibles : déplacement ample, légère rotation et respiration de la nappe.
    const v = vmax(), x = Math.sin(drift / 2.6) * 7 * v + Math.sin(drift / 1.35) * 1.6 * v + px, y = Math.cos(drift / 3.1) * 5.5 * v + Math.sin(drift / 1.7) * 1.4 * v + py;
    const rot = Math.sin(drift / 3.7) * 9, sc = 1 + Math.sin(drift / 2.2) * .07;
    orbs.style.transform = `translate3d(${x.toFixed(2)}px,${y.toFixed(2)}px,0) rotate(${rot.toFixed(2)}deg) scale(${sc.toFixed(4)})`;
  };
  // Nappe masquée (cas actuel) : la boucle ne tourne pas du tout, rien n’est recalculé à chaque image.
  // Appareils légers : la nappe reste en place (aucun calcul à chaque image).
  if (!lite && getComputedStyle(orbs).display !== 'none') requestAnimationFrame(t => { lastT = t; orbTick(t); });

  /* ---------- Apparence : Épuré ou Verre liquide ---------- */
  const LG = ['.cards article', '.news-teaser', '.commitments article', '.pillars article', '.steps article', '.testimonials article', '.prices article',
    '.download', '.price-accordion', '#faq details', '.ap-faq details', '.trainer-entry', '.contact-grid form', '.legal-notice', '.ap-join',
    '.ct-tile', '.ct-form', '.nw-feature', '.nw-tile', '.cj-tile.light', '.cj-card', '.cj-rules article', '.cj-amount:not(.total)', '.bafa-resource-card',
    '.dg-teaser-in', '.bafa-infographic', '.help', '.fo-tile', '.fo-promo', '.fo-chips li', '.bf-choice'].join(',');
  const lgOn = () => document.querySelectorAll(LG).forEach((el, i) => { el.classList.add('lg'); if (i % 2) el.classList.add('lg-o'); });
  const lgOff = () => document.querySelectorAll('.lg').forEach(el => el.classList.remove('lg', 'lg-o'));
  // Toujours « Verre liquide » : plus de sélecteur d’apparence.
  root.classList.add('theme-verre'); lgOn(); requestAnimationFrame(lensOn);
  // Reflet qui suit le pointeur sur le verre.
  let lgRaf = 0, lgEv = null;
  const lgMove = e => {
    if (!root.classList.contains('theme-verre')) return;
    lgEv = e; if (lgRaf) return;
    lgRaf = requestAnimationFrame(() => {
      lgRaf = 0; const el = lgEv.target.closest && lgEv.target.closest('.lg'); if (!el) return;
      const r = el.getBoundingClientRect();
      el.style.setProperty('--mx', ((lgEv.clientX - r.left) / r.width * 100).toFixed(1) + '%');
      el.style.setProperty('--my', ((lgEv.clientY - r.top) / r.height * 100 - 30).toFixed(1) + '%');
    });
  };
  document.addEventListener('pointermove', lgMove, { passive: true });
  document.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') lgMove(e); }, { passive: true });

  /* ---------- Schémas : avancement piloté par le défilement ---------- */
  document.querySelectorAll('[data-dg-scrub]').forEach(el => { let last = ''; scenes.push(() => {
    const r = box(el); if (r.bottom < -100 || r.top > VH + 100) return;
    const p = clamp((VH * .75 - r.top) / (VH * .28 + r.height * .3)).toFixed(3); if (p === last) return; last = p;
    el.style.setProperty('--p', p);
  }); });

  /* ---------- Menus déroulants (Fourmi’Action, Nos actions) ---------- */
  const navGroups = [...document.querySelectorAll('.nav-group')];
  if (navGroups.length) {
    const desk = matchMedia('(min-width:1151px)');
    const dim = document.createElement('div'); dim.className = 'nav-dim'; document.body.appendChild(dim);
    let timer = 0, current = null;
    const set = g => {
      clearTimeout(timer);
      navGroups.forEach(x => { const on = x === g; x.classList.toggle('open', on); x.querySelector('.nav-top').setAttribute('aria-expanded', String(on)); });
      current = g; dim.classList.toggle('on', !!g && desk.matches);
    };
    const later = (g, ms) => { clearTimeout(timer); timer = setTimeout(() => set(g), ms); };
    navGroups.forEach(g => {
      const top = g.querySelector('.nav-top');
      g.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse' && desk.matches) later(g, current ? 0 : 140); });
      g.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && desk.matches) later(null, 260); });
      g.addEventListener('focusin', () => { if (desk.matches) set(g); });
      g.addEventListener('focusout', e => { if (desk.matches && !g.contains(e.relatedTarget)) later(null, 10); });
      top.addEventListener('click', e => { // écran tactile large : le premier appui ouvre le menu ; téléphone : la catégorie se déplie
        if (desk.matches && matchMedia('(hover:none)').matches && current !== g) { e.preventDefault(); set(g); }
        else if (!desk.matches) { e.preventDefault(); set(current === g ? null : g); }
      });
    });
    dim.addEventListener('pointerenter', () => later(null, 120));
    dim.addEventListener('click', () => set(null));
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && current) { const t = current.querySelector('.nav-top'); set(null); t.focus(); } });
    addEventListener('scroll', () => { if (desk.matches && current && !current.contains(document.activeElement)) set(null); }, { passive: true });
    desk.addEventListener?.('change', () => set(null));
  }

  /* ---------- Contact : envoi direct du message (repli vers la messagerie si l’envoi est indisponible) ---------- */
  const cform = document.getElementById('contact-form');
  if (cform && document.getElementById('email')) {
    const t0 = Date.now(), cstatus = document.getElementById('contact-status'), csend = cform.querySelector('button[type=submit]');
    const val = id => (document.getElementById(id) || {}).value || '';
    const repli = () => {
      const body = val('message') + '\n\n' + val('name') + (val('phone') ? '\n' + val('phone') : '');
      location.href = 'mailto:fourmi.action@gmail.com?subject=' + encodeURIComponent(val('subject')) + '&body=' + encodeURIComponent(body);
    };
    document.addEventListener('submit', async e => {
      if (e.target !== cform) return;
      e.preventDefault(); e.stopImmediatePropagation();
      if (!cform.reportValidity()) return;
      csend.disabled = true; cform.setAttribute('aria-busy', 'true');
      cstatus.dataset.kind = 'info'; cstatus.textContent = 'Envoi en cours…';
      try {
        const r = await fetch('/api/contact', { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: val('name'), email: val('email'), phone: val('phone'), subject: val('subject'), message: val('message'), site: val('site'), t: Date.now() - t0 }) });
        let j = {}; try { j = await r.json(); } catch (_) {}
        if (r.ok && j.ok) {
          cform.classList.add('ct-sent');
          cstatus.dataset.kind = 'ok';
          cstatus.textContent = 'Merci, votre message est bien parti. L’équipe vous répondra à ' + val('email') + '.';
          ['message', 'phone'].forEach(id => { const f = document.getElementById(id); if (f) f.value = ''; });
        } else if (j.repli) {
          cstatus.dataset.kind = 'error';
          cstatus.textContent = (j.error || 'L’envoi direct est indisponible.') + ' Votre messagerie va s’ouvrir avec le message préparé.';
          setTimeout(repli, 900);
        } else {
          cstatus.dataset.kind = 'error';
          cstatus.textContent = j.error || 'Le message n’a pas pu partir. Réessayez dans un instant.';
          if (j.champ) document.getElementById(j.champ)?.focus();
        }
      } catch (_) {
        cstatus.dataset.kind = 'error';
        cstatus.textContent = 'Connexion impossible. Votre messagerie va s’ouvrir avec le message préparé.';
        setTimeout(repli, 900);
      }
      csend.disabled = false; cform.removeAttribute('aria-busy');
    }, true);
  }

  /* ---------- Défilement : en-tête, halos, titre principal ---------- */
  const header = document.querySelector('header');
  const progress = document.createElement('div');
  progress.className = 'reading-progress';
  progress.setAttribute('aria-hidden', 'true');
  document.body.appendChild(progress);
  let ticking = false;
  const touchOnly = matchMedia('(hover: none)').matches; // écran tactile : la lumière de fond reste fixe (aucun calcul pendant le défilement)
  // Hauteur de la page gardée en mémoire (relue seulement quand la mise en page change) ; halo de fond fixe.
  let range = 0, scrolledOn = null;
  function onScrollRange() { range = root.scrollHeight - (document.documentElement.clientHeight || innerHeight); }
  onScrollRange();
  function onScroll() {
    const y = scrollY;
    const s = y > 8; if (s !== scrolledOn) { scrolledOn = s; header?.classList.toggle('is-scrolled', s); }
    progress.style.transform = `scaleX(${range > 0 ? Math.min(1, y / range) : 0})`;
    ticking = false;
  }
  void touchOnly;
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* ---------- Menu mobile (complète site.js) ---------- */
  const nav = document.querySelector('#navigation');
  const menuBtn = document.querySelector('.menu-toggle');
  const closeMenu = () => { if (nav?.classList.contains('open')) { nav.classList.remove('open'); menuBtn?.setAttribute('aria-expanded', 'false'); } };
  nav?.addEventListener('click', e => { const a = e.target.closest('a'); if (a && !(a.classList.contains('nav-top') && !matchMedia('(min-width: 1151px)').matches)) closeMenu(); }); // une catégorie qui se déplie ne ferme pas le menu
  document.addEventListener('click', e => { if (header && !header.contains(e.target)) closeMenu(); });
  document.addEventListener('focusin', e => { if (header && !header.contains(e.target)) closeMenu(); });
  window.matchMedia('(min-width: 1151px)').addEventListener?.('change', closeMenu);

  /* ---------- Vidéo : partage ---------- */
  document.querySelectorAll('[data-share]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const url = new URL(btn.dataset.share, location.href).href;
      const status = btn.parentElement.querySelector('[role="status"]');
      try {
        if (navigator.share) { await navigator.share({ title: document.title, url }); return; }
        await navigator.clipboard.writeText(url);
        if (status) status.textContent = 'Lien copié : ' + url;
      } catch (err) {
        if (err?.name !== 'AbortError' && status) status.textContent = 'Copiez ce lien : ' + url;
      }
    });
  });

  /* ---------- HelloAsso : hauteur du formulaire intégré ---------- */
  const haWidget = document.getElementById('haWidget');
  if (haWidget) {
    addEventListener('message', e => {
      let host = '';
      try { host = new URL(e.origin).hostname; } catch { return; }
      if (!/(^|\.)helloasso\.com$/.test(host)) return;
      let d = e.data; if (typeof d === 'string') { try { d = JSON.parse(d); } catch { d = null; } }
      const h = Math.round(Number(d && d.height));
      if (!(h > 300 && h < 6000)) return;
      const cur = parseFloat(haWidget.style.height) || 0;
      if (Math.abs(h - cur) < 12) return;               // évite l’aller-retour de hauteur (tremblement)
      haWidget.style.height = h + 'px'; haWidget.height = String(h);
    });
  }
})();
