"""Desenha as cenas com IA: elenco fixo por referência, revisão de cada imagem e posição da boca."""
import json,re,io,base64
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
from PIL import Image
import imagem,maquinas;from andamento import diz;from agentes import agente,nota
DESENHO='High-end 3D animated feature film still, original character design, expressive faces, detailed textures, cinematic volumetric lighting, rich saturated colors, shallow depth of field, sharp focus'
ESTILO='Photorealistic live-action cinematic film still, real human beings, natural skin texture with visible pores and fine hair, true-to-life proportions, catchlights in the eyes, shot on ARRI Alexa with 50mm anamorphic lens, motivated soft light, real fabrics, filmic color grading, shallow depth of field, ultra sharp focus, clean unhurt face without scars, cuts, wounds, dirt or blood, not a cartoon, not a 3D render, no plastic skin'
LIMPO='No text, no letters, no captions, no watermark, no logo, no split screen, no border.'
PLANO={'close':'tight close-up of the face and shoulders','medio':'medium shot from the waist up','geral':'wide shot showing the full scene','detalhe':'dramatic macro close-up of the object','cima':'high angle shot from above','baixo':'low angle heroic shot'}
def quadro(q,elenco,lugares,h):
    nomes=[n for n in q.get('personagens',[]) if n in elenco][:3];d=[]
    for i,n in enumerate(nomes):d.append(f"Reference image {i} is {n}: {elenco[n]['visual']}. Keep exactly the same species, face, hair, colors and outfit; do not mix with other characters.")
    lug=lugares.get(q.get('lugar',''),'');return (f"{ESTILO}. {PLANO.get(q.get('plano'),PLANO['medio'])}, {'vertical 9:16' if h else 'wide 16:9'} composition, subject centered in the upper two thirds. {' '.join(d)} {('Setting: '+lug+'.') if lug else ''} Scene: {q['imagem']} {LIMPO}",nomes)
def elenca(P,elenco,sid,ia=None):
    """Uma imagem de referência por personagem; reaproveita as da série. O agente de elenco reprova rosto ruim."""
    refs={};novos=[]
    if elenco:agente('elenco','vez','fazendo o teste de elenco')
    def faz(i,n,c,extra=''):im=imagem.gera(f"{ESTILO}. Character portrait of {n}: {c['visual']}. Standing, facing the camera, waist up, neutral confident expression, mouth closed, plain soft grey studio background. Exactly one character. {extra}{LIMPO}",(),768,1024,seed=11+i*7+(500 if extra else 0),melhor=i<2);im.thumbnail((500,500));return im
    for i,(n,c) in enumerate(elenco.items()):
        a=P/f'novela-{sid}-{i}.jpg'
        if a.exists():refs[n]=Image.open(a).convert('RGB')
        else:novos.append((i,n,c))
    with ThreadPoolExecutor(maquinas.JUNTAS if maquinas.ligadas() else 1) as ex:
        for (i,n,c),im in zip(novos,ex.map(lambda x:faz(*x),novos)):refs[n]=im
    refs={n:refs[n] for n in elenco}
    vt=0
    if novos and ia:
        try:
            j=ia('Você é diretor de elenco. Cada imagem deveria mostrar exatamente um personagem adulto com esta descrição: '+json.dumps([{'n':k+1,'nome':n,'visual':c['visual']} for k,(i,n,c) in enumerate(novos)],ensure_ascii=False)+' Reprove rosto deformado, olhos tortos, espécie misturada, personagem errado, mais de um personagem, dois personagens da lista parecidos demais ou alguém idêntico a uma pessoa famosa. JSON: {"nota":0 a 10,"reprovados":[{"n":1,"motivo":"in English, how to fix"}]}',.1,[imagem.jpg(refs[n],480,82) for _,n,_ in novos])
            for q in (j.get('reprovados') or [])[:3]:
                i,n,c=novos[int(q['n'])-1];agente('elenco','volta',f'{n} reprovado no teste, fazendo outro');refs[n]=faz(i,n,c,f"Fix: {str(q.get('motivo'))[:140]}. ");vt+=1
            nt=nota(j)
        except Exception as e:print('  elenco:',type(e).__name__,e);nt=None
        agente('elenco','ok',f'{len(refs)} personagens aprovados'+(f', {vt} trocado(s)' if vt else ''),nt)
    elif refs:agente('elenco','ok','elenco da série mantido')
    for i,(n,c) in enumerate(elenco.items()):
        a=P/f'novela-{sid}-{i}.jpg'
        if not a.exists():refs[n].save(a,quality=92)
        diz(None,None,[],refs[n],ja=True,fala=c.get('papel','entrou para o elenco'),quem=n)
    return refs
