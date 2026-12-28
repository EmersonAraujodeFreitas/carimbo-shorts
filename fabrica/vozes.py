"""Vozes: interpretação do Gemini (grátis, poucas por dia) e, se faltar, Kokoro com tom ajustado. Tudo em 24 kHz mono."""
import os,re,json,base64,urllib.request,urllib.error
import numpy as np
SR=24000
CASA={'mulher jovem':['Leda','Aoede','Zephyr'],'mulher madura':['Gacrux','Sulafat','Kore'],'homem jovem':['Puck','Achird','Fenrir'],'homem maduro':['Orus','Iapetus','Alnilam'],'homem grave':['Algenib','Charon','Enceladus'],'narrador':['Sadaltager','Charon','Rasalgethi']}
KOK={'mulher jovem':('pf_dora',1.13),'mulher madura':('pf_dora',.94),'homem jovem':('pm_alex',1.09),'homem maduro':('pm_santa',1.0),'homem grave':('pm_santa',.9),'narrador':('pm_alex',1.0)}
G='https://generativelanguage.googleapis.com/v1beta/';_mod=None;_k=None
def distribui(tipos):
    us,r=set(),[]
    for t in tipos:
        v=next((x for x in CASA.get(t,CASA['narrador']) if x not in us),CASA.get(t,CASA['narrador'])[0]);us.add(v);r.append(v)
    return r
def _fala(texto,voz):
    global _mod
    k=os.environ.get('GEMINI_API_KEY','').strip().strip('"\'')
    if not k:return None
    H={'x-goog-api-key':k,'Content-Type':'application/json'}
    def P(u,d=None):
        with urllib.request.urlopen(urllib.request.Request(u,data=d,headers=H),timeout=180) as r:return json.loads(r.read())
    try:
        if _mod is None:
            t=[m['name'].split('/')[-1] for m in P(G+'models?pageSize=1000')['models']];_mod=sorted([m for m in t if 'tts' in m and 'pro' not in m],reverse=True)
    except Exception as e:print('  vozes:',type(e).__name__);_mod=[]
    for m in list(_mod):
        try:
            j=P(G+f'models/{m}:generateContent',json.dumps({'contents':[{'role':'user','parts':[{'text':texto}]}],'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':voz}}}}}).encode())
            q=next(p['inlineData'] for p in j['candidates'][0]['content']['parts'] if 'inlineData' in p);sr=int((re.search(r'rate=(\d+)',q.get('mimeType','')) or [0,SR])[1]);b=base64.b64decode(q['data']);b=b[44:] if b[:4]==b'RIFF' else b
            a=np.frombuffer(b[:len(b)//2*2],'<i2').astype(np.float32)/32768;print('  voz:',m,voz);return a if sr==SR else np.interp(np.arange(0,len(a),sr/SR),np.arange(len(a)),a).astype(np.float32)
        except urllib.error.HTTPError as e:
            print('  voz',m,e.code)
            if e.code in(400,403,404,429):_mod.remove(m)
        except Exception as e:print('  voz',m,type(e).__name__)
    return None
def separa(a,n,pal):
    """Corta a gravação nas pausas longas. Só aceita se cada pedaço tiver a duração esperada para o texto."""
    j=240;e=np.sqrt(np.convolve(a[:len(a)//j*j].reshape(-1,j).__pow__(2).mean(1),np.ones(3)/3,'same'));q=e>max(.006,e.max()*.035);ix=np.where(q)[0]
    if not len(ix):return None
    si=[];u=ix[0]
    for i in ix[1:]:
        if i-u>12:si.append((i-u,u,i))
        u=i
    if len(si)<n-1:return None
    cs=sorted(sorted(si,reverse=True)[:n-1],key=lambda s:s[1]);pt=[ix[0]]+[c for s in cs for c in(s[1],s[2])]+[ix[-1]];r=[a[max(0,pt[2*i]*j-500):(pt[2*i+1]+1)*j+1300] for i in range(n)]
    if n>1 and min(c[0] for c in cs)<38:return None
    rt=[len(x)/SR/(p+1) for x,p in zip(r,pal)];md=sorted(rt)[len(rt)//2]
    return r if all(.42*md<t<2.4*md and .1<t<1.3 for t in rt) else None
def _kokoro(texto,tipo,vel):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro;from pathlib import Path;m=Path.home()/'.cache/kokoro';_k=Kokoro(str(m/'kokoro-v1.0.onnx'),str(m/'voices-v1.0.bin'))
    v,tom=KOK.get(tipo,KOK['narrador']);a,_=_k.create(texto,voice=v,speed=vel/tom,lang='pt-br');return a if tom==1 else np.interp(np.arange(0,len(a),tom),np.arange(len(a)),a).astype(np.float32)
def grava(falas,elenco,vel=1.12):
    """falas: [{texto,dito?,quem,emocao?}]; elenco: {quem:{tipo,voz,jeito?}}. Devolve uma gravação por fala, na ordem."""
    r=[None]*len(falas)
    for q,c in elenco.items():
        ix=[i for i,f in enumerate(falas) if f.get('quem','narrador')==q]
        if not ix:continue
        tx=[falas[i].get('dito') or falas[i]['texto'] for i in ix];g=None
        ped=f"Interprete em português do Brasil, com sotaque brasileiro natural, {c.get('jeito') or 'como narrador de vídeo curto, com energia, curiosidade e ritmo rápido'}. Atuação expressiva, sem exagerar no volume. São {len(ix)} falas separadas. Faça silêncio total de 2 segundos entre uma fala e a próxima. Não leia as indicações entre parênteses nem números de ordem.\n\n"+'\n\n'.join(f"({falas[i]['emocao']}) {t}" if falas[i].get('emocao') else t for i,t in zip(ix,tx))
        a=_fala(ped,c['voz'])
        if a is not None:
            g=separa(a,len(ix),[len(t.split()) for t in tx])
            if g is None:print('  pausas incertas em',q)
        for n,i in enumerate(ix):r[i]=g[n] if g else _kokoro(tx[n],c.get('tipo','narrador'),falas[i].get('vel',vel))
    for i,a in enumerate(r):
        s=np.where(np.abs(a)>.012)[0];a=a[max(0,s[0]-400):s[-1]+1200] if len(s) else a;r[i]=a*(.16/max(.02,float(np.sqrt((a**2).mean())))) if len(a) else a;r[i]=np.clip(r[i],-1,1)
    return r
