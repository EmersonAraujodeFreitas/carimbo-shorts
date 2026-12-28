"""Desenha as cenas com IA: elenco fixo por referência, revisão de cada imagem e posição da boca."""
import json,re,io,base64
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from PIL import Image
import imagem;from andamento import diz
ESTILO='High-end 3D animated feature film still, original character design, expressive faces, detailed textures, cinematic volumetric lighting, rich saturated colors, shallow depth of field, sharp focus'
LIMPO='No text, no letters, no captions, no watermark, no logo, no split screen, no border.'
PLANO={'close':'tight close-up of the face and shoulders','medio':'medium shot from the waist up','geral':'wide shot showing the full scene','detalhe':'dramatic macro close-up of the object','cima':'high angle shot from above','baixo':'low angle heroic shot'}
def quadro(q,elenco,lugares,h):
    nomes=[n for n in q.get('personagens',[]) if n in elenco][:3];d=[]
    for i,n in enumerate(nomes):d.append(f"Reference image {i} is {n}: {elenco[n]['visual']}. Keep exactly the same face, colors and outfit.")
    lug=lugares.get(q.get('lugar',''),'');return (f"{ESTILO}. {PLANO.get(q.get('plano'),PLANO['medio'])}, {'vertical 9:16' if h else 'wide 16:9'} composition, subject centered in the upper two thirds. {' '.join(d)} {('Setting: '+lug+'.') if lug else ''} Scene: {q['imagem']} {LIMPO}",nomes)
def elenca(P,elenco,sid):
    """Uma imagem de referência por personagem; reaproveita as da série."""
    refs={}
    for i,(n,c) in enumerate(elenco.items()):
        a=P/f'novela-{sid}-{i}.jpg'
        if a.exists():refs[n]=Image.open(a).convert('RGB');continue
        im=imagem.gera(f"{ESTILO}. Character portrait of {n}: {c['visual']}. Standing, facing the camera, waist up, neutral confident expression, mouth closed, plain soft grey studio background. {LIMPO}",(),768,1024,seed=11+i*7);im.thumbnail((500,500));im.save(a,quality=92);refs[n]=im;diz(None,None,[f'elenco: {n} ganhou rosto'],im,ja=True,fala=c.get('papel','entrou para o elenco'),quem=n)
    return refs
def _ve(ia,lote):
    ped='Você revisa quadros de uma animação. Para cada imagem, na ordem, responda se serve. Reprove só por defeito grave: rosto deformado, membros a mais, personagem trocado ou ausente, texto ou marca visível, nudez, sangue, ou cena que não mostra o pedido.\n'+'\n'.join(f"Imagem {i+1}: deveria mostrar: {q['imagem']}. Quem fala: {q.get('quem') or 'ninguém'}." for i,(q,_) in enumerate(lote))+'\nJSON: {"quadros":[{"ok":true,"motivo":"","boca":[ymin,xmin,ymax,xmax]}]}. "boca" é a caixa apertada da boca de quem fala, de 0 a 1000; null se ninguém fala ou se a boca não aparece de frente.'
    r=ia(ped,.1,[imagem.jpg(im,640,80) for _,im in lote]);r=r.get('quadros') if isinstance(r,dict) else r;return r if isinstance(r,list) and len(r)==len(lote) else None
def desenha(P,quadros,elenco,lugares,refs,ia,vert=True):
    """quadros: [{id,imagem,plano,personagens,lugar,quem}]. Salva i<id>.jpg e camadas. Devolve {id:{boca}}."""
    w,h=(768,1344) if vert else (1344,768);N=len(quadros);feito=[0]
    def faz(q,seed,extra=''):
        p,ns=quadro(q,elenco,lugares,vert)
        try:return imagem.gera(p+extra,[refs[n] for n in ns if n in refs],w,h,seed)
        except imagem.ErroImagem as e:
            if not str(e).startswith('recusada'):raise
            return imagem.gera(f"{ESTILO}. {PLANO['geral']} of an empty atmospheric place. {lugares.get(q.get('lugar',''),'cinematic interior')}. {LIMPO}",(),w,h,seed)
    ims={}
    with ThreadPoolExecutor(4) as ex:
        fs={ex.submit(faz,q,101+i):q for i,q in enumerate(quadros)}
        for f in as_completed(fs):q=fs[f];ims[q['id']]=f.result();feito[0]+=1;diz(30+feito[0]/N*24,None,[f"imagem {feito[0]}/{N}: {q.get('mostra') or q['imagem'][:90]}"],ims[q['id']],fala=q.get('mostra',''),quem='' if q.get('quem')=='narrador' else q.get('quem',''))
    bocas={}
    def revisa(qs):
        ruins=[]
        for i in range(0,len(qs),7):
            lote=[(q,ims[q['id']]) for q in qs[i:i+7]]
            try:r=_ve(ia,lote)
            except Exception as e:print('  sem revisão:',e);r=None
            for (q,_),v in zip(lote,r or [{}]*len(lote)):
                v=v if isinstance(v,dict) else {};b=v.get('boca')
                if v.get('ok') is False:ruins.append((q,str(v.get('motivo',''))[:120]))
                try:
                    y0,x0,y1,x1=[float(t)/1000 for t in b]
                    if .02<x1-x0<.4 and .008<y1-y0<.25:bocas[q['id']]=[round(t,4) for t in(x0,y0,x1,y1)]
                except (TypeError,ValueError):pass
        return ruins
    ruins=revisa(quadros)[:6];diz(56,None,[f'revisão: {len(ruins)} imagem(ns) para refazer' if ruins else 'revisão: todas as imagens aprovadas'],ja=True)
    for q,m in ruins:
        print('  refaz',q['id'],m);bocas.pop(q['id'],None)
        try:ims[q['id']]=faz(q,701+int(re.sub(r'\D','',q['id']) or 0),' Correct anatomy, single clean image.')
        except imagem.ErroImagem as e:print('  ',e)
    if ruins:revisa([q for q,_ in ruins])
    for q in quadros:imagem.camadas(ims[q['id']],P,q['id'])
    return bocas