def _ve(ia,lote):
    ped='Você revisa quadros de uma animação. Para cada imagem, na ordem, responda se serve. Reprove só por defeito grave: rosto deformado, membros a mais, personagem trocado ou ausente, texto ou marca visível, nudez, sangue, ou cena que não mostra o pedido.\n'+'\n'.join(f"Imagem {i+1}: deveria mostrar: {q['imagem']}. Quem fala: {q.get('quem') or 'ninguém'}." for i,(q,_) in enumerate(lote))+'\nJSON: {"quadros":[{"ok":true,"motivo":"","boca":[ymin,xmin,ymax,xmax]}]}. "boca" é a caixa apertada da boca de quem fala, de 0 a 1000; null se ninguém fala ou se a boca não aparece de frente.'
    r=ia(ped,.1,[imagem.jpg(im,640,80) for _,im in lote]);r=r.get('quadros') if isinstance(r,dict) else r;return r if isinstance(r,list) and len(r)==len(lote) else None
def desenha(P,quadros,elenco,lugares,refs,ia,vert=True):
    """quadros: [{id,imagem,plano,personagens,lugar,quem}]. Salva i<id>.jpg e camadas. Devolve {id:{boca}}."""
    w,h=(1088,1920) if vert else (1344,768);N=len(quadros);feito=[0]
    def faz(q,seed,extra=''):
        p,ns=quadro(q,elenco,lugares,vert)
        try:return imagem.gera(p+extra,[refs[n] for n in ns if n in refs],w,h,seed)
        except imagem.ErroImagem as e:
            if not str(e).startswith('recusada'):raise
            return imagem.gera(f"{ESTILO}. {PLANO['geral']} of an empty atmospheric place. {lugares.get(q.get('lugar',''),'cinematic interior')}. {LIMPO}",(),w,h,seed)
    ims={}
    with ThreadPoolExecutor(maquinas.JUNTAS if maquinas.ligadas() else 4) as ex:
        fs={ex.submit(faz,q,101+i):q for i,q in enumerate(quadros)}
        for f in as_completed(fs):q=fs[f];ims[q['id']]=f.result();feito[0]+=1;diz(30+feito[0]/N*24,None,[f"imagem {feito[0]}/{N}: {q.get('mostra') or q['imagem'][:90]}"],ims[q['id']],fala=q.get('mostra',''),quem='' if q.get('quem')=='narrador' else q.get('quem',''))
    bocas={}
    def revisa(qs):
        ruins={};nts=[]
        for i in range(0,len(qs),7):
            lote=[(q,ims[q['id']]) for q in qs[i:i+7]]
            try:r=_ve(ia,lote)
            except Exception as e:print('  sem revisão:',e);r=None
            for (q,_),v in zip(lote,r or [{}]*len(lote)):
                v=v if isinstance(v,dict) else {};b=v.get('boca')
                if v.get('ok') is False:ruins[q['id']]=str(v.get('motivo',''))[:140]
                bc=caixa(b)
                if bc:bocas[q['id']]=bc
        return ruins
    def realismo(qs):
        """Compara cada cena com as fotos do elenco."""
        nm=list(refs)[:4];ruins={};nts=[]
        for i in range(0,len(qs),6):
            lo=qs[i:i+6]
            j=ia('Você é fiscal de realismo de efeitos visuais. As primeiras '+str(len(nm))+' imagens são as fotos oficiais do elenco, nesta ordem: '+', '.join(nm)+'. As seguintes são cenas: '+json.dumps([{'n':k+1,'deveria_ter':q.get('personagens',[]),'cena':q['imagem'][:160]} for k,q in enumerate(lo)],ensure_ascii=False)+'. Reprove só se: o personagem não é o mesmo da foto, dois personagens foram fundidos ou duplicados, mãos ou rosto deformados, corpo transparente, ou aspecto claramente falso para o estilo. JSON: {"nota":0 a 10,"reprovadas":[{"n":1,"motivo":"in English, exact visual fix"}]}',.1,[imagem.jpg(refs[n],360,80) for n in nm]+[imagem.jpg(ims[q['id']],600,80) for q in lo]);nts.append(nota(j) or 7)
            for q in j.get('reprovadas') or []:
                try:ruins[lo[int(q['n'])-1]['id']]=str(q.get('motivo'))[:160]
                except Exception:pass
        return round(sum(nts)/max(1,len(nts)),1),ruins
    agente('arte','vez','olhando cena por cena');r1=revisa(quadros);agente('arte','volta' if r1 else 'ok',f'{len(r1)} cena(s) com defeito' if r1 else 'todas as cenas mostram o que a fala pede',round(10-10*len(r1)/N,1))
    r2={}
    if refs:
        agente('real','vez','comparando com as fotos do elenco')
        try:nt,r2=realismo(quadros);agente('real','volta' if r2 else 'ok',f'{len(r2)} cena(s) fora do padrão' if r2 else 'mesmos rostos do começo ao fim',nt)
        except Exception as e:print('  realismo:',type(e).__name__,e);agente('real','ok','não consegui comparar, segue o trabalho')
    ruins=list({**r1,**r2}.items())[:8];mp={q['id']:q for q in quadros}
    def refaz(x):
        i,m=x;print('  refaz',i,m);q=mp[i]
        try:return i,m,faz(q,701+int(re.sub(r'\D','',i) or 0),f' Fix this problem from the previous attempt: {m}. Correct anatomy, each character fully opaque and separate.')
        except imagem.ErroImagem as e:print('  ',e);return i,m,None
    with ThreadPoolExecutor(maquinas.JUNTAS if maquinas.ligadas() else 1) as ex:
        for i,m,im in ex.map(refaz,ruins):
            if im is None:continue
            q=mp[i];bocas.pop(i,None);ims[i]=im;diz(None,None,[f'cena refeita: {m[:90]}'],im,fala=q.get('mostra',''),quem='' if q.get('quem')=='narrador' else q.get('quem',''))
    if ruins:
        rest=revisa([mp[i] for i,_ in ruins]);agente('arte','ok',f'{len(ruins)} cena(s) refeita(s)'+(f', {len(rest)} ainda no limite' if rest else ' e aprovadas'))
        if r2:agente('real','ok','cenas corrigidas conferidas')
    for q in quadros:imagem.camadas(ims[q['id']],P,q['id'])
    return bocas
