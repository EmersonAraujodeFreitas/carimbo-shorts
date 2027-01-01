#!/usr/bin/env python3
"""Miniatura com foto e texto grande.
  python3 fabrica/miniatura.py uma PASTA        cria PASTA/mini.jpg para o vídeo que acabou de ser gravado
  python3 fabrica/miniatura.py lote SAIDA [IDS]  cria as que faltam para o canal e a fila (IDS separados por vírgula refaz só esses)
A foto é criada por IA. Se a cota grátis acabar, reaproveita uma foto do mesmo tema já guardada na branch "minis"."""
import os,sys,json,re,io,time,base64,random,subprocess,unicodedata,urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
AQUI=Path(__file__).resolve().parent;sys.path.insert(0,str(AQUI))
import jogo,imagem,figuras,paises
RAW=f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY','EmersonAraujodeFreitas/carimbo-shorts')}/"
lim=lambda t:unicodedata.normalize('NFD',t.lower()).encode('ascii','ignore').decode()
GENTE=['a Black Brazilian woman in her twenties with curly hair, yellow t-shirt','a Brazilian man in his thirties with short beard, red hoodie','a brunette Brazilian woman in her thirties, turquoise blouse','a young Black Brazilian man with short fade haircut, orange jacket','a Brazilian man in his forties with glasses, green shirt','a red-haired woman in her twenties with freckles, white t-shirt','an Asian Brazilian man in his twenties, blue hoodie','a blonde woman in her thirties, pink jacket']
CARA=['mouth wide open in total shock, eyebrows raised high, both hands on the head','stunned look straight into the camera, mouth open, one hand pointing to the side','thinking hard with a doubtful grimace, one hand on the chin, eyes wide open','amazed huge smile, eyes wide open, both hands next to the face']
TEMA={'gerais':'a glowing giant light bulb and flying books','animais':'a real majestic lion right beside the person, looking at the camera','espaco':'a huge planet Saturn and stars filling the background','corpo':'a detailed glowing anatomical human brain model floating beside the person','geografia':'a giant realistic planet Earth globe beside the person','historia':'the Egyptian pyramids and an ancient golden pharaoh mask','ciencia':'colorful bubbling laboratory flasks and sparks','esportes':'a football flying toward the camera in a packed stadium','cinema':'a cinema room with giant popcorn bucket and film lights','comida':'a gigantic dripping cheeseburger and fries','brasil':'the Rio de Janeiro landscape with Sugarloaf mountain','atual':'a television studio with bright breaking news lights','bandeiras':'many colorful waving fabric flags in the background, out of focus','capitais':'a glittering big city skyline at night','emojis':'many shiny yellow balls with smiling faces floating around'}
CORR={'populacao':'an enormous dense crowd of people seen from the front','pib':'mountains of gold coins and banknotes','exporta':'a giant cargo ship full of colorful containers','voos':'a big passenger airplane flying very low right behind','cidades':'an endless megacity of skyscrapers at sunset','celular':'hundreds of glowing smartphones'}
FOTO='Ultra realistic YouTube thumbnail photograph, real photo, high contrast, very saturated vivid colors, bright rim light around the person, dramatic studio lighting, razor sharp face, natural skin texture, not a cartoon, not a 3D render. The person is an ordinary unknown person, not resembling any celebrity. '
def pessoa(sem):r=random.Random(sem);return f'{r.choice(GENTE)}, {r.choice(CARA)}'
def enquadra(d):return ('Wide 16:9 composition, the person is on the right half of the frame, the left half is simple and darker with empty space.' if d else 'Vertical 9:16 composition, the head is exactly at the middle of the frame, the top third above the head is simple background with empty space.')+' '+'No text, no letters, no numbers, no captions, no watermark, no logo, no border.'
# ---------- o que escrever e o que fotografar ----------
TX=json.loads(os.environ.get('TEXTOS') or '{}')
def plano(tit,tipo,uni,d,nome='',ia=None,sem=1):
    """Devolve {linhas,selo,fotos:[(chave,pedido)],emoji,bandeiras}. Só promete o que o título já diz."""
    s=lim(tit);ps=pessoa(sem);uni=(uni or '').replace('tema-','');cena=lambda k,o:(k+('-l' if d else '-p'),f'{FOTO}Close-up from the chest up of {ps}. Beside and behind: {o}. {enquadra(d)}')
    if not tipo:tipo='escolha' if re.search(r'isso ou aquilo|\bou\b.*\?',s) else 'quiz' if re.search(r'pergunta|quiz|teste rapido|acerta|bandeiras',s) else 'corrida' if re.search(r'^(as|os) (paises|maiores|campeoes)',s) else 'livre'
    if tipo=='quiz' and jogo.moldes.eh(uni):
        n=re.search(r'\b(\d{1,3})\b',tit);return{'molde':{**jogo.moldes.capa(jogo.moldes.base(uni)),'n':int(n[1]) if n else 0},'linhas':[jogo.NOMES[jogo.moldes.base(uni)],''],'selo':'','fotos':[],'emoji':'','bandeiras':[]}
    if tipo in('quiz',):
        todo=lim(tit+' '+nome);u=uni if uni in jogo.NOMES else next((k for k,n in jogo.NOMES.items() if lim(n) in todo),'gerais');n=re.search(r'\b(\d{1,3})\b(?! segundos)(?=.*(?:pergunta|bandeira|capita|emoji|\?|acerta|segundos))',re.sub(r'(?i)quiz \d+|com 4 alternativas|em \d+ segundos','',tit)) ;n=n and n[1];nm=jogo.NOMES[u].upper();g=re.search(r'em (\d+) segundos',s)
        va=u[10:] if u in jogo.bd.VAR else ''
        if va:l={'zoom':['SÓ UM PEDAÇO','QUE PAÍS É?'],'iguais':['QUASE IGUAIS','VOCÊ ACERTA?'],'pb':['SEM AS CORES','QUE PAÍS É?'],'europa':['BANDEIRAS','DA EUROPA'],'asia':['BANDEIRAS','DA ÁSIA'],'africa':['BANDEIRAS','DA ÁFRICA'],'americas':['BANDEIRAS','DAS AMÉRICAS']}[va]
        elif u in('bandeiras','capitais','emojis'):l=['ACERTA',f'{n} {nm}?'] if n else [nm,'VOCÊ ACERTA?']
        elif u=='gerais':l=[f'{n} PERGUNTAS','VOCÊ ACERTA?'] if n else ['SÓ PERGUNTAS','VOCÊ ACERTA?']
        else:l=[f'QUIZ: {nm}',f'ACERTA AS {n}?' if n else 'VOCÊ ACERTA?']
        return{'linhas':l,'selo':f'{g[1]} SEGUNDOS' if g else f'{n} PERGUNTAS' if n and u not in('bandeiras','capitais','gerais') else '4 ALTERNATIVAS','fotos':[cena('quiz-'+u.split('-')[0],TEMA.get(u.split('-')[0],TEMA['gerais']))],'emoji':'🤔' if va or u in('bandeiras','capitais') else (jogo.TEMAS.get(u) or('','🤔'))[1],'bandeiras':random.Random(sem).sample(['ro','md','it'] if va=='iguais' else jogo.bd.CONT[va].split()[:14] if va in jogo.bd.CONT else ['jp','ca','za','mx','kr','no','gr','tr','ar','se','in','jm','ke','np','pt'],3) if va or u=='bandeiras' else []}
    if tipo=='escolha':
        m=re.search(r'(?:isso ou aquilo\s*\d*\s*:\s*)?(.+?) ou (.+?)(?:\?|$)',nome or tit,re.I);a,b=(re.sub(r'(?i)^isso ou aquilo\s*\d*\s*:\s*','',m[1]).strip(),m[2].strip()) if m else('Isso','aquilo');en=[a,b]
        if ia:
            try:r=ia('Traduza cada opção para uma cena de fotografia em inglês, até 25 palavras, concreta e impressionante: só lugar e objetos, com o objeto principal no alto do quadro, sem nenhuma pessoa, rosto ou texto. E resuma cada opção em português em até 3 palavras, sem mudar o sentido. Opções: '+json.dumps([a,b],ensure_ascii=False)+'. JSON: {"cenas":["",""],"curto":["",""]}',.5);en=[str(x) for x in r['cenas']][:2];c=[str(x) for x in r['curto']][:2];a,b=c if all(0<len(x)<=26 for x in c) else (a,b)
            except Exception as e:print('  dilema sem IA:',type(e).__name__)
        q='Square-ish composition, subject centered.' ;return{'dupla':[a.upper(),b.upper()],'linhas':[],'selo':'','fotos':[('',f'Ultra realistic dramatic photograph, very saturated vivid colors, high contrast, cinematic light, sharp focus, not a cartoon. {x}. {q} No people, no faces, no text, no letters, no logo.') for x in en],'emoji':'','bandeiras':[]}
    if tipo=='corrida':
        k=uni.split('-')[0];k=k if k in CORR else next((x for x,p in{'voos':'avia|viage','pib':'economia','exporta':'exporta','cidades':'urban|cidade','celular':'celular','populacao':'gente|popula'}.items() if re.search(p,s)),'populacao');onde=next((n for p,n in{'latina':'NA AMÉRICA LATINA','africa':'NA ÁFRICA','europa':'NA EUROPA'}.items() if p in s),'DO MUNDO')
        return{'linhas':[{'populacao':'MAIS GENTE','pib':'MAIS RICOS','exporta':'QUEM VENDE MAIS','voos':'QUEM MAIS VOA','cidades':'MAIS GENTE NAS CIDADES','celular':'MAIS CELULARES'}[k],'QUEM É O Nº 1?'],'selo':(re.search(r'\d{4} a \d{4}',tit) or [''])[0] or onde,'fotos':[cena('corrida-'+k,CORR[k])],'emoji':'🏆','bandeiras':[]}
    l=None;f=''
    if ia:
        try:
            r=ia(f'Você faz miniaturas de YouTube que dão vontade de clicar, sem mentir. Título do vídeo: "{tit}". Assunto: "{nome or tit}". Escreva a chamada em português do Brasil em 2 linhas curtas, com 1 a 3 palavras cada e até 15 letras por linha; a segunda é a mais forte. Lidas juntas, as duas precisam fazer sentido sozinhas, como "ILHA PROIBIDA / NO BRASIL", "CLEÓPATRA / TINHA IPHONE?" ou "O 1º / ALGODÃO-DOCE". Nunca termine uma linha em preposição ou artigo e nunca use palavras vagas como REVELADO, INCRÍVEL ou PERIGO. Não prometa nada que o título não diga e não invente número. E descreva em inglês, em até 30 palavras, o objeto ou lugar mais impressionante do assunto, para aparecer grande ao lado de uma pessoa espantada: concreto, sem texto, sem marca e sem pessoa real. JSON: {{"linhas":["",""],"foto":"","emoji":"um emoji"}}',.7);q=[re.sub(r'[<>"]','',str(x)).strip().upper() for x in r['linhas']][:2];f=str(r['foto'])[:260]
            if len(q)==2 and all(0<len(x)<=20 for x in q):l=q
            em=str(r.get('emoji',''))[:4]
        except Exception as e:print('  chamada sem IA:',type(e).__name__)
    if not l:
        w=[x for x in re.findall(r"[\w-]+",tit) if len(x)>3];g=[x for x in w if x.isupper()];l=['VOCÊ SABIA?',(g or sorted(w,key=len)[-1:])[0].upper()]
    return{'linhas':l,'selo':'','fotos':[cena('livre',f or 'a mysterious glowing object')],'emoji':locals().get('em') or '😱','bandeiras':[]}
