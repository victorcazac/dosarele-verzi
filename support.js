/* Runtime mic pentru paginile Dosarele Verzi: x-dc, sc-for, sc-if, {{expr}} */
(function(){
  class DCLogic{constructor(r){this.state={};this._r=r}setState(s){Object.assign(this.state,s);this._r()}}
  window.DCLogic=DCLogic;
  function ev(expr,scope){try{return Function.apply(null,Object.keys(scope).concat('return ('+expr+');')).apply(null,Object.values(scope))}catch(e){return ''}}
  function interp(str,scope){
    var m=str.match(/^\s*\{\{([\s\S]+?)\}\}\s*$/); if(m) return ev(m[1],scope);
    return str.replace(/\{\{([\s\S]+?)\}\}/g,function(_,e){var v=ev(e,scope);return v==null?'':v});
  }
  function proc(node,scope,out){
    if(node.nodeType===3){out.appendChild(document.createTextNode(node.nodeValue.indexOf('{{')<0?node.nodeValue:String(interp(node.nodeValue,scope))));return}
    if(node.nodeType!==1)return;
    var tag=node.tagName.toLowerCase();
    if(tag==='template'&&node.hasAttribute('data-for')){var list=interp(node.getAttribute('data-for'),scope)||[],as=node.getAttribute('data-as')||'item';
      list.forEach(function(it,i){var s=Object.assign({},scope);s[as]=it;s.index=i;node.content.childNodes.forEach(function(c){proc(c,s,out)})});return}
    if(tag==='template'&&node.hasAttribute('data-if')){if(interp(node.getAttribute('data-if'),scope))node.content.childNodes.forEach(function(c){proc(c,scope,out)});return}
    var el=document.createElementNS(node.namespaceURI,node.localName);
    Array.from(node.attributes).forEach(function(a){
      if(/^hint-/.test(a.name))return;
      if(/^on/i.test(a.name)&&a.value.indexOf('{{')>=0){var f=interp(a.value,scope);if(typeof f==='function')el.addEventListener(a.name.slice(2).toLowerCase(),f);return}
      el.setAttribute(a.name,a.value.indexOf('{{')<0?a.value:String(interp(a.value,scope)));
    });
    var src=tag==='template'?node.content:node;
    src.childNodes.forEach(function(c){proc(c,scope,el)});
    out.appendChild(el);
  }
  document.addEventListener('DOMContentLoaded',function(){
    var x=document.querySelector('x-dc');if(!x)return;
    var tpl=document.getElementById('dc-root').content;
    var sc=document.querySelector('script[data-dc-script]'),comp=null;
    function render(){var vals=comp?comp.renderVals():{};var frag=document.createDocumentFragment();
      tpl.childNodes.forEach(function(c){proc(c,vals,frag)});x.innerHTML='';x.appendChild(frag);if(window.dvEnhance)window.dvEnhance()}
    if(sc){try{var C=Function('DCLogic',sc.textContent+';return Component;')(DCLogic);comp=new C(render);comp._r=render}catch(e){console.error(e)}}
    render();x.style.display='block';
  });
})();
