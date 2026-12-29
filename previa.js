// Prévia ao vivo: manchetes, diálogos, cenas e trailer, conforme a fábrica produz.
const Previa=(()=>{let el,t=0,i=0,fila=[],modo='',url={},pega={},clipe='',som=false;
const arq=a=>url[a]?Promise.resolve(url[a]):pega[a]||(pega[a]=(async()=>{const r=await fetch(GH+`contents/${encodeURIComponent(a)}?ref=andamento`,{cache:'no-store',headers:{Accept:'application/vnd.github.raw+json',Authorization:'Bearer '+chaveGH()}});if(!r.ok)throw 0;const b=await r.blob();return url[a]=URL.createObjectURL(new Blob([b],{type:a.endsWith('.mp4')?'video/mp4':'image/jpeg'}))})().catch(()=>{delete pega[a];return null}));
const palavras=(s,c)=>h('p',{className:c},String(s).split(/\s+/).map((w,n)=>{const e=h('span',{},w+' ');e.style.animationDelay=n*.13+'s';return e}));
function zera(){clearTimeout(t);Object.values(url).forEach(URL.revokeObjectURL);url={};pega={};fila=[];modo='';clipe='';i=0;el?.replaceChildren();if(el)el.hidden=true}
function monta(){if(el)return;el=$('previa')}
function recebe(s){monta();if(!el)return;el.hidden=false;el.classList.toggle('deit',!!GE&&(lerM(GE.inp)?.[0]??(GE.longa||GE.tipo=='video')));
 if(s.clipe&&s.clipe!=clipe){const tom=s.etapa=='atores';clipe=s.clipe;arq(clipe).then(u=>{if(!u){clipe='';return}modo='clipe';clearTimeout(t);const v=h('video',{src:u,muted:!som,autoplay:true,loop:true,playsInline:true}),b=h('button',{type:'button',className:'pso',on:{click:()=>{som=!som;v.muted=!som;b.textContent=som?'Tirar o som':'Ouvir';v.play().catch(()=>{})}}},som?'Tirar o som':'Ouvir');el.replaceChildren(h('div',{className:'pq'},v,h('span',{className:'ptag'},tom?'Tomada pronta':'Trailer'),b));v.play().catch(()=>{v.muted=true;som=false;b.textContent='Ouvir';v.play().catch(()=>{})})})}
 if(modo=='clipe')return;const im=(s.imgs||[]).filter(x=>x&&/^c\d+\.jpg$/.test(x.a));im.forEach(x=>arq(x.a));
 const cart=(s.falas||[]).map(([q,f])=>({q,f})),man=(s.linhas||[]).map(l=>l[1]).filter(l=>/^(em alta|escolhido): /.test(l)).map(l=>({q:l.startsWith('em')?'Em alta agora':'Escolhido',f:l.replace(/^[^:]+: /,'')}));
 const m=im.length?'cenas':cart.length?'falas':man.length?'manchetes':'espera';fila=im.length?im.map(x=>({a:x.a,q:x.q,f:x.t})):cart.length?cart:man;if(m!=modo){modo=m;i=m=='cenas'?Math.max(0,fila.length-1):0;clearTimeout(t);passa()}}
async function passa(){if(!el||!GE||modo=='clipe')return;const x=fila.length?fila[i%fila.length]:null;i++;let q;if(!x)q=h('div',{className:'pq esp'},icone('estudio','vez'),h('p',{className:'pf'},'Preparando a primeira cena'));
 else if(x.a){const u=await arq(x.a);if(modo!='cenas')return;q=h('div',{className:'pq'},u?h('img',{src:u,alt:'',className:'k'+i%4}):null,h('span',{className:'ptag'},`Cena ${(i-1)%fila.length+1} de ${fila.length}`),h('div',{className:'pl'},x.q?h('b',{},x.q):null,x.f?palavras(x.f,'pf'):null))}
 else q=h('div',{className:'pq cart c'+i%4},h('span',{className:'ptag'},modo=='falas'?'Roteiro':'Radar'),h('div',{className:'pl'},x.q?h('b',{},x.q):null,palavras(x.f,'pf')));
 el.append(q);while(el.children.length>2)el.firstChild.remove();t=setTimeout(passa,x?Math.max(2600,900+x.f.split(' ').length*230):3000)}
return{recebe,zera}})();
