// Desenhos das peças (canvas): Reels, post e carrossel.
const PAL = [['#1b2bd0','#fff','#ffe27a','#0b0f3d'],['#c91f1a','#fff','#ffd6a0','#2b0806'],['#0b6b4f','#fff','#ffe08a','#06281f'],['#b3124a','#fff','#ffc4d6','#33051a'],['#1d1d24','#fff','#ffab87','#08080b'],['#ffc400','#1a1400','#ff9ebb','#1a1400'],['#00796b','#fff','#ffd9c2','#00261f'],['#5b2a86','#fff','#ffd166','#1f0a33'],['#0f4c81','#fff','#ffb3a1','#041c33'],['#8a3b12','#fff','#ffd9a0','#2b1003']];
// Cada desenho: [cor, caminho] em uma caixa de 100. c=claro, a=destaque, e=escuro
const DES = {
 roupa:[['a','M32 16L8 32l10 20 10-5v39h44V47l10 5 10-20-24-16c-4 9-32 9-36 0z'],['e','M44 40h12v5H44zM44 52h12v5H44z']],
 comida:[['a','M12 44a38 30 0 0 1 76 0z'],['c','M8 48h84v9H8z'],['e','M12 60h76v11H12z'],['a','M12 74h76q0 14-14 14H26q-14 0-14-14z'],['c','M34 28h6v4h-6zM52 24h6v4h-6zM66 33h6v4h-6z']],
 celular:[['e','M32 6h36q7 0 7 7v74q0 7-7 7H32q-7 0-7-7V13q0-7 7-7z'],['a','M31 15h38v60H31z'],['c','M45 81h10v5H45zM43 34l19 11-19 11z']],
 grafico:[['e','M10 86h80v6H10z'],['c','M16 60h15v24H16zM37 46h15v38H37z'],['a','M58 28h15v56H58zM62 8l20 4-6 6 10 0z'],['a','M78 14h8v70h-8z']],
 relogio:[['a','M50 8a42 42 0 1 0 .1 0z'],['c','M50 17a33 33 0 1 0 .1 0z'],['e','M47 26h6v22l16 10-4 6-18-11z']],
 dinheiro:[['a','M6 24h88v52H6z'],['c','M12 30h76v40H12z'],['e','M50 35a15 15 0 1 0 .1 0z'],['a','M46 41h8v18h-8z'],['e','M17 46h8v8h-8zM75 46h8v8h-8z']],
 pessoa:[['e','M50 8a22 22 0 0 0-22 24v20h44V32A22 22 0 0 0 50 8z'],['c','M50 18a15 17 0 1 0 .1 0z'],['a','M14 92q0-34 36-34t36 34z'],['e','M42 33h5v5h-5zM54 33h5v5h-5z']],
 caixa:[['a','M50 8l42 20-42 20L8 28z'],['c','M8 32l39 19v41L8 73z'],['e','M92 32L53 51v41l39-19z']],
 coracao:[['a','M50 90C-12 50 14 8 38 16q9 3 12 14 3-11 12-14c24-8 50 34-12 74z'],['c','M26 28q-9 7-4 19l6-3q-3-7 3-12z']],
 estrela:[['a','M50 5l13 30 32 3-24 21 7 32-28-17-28 17 7-32L5 38l32-3z'],['c','M50 24l7 17-7 0z']],
 conversa:[['a','M8 14h62q6 0 6 6v32q0 6-6 6H32L16 72V58H8q-6 0-6-6V20q0-6 6-6z'],['c','M44 64h38V34h8q6 0 6 6v32q0 6-6 6h-4v14L70 78H50q-6 0-6-6z'],['e','M16 28h46v6H16zM16 40h32v6H16z']],
 computador:[['e','M12 14h76q5 0 5 5v50H7V19q0-5 5-5z'],['a','M14 21h72v41H14z'],['c','M2 73h96l-6 11H8zM24 31h26v5H24zM24 42h40v5H24z']],
 carrinho:[['c','M4 14h15l4 12h69L80 62H32L16 22H4z'],['a','M30 34h52l-6 20H37z'],['e','M36 70a9 9 0 1 0 .1 0zM74 70a9 9 0 1 0 .1 0z']],
 estudo:[['e','M50 14l46 20-46 20L4 34z'],['a','M22 46l28 13 28-13v22q-28 20-56 0z'],['c','M88 38h5v32h-5zM85 70h11v10H85z']],
 ferramenta:[['a','M66 8q-20 2-20 22l2 6L10 74q-6 10 4 16t16-2l36-38q22 4 28-16l1-10-14 12-13-4-3-13z'],['c','M20 74a6 6 0 1 0 .1 0z']]};
