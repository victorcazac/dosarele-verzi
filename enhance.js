window.dvEnhance=function(){
  var I={
    pdf:'<svg width="22" height="26" viewBox="0 0 22 26" aria-hidden="true"><path d="M2 1h12l6 6v18H2z" fill="#fff" stroke="#15191f" stroke-width="1.4"/><path d="M14 1v6h6" fill="none" stroke="#15191f" stroke-width="1.4"/><rect x="0" y="13" width="16" height="8" fill="#b4232a"/><text x="8" y="19.4" font-family="Arial" font-size="6.2" font-weight="700" fill="#fff" text-anchor="middle">PDF</text></svg>',
    reg:'<svg width="22" height="26" viewBox="0 0 22 26" aria-hidden="true"><rect x="2" y="2" width="18" height="22" fill="#fff" stroke="#15191f" stroke-width="1.4"/><path d="M2 8h18M2 14h18M2 20h18M9 2v22" stroke="#15191f" stroke-width="1.1"/></svg>',
    img:'<svg width="22" height="26" viewBox="0 0 22 26" aria-hidden="true"><rect x="1" y="4" width="20" height="18" fill="#fff" stroke="#15191f" stroke-width="1.4"/><circle cx="7" cy="10" r="2" fill="#15191f"/><path d="M1 20l6-6 4 4 3-3 7 7" fill="none" stroke="#15191f" stroke-width="1.4"/></svg>',
    c:'<svg width="12" height="12" viewBox="0 0 12 12"><path d="M2 6.5l2.5 2.5L10 3" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    d:'<svg width="12" height="12" viewBox="0 0 12 12"><path d="M1 2h10v6H5l-3 3V8H1z" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    n:'<svg width="12" height="12" viewBox="0 0 12 12"><circle cx="6" cy="6" r="5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M4.5 4.6a1.6 1.6 0 1 1 2 1.5c-.5.2-.5.6-.5 1.2M6 9v.5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>',
    i:'<svg width="12" height="12" viewBox="0 0 12 12"><path d="M2.5 2.5l7 7M9.5 2.5l-7 7" stroke="currentColor" stroke-width="2"/></svg>',
    v:'<svg width="12" height="12" viewBox="0 0 12 12"><circle cx="6" cy="6" r="5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M6 3v3l2 1.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
  };
  document.querySelectorAll('a').forEach(function(a){
    if(a.textContent.trim()==='PDF'&&!a.classList.contains('doc-pdf')){a.classList.add('doc-pdf');a.innerHTML=I.pdf+'<span>PDF</span>';a.title='Deschide documentul (PDF)'}
  });
  document.querySelectorAll('.tag').forEach(function(t){
    if(t.querySelector('svg'))return;
    var k=['c','d','n','i','v'].find(function(x){return t.classList.contains(x)});
    if(k)t.insertAdjacentHTML('afterbegin',I[k]);
  });
  var n=0;
  document.querySelectorAll('main>section>h2').forEach(function(h){
    if(h.closest('section').getAttribute('style')&&h.closest('section').getAttribute('style').indexOf('display: grid')>=0)return;
    n++;if(!h.querySelector('.nr'))h.insertAdjacentHTML('afterbegin','<span class="nr">'+String(n).padStart(2,'0')+'</span>');
  });
  var s=document.getElementById('surse');
  if(s){var ul=s.querySelector('ul');if(ul&&!ul.classList.contains('doc-list')){ul.classList.add('doc-list');
    ul.querySelectorAll('li').forEach(function(li){var t=li.textContent,ic=/Registrul/.test(t)?I.reg:(/anun|fotograf/i.test(t)?I.img:I.pdf);
      li.innerHTML=ic+'<span>'+t+'<span class="meta">'+(/Registrul/.test(t)?'Extras din registru public':(/anun/i.test(t)?'Capturi salvate cu data':'Document oficial, date private acoperite'))+'</span></span>'})}}
  if(!document.querySelector('.dv-foot')){var f=document.createElement('footer');f.className='dv-foot';
    f.innerHTML='<b style="color:#15191f">Dosarele Verzi</b> · prototip. Publicăm doar ce se sprijină pe documente. Fiecare persoană are drept la replică, publicată integral.';
    document.querySelector('x-dc').appendChild(f)}
};
