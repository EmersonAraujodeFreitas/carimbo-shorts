// Login com Google. A lista de quem entra fica no servidor (regras do Firestore), não neste arquivo.
import config from './firebase-config.js?v=202612302217';
const V='13.4.0',B=`https://www.gstatic.com/firebasejs/${V}/`,porta=document.getElementById('porta'),app=document.getElementById('app');
const el=(t,p={},...k)=>{const e=document.createElement(t);Object.assign(e,p);e.append(...k.filter(Boolean));return e};
const arte=()=>{const a=el('div',{className:'arte'});a.innerHTML='<img src="logo.svg" alt="">';return a};
const tela=(t,p,...k)=>{window.Abre?.fim();app.hidden=true;porta.hidden=false;porta.replaceChildren(el('div',{},el('h1',{textContent:t}),el('p',{textContent:p}),...k),arte())};
const limpaLocal=()=>{for(const k of Object.keys(localStorage))if(k.startsWith('carimbo:')&&k!='carimbo:tema')localStorage.removeItem(k)};
if(!config)tela('Falta ligar o login','O painel fica fechado até o login do Google ser configurado.');
else try{
 const [{initializeApp},A,D]=await Promise.all([import(B+'firebase-app.js'),import(B+'firebase-auth.js'),import(B+'firebase-firestore.js')]);
 const fb=initializeApp(config),auth=A.getAuth(fb),db=D.getFirestore(fb);auth.languageCode='pt-BR';
 let recado='',aberto=false;
 const prov=esc=>{const p=new A.GoogleAuthProvider();for(const e of[esc||[]].flat())p.addScope(e);p.setCustomParameters(auth.currentUser?{login_hint:auth.currentUser.email}:{prompt:'select_account'});return p};
 const entrar=()=>{const m=el('p',{textContent:recado});m.setAttribute('role','status');const b=el('button',{className:'go',textContent:'Entrar com Google'});b.onclick=async()=>{recado='';m.textContent='';b.disabled=true;try{await A.signInWithPopup(auth,prov())}catch(e){m.textContent={'auth/popup-blocked':'O navegador bloqueou a janela do Google. Libere pop-ups para este site.','auth/unauthorized-domain':'Este endereço ainda não está na lista de domínios do Firebase.','auth/popup-closed-by-user':'A janela do Google foi fechada.','auth/operation-not-allowed':'Falta ativar o login com Google no Firebase.'}[e.code]||'Não consegui entrar. Tente de novo.'}b.disabled=false};tela('CarimbooN','Entre com a conta autorizada para administrar o canal.',b,m);porta.querySelector('h1').innerHTML='Carimboo<i>N</i>'};
 const col=c=>({doc:i=>{const r=D.doc(db,c,i);return{get:async()=>{const s=await D.getDoc(r);return{exists:s.exists(),data:()=>s.data()}},set:v=>D.setDoc(r,JSON.parse(JSON.stringify(v))),delete:()=>D.deleteDoc(r)}},get:async()=>({docs:(await D.getDocs(D.collection(db,c))).docs.map(d=>({id:d.id,data:()=>d.data()}))})});
 A.onAuthStateChanged(auth,async u=>{
  if(!u){if(aberto){limpaLocal();location.reload();return}entrar();return}
  const jaSaiu=!document.getElementById('splash');if(jaSaiu)tela('Abrindo...','Conferindo o seu acesso.');window.Abre?.p(80,'Conferindo o seu acesso');let papel=null;
  try{await D.getDocs(D.query(D.collection(db,'acessos'),D.limit(1)));papel='dono'}catch(e){if(e.code!='permission-denied'){tela('Sem conexão','Não consegui conferir o acesso. Verifique a internet e recarregue.',Object.assign(el('button',{textContent:'Tentar de novo'}),{onclick:()=>location.reload()}));return}
   try{const s=await D.getDoc(D.doc(db,'acessos',u.email));papel=s.exists()?s.data().papel:null}catch{}}
  if(!papel){recado=`${u.email} não tem acesso a este painel.`;await A.signOut(auth);return}
  if(localStorage.getItem('carimbo:uid')!=u.uid){limpaLocal();localStorage.setItem('carimbo:uid',u.uid)}
  soLer=papel!='dono'&&papel!='editor';
  window.Acesso={usuario:{email:u.email,nome:u.displayName},papel,
   listar:async()=>(await D.getDocs(D.collection(db,'acessos'))).docs.map(d=>({email:d.id,papel:d.data().papel})),
   liberar:(e,p)=>D.setDoc(D.doc(db,'acessos',e.toLowerCase()),{papel:p}),remover:e=>D.deleteDoc(D.doc(db,'acessos',e)),
   youtube:async()=>{const r=await A.reauthenticateWithPopup(auth.currentUser,prov(['https://www.googleapis.com/auth/youtube.force-ssl','https://www.googleapis.com/auth/yt-analytics.readonly'])).catch(e=>{throw{msg:{'auth/popup-blocked':'O navegador bloqueou a janela do Google. Libere pop-ups para este site.','auth/user-mismatch':'Escolha a mesma conta Google que entrou no painel.','auth/popup-closed-by-user':'A janela do Google foi fechada.'}[e.code]||'O Google não liberou o YouTube. Confira se a sua conta está em usuários de teste.'}});const t=A.GoogleAuthProvider.credentialFromResult(r)?.accessToken;if(!t)throw{msg:'O Google não enviou a permissão do YouTube.'};return t},
   sair:async()=>{YT.solta();limpaLocal();await A.signOut(auth)}};
  porta.hidden=true;porta.replaceChildren();app.hidden=false;aberto=true;window.Abre?.p(95,'Tudo pronto');
  const s=el('button',{textContent:'Sair'});s.onclick=()=>Acesso.sair();document.getElementById('conta').replaceChildren(s);
  comeca();window.Abre?.fim();ligaNuvem(col('painel/dados/shorts'),col('painel/dados/geral')).then(buscaFabrica).then(vigia)});
}catch(e){console.error(e);tela('Não consegui abrir o login','Verifique a internet e recarregue a página.')}
