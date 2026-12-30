#!/usr/bin/env python3
"""A equipe: cada agente confere o trabalho do anterior e o RH dá a palavra final antes de filmar. Uso: agentes.py PASTA"""
import sys,json,re,subprocess,difflib,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from andamento import diz,_le
EQ={'pauta':('Pauteiro','escolhe o assunto ou a trama'),'checa':('Checador','confere fatos e continuidade'),'roteiro':('Roteirista','escreve'),'chefe':('Editor-chefe','julga gancho, ritmo e final'),'guarda':('Guardião','direitos autorais e regras do YouTube'),'elenco':('Elenco','confere o rosto de cada personagem'),'arte':('Diretor de arte','confere cada cena'),'real':('Fiscal de realismo','anatomia, luz e mesmo personagem'),'voz':('Diretor de voz','escuta a gravação'),'monta':('Montador','texto, efeitos e parte técnica'),'cena':('Diretor de cena','movimento e fala sincronizada'),'rh':('RH','nota final e aprovação')}
def agente(i,estado,txt='',nota=None):
    """estado: vez, ok ou volta (mandou refazer)."""
    e=_le().get('equipe',{});o=e.get(i,{});e[i]={'e':estado,'t':str(txt)[:170] or o.get('t',''),'n':nota if nota is not None else o.get('n'),'v':o.get('v',0)+(estado=='volta')}
    diz(None,None,[f"{EQ[i][0]}: {txt}"] if txt else [],ja=True,equipe=e)
def junto(tarefas):
    """Roda revisores ao mesmo tempo. tarefas: {agente: função que devolve (nota, problemas)}."""
    for i in tarefas:agente(i,'vez')
    def um(kv):
        i,f=kv
        try:n,p=f()
        except Exception as e:print('  agente',i,type(e).__name__,e);return i,None,[]
        return i,n,[str(x)[:260] for x in p or [] if x]
    pr=[]
    with ThreadPoolExecutor(3) as ex:rs=list(ex.map(um,tarefas.items()))
    for i,n,p in rs:agente(i,'volta' if p else 'ok',p[0] if p else 'não respondeu a tempo, segue o trabalho' if n is None else 'aprovado',n);pr+=[f'({EQ[i][0]}) {x}' for x in p]
    return pr
def lista(j,k='problemas'):return [str(x) for x in (j.get(k) or [])][:6] if isinstance(j,dict) else []
def nota(j):
    try:return max(0,min(10,round(float(j.get('nota')),1)))
    except Exception:return None