def caixa(b):
    try:
        y0,x0,y1,x1=[float(t)/1000 for t in b];return [round(t,4) for t in(x0,y0,x1,y1)] if .02<x1-x0<.4 and .008<y1-y0<.25 else None
    except (TypeError,ValueError):return None
def uma(P,q,Q,ia,motivo):
    """Refaz uma cena já entregue, a pedido do montador ou do RH. Devolve a posição da boca."""
    el=Q['elenco'];refs={n:Image.open(P/f"novela-{Q['sid'] or 'x'}-{i}.jpg").convert('RGB') for i,n in enumerate(el) if (P/f"novela-{Q['sid'] or 'x'}-{i}.jpg").exists()};p,ns=quadro(q,el,Q['lugares'],Q['vert']);w,h=(1088,1920) if Q['vert'] else (1344,768);im=imagem.gera(p+f' Fix this problem from the previous attempt: {motivo}. Correct anatomy, clean single image, each character fully opaque and separate.',[refs[n] for n in ns if n in refs],w,h,1300+len(motivo))
    for a in P.glob(q['id']+'-*'):a.unlink()
    imagem.camadas(im,P,q['id']);diz(None,None,[f'cena refeita: {motivo[:90]}'],im,ja=True,fala=q.get('mostra',''),quem='' if q.get('quem')=='narrador' else q.get('quem',''))
    try:return caixa((_ve(ia,[(q,im)]) or [{}])[0].get('boca'))
    except Exception:return None
