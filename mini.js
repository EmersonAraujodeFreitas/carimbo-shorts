// Miniaturas com foto: a fábrica cria, você confere e o site coloca no YouTube.
const Mini=(()=>{const RM=FAB.replace('/videos/','/minis/');let IX=ls.g('carimbo:minis')||{},OK=ls.g('carimbo:minisok')||{},corre=0,sel=null,esp=null,t0;
const nd=c=>String(c?.id||'').replace(/^f-/,''),yt=i=>i.v?.id||i.c?.pub?.id||'';
// a do YouTube vale primeiro; a do vídeo da fila serve enquanto ele ainda não foi enviado
function de(i){const m=IX[yt(i)]||IX[nd(i.c)];return m?{url:RM+encodeURIComponent(m.arq),k:m.arq}:i.c?.filme?.mini?{url:i.c.filme.mini,k:i.c.filme.mini.split('/').pop()}:null}
const posta=i=>{const m=de(i),y=yt(i);return!!(m&&y&&OK[y]==m.k)};
async function le(){try{const r=await fetch(RM+'index.json?t='+Math.floor(Date.now()/3e4));if(r.ok){IX=(await r.json()).minis||{};ls.s('carimbo:minis',IX)}}catch{}try{const d=await geral?.doc('minis').get();if(d?.exists)OK={...d.data().ok,...OK}}catch{}return IX}
const marca=(y,k)=>{OK[y]=k;ls.s('carimbo:minisok',OK);if(!soLer)geral?.doc('minis').set({ok:OK}).catch(()=>{})};
const alvos=()=>Real.itens().filter(i=>['noar','prog'].includes(i.e)&&yt(i));
const faltam=()=>alvos().filter(i=>de(i)&&!posta(i)),sem=()=>alvos().filter(i=>!de(i));
async function põe(i,diz=()=>{}){const m=de(i),y=yt(i);if(!m)throw{msg:'A miniatura ainda não foi criada.'};const r=await fetch(m.url).catch(()=>null);if(!r?.ok)throw{msg:'Não consegui abrir a miniatura. Tente de novo em 1 minuto.'};await YT.miniatura(y,new Blob([await r.arrayBuffer()],{type:'image/jpeg'}),diz);marca(y,m.k)}
// logo depois do envio, espera o YouTube processar e coloca sozinho
async function depois(c){const i={c,v:null};if(!de(i))return;try{await põe(i);aviso('Miniatura colocada em "'+nomeC(c).slice(0,50)+'".')}catch(e){aviso((e?.msg||'A miniatura não entrou.')+' Ela fica guardada em Meus vídeos.')}if(vista=='videos')Real.tela()}
async function pede(ids){if(!chaveGH()){ligaChave(()=>pede(ids));return}try{const ant=ids.map(k=>IX[k]?.em||0);await gh('actions/workflows/miniaturas.yml/dispatches',{method:'POST',body:JSON.stringify({ref:'main',inputs:{ids:ids.join(',')}})});esp={ids,ant,em:Date.now()};pinta();vigia()}catch(e){aviso(e?.msg||'O GitHub não aceitou o pedido agora.')}}
async function vigia(){clearTimeout(t0);if(!esp)return;await le();const fez=esp.ids.filter((k,n)=>(IX[k]?.em||0)>esp.ant[n]).length;if(fez==esp.ids.length||Date.now()-esp.em>36e5){const ok=fez==esp.ids.length;esp=null;aviso(ok?'Miniaturas novas prontas. Confira antes de colocar.':'As miniaturas demoraram demais. Peça de novo.');pinta();return}pinta();t0=setTimeout(vigia,2e4)}
let msg='',est={};
const chave=i=>IX[nd(i.c)]&&!IX[yt(i)]?nd(i.c):yt(i);
function pinta(){const e=$('minis');if(!e)return;const xs=alvos(),q=xs.filter(i=>de(i)&&!posta(i)&&!sel.has(yt(i))),sm=sem();e.replaceChildren(
 h('p',{className:'mut'},xs.length?'Confira cada uma. Toque para tirar da lista as que você não quer trocar.':'Nenhum vídeo no ar ou programado ainda.'),
 esp?h('p',{className:'forte',role:'status'},`A fábrica está criando ${esp.ids.length} miniatura${esp.ids.length>1?'s':''}. Leva de 3 a 20 minutos.`):sm.length?h('div',{className:'row'},h('span',{},`${sm.length} ainda sem miniatura.`),h('button',{type:'button',on:{click:()=>pede(sm.map(yt))}},'Criar as que faltam')):'',
 h('div',{className:'mng'},xs.map(i=>{const m=de(i),y=yt(i),p=posta(i),f=sel.has(y);return h('div',{className:'mn '+i.f+(p?' posta':f?' fora':'')},h('button',{type:'button',className:'mnf',disabled:!m||p||corre,'aria-pressed':String(!!m&&!p&&!f),'aria-label':i.t,style:m?`background-image:url("${m.url}")`:'',on:{click:()=>{f?sel.delete(y):sel.add(y);pinta()}}},m?null:h('span',{},'Sem miniatura')),h('b',{},i.t),h('small',{},est[y]||(p?'No YouTube':m?f?'Fora da lista':'Pronta para colocar':'')),h('button',{type:'button',className:'liso',disabled:!!esp||corre||soLer,on:{click:()=>pede([chave(i)])}},'Trocar foto'))})),
 h('p',{className:'forte',role:'status'},msg),
 h('div',{className:'row fim'},h('button',{type:'button',className:'go',disabled:!q.length||corre||soLer,on:{click:()=>todas(q)}},q.length?`Colocar ${q.length} no YouTube`:'Tudo em dia'),h('button',{type:'button',on:{click:()=>$('dlg').close()}},corre?'Continuar em segundo plano':'Fechar')))}
async function todas(xs){if(corre)return;corre=1;msg='Conectando ao YouTube...';pinta();let n=0,er='';try{await YT.token();for(const i of xs){const y=yt(i);est[y]='Colocando...';msg=`${n} de ${xs.length} colocadas.`;pinta();try{await põe(i,t=>{est[y]=t;pinta()});est[y]='';n++}catch(e){est[y]='Não entrou';er=e?.msg||'O YouTube recusou.';if(e?.para)break}}}catch(e){er=e?.msg||'Não consegui conectar.'}corre=0;msg=er?`${n} de ${xs.length} colocadas. ${er}`:`${n} colocadas. O YouTube pode levar alguns minutos para mostrar.`;pinta();if(!$('dlg').open)aviso(msg);if(vista=='videos')Real.tela();Passo.pinta()}
async function abre(){const d=$('dlg');sel??=new Set();msg='';d.replaceChildren(h('h2',{},'Miniaturas'),h('div',{id:'minis'}));if(!d.open)d.showModal();pinta();await le();pinta()}
return{de,posta,le,faltam,sem,abre,depois,pede,novas:()=>IX}})();