function icone(x,n,cx,cy,s,c,a,e){x.save();x.translate(cx-s/2,cy-s/2);x.scale(s/100,s/100);for(const [k,d] of DES[n]||DES.estrela){x.fillStyle=k=='c'?c:k=='a'?a:e;x.fill(new Path2D(d))}x.restore()}
function linhas(x,t,w){const o=[];for(const p of String(t).split('\n')){let l='';for(const q of p.split(/\s+/)){const n=l?l+' '+q:q;if(l&&x.measureText(n).width>w){o.push(l);l=q}else l=n}o.push(l)}return o}
function caixaTexto(x,t,w,h,max,fam){let s=max,l;do{x.font=fam.replace('$',s);l=linhas(x,t,w);if(l.length*s*1.08<=h&&l.every(i=>x.measureText(i).width<=w))break;s-=4}while(s>20);return{s,l,h:l.length*s*1.08}}
const TIT='400 $px "Archivo Black", Arial, sans-serif',TXT='600 $px Archivo, Arial, sans-serif';
function esquema(p,i){const[f,on,ac,dk]=PAL[p]||PAL[0];return [{f,t:on,c:on,a:ac,e:dk},{f:ac,t:dk,c:'#fff',a:f,e:dk},{f:dk,t:'#fff',c:'#fff',a:ac,e:f}][i%3]}
// k: 0..1 tempo da cena; seg: segundos desde o início dela
function cartaz(cv,o){const x=cv.getContext('2d'),W=cv.width,H=cv.height,q=esquema(o.pal,o.i),m=W*.08,seg=o.seg??9,sai=v=>{v=Math.max(0,Math.min(1,v));return 1+2.2*(v-1)**3+1.2*(v-1)**2};
 x.globalAlpha=1;x.fillStyle=q.f;x.fillRect(0,0,W,H);
 const R=W*.43,cy=H*.33;x.fillStyle=q.e;x.globalAlpha=.16;x.beginPath();x.arc(W*(.5+.03*Math.sin(seg)),cy,R*(.9+.1*sai(seg*2)),0,7);x.fill();x.globalAlpha=1;
 const s=W*.56*sai(seg*2.6);x.save();x.translate(W/2,cy+Math.sin(seg*2.4)*H*.008);x.rotate(Math.sin(seg*1.7)*.05);icone(x,o.visual,0,0,s,q.c,q.a,q.e);x.restore();
 x.fillStyle=q.t;x.textBaseline='top';const T=caixaTexto(x,o.titulo,W-2*m,H*.24,W*.135,TIT);x.font=TIT.replace('$',T.s);let y=H*.58,n=0;
 for(const l of T.l){let px=m;for(const w of l.split(' ')){const v=sai((seg-.25-n++*.11)*5);if(seg>.25+(n-1)*.11){x.save();x.translate(px,y+T.s*(1-v)*.5);x.fillText(w,0,0);x.restore()}px+=x.measureText(w+' ').width}y+=T.s*1.08}
 if(seg>.9){x.globalAlpha=Math.min(1,(seg-.9)*3);const A=caixaTexto(x,o.apoio||'',W-2*m,Math.max(40,H-m*1.1-y-H*.035),W*.058,TXT);x.font=TXT.replace('$',A.s);A.l.forEach((l,i)=>x.fillText(l,m,y+H*.018+i*A.s*1.2));x.globalAlpha=1}
 x.font=TXT.replace('$',Math.round(W*.036));x.fillText(o.marca||'',m,H-m*1.1);if(o.pag){const w=x.measureText(o.pag).width;x.fillText(o.pag,W-m-w,H-m*1.1)}}
