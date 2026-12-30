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
    if tipo in('quiz',):
        todo=lim(tit+' '+nome);u=uni if uni in jogo.NOMES else next((k for k,n in jogo.NOMES.items() if lim(n) in todo),'gerais');n=re.search(r'\b(\d{1,3})\b(?! segundos)(?=.*(?:pergunta|bandeira|capita|emoji|\?|acerta|segundos))',re.sub(r'(?i)quiz \d+|com 4 alternativas|em \d+ segundos','',tit)) ;n=n and n[1];nm=jogo.NOMES[u].upper();g=re.search(r'em (\d+) segundos',s)
        if u in('bandeiras','capitais','emojis'):l=['ACERTA',f'{n} {nm}?'] if n else [nm,'VOCÊ ACERTA?']
        elif u=='gerais':l=[f'{n} PERGUNTAS','VOCÊ ACERTA?'] if n else ['SÓ PERGUNTAS','VOCÊ ACERTA?']
        else:l=[f'QUIZ: {nm}',f'ACERTA AS {n}?' if n else 'VOCÊ ACERTA?']
        return{'linhas':l,'selo':f'{g[1]} SEGUNDOS' if g else f'{n} PERGUNTAS' if n and u not in('bandeiras','capitais','gerais') else '4 ALTERNATIVAS','fotos':[cena('quiz-'+u,TEMA.get(u,TEMA['gerais']))],'emoji':'🤔' if u in('bandeiras','capitais') else (jogo.TEMAS.get(u) or('','🤔'))[1],'bandeiras':random.Random(sem).sample(['jp','ca','za','mx','kr','no','gr','tr','ar','se','in','jm','ke','np','pt'],3) if u=='bandeiras' else []}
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
    pl=plano(t,tp if tp in('quiz','corrida','escolha') else 'livre',os.environ.get('UNIVERSO',''),d,f['tema']['titulo'],ia,sem);fs=fotografa(pl,d,sem,ia,indice().get('banco',{}),[])
    if not fs[0] and not pl.get('dupla'):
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
            em=int(time.time()*1000);n=f'{a[0]}-{em}.jpg';v=M.get(a[0]);v and (D/v['arq']).unlink(missing_ok=True);(D/n).write_bytes(j);M[a[0]]={'arq':n,'em':em,'f':'video' if a[4] else 'short','foto':bool(x[1][0])}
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
