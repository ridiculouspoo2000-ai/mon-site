/* Fourmi'Action · compteur de visites interne : une page vue, sans cookie de suivi ni service extérieur. */
(function () {
  try {
    if (document.cookie.indexOf('fa_nocount=1') > -1) return;
    if (location.hostname !== 'fourmiaction.fr' && location.hostname !== 'www.fourmiaction.fr') return;
    var src = /[?&]src=qr\b/.test(location.search) ? 'qr' : '';
    var body = JSON.stringify({ p: location.pathname, src: src });
    fetch('/api/visite', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: body, keepalive: true, credentials: 'same-origin' }).catch(function () {});
  } catch (e) {}
})();