const suave=v=>{v=Math.max(0,Math.min(1,v));return 1-(1-v)**3};
function escreve(x,t,y,s,fam,lh=1.1,al='left',px=0){x.font=fam.replace('$',s);x.textAlign=al;t.forEach((l,i)=>x.fillText(l,px,y+i*s*lh));x.textAlign='left'}
const rr=(x,a,b,w,h,r)=>{x.beginPath();x.roundRect?x.roundRect(a,b,w,h,r):x.rect(a,b,w,h);x.fill()};
const VISUAL={cartaz,
 legenda(cv,o){const x=cv.getContext('2d'),W=cv.width,H=cv.height,q=esquema(o.pal,o.i),seg=o.seg??9;x.fillStyle=q.f;x.fillRect(0,0,W,H);x.fillStyle=q.e;x.globalAlpha=.14;for(let i=0;i<9;i++){x.beginPath();x.arc(W/2,H*.42,W*(.12+i*.13+.02*Math.sin(seg*2-i)),0,7);x.lineWidth=W*.012;x.strokeStyle=q.e;x.stroke()}x.globalAlpha=1;
  icone(x,o.visual,W/2,H*.2+Math.sin(seg*3)*H*.006,W*.3*suave(seg*3),q.c,q.a,q.e);x.textBaseline='top';const ps=String(o.titulo).toUpperCase().split(/\s+/),T=caixaTexto(x,ps.join(' '),W*.84,H*.42,W*.17,TIT);x.font=TIT.replace('$',T.s);let n=0,y=H*.36+(H*.4-T.h)/2,vez=Math.min(ps.length-1,Math.floor(seg*3.2));
  for(const l of T.l){let px=(W-x.measureText(l).width)/2;for(const w of l.split(' ')){const lw=x.measureText(w).width;if(n<=vez){if(n==vez){x.fillStyle=q.a==q.f?q.e:q.e;rr(x,px-W*.018,y-T.s*.06,lw+W*.036,T.s*1.08,W*.02);x.fillStyle=q.f}else x.fillStyle=q.t;x.fillText(w,px,y)}n++;px+=x.measureText(w+' ').width}y+=T.s*1.16}
  const A=caixaTexto(x,o.apoio||'',W*.8,H*.1,W*.055,TXT);x.fillStyle=q.t;x.globalAlpha=suave(seg-.8);escreve(x,A.l,H*.82,A.s,TXT,1.2,'center',W/2);x.globalAlpha=1;pe2(x,W,H,q.t,o)},
 noticia(cv,o){const x=cv.getContext('2d'),W=cv.width,H=cv.height,q=esquema(o.pal,o.i),seg=o.seg??9,m=W*.07;x.fillStyle=q.f;x.fillRect(0,0,W,H);x.fillStyle=q.e;x.globalAlpha=.18;for(let i=-2;i<8;i++){x.beginPath();x.moveTo(i*W*.2+seg*8%(W*.2),0);x.lineTo(i*W*.2+W*.1+seg*8%(W*.2),0);x.lineTo(i*W*.2-W*.25+seg*8%(W*.2),H*.56);x.lineTo(i*W*.2-W*.35+seg*8%(W*.2),H*.56);x.fill()}x.globalAlpha=1;
  icone(x,o.visual,W/2,H*.27,W*.54*suave(seg*2.4),q.c,q.a,q.e);x.textBaseline='top';const e=suave(seg*2.6),dx=(1-e)*-W;x.fillStyle='#fff';x.fillRect(dx,H*.52,W,H*.32);x.fillStyle=q.e;const r=o.rotulo||'Em resumo';x.font=TXT.replace('$',Math.round(W*.045));const rw=x.measureText(r).width;x.fillRect(dx,H*.485,rw+m*2,H*.05);x.fillStyle=q.f=='#fff'?'#fff':'#fff';x.fillText(r,dx+m,H*.485+(H*.05-W*.045)/2);
  x.fillStyle='#14141a';const T=caixaTexto(x,o.titulo,W-2*m,H*.26,W*.115,TIT);escreve(x,T.l,H*.565,T.s,TIT,1.08,'left',dx+m);x.fillStyle=q.t;const A=caixaTexto(x,o.apoio||'',W-2*m,H*.075,W*.052,TXT);x.globalAlpha=suave(seg-.7);escreve(x,A.l,H*.86,A.s,TXT,1.18,'left',m);x.globalAlpha=1;pe2(x,W,H,q.t,o)},
 ranking(cv,o){const x=cv.getContext('2d'),W=cv.width,H=cv.height,q=esquema(o.pal,o.i),seg=o.seg??9,m=W*.08;x.fillStyle=q.f;x.fillRect(0,0,W,H);x.fillStyle=q.a;x.beginPath();x.moveTo(0,H*.5);x.lineTo(W,H*.36);x.lineTo(W,0);x.lineTo(0,0);x.fill();x.textBaseline='top';x.font=TIT.replace('$',W*.62);x.fillStyle=q.a==q.f?q.t:q.f;x.save();x.translate(m*.6,H*.05+(1-suave(seg*2.6))*-H*.4);x.fillText(String((o.i||0)+1),0,0);x.restore();
  icone(x,o.visual,W*.72,H*.33+Math.sin(seg*2.6)*H*.006,W*.42*suave(seg*2.2-.2),'#fff',q.f,q.e);x.fillStyle=q.t;const T=caixaTexto(x,o.titulo,W-2*m,H*.24,W*.13,TIT);escreve(x,T.l,H*.55+(1-suave(seg*2.4))*H*.05,T.s,TIT,1.08,'left',m);const A=caixaTexto(x,o.apoio||'',W-2*m,H*.1,W*.056,TXT);x.globalAlpha=suave(seg-.7);escreve(x,A.l,H*.57+T.h,A.s,TXT,1.2,'left',m);x.globalAlpha=1;pe2(x,W,H,q.t,o)},
 conversa(cv,o){const x=cv.getContext('2d'),W=cv.width,H=cv.height,q=esquema(o.pal,o.i),seg=o.seg??9,m=W*.07;x.fillStyle=q.f;x.fillRect(0,0,W,H);x.fillStyle=q.e;x.fillRect(0,0,W,H*.12);x.fillStyle=q.a;x.beginPath();x.arc(m+W*.055,H*.06,W*.055,0,7);x.fill();icone(x,'pessoa',m+W*.055,H*.06,W*.075,'#fff',q.f,q.e);x.textBaseline='top';x.fillStyle='#fff';x.font=TXT.replace('$',Math.round(W*.048));x.fillText(o.marca||'Meu canal',m+W*.14,H*.06-W*.024);
  const b=(t,y,dir,bg,fg,at,mx,fam)=>{const e=suave((seg-at)*4);if(e<=0)return 0;const T=caixaTexto(x,t,W*.68,H*.22,mx,fam);x.font=fam.replace('$',T.s);const w=Math.max(...T.l.map(l=>x.measureText(l).width))+W*.1,hh=T.h+W*.09,px=dir?W-m-w:m;x.save();x.translate(dir?W-m:m,y);x.scale(e,e);x.translate(-(dir?W-m:m),-y);x.fillStyle=bg;rr(x,px,y,w,hh,W*.05);x.fillStyle=fg;escreve(x,T.l,y+W*.045,T.s,fam,1.08,'left',px+W*.05);x.restore();return hh};
  const h1=b(o.titulo,H*.18,0,'#fff','#14141a',0,W*.1,TIT);const y2=H*.21+(h1||H*.2);const h2=o.apoio?b(o.apoio,y2,1,q.a==q.f?q.e:q.a,q.a==q.f?'#fff':q.e,.8,W*.062,TXT):0;icone(x,o.visual,W/2,Math.min(H*.76,y2+(h2||H*.1)+H*.17),W*.4*suave(seg*2-.6),q.c,q.a,q.e);pe2(x,W,H,q.t,{pag:o.pag})},
 quadrinho(cv,o){const x=cv.getContext('2d'),W=cv.width,H=cv.height,q=esquema(o.pal,o.i),seg=o.seg??9,m=W*.08;x.fillStyle=q.f;x.fillRect(0,0,W,H);x.fillStyle=q.e;x.globalAlpha=.2;for(let a=0;a<16;a++)for(let b=0;b<27;b++){x.beginPath();x.arc(a*W/15+(b%2)*W/30,b*H/26,W*.018*(1-b/30),0,7);x.fill()}x.globalAlpha=1;
  const cy=H*.33,n=14,g=suave(seg*2.6);x.save();x.translate(W/2,cy);x.rotate(Math.sin(seg*1.4)*.05);x.fillStyle=q.a==q.f?q.e:q.a;x.strokeStyle='#14141a';x.lineWidth=W*.014;x.beginPath();for(let i=0;i<n*2;i++){const r=W*(i%2?.31:.44)*g,a=i*Math.PI/n;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.closePath();x.fill();x.stroke();x.restore();icone(x,o.visual,W/2,cy,W*.38*suave(seg*2.6-.2),'#fff',q.f,'#14141a');
  x.textBaseline='top';const T=caixaTexto(x,o.titulo,W-2*m-W*.08,H*.21,W*.12,TIT);x.save();x.translate(W/2,H*.7);x.rotate(-.035);x.fillStyle='#14141a';x.fillRect(-W/2+m*.8+8,-T.h/2-W*.03+8,W-m*1.6,T.h+W*.08);x.fillStyle='#fff';x.fillRect(-W/2+m*.8,-T.h/2-W*.03,W-m*1.6,T.h+W*.08);x.fillStyle='#14141a';escreve(x,T.l,-T.h/2+W*.01,T.s,TIT,1.08,'center',0);x.restore();
  const A=caixaTexto(x,o.apoio||'',W-2*m,H*.08,W*.054,TXT);x.fillStyle=q.t;x.globalAlpha=suave(seg-.7);escreve(x,A.l,H*.72+T.h/2+W*.07,A.s,TXT,1.18,'center',W/2);x.globalAlpha=1;pe2(x,W,H,q.t,o)}};
function pe2(x,W,H,c,o){const m=W*.08;x.fillStyle=c;x.font=TXT.replace('$',Math.round(W*.036));if(o.marca)x.fillText(o.marca,m,H-m*.9);if(o.pag){const w=x.measureText(o.pag).width;x.fillText(o.pag,W-m-w,H-m*.9)}}
function quadro(cv,o){(VISUAL[o.modelo]||cartaz)(cv,o)}
// Trilha simples, criada na hora (sem direitos de terceiros)
function trilha(ac,dest,dur,vol=.22){const g=ac.createGain();g.gain.value=vol;g.connect(dest);const t0=ac.currentTime+.05,b=60/112,N=[110,110,130.8,98],on=[];
 const nota=(f,t,d,tp,v,f2)=>{const o=ac.createOscillator(),e=ac.createGain();o.type=tp;o.frequency.setValueAtTime(f,t);if(f2)o.frequency.exponentialRampToValueAtTime(f2,t+d);e.gain.setValueAtTime(v,t);e.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(e).connect(g);o.start(t);o.stop(t+d);on.push(o)};
 for(let i=0;i*b/2<dur;i++){const t=t0+i*b/2,r=N[(i>>3)%4];if(i%2==0)nota(150,t,.18,'sine',1,45);if(i%2)nota(6000,t,.03,'square',.09);if(i%4!=3)nota(r,t,.2,'triangle',.7);nota(r*[4,5,6,8,6,5,4,6][i%8],t,.16,'sine',.25)}
 g.gain.setValueAtTime(vol,t0+Math.max(.1,dur-1));g.gain.linearRampToValueAtTime(0,t0+dur);return()=>{on.forEach(o=>{try{o.stop()}catch{}});g.disconnect()}}
