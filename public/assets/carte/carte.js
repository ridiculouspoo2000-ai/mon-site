(function(){
  var b=document.getElementById('share'),s=document.getElementById('status'),url='https://fourmiaction.fr/carte';
  b.addEventListener('click',function(){
    if(navigator.share){navigator.share({title:'Baris TEKER · Fourmi’Action',text:'Ma carte de visite Fourmi’Action',url:url}).catch(function(){});return;}
    var done=function(){s.textContent='Lien copié : '+url;};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(done,function(){s.textContent=url;});}else{s.textContent=url;}
  });
})();
