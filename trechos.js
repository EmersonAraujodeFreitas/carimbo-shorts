// Guia Reacts: acha reacts em alta e só libera a publicação com as três travas verdes.
let RE={itens:[],em:0};
const TRAVAS=[['streamer','Streamer autorizou','Por escrito, com link ou print guardado.'],['obra','Filme ou série resolvido','A autorização do streamer não cobre as cenas do filme.'],['proprio','Tem conteúdo seu','Comentário, análise ou roteiro próprio durante o vídeo.']];
const OBRA={'':'Ainda não resolvido',sem:'Não vou mostrar cenas do filme',dono:'O dono do filme autorizou por escrito',nossa:'Só desenhos nossos representam as cenas'};
const travasR=r=>({streamer:!!(r.autorizado&&r.prova),obra:!!r.obra,proprio:(r.angulo||'').trim().length>=40}),liberadoR=r=>r&&Object.values(travasR(r)).every(Boolean);
const limpaRE=x=>({em:+x?.em||0,itens:(Array.isArray(x?.itens)?x.itens:[]).filter(r=>r?.id).slice(0,200).map(r=>{const T=(k,n=300)=>String(r[k]??'').slice(0,n);return{id:T('id'),streamer:T('streamer'),link:/^https:\/\//.test(r.link)?T('link'):'',titulo:T('titulo'),nomeObra:T('nomeObra'),pedido:+r.pedido||0,autorizado:!!r.autorizado,prova:T('prova',600),divisao:Math.min(90,Math.max(0,+r.divisao||0)),dono:T('dono'),original:['sim','nao'].includes(r.original)?r.original:'',motivo:T('motivo'),obra:OBRA[r.obra]?r.obra:'',angulo:T('angulo',1200)}})});
let tre;function guardaRE(){if(soLer)return;RE.em=Date.now();ls.s('carimbo:reacts',RE);clearTimeout(tre);tre=setTimeout(()=>geral?.doc('reacts').set(cl(RE)).catch(naoSalvou),600)}
function carregaReacts(g){return g.doc('reacts').get().then(d=>{if(!d.exists)return;const r=limpaRE(cl(d.data()));if(r.em>RE.em){RE=r;ls.s('carimbo:reacts',RE);}})}
RE=limpaRE(ls.g('carimbo:reacts'));
const pedidoR=r=>`Oi, ${r.streamer||'tudo bem'}! Sou do canal ${canal().nome}. Gostei muito do seu react${r.titulo?` "${r.titulo}"`:''}${r.link?` (${r.link})`:''}.

Queria usar um trecho dele em um Short com comentário e edição nossos. A proposta:
- seu nome e o link do seu canal na tela, na descrição e no comentário fixado;
- ${r.divisao?`${r.divisao}% da receita desse Short para você`:'sem divisão de receita, ou me diga o que acha justo'};
- você vê o vídeo antes de sair e pode pedir para tirar do ar quando quiser.

Você autoriza o uso, inclusive com monetização? Pode responder por aqui mesmo. Se o vídeo tiver cenas de filme ou série, me diga também se você tem licença delas.`;
const acordoR=r=>`AUTORIZAÇÃO DE USO DE TRECHO DE VÍDEO

Criador do vídeo original: ${r.streamer||'____________________'}
Vídeo: ${r.titulo||'____________________'} ${r.link}
Canal que vai usar: ${canal().nome}

1. O criador autoriza o canal a usar trechos do vídeo acima em um Short com edição e comentário próprios.
2. O uso pode ser monetizado no YouTube.
3. O canal vai mostrar o nome do criador e o link do canal dele no vídeo, na descrição e no comentário fixado.
4. Divisão da receita desse Short: ${r.divisao||0}% para o criador, paga todo mês, com o print do YouTube Studio.
5. Esta autorização vale só para a parte criada pelo criador. Ela não inclui cenas de filmes, séries, músicas ou outras obras de terceiros.
6. O criador pode pedir a retirada a qualquer momento. O canal remove em até 24 horas.

Data: ____/____/________
Criador: ____________________   Canal: ____________________`;
const creditoR=r=>`Trecho de react: ${r.streamer}${r.link?` (${r.link})`:''}. Usado com autorização.`;
// Lista dos trechos com autorização, aberta a partir de Criar, React.
function reacts(){const d=$('dlg');d.replaceChildren(h('h2',{},'Usar o trecho de verdade'),h('p',{className:'mut'},'Dar crédito não é ter autorização, e o YouTube não monetiza trecho só repostado. ',link('https://support.google.com/youtube/answer/1311392','Ver a regra')),RE.itens.length?h('ul',{className:'lin'},RE.itens.map(r=>{const t=travasR(r);return h('li',{},h('div',{},h('b',{},r.titulo||r.streamer||'Sem título'),h('p',{className:'mut'},[r.streamer,r.nomeObra].filter(Boolean).join(', ')),r.original=='nao'?h('p',{className:'forte'},'Parece repostagem, não o canal original.'):null,h('div',{className:'tv'},TRAVAS.map(([k,n])=>h('span',{className:t[k]?'ok':''},n)))),h('button',{on:{click:()=>editaR(r)}},'Abrir'),h('button',{className:'go',disabled:!liberadoR(r),on:{click:()=>editaTrecho(r)}},'Editar'))})):h('p',{},'Adicione um react para pedir a autorização e montar o vídeo com as câmeras dos streamers.'),h('div',{className:'row'},h('button',{className:RE.itens.length?'':'go',on:{click:()=>editaR({id:'r'+Date.now().toString(36),streamer:'',link:'',titulo:'',divisao:30})}},'Adicionar react'),h('button',{on:{click:()=>d.close()}},'Fechar')));if(!d.open)if(!d.open)d.showModal();d.scrollTop=0}
function editaR(o){const r=cl({...limpaRE({itens:[o]}).itens[0]}),d=$('dlg'),cp=(k,l,e)=>h('div',{},h('label',{htmlFor:k},l),e),I=(k,p={})=>h('input',{id:'e-'+k,value:r[k]??'',on:{input:e=>{r[k]=e.target.value;st()}},...p}),box=h('div',{className:'tv'}),tem=RE.itens.some(x=>x.id==r.id),st=()=>{const t=travasR(r);box.replaceChildren(...TRAVAS.map(([k,n])=>h('span',{className:t[k]?'ok':''},(t[k]?'✓ ':'○ ')+n)))},m=h('p',{role:'status',className:'forte'});
 const au=h('input',{type:'checkbox',id:'e-au',checked:r.autorizado,on:{change:e=>{r.autorizado=e.target.checked;st()}}}),ob=h('select',{id:'e-ob',on:{change:e=>{r.obra=e.target.value;st()}}},Object.entries(OBRA).map(([k,n])=>h('option',{value:k,selected:k==r.obra},n))),an=h('textarea',{id:'e-an',rows:4,value:r.angulo||'',maxLength:1200,placeholder:'Ex.: vou explicar por que essa cena enganou todo mundo, com desenho do que aconteceu',on:{input:e=>{r.angulo=e.target.value;st()}}});
 const salvaR=()=>{if(soLer){m.textContent='Sua conta só pode ver.';return false}if(!r.streamer.trim()){m.textContent='Falta o nome do streamer.';return false}if(r.link&&!/^https:\/\//.test(r.link)){m.textContent='O link precisa começar com https://';return false}r.divisao=Math.min(90,Math.max(0,+r.divisao||0));const l=limpaRE({itens:[r]}).itens[0];RE.itens=[l,...RE.itens.filter(x=>x.id!=l.id)];guardaRE();return true};st();
 d.replaceChildren(...[h('h2',{},'React com autorização'),h('div',{className:'fp',style:'margin-top:14px'},box,cp('e-streamer','Streamer ou canal',I('streamer',{maxLength:120})),cp('e-titulo','Título do react',I('titulo',{maxLength:200})),cp('e-link','Link do vídeo',I('link',{type:'url',placeholder:'https://'})),cp('e-divisao','Parte da receita para o streamer (%)',I('divisao',{type:'number',min:0,max:90})),
  h('div',{className:'bloco'},h('h3',{},'1. Pedir ao streamer'),h('div',{className:'row'},copia(()=>{r.pedido=Date.now();return pedidoR(r)},'Copiar pedido'),copia(()=>acordoR(r),'Copiar termo')),h('p',{className:'mut s',style:'margin-block:8px'},'O termo é um modelo simples. Para valores altos, passe por um advogado.'),h('label',{className:'ck',htmlFor:'e-au'},au,h('span',{},'O streamer autorizou por escrito, inclusive com monetização')),cp('e-prova','Onde está a prova',I('prova',{placeholder:'Link do print, do e-mail ou da mensagem'}))),
  h('div',{className:'bloco'},h('h3',{},'2. O filme ou a série'),cp('e-ob','Como as cenas aparecem?',ob)),
  h('div',{className:'bloco'},h('h3',{},'3. O que você acrescenta'),cp('e-an','Seu comentário ou análise (40 letras ou mais)',an)),m,
  h('div',{className:'row'},h('button',{className:'go',on:{click:()=>{if(salvaR()){reacts();aviso('Salvo.')}}}},'Salvar'),tem?h('button',{on:{click:e=>{if(e.target.dataset.ok){RE.itens=RE.itens.filter(x=>x.id!=r.id);guardaRE();reacts()}else{e.target.dataset.ok=1;e.target.textContent='Toque de novo para apagar'}}}},'Apagar'):null,h('button',{on:{click:reacts}},'Voltar')))]);if(!d.open)d.showModal();d.scrollTop=0}
const travado=c=>c.tema.react&&!liberadoR(RE.itens.find(r=>r.id==c.tema.react));