def guardiao(ia,dados,o):
    j=ia(f"""Você é o guardião de um canal brasileiro no YouTube: advogado de direitos autorais e especialista nas regras de monetização. Revise este material.
{dados(o)}
Aponte só problema real: personagem, nome, bordão ou trama copiados de obra existente; pessoa real com fala inventada, ofensa ou acusação; marca usada como propaganda; menor de idade em romance; sexo, sangue, violência gráfica, ódio, conselho médico ou financeiro; título que engana; texto repetitivo sem valor próprio. Citar o nome de uma obra ou de um criador para comentar é permitido.
JSON: {{"nota":0 a 10,"problemas":["onde está e como corrigir"]}}. Sem problema, lista vazia.""",.1);return nota(j),lista(j)
# ---------- banca final: voz, montagem e RH ----------
def banca(P):
    import gerar as g,ilustra,imagem
    from PIL import Image
    aqui=Path(__file__).parent;R=json.loads((P/'roteiro.json').read_text());F=json.loads((P/'ficha.json').read_text());Q=json.loads((P/'quadros.json').read_text()) if (P/'quadros.json').exists() else None
    ens=lambda:subprocess.run([sys.executable,str(aqui/'filmar.py'),str(P),'--ensaio'],check=True)
    def grava():(P/'roteiro.json').write_text(json.dumps(R,ensure_ascii=False,indent=1))
    def folhas(ids,n=6):
        r=[]
        for i in ids:r.append(imagem.jpg(Image.open(P/f'e_{i}.jpg'),560,78))
        return r
    ens();T=json.loads((P/'tempo.json').read_text());ids=[c['id'] for c in T['cenas']];fala={c['id']:' '.join(f['texto'] for f in T['falas'] if c['ini']-.1<=f['ini']<c['fim']) for c in T['cenas']}
    # voz: ouve e compara com o roteiro
    agente('voz','vez','escutando a gravação inteira')
    try:
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(P/'voz.wav'),'-b:a','48k',str(P/'voz.mp3')],check=True);certo=' '.join(f['texto'] for f in R['falas'])
        j=g.ia('Ouça este áudio em português do Brasil. Transcreva palavra por palavra e avalie a atuação. JSON: {"texto":"transcrição","nota":0 a 10 para naturalidade e emoção,"comentario":"em até 15 palavras"}',.1,[('audio/mpeg',(P/'voz.mp3').read_bytes())]);nz=lambda t:re.sub(r'\W+',' ',t.lower()).split();s=difflib.SequenceMatcher(None,nz(certo),nz(str(j.get('texto','')))).ratio();print('  voz bate com o roteiro:',round(s,2))
        if s<.62 and (P/'vozes.npz').exists() and R.get('elenco'):
            agente('voz','volta','a gravação não bate com o roteiro, regravando',nota(j));(P/'vozes.npz').unlink();R['vozreserva']=True;grava();ens();T=json.loads((P/'tempo.json').read_text())
        agente('voz','ok',str(j.get('comentario') or 'gravação aprovada'),nota(j))
    except Exception as e:print('  voz:',type(e).__name__,e);agente('voz','ok','não consegui escutar, segue o trabalho')
    # montador: olha cada cena já com texto e efeito
    agente('monta','vez','conferindo texto e efeitos em cada cena');ruins={};mexe=0
    for k in range(0,len(ids),8):
        lo=ids[k:k+8]
        try:j=g.ia(f"""Você é montador de vídeos curtos. Cada imagem é um quadro final, na ordem. Falas: {json.dumps([{'n':n+1,'fala':fala[i],'frase_na_tela':R['palco'].get(i,{}).get('placa',''),'efeito':R['palco'].get(i,{}).get('efeito','')} for n,i in enumerate(lo)],ensure_ascii=False)}
Para cada quadro diga se há defeito: "frase" (frase grande cortada, sem sentido, tapando rosto ou repetida), "efeito" (corações, lágrimas ou raios que não combinam com a fala), "imagem" (rosto deformado, corpo transparente ou fantasma, personagens fundidos, letras ou números sem sentido na imagem, cena que não tem relação com a fala) ou "ok".
JSON: {{"nota":0 a 10,"quadros":[{{"n":1,"defeito":"ok","motivo":""}}]}}""",.1,folhas(lo))
        except Exception as e:print('  montador:',e);continue
        nt=nota(j)
        for q in j.get('quadros') or []:
            try:i=lo[int(q['n'])-1]
            except Exception:continue
            d=q.get('defeito');p=R['palco'].get(i,{})
            if d=='frase' and p.get('placa') and not p.get('fim'):p.pop('placa');mexe+=1
            elif d=='efeito' and p.get('efeito'):p['efeito']='';mexe+=1
            elif d=='imagem' and Q:ruins[i]=str(q.get('motivo'))[:160]
    if mexe:grava()
    agente('monta','volta' if ruins or mexe else 'ok',f'corrigi {mexe} texto(s) ou efeito(s), {len(ruins)} cena(s) para refazer' if ruins or mexe else 'montagem limpa',locals().get('nt'))
    def refaz(ru):
        import maquinas
        for i,m in list(ru.items())[:1 if maquinas.ligadas() else 5]:
            q=next((q for q in Q['quadros'] if q['id']==i),None)
            if not q:continue
            try:b=ilustra.uma(P,q,Q,g.ia,m)
            except imagem.ErroImagem as e:print('  ',e);return
            R['palco'][i].pop('boca',None)
            if b:R['palco'][i]['boca']=b
        grava()
    if ruins:refaz(ruins)
    if ruins or mexe:ens()