# ---------- foto ----------
def boa(ia,im):
    if not ia:return True
    try:r=ia('Esta foto vai virar miniatura. Reprove só por defeito visível: rosto ou mão deformados, dedos a mais, duas cabeças, letras ou marca legível, nudez, sangue ou semelhança clara com pessoa famosa. JSON: {"ok":true,"motivo":""}',.1,[imagem.jpg(im,640,80)]);return r.get('ok') is not False or print('  foto refeita:',str(r.get('motivo'))[:90])
    except Exception:return True
def fotografa(pl,d,sem,ia,banco,novas):
    dp=pl.get('dupla');w,h=((960,1088) if d else (1088,960)) if dp else ((1344,768) if d else (1088,1920));r=[]
    for i,(k,p) in enumerate(pl['fotos']):
        im=None
        for v in range(3):
            try:im=imagem._nuvem(p,(),w,h,sem*7+i+v*101,True)
            except imagem.ErroImagem as e:print('  sem foto nova:',str(e)[:90]);break
            if boa(ia,im):break
        if im and k and not k.startswith('livre'):novas.append((k,im))
        if not im and k and banco.get(k):
            try:im=Image.open(io.BytesIO(baixa('minis/'+random.Random(sem).choice(banco[k])))).convert('RGB');print('  foto reaproveitada de',k)
            except Exception as e:print('  banco:',type(e).__name__)
        if not im and imagem.maquinas.pode() and os.environ.get('MINI_ESPERA')=='sim':
            try:im=Image.open(io.BytesIO(imagem.maquinas.cria(p,[],w,h,sem+i))).convert('RGB');k and not k.startswith('livre') and novas.append((k,im))
            except Exception as e:print('  máquina:',str(e)[:90])
        r.append(im)
    return r
