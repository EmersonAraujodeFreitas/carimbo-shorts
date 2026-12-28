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
from kokoro_onnx import Kokoro
k=Kokoro(str(MOD/'kokoro-v1.0.onnx'),str(MOD/'voices-v1.0.bin'));t=.12;voz=[];falas=[];cenas=[]
for f in R['falas']:
    a,_=k.create(f.get('dito',f['texto']),voice=R.get('voz','pm_alex'),speed=f.get('vel',R.get('velocidade',1.12)),lang='pt-br')
    q=np.where(np.abs(a)>.012)[0];a=a[max(0,q[0]-400):q[-1]+1200];d=len(a)/SR
    ps=f['texto'].split();pes=[len(re.sub(r'\W','',p))+1.6+(2.6 if p[-1] in '.?!:' else 1.6 if p[-1]==',' else 0) for p in ps];s=sum(pes);c=t;pal=[]
    for p,w in zip(ps,pes):pal.append({'t':re.sub(r'[.,:;!]+$','',p),'ini':round(c,3)});c+=d*w/s
    if not cenas or cenas[-1]['id']!=f['cena']:
        if cenas:cenas[-1]['fim']=t-.06
        cenas.append({'id':f['cena'],'ini':0 if not cenas else t-.06,'tremor':f.get('tremor',0)})
    falas.append({'ini':t,'fim':t+d,'palavras':pal,'texto':f['texto']});voz.append((t,a));t+=d+f.get('pausa',.14)
dur=round(t+.15,2);cenas[-1]['fim']=dur
D={'falas':falas,'cenas':cenas,'dur':dur,'cores':R['cores'],'destaque':R.get('destaque'),'legendaY':R.get('legendaY')}
(P/'tempo.json').write_text(json.dumps(D,ensure_ascii=False,indent=1))
# ---- som: tudo sintetizado, sem direito de ninguém ----
N=int(dur*SR);v=np.zeros(N+SR)
for a0,a in voz:i=int(a0*SR);v[i:i+len(a)]+=a
v=v[:N];rng=np.random.default_rng(R.get('semente',7));m=np.zeros(N+SR*2);fx=np.zeros(N+SR*2)
def poe(b,s,em,vol):
    i=int(em*SR)
    if 0<=i<N:s=s[:len(b)-i];b[i:i+len(s)]+=s*vol
T=lambda d:np.arange(int(d*SR))/SR
def bumbo():q=T(.32);return np.sin(2*np.pi*(46*q+95*.05*(1-np.exp(-q/.05))))*np.exp(-q*9)
def chim(d=.05):q=T(d);s=rng.standard_normal(len(q));return np.diff(s,prepend=0)*np.exp(-q*70)
def nota(f,d,h=(1,.5,.25,.12)):q=T(d);return sum(g*np.sin(2*np.pi*f*(n+1)*q) for n,g in enumerate(h))*np.minimum(1,q*90)*np.exp(-q*4/d)
bpm=R.get('bpm',104);b=60/bpm;TOM=R.get('tons',[55,55,65.4,49]);ESC=R.get('melodia',[4,6,4.76,6,4,7.13,6,4.76])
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
SONS={'sopro':sopro,'baque':baque,'pop':pop,'sibilo':sibilo,'sino':sino}
poe(fx,baque(),0,.75)
for c in cenas[1:]:poe(fx,sopro(),c['ini']-.1,.42)
for e in R.get('efeitos',[]):
    c=next(c for c in cenas if c['id']==e['cena']);poe(fx,SONS[e['som']](),c['ini']+e['em'],e.get('vol',.5))
env=np.convolve(np.abs(v),np.ones(2400)/2400,'same');duck=1-.62*np.clip(env/.05,0,1);duck=np.convolve(duck,np.ones(3000)/3000,'same')
mus=m[:N]*duck*.30;mus[-int(.25*SR):]*=np.linspace(1,.4,int(.25*SR));mixd=v*1.15+mus+fx[:N]*.55;mixd=np.tanh(mixd*1.1)*.9
with wave.open(str(P/'som.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mixd*32000).astype('<i2').tobytes())
# ---- imagem ----
fonte=lambda n,fam,p:f"@font-face{{font-family:'{fam}';font-weight:{p};src:url(data:font/woff2;base64,{base64.b64encode((AQUI/'fontes'/n).read_bytes()).decode()})}}"
# Roteiro com "palco": as cenas vêm prontas do palcos.js e os desenhos, do acervo livre Fluent Emoji (MIT).
extra=''
if 'palco' in R:
    from figuras import figuras
    fs=figuras(json.dumps(R['palco'],ensure_ascii=False));extra=(AQUI/'palcos.js').read_text()+f"\nligaCenas({json.dumps(R['palco'],ensure_ascii=False)});window.pronto=carregaFig({json.dumps(fs,ensure_ascii=False)})"
extra=extra.replace('</','<\\/')
html=f"<meta charset=utf-8><style>{fonte('archivo-black.woff2','Archivo Black',400)}{fonte('archivo.woff2','Archivo','100 900')}</style><canvas id=c width=1080 height=1920></canvas><script>{(AQUI/'motor.js').read_text()}\n{extra or (P/'cenas.js').read_text()}\nD={json.dumps(D,ensure_ascii=False)}</script>"
(P/'palco.html').write_text(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    nav=p.chromium.launch();g=nav.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('file://'+str((P/'palco.html').resolve()));g.evaluate("Promise.all([window.pronto,document.fonts.load('96px \"Archivo Black\"'),document.fonts.load('700 40px Archivo')])")
    foto=lambda s,q=.9:base64.b64decode(g.evaluate("([s,q])=>{desenha(s);return document.getElementById('c').toDataURL('image/jpeg',q).split(',')[1]}",[s,q]))
    if '--quadros' in sys.argv:
        for s in sys.argv[sys.argv.index('--quadros')+1].split(','):(P/f'q_{float(s):05.1f}.jpg').write_bytes(foto(float(s)))
        print('dur',dur,[(c['id'],round(c['ini'],1)) for c in cenas],er);sys.exit()
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',str(P/'som.wav'),'-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-c:v','libx264','-preset','medium','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','-shortest',str(P/'video.mp4')],stdin=subprocess.PIPE)
    z=time.time()
    for i in range(int(dur*FPS)):ff.stdin.write(foto(i/FPS,.93))
    ff.stdin.close();ff.wait();(P/'capa.jpg').write_bytes(foto(R.get('capa',1.6)));print(f'{dur}s de vídeo em {time.time()-z:.0f}s',er)
    nav.close()