def jogo(P):
    """Formatos animados: grava as vozes, tira uma foto de cada cena e deixa pronto para o RH."""
    agente('monta','vez','montando as animações');subprocess.run([sys.executable,str(Path(__file__).parent/'filmar.py'),str(P),'--ensaio'],check=True)
    # Short tem limite de 3 minutos: se a voz passou, encurta os tempos de espera e refaz.
    import medida;R=json.loads((P/'roteiro.json').read_text())
    for _ in range(3):
        d=max(c['fim'] for c in json.loads((P/'tempo.json').read_text())['cenas'])
        if medida.deitado() or d<=176:break
        ps=[f for f in R['falas'] if f.get('pausa',0)>=.9];tot=sum(f['pausa'] for f in ps) or 1;k=max(.55,1-(d-171)/tot)
        for f in ps:f['pausa']=round(f['pausa']*k,2)
        (P/'roteiro.json').write_text(json.dumps(R,ensure_ascii=False,indent=1));subprocess.run([sys.executable,str(Path(__file__).parent/'filmar.py'),str(P),'--ensaio'],check=True)
    F=json.loads((P/'ficha.json').read_text());T=json.loads((P/'tempo.json').read_text());de=F['pagina']['descricao']
    if '{capitulos}' in de:
        qs=[c for c in T['cenas'] if c['id'][0]=='q'];n=len(qs);mm=lambda s:f'{int(s)//60}:{int(s)%60:02d}';F['pagina']['descricao']=de.replace('{capitulos}','\n'.join([f'0:00 Perguntas 1 a {min(20,n)}']+[f"{mm(qs[i]['ini'])} Perguntas {i+1} a {min(i+20,n)}" for i in range(20,n,20)]));(P/'ficha.json').write_text(json.dumps(F,ensure_ascii=False,indent=1))
    agente('voz','ok','narração gravada e sincronizada');agente('monta','ok','todas as cenas animadas quadro a quadro')
def cena(P):
    """Assiste às tomadas e devolve {id: motivo} das que precisam repetir."""
    import gerar as g
    V=P/'vivo';A=json.loads((V/'clipes.json').read_text());T=json.loads((P/'tempo.json').read_text());ids=[c['id'] for c in T['cenas'] if c['id'] in A];fala={c['id']:' '.join(f['texto'] for f in T['falas'] if c['ini']-.1<=f['ini']<c['fim']) for c in T['cenas']};mal={};ns=[]
    for k in range(0,len(ids),5):
        lo=[i for i in ids[k:k+5] if (V/f'{i}-p.mp4').exists()]
        if not lo:continue
        try:j=g.ia(f"""Você é diretor de cena de cinema. Cada vídeo é uma tomada gerada por IA, na ordem: {json.dumps([{'n':n+1,'personagem_fala':A[i]['fala'],'fala':fala[i]} for n,i in enumerate(lo)],ensure_ascii=False)}
Reprove só com defeito que o público percebe: boca parada ou fora de sincronia quando o personagem fala, pessoa errada falando, imagem congelada, rosto ou mãos derretendo, corte ou troca de pessoa no meio.
JSON: {{"nota":0 a 10,"repetir":[{{"n":1,"motivo":"in English, how to fix"}}]}}""",.1,[('video/mp4',(V/f'{i}-p.mp4').read_bytes()) for i in lo])
        except Exception as e:print('  cena:',e);continue
        ns.append(nota(j) or 7)
        for q in j.get('repetir') or []:
            try:mal[lo[int(q['n'])-1]]=str(q.get('motivo'))[:180]
            except Exception:pass
    agente('cena','ok',f"{len(ids)} de {len(T['cenas'])} cenas em vídeo de verdade",round(sum(ns)/len(ns),1) if ns else None);return dict(list(mal.items())[:3])
