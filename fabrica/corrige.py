#!/usr/bin/env python3
"""Uso: corrige.py PASTA  Refaz um vídeo pronto com as falas corrigidas no site. Reaproveita as imagens: não gasta cota."""
import os,sys,json,re,io,zipfile,urllib.request
from pathlib import Path
from andamento import diz
RAW=os.environ.get('OBRAS') or f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY','EmersonAraujodeFreitas/carimbo-shorts')}/videos/"
def baixa(n):
    with urllib.request.urlopen(urllib.request.Request(RAW+n,headers={'User-Agent':'carimbo'}),timeout=60) as r:return r.read()
def aplica(R,novas):
    """novas: textos na ordem das falas. Vazio tira a fala. Devolve quantas mudaram."""
    if len(novas)!=len(R['falas']):raise SystemExit('As falas mandadas não são deste vídeo.')
    fica=[];mud=0
    for f,t in zip(R['falas'],novas):
        t=re.sub(r'\s+',' ',re.sub(r'[<>{}]','',str(t))).strip()[:220]
        if t!=f['texto']:
            mud+=1;f['texto']=t;f.pop('dito',None);p=R.get('palco',{}).get(f['cena'],{})
            # número na tela que não é mais dito sai junto
            if p.get('num') and not re.search(r'(?<!\d)'+re.escape(str(int(p['num']['valor'])))+r'(?!\d)',re.sub(r'(?<=\d)\.(?=\d{3})','',t)):p.pop('num')
        if t:fica.append(f)
    if len(fica)<int(os.environ.get("MINIMO","3")):raise SystemExit('Deixe pelo menos 3 falas.')
    R['falas']=fica;tem={f['cena'] for f in fica};R['efeitos']=[e for e in R.get('efeitos',[]) if e['cena'] in tem and 'fala' not in e and 'fim' not in e];R['palco']={k:v for k,v in R.get('palco',{}).items() if k in tem}
    if isinstance(R.get('capa'),dict) and R['capa'].get('cena') not in tem:R['capa']=1.3
    return mud
def main(P):
    id=os.environ['CORRIGE'];P=Path(P);P.mkdir(parents=True,exist_ok=True)
    if not re.fullmatch(r'[a-z0-9-]{5,90}',id):raise SystemExit('código inválido')
    diz(20,'roteiro',['abrindo o vídeo para corrigir as falas'],ja=True)
    with zipfile.ZipFile(io.BytesIO(baixa(id+'-obra.zip'))) as z:
        for n in z.namelist():
            if re.fullmatch(r'[\w.-]+',n) and '..' not in n:(P/n).write_bytes(z.read(n))
    R=json.loads((P/'roteiro.json').read_text());n=aplica(R,json.loads(os.environ['FALAS']));(P/'roteiro.json').write_text(json.dumps(R,ensure_ascii=False,indent=1))
    F=json.loads((P/'ficha.json').read_text());F.pop('rh',None);F['corrigido']=id;(P/'ficha.json').write_text(json.dumps(F,ensure_ascii=False,indent=1))
    try:(P/'mini.jpg').write_bytes(baixa(id+'-mini.jpg'))
    except Exception as e:print('sem miniatura guardada:',type(e).__name__)
    (P/'etapa.txt').write_text('4');diz(55,'revisao',[f'{n} falas corrigidas, regravando a voz'],ja=True)
if __name__=='__main__':main(sys.argv[1])