def baixa(c,t=30):
    with urllib.request.urlopen(urllib.request.Request(RAW+c+'?t='+str(int(time.time())),headers={'User-Agent':'carimbo'}),timeout=t) as r:return r.read()
# ---------- arte ----------
JS=r"""
const F='"Archivo Black"',im=u=>new Promise(r=>{if(!u)return r(null);const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=u});
async function molde(o){await document.fonts.load('90px '+F);const L=o.d,W=L?1920:1080,H=L?1080:1920,c=document.getElementById('c');c.width=W;c.height=H;const x=c.getContext('2d'),[A,B,Y,Z]=o.cor,G={};for(const k in o.figs)G[k]=await im(o.figs[k]);const cy=L?640:1010;
 let g=x.createRadialGradient(W/2,cy,40,W/2,cy,H*.8);g.addColorStop(0,B);g.addColorStop(1,A);x.fillStyle=g;x.fillRect(0,0,W,H);x.save();x.translate(W/2,cy);x.fillStyle='#ffffff1c';for(let i=0;i<16;i++){x.rotate(Math.PI/8);x.beginPath();x.moveTo(0,0);x.lineTo(-150,-2200);x.lineTo(150,-2200);x.fill()}x.restore();
 const cx=(a,b,w,h,r,cor)=>{x.fillStyle=cor;x.beginPath();x.roundRect(a,b,w,h,r);x.fill()},T=(t,a,b,s,cor,bo=0,lg=9999)=>{do{x.font=`400 ${s}px ${F}`;s-=3}while(x.measureText(t).width>lg&&s>30);x.textAlign='center';x.textBaseline='middle';if(bo){x.lineJoin='round';x.lineWidth=bo;x.strokeStyle='#0a0a12';x.strokeText(t,a,b)}x.fillStyle=cor;x.fillText(t,a,b)},E=(e,a,b,s,r=0)=>{if(!G[e])return;x.save();x.translate(a,b);x.rotate(r);x.shadowColor='#0009';x.shadowBlur=40;x.shadowOffsetY=18;x.drawImage(G[e],-s/2,-s/2,s,s);x.restore()};
 const ty=L?0:210,th=L?250:300;x.fillStyle='#0006';x.fillRect(0,ty+14,W,th);x.fillStyle=Y;x.fillRect(0,ty,W,th);T(o.faixa,W/2,ty+th/2+8,L?190:170,'#14102e',0,W-90);
 const tiles=(pal,ve,cy,larg,mx)=>{const ps=[];let p=[];[...pal].forEach((c,i)=>{if(c==' '){ps.push(p);p=[]}else p.push([c,i])});ps.push(p);const mn=Math.max(...ps.map(p=>p.length)),s=Math.min(mx,larg/mn*.9,ps.length>1?mx*.72:mx);ps.forEach((p,l)=>p.forEach(([c,i],k)=>{const a=W/2+(k-(p.length-1)/2)*s*1.1,b=cy+(l-(ps.length-1)/2)*s*1.3;if(!/\p{L}/u.test(c))return T(c,a,b,s*.8,'#fff',s*.1);cx(a-s/2+10,b-s*.57+16,s,s*1.14,s*.16,'#0008');cx(a-s/2,b-s*.57,s,s*1.14,s*.16,ve.includes(i)?'#fff':'#ffffffe0');T(ve.includes(i)?c:'?',a,b+s*.05,s*(ve.includes(i)?.8:.62),ve.includes(i)?B:'#14102e2e')}))};
 if(o.tp=='caixas'){if(L){tiles(o.pal,o.ve,o.img?760:690,1780,300);if(o.img){const s=250;x.save();x.translate(W/2,440);x.rotate(-.06);cx(-s*.7,-s*.48,s*1.4,s*.96,26,'#fff');cx(-s*.65,-s*.43,s*1.3,s*.86,18,Z);x.restore();T('?',W/2,452,220,'#fff',34)}}else{const s=430;x.save();x.translate(W/2,860);x.rotate(-.06);cx(-s*.6,-s*.45,s*1.2,s*.9,44,'#fff');cx(-s*.55,-s*.4,s*1.1,s*.8,34,Z);x.restore();T('?',W/2,870,340,'#fff',44);tiles(o.pal,o.ve,1300,1000,240)}}
 else if(o.tp=='letra'){const s=L?640:760,a=L?W*.36:W/2;x.save();x.translate(a,cy+(L?20:0));x.rotate(-.05);cx(-s/2+18,-s/2+26,s,s,70,'#0008');cx(-s/2,-s/2,s,s,70,'#fff');cx(-s/2+26,-s/2+26,s-52,s-52,50,B);T(o.letra,0,s*.05,s*.8,Y,s*.07);x.restore();E(o.em,L?W*.74:W/2,L?cy:1590,L?480:330,.1)}
 else if(o.tp=='az'){const s=L?560:600;if(L){T('A',420,680,s,'#fff',60);T('Z',1500,680,s,'#fff',60);E(o.em,960,620,360,-.08);T('ATÉ',960,900,130,Y,30)}else{T('A',300,850,s,'#fff',60);T('Z',780,1450,s,'#fff',60);E(o.em,800,850,360,.1);T('ATÉ',300,1450,150,Y,30)}}
 else if(o.tp=='soma'){const s=L?560:470,d=L?520:0,v=L?0:330;[-1,1].forEach((k,i)=>E(o.es[i],W/2+k*d,cy+20+k*v,s,k*.07));cx(W/2-110,cy-16,220,72,18,'#fff');cx(W/2-36,cy-90,72,220,18,'#fff')}
 else if(o.tp=='grade'){const C=L?o.c:5,R=L?o.l:7,w=L?1720:980,h=L?700:1240,s=Math.min(w/C,h/R),py=L?cy+15:cy+130,p=(R>>1)*C+C-2;cx(W/2-s*C/2-26,py-s*R/2-20,s*C+52,s*R+40,44,'#fff');for(let k=0;k<C*R;k++)E(k==p?o.b:o.a,W/2+(k%C-(C-1)/2)*s,py+((k/C|0)-(R-1)/2)*s,s*.82)}
 else if(o.tp=='op'){const w=L?860:960,h=L?290:220;o.op.forEach((t,k)=>{const a=L?W/2+(k%2?1:-1)*470:W/2,b=L?470+(k>>1)*340:720+k*280;cx(a-w/2+10,b-h/2+16,w,h,50,'#0008');cx(a-w/2,b-h/2,w,h,50,'#fff');x.fillStyle=Y;x.beginPath();x.arc(a-w/2+(L?120:105),b,L?88:78,0,7);x.fill();T('ABCD'[k],a-w/2+(L?120:105),b+6,L?110:96,'#14102e');T(t,a+(L?100:85),b+6,L?100:92,'#14102e',0,w-(L?270:240))})}
 else{const w=L?1080:960,h=L?740:1080,py=L?cy+15:cy+90;cx(W/2-w/2+14,py-h/2+20,w,h,50,'#0008');cx(W/2-w/2,py-h/2,w,h,50,'#fff');x.strokeStyle='#14102e';x.lineWidth=16;x.lineJoin='round';x.beginPath();if(o.tp=='quad'){const s=Math.min((w-130)/o.c,(h-110)/o.l),a=W/2-s*o.c/2,b=py-s*o.l/2;for(let k=0;k<=o.c;k++){x.moveTo(a+k*s,b);x.lineTo(a+k*s,b+s*o.l)}for(let k=0;k<=o.l;k++){x.moveTo(a,b+k*s);x.lineTo(a+s*o.c,b+k*s)}x.stroke()}else if(o.tp=='tri'){const a=W/2,b=py-h/2+70,z=py+h/2-70,l=w/2-90;for(let k=0;k<=o.b;k++){x.moveTo(a,b);x.lineTo(a-l+2*l*k/o.b,z)}x.moveTo(a-l,z);x.lineTo(a+l,z);x.stroke()}else{const C=L?8:6,R=L?6:8;[[o.sa,o.a],[o.sb,o.b]].forEach(([q,e])=>q.forEach(k=>E(e,W/2+(k%C-(C-1)/2)*w/C*.95,py+((k/C|0)-(R-1)/2)*h/R*.95,Math.min(w/C,h/R)*.85,(k%5-2)*.15)))}T('?',L?W-190:W-170,L?cy-60:py-h/2+40,L?460:380,'#ff2d2d',60)}
 if(o.n>4){const t=o.n+' DESAFIOS',s=L?66:84;x.save();x.translate(L?W-330:W/2,L?H-74:H-190);x.rotate(-.03);x.font=`400 ${s}px ${F}`;const w=x.measureText(t).width+60;cx(-w/2,-s*.72,w,s*1.44,20,'#ff2d2d');T(t,0,6,s,'#fff');x.restore()}
 x.strokeStyle='#fff';x.lineWidth=L?14:18;x.strokeRect(7,7,W-14,H-14);return c.toDataURL('image/jpeg',.92).split(',')[1]}
async function arte(o){await document.fonts.load('90px '+F);const L=o.d,W=L?1920:1080,H=L?1080:1920,c=document.getElementById('c');c.width=W;c.height=H;const x=c.getContext('2d'),fs=await Promise.all(o.fotos.map(im)),cb=(i,a,b,w,h)=>{const k=Math.max(w/i.width,h/i.height),p=w/k,q=h/k;x.drawImage(i,(i.width-p)/2,(i.height-q)/2,p,q,a,b,w,h)};
 const raio=(cx,cy,a,b)=>{const g=x.createRadialGradient(cx,cy,60,cx,cy,H);g.addColorStop(0,a);g.addColorStop(1,b);x.fillStyle=g;x.fillRect(0,0,W,H);x.save();x.translate(cx,cy);x.fillStyle='#ffffff16';for(let i=0;i<14;i++){x.rotate(Math.PI/7);x.beginPath();x.moveTo(0,0);x.lineTo(-170,-2200);x.lineTo(170,-2200);x.fill()}x.restore()};
 const cabe=(t,larg,mx)=>{let s=mx;do{x.font=`400 ${s}px ${F}`;s-=3}while(x.measureText(t).width>larg&&s>40);return s+3};
 const texto=(t,cx,cy,s,cor)=>{x.font=`400 ${s}px ${F}`;x.textAlign='center';x.textBaseline='alphabetic';x.lineJoin='round';x.shadowColor='#000c';x.shadowBlur=s*.16;x.shadowOffsetY=s*.07;x.lineWidth=s*.24;x.strokeStyle='#0a0a12';x.strokeText(t,cx,cy);x.shadowColor='#0000';x.fillStyle=cor;x.fillText(t,cx,cy)};
 const faixa=(t,cx,cy,s,fundo,cor)=>{x.font=`400 ${s}px ${F}`;x.textAlign='center';x.textBaseline='alphabetic';const w=x.measureText(t).width+s*.5,h=s*1.12;x.fillStyle='#000a';x.beginPath();x.roundRect(cx-w/2+10,cy-s*.9+14,w,h,s*.14);x.fill();x.fillStyle=fundo;x.beginPath();x.roundRect(cx-w/2,cy-s*.9,w,h,s*.14);x.fill();x.fillStyle=cor;x.fillText(t,cx,cy-s*.02)};
 const adesivo=async(u,cx,cy,s,r)=>{const i=await im(u);if(!i)return;x.save();x.translate(cx,cy);x.rotate(r);x.shadowColor='#fff';for(let k=0;k<16;k++){x.shadowBlur=0;x.shadowOffsetX=Math.cos(k*Math.PI/8)*s*.035+9999*0;x.shadowOffsetY=Math.sin(k*Math.PI/8)*s*.035;x.drawImage(i,-s/2,-s/2,s,s)}x.shadowOffsetX=0;x.shadowOffsetY=18;x.shadowBlur=30;x.shadowColor='#000a';x.globalCompositeOperation='destination-over';x.globalCompositeOperation='source-over';x.shadowColor='#0000';x.drawImage(i,-s/2,-s/2,s,s);x.restore()};
 const [A,B,Y]=o.cor;
 if(o.dupla){for(const k of[0,1]){x.save();x.beginPath();if(L){k?(x.moveTo(W/2+70,0),x.lineTo(W,0),x.lineTo(W,H),x.lineTo(W/2-70,H)):(x.moveTo(0,0),x.lineTo(W/2+70,0),x.lineTo(W/2-70,H),x.lineTo(0,H))}else k?(x.moveTo(0,H/2+60),x.lineTo(W,H/2-60),x.lineTo(W,H),x.lineTo(0,H)):(x.moveTo(0,0),x.lineTo(W,0),x.lineTo(W,H/2-60),x.lineTo(0,H/2+60));x.clip();x.fillStyle=k?'#d9361a':'#1257d6';x.fillRect(0,0,W,H);const f=fs[k];if(f)L?cb(f,k?W/2-70:0,0,W/2+70,H):cb(f,0,k?H/2-60:0,W,H/2+60);const g=x.createLinearGradient(0,L?H*.5:k?H*.6:H*.18,0,L?H:k?H*.84:H*.5);g.addColorStop(0,'#0000');g.addColorStop(1,k?'#5a0c04b0':'#041f63b0');x.fillStyle=g;x.fillRect(0,0,W,H);x.restore()}
  x.strokeStyle='#fff';x.lineWidth=16;x.beginPath();L?(x.moveTo(W/2+70,-20),x.lineTo(W/2-70,H+20)):(x.moveTo(-20,H/2+62),x.lineTo(W+20,H/2-62));x.stroke();
  o.dupla.forEach((t,k)=>{const lg=L?W/2-170:W-110,ws=t.split(' ');let ls=[t];if(ws.length>1){let b=1,m=1e9;for(let i=1;i<ws.length;i++){const v=Math.max(ws.slice(0,i).join(' ').length,ws.slice(i).join(' ').length);if(v<m){m=v;b=i}}ls=[ws.slice(0,b).join(' '),ws.slice(b).join(' ')]}const s=Math.min(...ls.map(q=>cabe(q,lg,L?150:170))),cx=L?(k?W*.755:W*.245):W/2,by=L?H-90-(ls.length-1)*s*1.05:(k?H*.80:H*.42)-(ls.length-1)*s*1.05;ls.forEach((q,i)=>texto(q,cx,by+i*s*1.05,s,i==ls.length-1?Y:'#fff'))});
  x.fillStyle='#0009';x.beginPath();x.arc(W/2,H/2+10,132,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(W/2,H/2,130,0,7);x.fill();x.fillStyle='#14102e';x.font=`400 118px ${F}`;x.textAlign='center';x.textBaseline='middle';x.fillText('OU',W/2,H/2+8);return c.toDataURL('image/jpeg',.92).split(',')[1]}
 raio(L?W*.7:W/2,H*.55,B,A);const f=fs[0];if(f){x.filter='contrast(1.08) saturate(1.22) brightness(1.04)';cb(f,0,0,W,H);x.filter='none'}
 // escurece só onde o texto fica
 let g=L?x.createLinearGradient(0,0,W*.62,0):x.createLinearGradient(0,0,0,H*.46);g.addColorStop(0,A+(f?'f0':'00'));g.addColorStop(.55,A+(f?'90':'00'));g.addColorStop(1,A+'00');x.fillStyle=g;x.fillRect(0,0,W,H);
 const [p,q]=o.linhas,lg=L?W*.5:W-90,cx=L?W*.285:W/2,s1=cabe(p,lg,L?230:240),s2=cabe(q,lg-60,L?210:215),y1=L?H*.36+(s1-150)*.3:120+s1*.82;
 x.save();x.translate(cx,y1);x.rotate(-.035);texto(p,0,0,s1,'#fff');faixa(q,0,s2*1.02+s1*.24,s2,Y,'#14102e');x.restore();const y2=y1+s2*1.3+s1*.24;
 if(o.bandeiras.length){const bs=await Promise.all(o.bandeiras.map(im)),w=L?290:330;bs.forEach((i,k)=>{if(!i)return;const m=k-(bs.length-1)/2,bx=L?cx+m*w*.94:W/2+m*w*.98,by=L?y2+190:H*.81+Math.abs(m)*20;x.save();x.translate(bx,by);x.rotate(m*.09);x.shadowColor='#000c';x.shadowBlur=30;x.shadowOffsetY=14;x.fillStyle='#fff';x.fillRect(-w/2-9,-w*.375-9,w+18,w*.75+18);x.shadowColor='#0000';x.drawImage(i,-w/2,-w*.375,w,w*.75);x.restore();x.save();x.translate(bx,by+w*.12);texto('?',0,w*.12,w*.62,'#fff');x.restore()})}
 else if(o.emoji)await adesivo(o.emoji,L?W*.115:W*.84,L?H*.80:H*.70,L?230:270,L?-.12:.14);
 if(o.selo&&!(o.bandeiras.length&&L)){const s=L?62:66;x.save();x.translate(o.bandeiras.length?W/2:L?W*.33:W*.36,L?H*.83:o.bandeiras.length?H*.705:H*.735);x.rotate(.025);faixa(o.selo,0,0,s,'#ff2d2d','#fff');x.restore()}
 x.strokeStyle=Y;x.lineWidth=L?16:18;x.strokeRect(x.lineWidth/2,x.lineWidth/2,W-x.lineWidth,H-x.lineWidth);return c.toDataURL('image/jpeg',.92).split(',')[1]}
"""
def desenha(itens):
    """itens: [(plano,fotos,deitado,semente)] -> lista de bytes JPEG."""
    from playwright.sync_api import sync_playwright
    fo=base64.b64encode((AQUI/'fontes/archivo-black.woff2').read_bytes()).decode();u=lambda im:im and 'data:image/jpeg;base64,'+base64.b64encode(imagem.jpg(im,None,94)).decode();r=[]
    with sync_playwright() as p:
        n=p.chromium.launch();g=n.new_page();g.set_content(f"<style>@font-face{{font-family:'Archivo Black';src:url(data:font/woff2;base64,{fo})}}</style><canvas id=c></canvas><script>{JS}</script>")
        for pl,fs,d,sem in itens:
            if pl.get('molde'):
                o=pl['molde'];sv=figuras.figuras(json.dumps(o,ensure_ascii=False));r.append(base64.b64decode(g.evaluate('o=>molde(o)',{**o,'d':bool(d),'pal':o.get('pal',''),'cor':jogo.CORES[sem%len(jogo.CORES)],'figs':{k:'data:image/svg+xml;base64,'+base64.b64encode(v.encode()).decode() for k,v in sv.items()}})));continue
            sv=figuras.figuras(pl['emoji']) if pl['emoji'] else {};e=next(iter(sv.values()),'');r.append(base64.b64decode(g.evaluate('o=>arte(o)',{'d':bool(d),'fotos':[u(f) for f in fs],'linhas':pl['linhas'],'dupla':pl.get('dupla'),'selo':pl['selo'],'cor':jogo.CORES[sem%len(jogo.CORES)][:3],'emoji':e and 'data:image/svg+xml;base64,'+base64.b64encode(e.encode()).decode(),'bandeiras':[paises.bandeira(b) for b in pl['bandeiras']]})))
        n.close()
    return r
