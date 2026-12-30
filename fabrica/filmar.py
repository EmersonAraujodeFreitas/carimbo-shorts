#!/usr/bin/env python3
"""Uso: python3 fabrica/filmar.py PASTA  (a pasta tem roteiro.json e cenas.js). Gera PASTA/video.mp4 e PASTA/capa.jpg.
   --quadros 1.5,8,20  tira só fotos desses segundos, para conferir o desenho."""
import sys,json,re,subprocess,base64,wave,time
from pathlib import Path
import numpy as np
AQUI=Path(__file__).parent;P=Path(sys.argv[1]);R=json.loads((P/'roteiro.json').read_text());SR=24000;FPS=30
MOD=Path.home()/'.cache/kokoro';MOD.mkdir(parents=True,exist_ok=True)
for f in('kokoro-v1.0.onnx','voices-v1.0.bin'):
    if not(MOD/f).exists() or (MOD/f).stat().st_size<1e7:subprocess.run(['curl','-fsSL','-o',str(MOD/f),'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+f],check=True)
# ---- voz ----
import vozes
from andamento import diz
ENS='--ensaio' in sys.argv
if '--quadros' not in sys.argv:diz(58 if ENS else 67,'revisao' if ENS else 'video',['gravando as vozes'] if ENS and not (P/'vozes.npz').exists() else [],ja=True)
if R.get('elenco'):
    if (P/'vozes.npz').exists():GR=list(np.load(P/'vozes.npz').values())
    else:GR=vozes.grava(R['falas'],R['elenco'],R.get('velocidade',1.12),R.get('vozreserva',False));np.savez(P/'vozes.npz',*GR)
else:
    from kokoro_onnx import Kokoro
    k=Kokoro(str(MOD/'kokoro-v1.0.onnx'),str(MOD/'voices-v1.0.bin'))
t=.12;voz=[];falas=[];cenas=[]
for nf,f in enumerate(R['falas']):
    a=GR[nf] if R.get('elenco') else k.create(f.get('dito',f['texto']),voice=R.get('voz','pm_alex'),speed=f.get('vel',R.get('velocidade',1.12)),lang='pt-br')[0]
    q=np.where(np.abs(a)>.012)[0];a=a[max(0,q[0]-400):q[-1]+1200];d=len(a)/SR
    ps=f['texto'].split();pes=[len(re.sub(r'\W','',p))+1.6+(2.6 if p[-1] in '.?!:' else 1.6 if p[-1]==',' else 0) for p in ps];s=sum(pes);c=t;pal=[]
    for p,w in zip(ps,pes):pal.append({'t':re.sub(r'[.,:;!]+$','',p),'ini':round(c,3)});c+=d*w/s
    if not cenas or cenas[-1]['id']!=f['cena']:
        if cenas:cenas[-1]['fim']=t-.06
        cenas.append({'id':f['cena'],'ini':0 if not cenas else t-.06,'tremor':f.get('tremor',0)})
    falas.append({'ini':t,'fim':t+d,'palavras':pal,'texto':f['texto'],**({'quem':f['quem']} if f.get('quem') else {})});voz.append((t,a));t+=d+f.get('pausa',.14)
dur=round(t+.15,2);cenas[-1]['fim']=dur
D={'falas':falas,'cenas':cenas,'dur':dur,'cores':R['cores'],'destaque':R.get('destaque'),'legendaY':R.get('legendaY'),'corte':R.get('corte',False),'selo':R.get('selo',''),'semLegenda':R.get('semLegenda',[]),'convite':R.get('convite')}
VJ=P/'vivo/clipes.json';VI=json.loads(VJ.read_text()) if VJ.exists() and not ENS else {}
for c in cenas:
    if c['id'] in VI:c['vivo']=VI[c['id']]['n'];R['palco'][c['id']]['vivo']=True
if VI:FPS=24
LA,AL=R.get('larg',1080),R.get('alt',1920)
(P/'tempo.json').write_text(json.dumps(D,ensure_ascii=False,indent=1))
# ---- som: tudo sintetizado, sem direito de ninguém ----
N=int(dur*SR);v=np.zeros(N+SR)
for a0,a in voz:i=int(a0*SR);v[i:i+len(a)]+=a
v=v[:N];
with wave.open(str(P/'voz.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(v,-1,1)*32000).astype('<i2').tobytes())
D['env']=[round(float(x),2) for x in np.clip(np.sqrt((v[:N//800*800].reshape(-1,800)**2).mean(1))/.2,0,1)];rng=np.random.default_rng(R.get('semente',7));m=np.zeros(N+SR*2);fx=np.zeros(N+SR*2)
def poe(b,s,em,vol):
    i=int(em*SR)
    if 0<=i<N:s=s[:len(b)-i];b[i:i+len(s)]+=s*vol
T=lambda d:np.arange(int(d*SR))/SR
def bumbo():q=T(.32);return np.sin(2*np.pi*(46*q+95*.05*(1-np.exp(-q/.05))))*np.exp(-q*9)
def chim(d=.05):q=T(d);s=rng.standard_normal(len(q));return np.diff(s,prepend=0)*np.exp(-q*70)
def nota(f,d,h=(1,.5,.25,.12)):q=T(d);return sum(g*np.sin(2*np.pi*f*(n+1)*q) for n,g in enumerate(h))*np.minimum(1,q*90)*np.exp(-q*4/d)
def drama():
    q=np.arange(N+SR*2)/SR;ac=R.get('acordes',[[57,60,64],[53,57,60],[50,53,57],[52,56,59]]);hz=lambda n:440*2**((n-69)/12);L=3.2;o=np.zeros(N+SR*2)
    for i in range(int(dur/L)+1):
        c=ac[i%4];T0=T(L+.8);en=np.minimum(1,T0/.7)*np.clip((L+.8-T0)/.8,0,1);pad=sum(np.sin(2*np.pi*hz(n)*(1+d)*T0+d*900)/(h) *np.sin(2*np.pi*.2*T0+n)**0 for n in c for d in(-.003,.003) for h in(1,))+.35*sum(np.sin(4*np.pi*hz(n)*T0*(1.002)) for n in c)
        poe(o,pad*en,i*L,.07);poe(o,np.sin(2*np.pi*hz(c[0]-24)*T0)*en,i*L,.22)
        for j,n in enumerate([c[0]+12,c[1]+12,c[2]+12,c[1]+12,c[2]+12,c[0]+24,c[2]+12,c[1]+12]):poe(o,nota(hz(n),1.1,(1,.35,.14,.06)),i*L+j*L/8,.1)
        for j in(0,.32):poe(o,bumbo(),i*L+j,.3)
    return o
bpm=R.get('bpm',104);b=60/bpm;TOM=R.get('tons',[55,55,65.4,49]);ESC=R.get('melodia',[4,6,4.76,6,4,7.13,6,4.76])
if R.get('trilha')=='drama':m+=drama()
else:
  for i in range(int(dur/b*2)+1):
      x=i*b/2;r=TOM[(i//8)%len(TOM)]
      if i%8 in(0,3,6):poe(m,bumbo(),x,.8)
      if i%2:poe(m,chim(),x,.16)
      if i%8==4:poe(m,chim(.16),x,.34)
      if i%4!=3:poe(m,nota(r,.26),x,.34)
      poe(m,nota(r*ESC[i%8],.22,(1,.2,.1)),x,.09)
def sopro(d=.42):q=T(d);s=np.cumsum(rng.standard_normal(len(q)));s-=np.convolve(s,np.ones(60)/60,'same');return s/np.abs(s).max()*np.sin(np.pi*q/d)**2
def baque():q=T(.9);return np.sin(2*np.pi*(38*q+120*.06*(1-np.exp(-q/.06))))*np.exp(-q*4.5)
def pop():q=T(.09);return np.sin(2*np.pi*(420+2600*q)*q)*np.exp(-q*38)
def sibilo():q=T(.7);s=np.diff(rng.standard_normal(len(q)),n=2,prepend=[0,0]);return s/np.abs(s).max()*np.minimum(1,q*12)*np.exp(-q*3.4)
def sino():return nota(1320,.7,(1,.4,.3))
def tcham():q=T(1.5);return sum(np.sign(np.sin(2*np.pi*f*q))*.16+np.sin(2*np.pi*f*q)*.4 for f in(110,130.8,164.8,220,329.6))*np.minimum(1,q*160)*np.exp(-q*3)+baque_(1.5)
def baque_(d):q=T(d);return np.sin(2*np.pi*(38*q+120*.06*(1-np.exp(-q/.06))))*np.exp(-q*4.5)
def coracao():return np.concatenate([bumbo()[:4800],bumbo()])
def tique():q=T(.07);return np.sin(2*np.pi*1500*q)*np.exp(-q*70)+.5*np.sin(2*np.pi*750*q)*np.exp(-q*50)
def acerto():
    o=np.zeros(int(.9*SR))
    for n,f in enumerate((784,988,1319)):a=nota(f,.6,(1,.4,.2));i=int(n*.075*SR);o[i:i+len(a)]+=a[:len(o)-i]*.7
    return o
SONS={'tique':tique,'acerto':acerto,'tcham':tcham,'coracao':coracao,'sopro':sopro,'baque':baque,'pop':pop,'sibilo':sibilo,'sino':sino}
poe(fx,baque(),0,.75)
for c in cenas[1:]:poe(fx,sopro(),c['ini']-.1,.16 if R.get('corte') else .42)
for e in R.get('efeitos',[]):
    c=next(c for c in cenas if c['id']==e['cena']);fs=[f for f in falas if c['ini']-.01<=f['ini']<c['fim']];b0=fs[e['fala']]['ini'] if 'fala' in e and e['fala']<len(fs) else fs[e['fim']]['fim'] if 'fim' in e and e['fim']<len(fs) else c['ini'];poe(fx,SONS[e['som']](),b0+e['em'],e.get('vol',.5))
env=np.convolve(np.abs(v),np.ones(2400)/2400,'same');duck=1-.62*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(3000)/3000,'same')
mus=m[:N]*duck*(.62 if R.get('trilha')=='drama' else R.get('volume',.30));mus[-int(.25*SR):]*=np.linspace(1,.4,int(.25*SR));mixd=v*1.15+mus+fx[:N]*.55;mixd=np.tanh(mixd*1.1)*.9
with wave.open(str(P/'som.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mixd*32000).astype('<i2').tobytes())
# ---- imagem ----
fonte=lambda n,fam,p:f"@font-face{{font-family:'{fam}';font-weight:{p};src:url(data:font/woff2;base64,{base64.b64encode((AQUI/'fontes'/n).read_bytes()).decode()})}}"
# Roteiro com "palco": as cenas vêm prontas do palcos.js e os desenhos, do acervo livre Fluent Emoji (MIT).
extra=''
if 'palco' in R:
    from figuras import figuras
    fs=figuras(json.dumps(R['palco'],ensure_ascii=False));extra=(AQUI/'palcos.js').read_text()+f"\nligaCenas({json.dumps(R['palco'],ensure_ascii=False)});window.pronto=carregaFig({json.dumps(fs,ensure_ascii=False)})"
    FO={}
    for a in sorted(P.glob('i*.*')):
        if a.suffix in('.jpg','.webp'):FO[a.stem]=f"data:image/{'webp' if a.suffix=='.webp' else 'jpeg'};base64,"+base64.b64encode(a.read_bytes()).decode()
    if FO:extra+=f";window.pronto=Promise.all([window.pronto,carregaFotos({json.dumps(FO)})])"
extra=extra.replace('</','<\\/')
html=f"<meta charset=utf-8><style>{fonte('archivo-black.woff2','Archivo Black',400)}{fonte('archivo.woff2','Archivo','100 900')}</style><canvas id=c width={LA} height={AL}></canvas><script>window.FW={LA};window.FH={AL};</script><script>{(AQUI/'motor.js').read_text()}\n{extra or (P/'cenas.js').read_text()}\nD={json.dumps(D,ensure_ascii=False)}</script>"
(P/'palco.html').write_text(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    nav=p.chromium.launch();g=nav.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));
    if VI:g.route('http://tomada.local/**',lambda r:r.fulfill(body=(P/'vivo'/r.request.url.split('.local/')[1]).read_bytes(),content_type='image/jpeg',headers={'Access-Control-Allow-Origin':'*'}))
    g.goto('file://'+str((P/'palco.html').resolve()));g.evaluate("Promise.all([window.pronto,document.fonts.load('96px \"Archivo Black\"'),document.fonts.load('700 40px Archivo')])")
    g.evaluate("window.VIVO=null;let _u='';window.poe=async s=>{const c=[...D.cenas].reverse().find(c=>s>=c.ini-1e-4)||D.cenas[0];if(!c.vivo){VIVO=null;_u='';return}const u='http://tomada.local/'+c.id+'/'+String(Math.min(c.vivo,Math.floor((s-c.ini)*24+.01)+1)).padStart(4,'0')+'.jpg';if(u==_u)return;const b=await(await fetch(u)).blob();VIVO?.close?.();VIVO=await createImageBitmap(b);_u=u}")
    foto=lambda s,q=.9:base64.b64decode(g.evaluate("async([s,q])=>{await poe(s);desenha(s);return document.getElementById('c').toDataURL('image/jpeg',q).split(',')[1]}",[s,q]))
    if '--quadros' in sys.argv:
        for s in sys.argv[sys.argv.index('--quadros')+1].split(','):(P/f'q_{float(s):05.1f}.jpg').write_bytes(foto(float(s)))
        print('dur',dur,[(c['id'],round(c['ini'],1)) for c in cenas],er);sys.exit()
    if ENS:
        for c in cenas:(P/f"e_{c['id']}.jpg").write_bytes(foto(c['ini']+(c['fim']-c['ini'])*.62,.85))
        print('ensaio',len(cenas),er);nav.close();sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',str(P/'som.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:v','libx264','-preset','medium',*(['-crf','23','-maxrate',f'{int(min(2500,88e6*8/dur/1000-100))}k','-bufsize','6M'] if R.get('leve') else ['-crf','20']),'-pix_fmt','yuv420p','-c:a','aac','-b:a','96k' if R.get('leve') else '160k','-movflags','+faststart','-shortest',str(P/'video.mp4')],stdin=subprocess.PIPE)
    z=time.time()
# trailer: um pedacinho de cada uma das primeiras cenas, pequeno e com som, para o site mostrar antes do fim
    try:
        TR=[(c['ini']+.15,min(2.2,c['fim']-c['ini']-.2)) for c in cenas[:3]+cenas[-1:]];sm=wave.open(str(P/'som.wav'));raw=np.frombuffer(sm.readframes(sm.getnframes()),'<i2');wt=wave.open(str(P/'t.wav'),'wb');wt.setnchannels(1);wt.setsampwidth(2);wt.setframerate(SR);wt.writeframes(b''.join(raw[int(a*SR):int((a+d)*SR)].tobytes() for a,d in TR));wt.close()
        g.evaluate("window.mini=document.createElement('canvas');mini.width=W/3;mini.height=H/3")
        tf=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','15','-c:v','mjpeg','-i','-','-i',str(P/'t.wav'),'-c:v','libx264','-preset','veryfast','-crf','26','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart','-shortest',str(P/'trailer.mp4')],stdin=subprocess.PIPE)
        for a,d in TR:
            for i in range(int(d*15)):tf.stdin.write(base64.b64decode(g.evaluate("async s=>{await poe(s);desenha(s);mini.getContext('2d').drawImage(document.getElementById('c'),0,0,mini.width,mini.height);return mini.toDataURL('image/jpeg',.85).split(',')[1]}",a+i/15)))
        tf.stdin.close();tf.wait();diz(69,None,['trailer pronto: dê uma olhada na prévia'],ja=True,clipe=P/'trailer.mp4')
    except Exception as e:print('  sem trailer:',type(e).__name__,e)
    TQ=int(dur*FPS);diz(70,None,['animando quadro a quadro'],ja=True)
    for i in range(TQ):
        ff.stdin.write(foto(i/FPS,.93))
        if i%90==89:diz(70+i/TQ*24,None,[f'quadro {i+1} de {TQ}'])
    ff.stdin.close();ff.wait();(P/'capa.jpg').write_bytes(foto(next((c['ini'] for c in cenas if c['id']==R['capa']['cena']),0)+R['capa']['em'] if isinstance(R.get('capa'),dict) else R.get('capa',1.6)));print(f'{dur}s de vídeo em {time.time()-z:.0f}s',er)
    nav.close()
