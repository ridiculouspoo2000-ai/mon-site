/* Page statistiques : lecture du compteur interne et exclusion de l'appareil. */
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var NOMS = { '/': 'Accueil', '/partenaires-collectif-jeunes': 'Partenaires Collectif jeunes', '/collectif-jeunes': 'Collectif jeunes', '/bafa': 'BAFA', '/contact': 'Contact', '/nos-actions': 'Nos actions', '/fourmi-action': 'L’association', '/actualites': 'Actualités', '/ressources': 'Ressources' };
  var fmt = function (n) { return n.toLocaleString('fr-FR'); };

  function exclu() { return document.cookie.indexOf('fa_nocount=1') > -1; }
  function majMoi() {
    var off = exclu();
    $('st-me-txt').textContent = off ? 'Cet appareil n’est pas compté.' : 'Cet appareil est compté.';
    $('st-me-btn').textContent = off ? 'Compter à nouveau cet appareil' : 'Ne plus compter cet appareil';
    document.querySelector('.st-me').classList.toggle('off', off);
  }
  $('st-me-btn').addEventListener('click', function () {
    if (exclu()) document.cookie = 'fa_nocount=; Max-Age=0; Path=/; SameSite=Lax; Secure';
    else document.cookie = 'fa_nocount=1; Max-Age=157680000; Path=/; SameSite=Lax; Secure';
    majMoi();
  });
  majMoi();

  function rendre(jours) {
    var t = { v: 0, u: 0, q: 0, qu: 0 }, pages = {};
    jours.forEach(function (d) {
      t.v += d.vues; t.u += d.visiteurs; t.q += d.scans; t.qu += d.scanneurs;
      for (var p in d.pages) pages[p] = (pages[p] || 0) + d.pages[p];
    });
    $('k-visiteurs').textContent = fmt(t.u);
    $('k-vues').textContent = fmt(t.v);
    $('k-scans').textContent = fmt(t.q);
    $('k-scanneurs').textContent = t.q ? fmt(t.qu) + ' appareil' + (t.qu > 1 ? 's' : '') + ' différent' + (t.qu > 1 ? 's' : '') + ' par jour' : '';
    var ch = $('st-chart'); ch.textContent = '';
    var max = Math.max(1, Math.max.apply(null, jours.map(function (d) { return Math.max(d.visiteurs, d.scans); })));
    jours.slice().reverse().forEach(function (d) {
      var c = document.createElement('div'); c.title = d.jour + ' : ' + d.visiteurs + ' visiteurs, ' + d.scans + ' scans';
      var v = document.createElement('span'); v.className = 'v'; v.style.height = (d.visiteurs / max * 100) + '%';
      var q = document.createElement('span'); q.className = 'q'; q.style.height = (d.scans / max * 100) + '%';
      c.appendChild(v); c.appendChild(q); ch.appendChild(c);
    });
    var tb = $('st-pages'); tb.textContent = '';
    var L = Object.keys(pages).map(function (p) { return [p, pages[p]]; }).sort(function (a, b) { return b[1] - a[1]; }).slice(0, 25);
    if (!L.length) { var r = tb.insertRow(); var c0 = r.insertCell(); c0.colSpan = 2; c0.textContent = 'Pas encore de visite sur cette période.'; }
    L.forEach(function (x) { var r = tb.insertRow(); r.insertCell().textContent = NOMS[x[0]] ? NOMS[x[0]] + ' (' + x[0] + ')' : x[0]; r.insertCell().textContent = fmt(x[1]); });
  }
  function charger(j) {
    document.querySelectorAll('.st-periods button').forEach(function (b) { b.setAttribute('aria-selected', String(b.dataset.j === String(j))); });
    fetch('/api/visite?j=' + j, { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (o) { if (o.ok) rendre(o.jours); })
      .catch(function () { $('st-pages').innerHTML = '<tr><td colspan="2">Statistiques indisponibles pour le moment.</td></tr>'; });
  }
  document.querySelectorAll('.st-periods button').forEach(function (b) { b.addEventListener('click', function () { charger(+b.dataset.j); }); });
  charger(30);
})();
