/* Nos actions (téléphone) : les points sous les cartes suivent la carte affichée ; un lien #action-N amène sa carte. */
(function () {
  function init() {
    var rail = document.querySelector('[data-rail]'); if (!rail) return;
    var track = rail.querySelector('.act-track'), dots = rail.querySelector('.act-dots');
    var cards = [].slice.call(track.children);
    cards.forEach(function () { dots.appendChild(document.createElement('i')); });
    var d = [].slice.call(dots.children);
    function sync() {
      var T = track.getBoundingClientRect().left, best = 0, bd = 1e9;
      cards.forEach(function (c, i) { var dd = Math.abs(c.getBoundingClientRect().left - T - 20); if (dd < bd) { bd = dd; best = i; } });
      d.forEach(function (e, i) { e.classList.toggle('on', i === best); });
    }
    track.addEventListener('scroll', function () { requestAnimationFrame(sync); }, { passive: true });
    sync();
    function go() {
      if (!matchMedia('(max-width:760px)').matches) return;
      var c = location.hash && document.getElementById(location.hash.slice(1));
      if (!c || c.parentNode !== track) return;
      track.scrollTo({ left: c.getBoundingClientRect().left - track.getBoundingClientRect().left + track.scrollLeft - 20 });
      rail.scrollIntoView({ block: 'start' });
    }
    addEventListener('hashchange', go); setTimeout(go, 60);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
