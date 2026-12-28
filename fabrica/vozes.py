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
    """Acha as n-1 pausas que melhor dividem a gravação, pesando silêncio longo e duração esperada de cada fala."""
    if n==1:return [a]
    j=240;e=np.sqrt(np.convolve((a[:len(a)//j*j].reshape(-1,j)**2).mean(1),np.ones(3)/3,'same'));ix=np.where(e>max(.006,e.max()*.035))[0]
    if not len(ix):return None
    si=[];u=ix[0]
    for i in ix[1:]:
        if i-u>14:si.append((u,i,i-u))
        u=i
    if len(si)<n-1:return None
    fala=np.zeros(len(e)+1);fala[1:]=np.cumsum(e>max(.006,e.max()*.035));tot=fala[ix[-1]+1]-fala[ix[0]];pes=[p+1.2 for p in pal];ac=np.cumsum(pes)/sum(pes)
    M=len(si);C=np.full((n-1,M),1e9);D=np.zeros((n-1,M),int);feito=[(fala[s[0]+1]-fala[ix[0]])/tot for s in si]
    cus=lambda k,m:((feito[m]-ac[k])*n)**2*2.2-min(si[m][2],160)/55
    for m in range(M):C[0,m]=cus(0,m)
    for k in range(1,n-1):
        best,bi=1e9,0
        for m in range(k,M):
            if C[k-1,m-1]<best:best,bi=C[k-1,m-1],m-1
            C[k,m]=best+cus(k,m);D[k,m]=bi
    m=int(C[n-2].argmin());es=[m]
    for k in range(n-2,0,-1):m=D[k,m];es.append(int(m))
    cs=[si[m] for m in es[::-1]];pt=[ix[0]]+[c for s in cs for c in s[:2]]+[ix[-1]];r=[a[max(0,pt[2*i]*j-500):(pt[2*i+1]+1)*j+1300] for i in range(n)]
    rt=[len(x)/SR/(p+1) for x,p in zip(r,pal)];md=sorted(rt)[len(rt)//2];ruim=sum(not(.4*md<t<2.6*md) for t in rt)
    return r if ruim<=max(0,n//8) else None
def _kokoro(texto,tipo,vel):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro;from pathlib import Path;m=Path.home()/'.cache/kokoro';_k=Kokoro(str(m/'kokoro-v1.0.onnx'),str(m/'voices-v1.0.bin'))
    v,tom=KOK.get(tipo,KOK['narrador']);a,_=_k.create(texto,voice=v,speed=vel/tom,lang='pt-br');return a if tom==1 else np.interp(np.arange(0,len(a),tom),np.arange(len(a)),a).astype(np.float32)
def grava(falas,elenco,vel=1.12,reserva=False):
    """falas: [{texto,dito?,quem,emocao?}]; elenco: {quem:{tipo,voz,jeito?}}. Devolve uma gravação por fala, na ordem."""
    r=[None]*len(falas)
    for q,c in elenco.items():
        ix=[i for i,f in enumerate(falas) if f.get('quem','narrador')==q]
        if not ix:continue
        tx=[falas[i].get('dito') or falas[i]['texto'] for i in ix];g=None
        ped=f"Interprete em português do Brasil, com sotaque brasileiro natural, {c.get('jeito') or 'como narrador de vídeo curto, com energia, curiosidade e ritmo rápido'}. Atuação expressiva, sem exagerar no volume. São {len(ix)} falas separadas. Faça silêncio total de 2 segundos entre uma fala e a próxima. Não leia as indicações entre parênteses nem números de ordem.\n\n"+'\n\n'.join(f"({falas[i]['emocao']}) {t}" if falas[i].get('emocao') else t for i,t in zip(ix,tx))
        a=None if reserva else _fala(ped,c['voz'])
        if a is not None:
            g=separa(a,len(ix),[len(t.split()) for t in tx])
            if g is None:print('  pausas incertas em',q)
        for n,i in enumerate(ix):r[i]=g[n] if g else _kokoro(tx[n],c.get('tipo','narrador'),falas[i].get('vel',vel))
    for i,a in enumerate(r):
        s=np.where(np.abs(a)>.012)[0];a=a[max(0,s[0]-400):s[-1]+1200] if len(s) else a;r[i]=a*(.16/max(.02,float(np.sqrt((a**2).mean())))) if len(a) else a;r[i]=np.clip(r[i],-1,1)
    return r
