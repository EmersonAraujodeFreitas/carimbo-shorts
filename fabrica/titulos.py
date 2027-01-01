"""Nenhum vídeo sai com título já usado no canal."""
import json,re,time,unicodedata
def base(t):
    'Ignora número, acento, pontuação e hashtag: "7 bandeiras" e "9 bandeiras" contam como iguais.'
    t=unicodedata.normalize('NFD',re.sub(r'#\S+','',str(t))).encode('ascii','ignore').decode().lower();return re.sub(r'[^a-z]+',' ',t).strip()
def cru(t):return re.sub(r'\W+',' ',re.sub(r'#\S+','',str(t)).lower()).strip()
def usados():
    import gerar as g,os
    b=f"https://raw.githubusercontent.com/{os.environ.get('GITHUB_REPOSITORY','EmersonAraujodeFreitas/carimbo-shorts')}/";r=[]
    for c,f in(('dados/canal.json',lambda j:[v['t'] for v in j.get('videos',[])]),('videos/fila.json',lambda j:[t for x in j for t in (x.get('pagina',{}).get('titulos') or [])[:1]])):
        try:r+=f(json.loads(g.baixa(b+c+f'?t={int(time.time()//60)}')))
        except Exception as e:print('  títulos já usados:',type(e).__name__)
    return r
def escolhe(pool,ja,conta=3):
    'Primeiro os que nunca saíram; se todos já saíram, ganha um número de série.'
    pool=[t.strip()[:95] for t in dict.fromkeys(pool) if t and t.strip()];bj=[base(t) for t in ja];cj={cru(t) for t in ja}
    novos=[t for t in pool if base(t) not in bj and cru(t) not in cj];r=novos[:conta]
    for t in sorted((t for t in pool if t not in r),key=lambda t:bj.count(base(t))):
        if len(r)>=conta:break
        k=2
        while cru(f'{t} Parte {k}') in cj|{cru(x) for x in r}:k+=1
        r.append(f'{t[:84]} | Parte {k}')
    return r
