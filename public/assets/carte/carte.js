(function () {
  var root = document.documentElement, card = document.getElementById('card');
  var reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // arrivée en cascade : on attend que la photo et les polices soient prêtes (pas d’apparition à moitié chargée)
  root.classList.add('js');

  // toute la carte tient dans l’écran, sans défiler, sur tous les téléphones : on la réduit juste ce qu’il faut
  var probe = document.createElement('div'); probe.className = 'vh'; document.body.appendChild(probe);
  var fit = function () {
    if (!card) return;
    card.style.zoom = '';
    var m = getComputedStyle(card.parentNode), avail = probe.offsetHeight - parseFloat(m.paddingTop) - parseFloat(m.paddingBottom) - 6, h = card.offsetHeight;
    var k = Math.min(1, avail / h);
    if (k < .999) card.style.zoom = k.toFixed(3);
  };
  fit();
  if (document.fonts) document.fonts.ready.then(fit);
  var rz = 0; addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(fit, 120); });
  var go = function () { if (root.classList.contains('go')) return; requestAnimationFrame(function () { root.classList.add('go'); setTimeout(function () { root.classList.add('live'); }, 1400); }); };
  var img = document.querySelector('.photo img');
  Promise.all([img && img.decode ? img.decode().catch(function () {}) : null, document.fonts ? document.fonts.ready : null]).then(go);
  setTimeout(go, 1200);   // filet de sécurité

  // la carte s’incline vers le doigt ou la souris, avec un reflet qui suit ; sans contact, elle respire doucement
  if (card && !reduced) {
    var gl = card.querySelector('.glare'), tx = 0, ty = 0, cx = 0, cy = 0, gx = 50, gy = 20, active = false, t0 = performance.now(), raf = 0;
    var aim = function (x, y) {
      var r = card.getBoundingClientRect();
      tx = Math.max(-1, Math.min(1, (x - r.left) / r.width * 2 - 1));
      ty = Math.max(-1, Math.min(1, (y - r.top) / r.height * 2 - 1));
      gx = 50 + tx * 40; gy = 50 + ty * 40; active = true; if (gl) gl.classList.add('on');
    };
    var leave = function () { active = false; if (gl) gl.classList.remove('on'); };
    card.addEventListener('pointermove', function (e) { aim(e.clientX, e.clientY); }, { passive: true });
    card.addEventListener('pointerdown', function (e) { aim(e.clientX, e.clientY); }, { passive: true });
    card.addEventListener('pointerleave', leave, { passive: true });
    card.addEventListener('pointerup', function (e) { if (e.pointerType !== 'mouse') leave(); }, { passive: true });
    card.addEventListener('pointercancel', leave, { passive: true });
    var tick = function (now) {
      var t = (now - t0) / 1000, ix = active ? tx : Math.sin(t * .55) * .35, iy = active ? ty : Math.cos(t * .43) * .28;
      cx += (ix - cx) * .08; cy += (iy - cy) * .08;
      // (seulement une fois l’arrivée terminée ; une seule propriété écrite sur la carte, et le reflet à part)
      if (root.classList.contains('live')) {
        card.style.transform = 'perspective(1200px) rotateX(' + (-cy * 6).toFixed(2) + 'deg) rotateY(' + (cx * 7).toFixed(2) + 'deg)';
        if (gl && active) { gl.style.setProperty('--gx', gx.toFixed(1) + '%'); gl.style.setProperty('--gy', gy.toFixed(1) + '%'); }
      }
      raf = requestAnimationFrame(tick);
    };
    document.addEventListener('visibilitychange', function () { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (!raf) raf = requestAnimationFrame(tick); });
    raf = requestAnimationFrame(tick);
  }

  // partager la carte
  var b = document.getElementById('share'), s = document.getElementById('status'), url = 'https://fourmiaction.fr/carte';
  if (b) b.addEventListener('click', function () {
    if (navigator.share) { navigator.share({ title: 'Baris TEKER · Fourmi’Action', text: 'Ma carte de visite Fourmi’Action', url: url }).catch(function () {}); return; }
    var done = function () { s.textContent = 'Lien copié : ' + url; };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { s.textContent = url; }); else s.textContent = url;
  });
})();