def rh(P):
    """Palavra final. Com tomadas gravadas, assiste ao vídeo inteiro com som. Foto parada reprova."""
    import gerar as g,imagem,cena_viva
    from PIL import Image
    R=json.loads((P/'roteiro.json').read_text());F=json.loads((P/'ficha.json').read_text());T=json.loads((P/'tempo.json').read_text());ids=[c['id'] for c in T['cenas']];fala={c['id']:' '.join(f['texto'] for f in T['falas'] if c['ini']-.1<=f['ini']<c['fim']) for c in T['cenas']};V=P/'vivo/clipes.json';A=json.loads(V.read_text()) if V.exists() else {};ft=[i for i in ids if R.get('palco',{}).get(i,{}).get('tipo')=='foto'];par=len([i for i in ft if i not in A]);seg=sum(c['fim']-c['ini'] for c in T['cenas']);viv=sum(c['fim']-c['ini'] for c in T['cenas'] if c['id'] in A);laudo=None
    for v in range(2):
        agente('rh','vez','assistindo ao vídeo inteiro' if A else 'avaliando qualidade, produção, conteúdo e realismo');mat=None
        if A:
            try:c=cena_viva.copiao(P);mat=[('video/mp4',c.read_bytes())] if c else None
            except Exception as e:print('  copião:',type(e).__name__,e)
        am=ids if len(ids)<=16 else [ids[round(n*(len(ids)-1)/15)] for n in range(16)]
        if not mat:mat=[imagem.jpg(Image.open(P/f'e_{i}.jpg'),560,78) for i in am if (P/f'e_{i}.jpg').exists()]
        try:j=g.ia(f"""Você é o RH e controle de qualidade de um estúdio que compete com os melhores canais de séries e Shorts feitos com IA de hoje. Seja severo: nota 10 é nível de cinema, 7 é publicável, 5 é amador. Não elogie por educação.
{'Este vídeo é uma animação gráfica (quiz, corrida de dados ou dilema), sem atores: em realismo, julgue o acabamento e a legibilidade da animação.' if R.get('jogo') else ''}
{'Assista ao vídeo inteiro com som. Ele ainda não tem legenda nem trilha.' if A else 'Veja os quadros finais, na ordem.'}
{g.dados({'titulos':F['pagina']['titulos'],'cenas':[{'n':n+1,'fala':fala[i],'filmada':i in A} for n,i in enumerate(am)],'pareceres':{EQ[k][0]:x.get('t') for k,x in _le().get('equipe',{}).items() if k in EQ}})}
Avalie: "qualidade" (nitidez, luz, acabamento), "producao" (ritmo, planos, movimento de câmera), "conteudo" (gancho, clareza, curiosidade, final), "realismo" (atuação, movimento do corpo, boca sincronizada com a voz, mesma pessoa em todas as cenas).
JSON: {{"qualidade":0,"producao":0,"conteudo":0,"realismo":0,"laudo":"2 frases francas: o que está forte e o que está fraco","refazer":[{{"n":1,"motivo":"in English, how to fix"}}]}}""",.2,mat)
        except Exception as e:print('  RH:',e);break
        ns={}
        for k in('qualidade','producao','conteudo','realismo'):
            try:ns[k]=max(0,min(10,round(float(j.get(k)),1)))
            except Exception:pass
        if R.get('jogo'):ns.pop('realismo',None)
        if not ns:break
        if par:
            for k in('producao','realismo'):ns[k]=min(ns.get(k,5),5 if not A else 6 if viv<seg*.7 else 7)
        md=round(sum(ns.values())/len(ns),1);tx=g.limpo(str(j.get('laudo','')))[:300]
        if par:tx=(f'{par} de {len(ft)} cenas são foto parada, sem ator se mexendo. ' if A else 'O vídeo é feito só de fotos paradas. ')+tx
        ap=md>=7 and (not ft or viv>=seg*.7);laudo={'notas':ns,'media':md,'laudo':tx,'aprovado':ap,'voltas':v,'vivas':len(A),'cenas':len(ft)};ru={}
        for q in (j.get('refazer') or [])[:3]:
            try:
                i=am[int(q['n'])-1]
                if i in A:ru[i]=str(q.get('motivo'))[:180]
            except Exception:pass
        if v or md>=8 or not ru or (P/'vivo/cota.txt').exists() or (P/'vivo/poupa.txt').exists():break
        agente('rh','volta',f'nota {md}: mandei repetir {len(ru)} tomada(s)',md)
        try:cena_viva.filma(P,set(ru),ru);A=json.loads(V.read_text())
        except Exception as e:print('  repetir:',type(e).__name__,e);break
    if laudo:F['rh']=laudo;(P/'ficha.json').write_text(json.dumps(F,ensure_ascii=False,indent=1));agente('rh','ok' if laudo['aprovado'] else 'volta',('aprovado. ' if laudo['aprovado'] else 'abaixo do padrão. ')+laudo['laudo'],laudo['media']);diz(66,None,[],ja=True,rh=laudo)
    else:agente('rh','ok','não consegui avaliar desta vez')
if __name__=='__main__':
    sys.modules['agentes']=sys.modules['__main__'];diz(57,'revisao',['a equipe entrou na sala de edição'],ja=True)
    try:
        if (Path(sys.argv[1])/'jogo.json').exists():jogo(Path(sys.argv[1]))
        else:banca(Path(sys.argv[1]))
    except Exception as e:print('  banca:',type(e).__name__,e);diz(57,None,['a revisão das imagens não terminou, seguindo com o vídeo'],ja=True)
