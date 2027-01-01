// Criar mostra uma parte por vez, embaixo do estúdio: modelos, estratégia e canal, em alta ou equipe.
const Secoes=(()=>{const S=[['modelos','Modelos prontos','Modelos','criar'],['canal','Estratégia','Estratégia','radar'],['alta','Em alta','Em alta','chama'],['equipe','Equipe','Equipe','livro']];let sel=ls.g('carimbo:secao2')||'canal',ge='',era=false;if(!S.some(s=>s[0]==sel))sel='modelos';
const v=()=>document.querySelector('.v[data-v=criar]'),qual=()=>GE&&ge?ge:sel;
function pinta(){const e=$('secoes');if(!e)return;if(!!GE!=era){era=!!GE;ge=GE?'equipe':''}const q=qual();v().dataset.sec=q;if(!e.children.length)e.replaceChildren(...S.map(([k,n,c])=>h('button',{type:'button','data-k':k,on:{click:()=>vai(k)}},Lupa.Ic({modelos:'livro',canal:'alvo',alta:'chama',equipe:'radar'}[k]),h('span',{className:'lgo'},n),h('span',{className:'cto'},c))));e.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.k==q)))}
function vai(k){if(GE)ge=k;else{sel=k;ls.s('carimbo:secao2',k)}pinta()}
return{pinta,vai}})();
