#!/usr/bin/env python3
"""A equipe: cada agente confere o trabalho do anterior e o RH dá a palavra final antes de filmar. Uso: agentes.py PASTA"""
import sys,json,re,subprocess,difflib,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from andamento import diz,_le
EQ={'pauta':('Pauteiro','escolhe o assunto ou a trama'),'checa':('Checador','confere fatos e continuidade'),'roteiro':('Roteirista','escreve'),'chefe':('Editor-chefe','julga gancho, ritmo e final'),'guarda':('Guardião','direitos autorais e regras do YouTube'),'elenco':('Elenco','confere o rosto de cada personagem'),'arte':('Diretor de arte','confere cada cena'),'real':('Fiscal de realismo','anatomia, luz e mesmo personagem'),'voz':('Diretor de voz','escuta a gravação'),'monta':('Montador','texto, efeitos e parte técnica'),'rh':('RH','nota final e aprovação')}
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
        for i,m in list(ru.items())[:5]:
            q=next((q for q in Q['quadros'] if q['id']==i),None)
            if not q:continue
            try:b=ilustra.uma(P,q,Q,g.ia,m)
            except imagem.ErroImagem as e:print('  ',e);return
            R['palco'][i].pop('boca',None)
            if b:R['palco'][i]['boca']=b
        grava()
    if ruins:refaz(ruins)
    if ruins or mexe:ens()
    # RH
    eq=_le().get('equipe',{});laudo=None
    for v in range(2):
        agente('rh','vez','avaliando qualidade, produção, conteúdo e realismo' if not v else 'reavaliando depois das correções');am=ids if len(ids)<=16 else [ids[round(n*(len(ids)-1)/15)] for n in range(16)]
        try:j=g.ia(f"""Você é o RH e controle de qualidade de um estúdio que compete com os melhores canais de séries e Shorts feitos com IA de hoje. Seja severo: nota 10 é nível de cinema, 7 é publicável, 5 é amador. Não elogie por educação.
Veja os quadros finais, na ordem, e o roteiro.
{g.dados({'titulos':F['pagina']['titulos'],'falas':[{'n':n+1,'fala':fala[i]} for n,i in enumerate(am)],'pareceres':{EQ[k][0]:x.get('t') for k,x in eq.items() if k in EQ}})}
Avalie: "qualidade" (nitidez, luz, acabamento), "producao" (montagem, texto na tela, variedade de planos), "conteudo" (gancho, clareza, curiosidade, final), "realismo" ({'pessoas e lugares convincentes, mesma pessoa em todas as cenas' if F.get('realista') else 'personagens consistentes, anatomia e materiais convincentes no estilo escolhido'}).
Em "refazer", no máximo 4 quadros que derrubam o vídeo, com o motivo visual exato em inglês para o desenhista corrigir.
JSON: {{"qualidade":0,"producao":0,"conteudo":0,"realismo":0,"decisao":"aprovado ou refazer","laudo":"2 frases francas: o que está forte e o que está fraco","refazer":[{{"n":1,"motivo":""}}]}}""",.2,folhas(am))
        except Exception as e:print('  RH:',e);break
        ns={}
        for k in('qualidade','producao','conteudo','realismo'):
            try:ns[k]=max(0,min(10,round(float(j.get(k)),1)))
            except Exception:pass
        if not ns:break
        md=round(sum(ns.values())/len(ns),1);laudo={'notas':ns,'media':md,'laudo':g.limpo(str(j.get('laudo','')))[:360],'aprovado':md>=7,'voltas':v};ru={}
        for q in (j.get('refazer') or [])[:4]:
            try:ru[am[int(q['n'])-1]]=str(q.get('motivo'))[:200]
            except Exception:pass
        if v or not Q or not ru or (md>=8.5 and j.get('decisao')!='refazer'):break
        agente('rh','volta',f'nota {md}: mandei refazer {len(ru)} cena(s)',md);refaz(ru);ens()
    if laudo:F['rh']=laudo;(P/'ficha.json').write_text(json.dumps(F,ensure_ascii=False,indent=1));agente('rh','ok' if laudo['aprovado'] else 'volta',('aprovado. ' if laudo['aprovado'] else 'abaixo do padrão. ')+laudo['laudo'],laudo['media']);diz(66,None,[],ja=True,rh=laudo)
    else:agente('rh','ok','não consegui avaliar desta vez')
if __name__=='__main__':
    sys.modules['agentes']=sys.modules['__main__'];diz(58,'revisao',['a equipe entrou na sala de edição'],ja=True)
    try:banca(Path(sys.argv[1]))
    except Exception as e:print('  banca:',type(e).__name__,e);diz(66,None,['a revisão final não terminou, seguindo com o vídeo'],ja=True)