def _ia():
    try:
        if os.environ.get('GEMINI_API_KEY'):import gerar;return gerar.ia
    except Exception as e:print('  sem IA de texto:',e)
def indice():
    try:return json.loads(baixa('minis/index.json'))
    except Exception:return {'minis':{},'banco':{}}
def uma(P):
    P=Path(P);f=json.loads((P/'ficha.json').read_text());R=json.loads((P/'roteiro.json').read_text());d=bool(R.get('larg'));sem=random.randrange(1,9999);ia=_ia();tp=os.environ.get('TIPO','');ts=f['pagina']['titulos'];t=next((x for x in ts if re.search(r'\d',x)),ts[0]) if tp=='quiz' else ts[0]
    pl=plano(t,tp if tp in('quiz','corrida','escolha') else 'livre',os.environ.get('UNIVERSO',''),d,f['tema']['titulo'],ia,sem);f.get('molde') and pl.get('molde') and pl.update(molde=f['molde']);fs=fotografa(pl,d,sem,ia,indice().get('banco',{}),[])
    if fs and not fs[0] and not pl.get('dupla'):
        a=next((a for a in sorted(P.glob('i*.jpg')) if 'fundo' not in a.name),None)
        if a:fs=[Image.open(a).convert('RGB')]
    (P/'mini.jpg').write_bytes(desenha([(pl,fs,d,sem)])[0]);print('  miniatura:',' / '.join(pl['linhas'] or pl['dupla']))
