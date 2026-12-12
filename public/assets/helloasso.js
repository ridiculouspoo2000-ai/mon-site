/* Formulaire HelloAsso : sa hauteur s'ajuste à son contenu (message envoyé par HelloAsso). */
addEventListener('message', function (e) {
  var f = document.getElementById('haWidgetLight');
  if (!f || e.source !== f.contentWindow || !e.data || !e.data.height) return;
  f.style.height = e.data.height + 'px';
});
