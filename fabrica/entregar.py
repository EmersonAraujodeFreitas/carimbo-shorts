#!/usr/bin/env python3
"""Uso: python3 fabrica/entregar.py PASTA  Manda o vídeo pronto para a fila do site (branch "videos", sem histórico, só os 8 últimos)."""
import os,sys,json,subprocess,tempfile,shutil,time,re,unicodedata
from pathlib import Path
from andamento import diz
diz(95,'entrega',['enviando o vídeo, a capa, o título e as hashtags'],ja=True)
P=Path(sys.argv[1]).resolve();RAIZ=Path(__file__).resolve().parent.parent
g=lambda *a,cwd=RAIZ,ok=True:subprocess.run(['git',*a],cwd=cwd,check=ok,capture_output=True,text=True).stdout.strip()
f=json.loads((P/'ficha.json').read_text());t=json.loads((P/'tempo.json').read_text())
for k in('titulos','descricao','hashtags','busca'):assert f['pagina'][k],k
assert len(f['pagina']['titulos'][0])<=100 and not re.search('[<>]',json.dumps(f['pagina'],ensure_ascii=False))
nome=re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFD',f['tema']['titulo']).encode('ascii','ignore').decode().lower()).strip('-')[:50];id=time.strftime('%Y%m%d-%H%M-' if len(sys.argv)>2 else '%Y%m%d-')+nome
def entrega():
    D=Path(tempfile.mkdtemp());url=g('remote','get-url','origin')
    tem=subprocess.run(['git','clone','-q','--depth','1','-b','videos',url,str(D)],capture_output=True).returncode==0
    base=g('rev-parse','HEAD',cwd=D) if tem else ''
    fila=json.loads((D/'fila.json').read_text()) if tem else []
    fila=[{'id':id,'em':int(time.time()*1000),'dur':t['dur'],'formato':'video' if json.loads((P/'roteiro.json').read_text()).get('larg') else 'short','pedido':os.environ.get('PEDIDO',''),'universo':os.environ.get('UNIVERSO',''),'video':id+'.mp4','capa':id+'.jpg',**({'mini':id+'-mini.jpg'} if (P/'mini.jpg').exists() else {}),**f}]+[x for x in fila if x['id']!=id]
    shutil.copy(P/'video.mp4',D/(id+'.mp4'));shutil.copy(P/'capa.jpg',D/(id+'.jpg'));(P/'mini.jpg').exists() and shutil.copy(P/'mini.jpg',D/(id+'-mini.jpg'))
    fila=[x for x in fila if (D/x['video']).exists()][:30];soma=0;fica=[]
    for x in fila:
        soma+=(D/x['video']).stat().st_size
        if len(fica)<8 or soma<600e6:fica.append(x)
    fila=fica
    usa={x[k] for x in fila for k in('video','capa','mini') if x.get(k)}
    for a in D.iterdir():
        if a.suffix in('.mp4','.jpg') and a.name not in usa and not a.name.startswith('novela-'):a.unlink()
    (D/'fila.json').write_text(json.dumps(fila,ensure_ascii=False,indent=1));
    if (P/'novela.json').exists():
        n=json.loads((P/'novela.json').read_text());N=D/'novelas.json';ns=json.loads(N.read_text()) if N.exists() else [];ns=[n]+[x for x in ns if x['id']!=n['id']]
        for x in ns[12:]:
            for a in D.glob(f"novela-{x['id']}-*.jpg"):a.unlink()
        N.write_text(json.dumps(ns[:12],ensure_ascii=False,indent=1))
        for a in P.glob(f"novela-{n['id']}-*.jpg"):shutil.copy(a,D/a.name)
    H=D/'historico.json';hist=json.loads(H.read_text()) if H.exists() else [x['tema']['titulo'] for x in fila[1:]];H.write_text(json.dumps(([f['tema']['titulo']]+hist)[:200],ensure_ascii=False));shutil.rmtree(D/'.git',ignore_errors=True)
    g('init','-q','-b','videos',cwd=D);g('add','-A',cwd=D);g('-c','user.name=Fabrica','-c','user.email=EmersonAraujodeFreitas@users.noreply.github.com','commit','-qm','Fila de vídeos',cwd=D);r=subprocess.run(['git','push','-q',f'--force-with-lease=videos:{base}',url,'videos'],cwd=D,capture_output=True,text=True)
    if r.returncode:raise RuntimeError(r.stderr[-200:])
    print('Entregue: '+id)
# dois vídeos podem terminar juntos: se outro chegou antes, junta com ele e tenta de novo
for v in range(8):
    try:entrega();break
    except RuntimeError as e:
        print('  outro vídeo entrou na fila antes, juntando:',e)
        if v==7:raise
        time.sleep(3+v*4+os.getpid()%5)
diz(100,'pronto',['pronto: '+f['pagina']['titulos'][0]],ja=True)