def lote(D,ids=()):
    D=Path(D);D.mkdir(exist_ok=True,parents=True);ix=json.loads((D/'index.json').read_text()) if (D/'index.json').exists() else {'minis':{},'banco':{}};M=ix.setdefault('minis',{});B=ix.setdefault('banco',{});ia=_ia();al=[]
    try:
        for v in json.loads(baixa('dados/canal.json'))['videos']:al.append((v['id'],v['t'],'','',v['f']=='video',''))
    except Exception as e:print('canal:',type(e).__name__)
    try:
        for x in json.loads(baixa('videos/fila.json')):
            if x.get('mini') and x['id'] not in ids:continue
            ts=x['pagina']['titulos'];tp=x['tema'].get('tipo','');tp=tp if tp in('quiz','corrida','escolha') else 'livre';t=next((q for q in ts if re.search(r'\d',q)),ts[0]) if tp=='quiz' else ts[0];al.append((x['id'],t,tp,x.get('universo',''),x['formato']=='video',x['tema']['titulo']))
    except Exception as e:print('fila:',type(e).__name__)
    al=[a for a in al if (a[0] in ids if ids else a[0] not in M)][:60];print(len(al),'miniaturas para criar');novas=[]
    def faz(a):
        i,t,tp,u,d,nm=a;sem=random.randrange(1,9999);pl=plano(re.sub(r'#\S+','',t).strip(),tp,u,d,nm,ia,sem);pl.update({'linhas':TX[i]} if i in TX and not pl.get('dupla') else {});print('·',t[:60],'->',pl['linhas'] or pl['dupla'],flush=True);return pl,fotografa(pl,d,sem,ia,B,novas),d,sem
    # de 8 em 8, guardando a cada volta: se a máquina parar no meio, o que já ficou pronto não se perde
    for k0 in range(0,len(al),8):
        parte=al[k0:k0+8];novas.clear()
        with ThreadPoolExecutor(8) as ex:it=list(ex.map(faz,parte))
        for a,j,x in zip(parte,desenha(it),it):
            em=int(time.time()*1000);n=f'{a[0]}-{em}.jpg';v=M.get(a[0]);v and (D/v['arq']).unlink(missing_ok=True);(D/n).write_bytes(j);M[a[0]]={'arq':n,'em':em,'f':'video' if a[4] else 'short','foto':not x[1] or bool(x[1][0])}
        for k,im in novas:
            n=f'foto-{k}-{random.randrange(10**6)}.jpg';(D/n).write_bytes(imagem.jpg(im,1344,86));B.setdefault(k,[]).append(n)
            for v in B[k][:-3]:(D/v).unlink(missing_ok=True)
            B[k]=B[k][-3:]
        for i in sorted(M,key=lambda i:-M[i]['em'])[150:]:(D/M[i]['arq']).unlink(missing_ok=True);del M[i]
        (D/'index.json').write_text(json.dumps(ix,ensure_ascii=False,indent=1))
        if os.environ.get('GUARDA'):subprocess.run(['bash','-c',os.environ['GUARDA']],cwd=D,check=True)
if __name__=='__main__':
    if sys.argv[1]=='uma':uma(sys.argv[2])
    else:lote(sys.argv[2],[x for x in (sys.argv[3] if len(sys.argv)>3 else '').split(',') if x])
