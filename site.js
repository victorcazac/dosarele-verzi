// Pagina se citește complet și fără acest fișier. Aici sunt doar copierea linkurilor și cuprinsul activ.
(function(){
  function copiaza(url,b){var t=b.textContent;function gata(m){b.textContent=m;setTimeout(function(){b.textContent=t},1800)}
    if(navigator.clipboard)navigator.clipboard.writeText(url).then(function(){gata('Link copiat')},function(){gata('Nu s-a copiat')});else prompt('Linkul:',url)}
  var baza=location.href.split('#')[0];
  document.querySelectorAll('[data-copiaza]').forEach(function(b){b.addEventListener('click',function(){copiaza(baza+'#'+b.dataset.copiaza,b)})});
  document.querySelectorAll('[data-distribuie]').forEach(function(b){b.addEventListener('click',function(){
    if(navigator.share)navigator.share({title:document.title,url:baza}).catch(function(){});else copiaza(baza,b)})});
  // pe telefon, secțiunile de detaliu pornesc pliate; se deschid din titlu, din cuprins sau dintr-un link
  var deschide={'pe-scurt':1,media:1,promisiuni:1,avere:1,legaturi:1,intrebari:1};
  if(document.getElementById('pe-scurt')&&matchMedia('(max-width:760px)').matches)document.querySelectorAll('.pag.cu section').forEach(function(s){if(deschide[s.id])return;
    s.classList.add('pliat');var h=s.querySelector('h2'),b=document.createElement('button');b.type='button';b.className='plb';b.setAttribute('aria-expanded','false');while(h.firstChild)b.appendChild(h.firstChild);h.appendChild(b);
    b.addEventListener('click',function(){b.setAttribute('aria-expanded',!s.classList.toggle('pliat'))})});
  // sursele stau într-o listă pliată: se deschide când un link duce la una din ele
  function arata(){var e=location.hash.length>1&&document.getElementById(decodeURIComponent(location.hash.slice(1))),s=e&&e.closest('section.pliat');if(s){s.querySelector('.plb').click();e.scrollIntoView()}var deschis=false;for(var d=e&&e.closest('details');d;d=d.parentElement.closest('details'))if(!d.open){d.open=true;deschis=true}if(deschis)e.scrollIntoView()}
  addEventListener('hashchange',arata);arata();
  // timpul rămas până la termenul promisiunilor, cu data de azi
  var caz=document.querySelector('[data-azi]');
  if(caz){var n=new Date(),azi=Date.UTC(n.getFullYear(),n.getMonth(),n.getDate()),zile=function(k){return k+(k===1?' zi':(k%100>19||k%100===0)?' de zile':' zile')},p2=function(k){return(k<10?'0':'')+k};
    caz.textContent=p2(n.getDate())+'.'+p2(n.getMonth()+1)+'.'+n.getFullYear();
    document.querySelectorAll('.tr:not([data-final])').forEach(function(t){var a=Date.parse(t.dataset.de),b=Date.parse(t.dataset.termen),x=t.querySelector('[data-rest]'),bt=t.querySelector('.bt');
      if(isNaN(b)){x.textContent='fără termen, au trecut '+zile(Math.round((azi-a)/864e5));return}
      var k=Math.round((b-azi)/864e5);x.classList.toggle('dep',k<0);bt.classList.toggle('dep',k<0);
      x.textContent=k<0?'termen trecut de '+zile(-k):k===0?'termenul e azi':(k===1?'a rămas ':'au rămas ')+zile(k);
      bt.firstChild.style.width=(k<=0?100:Math.max(1,Math.min(100,(azi-a)/(b-a)*100)))+'%'})}
  // schema de legături: liniile se desenează din rândurile listei, după poziția reală a căsuțelor
  var g=document.querySelector('[data-graf]');
  if(g){var svg=g.querySelector('svg'),r=[].slice.call(document.querySelectorAll('[data-legaturi] .rand')),nod={},ales='',tip='',
      f=document.querySelector('[data-filtre]'),st=document.querySelector('[data-stare]');
    g.querySelectorAll('.nod').forEach(function(n){nod[n.dataset.nod]=n;n.addEventListener('click',function(){ales=ales===n.dataset.nod?'':n.dataset.nod;stare()})});
    f.hidden=false;f.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){tip=b.dataset.tip;ales='';stare()})});
    function deseneaza(){var o=g.getBoundingClientRect(),ingust=matchMedia('(max-width:760px)').matches,q=g.querySelector('.centru .nod').getBoundingClientRect(),sus=0,jos=0;svg.textContent='';
      r.forEach(function(x){var a=nod[x.dataset.de].getBoundingClientRect(),b=nod[x.dataset.la].getBoundingClientRect(),
          ax=a.left-o.left-1,ay=a.top-o.top-1,bx=b.left-o.left-1,by=b.top-o.top-1,d;
        if(Math.abs(ax-bx)<20){var x0=ax+a.width,m=Math.min(x0+14+Math.abs(ay-by)/9,o.width-4);d='M'+x0+' '+(ay+a.height/2+6)+'C'+m+' '+(ay+a.height/2+6)+' '+m+' '+(by+b.height/2-6)+' '+(bx+b.width)+' '+(by+b.height/2-6)}
        else if(nod[x.dataset.de].parentNode.classList.contains('centru')&&ingust){var la=bx>ax?bx-8:bx+b.width+8,ty=by+b.height/2;d='M'+(ax+a.width/2)+' '+(ay+a.height)+'C'+(ax+a.width/2)+' '+(ay+a.height+34)+' '+la+' '+(ay+a.height+10)+' '+la+' '+(ty-14)+'Q'+la+' '+ty+' '+(bx>ax?bx:bx+b.width)+' '+ty}
        else{if(ax>bx){var t=a;a=b;b=t;ax=a.left-o.left-1;ay=a.top-o.top-1;bx=b.left-o.left-1;by=b.top-o.top-1}
          var s=ax+a.width,y1=ay+a.height/2,y2=by+b.height/2,h=(bx-s)/2,qa=q.left-o.left,qb=q.right-o.left,qm=q.top-o.top+q.height/2;
          if(!ingust&&s<qa-5&&bx>qb+5){var w=(y1+y2)/2<qm?q.top-o.top-16-12*sus++:q.bottom-o.top+16+12*jos++,k=(qa-s)/2,z=(bx-qb)/2;d='M'+s+' '+y1+'C'+(s+k)+' '+y1+' '+(qa-k)+' '+w+' '+qa+' '+w+'L'+qb+' '+w+'C'+(qb+z)+' '+w+' '+(bx-z)+' '+y2+' '+bx+' '+y2}
          else d='M'+s+' '+y1+'C'+(s+h)+' '+y1+' '+(bx-h)+' '+y2+' '+bx+' '+y2}
        var p=document.createElementNS('http://www.w3.org/2000/svg','path');p.setAttribute('d',d);if(x.dataset.fel==='d')p.classList.add('d');svg.appendChild(p);x._p=p});stare()}
    function stare(){var n=0,viu={};r.forEach(function(x){var e=x.dataset,on=(!tip||e.tip===tip)&&(!ales||e.de===ales||e.la===ales);x.hidden=!on;if(x._p)x._p.classList.toggle('stins',!on);if(on){n++;viu[e.de]=viu[e.la]=1}});
      for(var k in nod){nod[k].classList.toggle('stins',!viu[k]&&k!==ales);nod[k].setAttribute('aria-pressed',k===ales)}
      f.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.tip===tip)});
      st.textContent=n+(n===1?' legătură':' legături')+(ales?' pentru '+nod[ales].querySelector('b').textContent:'')+(tip?' · '+tip:'')}
    new ResizeObserver(deseneaza).observe(g);if(document.fonts)document.fonts.ready.then(deseneaza)}
  var c=document.querySelector('.cup');if(!c)return;
  var lat=matchMedia('(min-width:1200px)');function mod(){c.open=lat.matches}mod();lat.addEventListener('change',mod);
  var l=c.querySelectorAll('a');l.forEach(function(a){a.addEventListener('click',function(){if(!lat.matches)c.open=false;setTimeout(arata,0)})});
  var acum=c.querySelector('[data-acum]');
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting)l.forEach(function(a){var on=a.hash==='#'+e.target.id;a.classList.toggle('on',on);if(on)acum.textContent=a.textContent})})},{rootMargin:'-20% 0px -70% 0px'});
  document.querySelectorAll('.pag.cu section').forEach(function(s){io.observe(s)});
})();
