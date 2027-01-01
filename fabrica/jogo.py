"""Formatos animados por código: quiz, corrida de dados e isso ou aquilo. Não usam imagem de IA nem atores."""
import os,json,random,re,time
from pathlib import Path
import paises as pa,figuras,medida
from andamento import diz
AQUI=Path(__file__).parent
TEMAS={'gerais':('Conhecimentos gerais','🧠',['natureza e animais','geografia do mundo','história antiga e grandes invenções','corpo humano e ciência','espaço e planetas','comida, objetos e costumes','arte, música clássica e literatura clássica','esportes: regras e origens','língua portuguesa e palavras','Brasil: natureza e geografia']),
'animais':('Animais','🐾',['mamíferos','aves','animais do mar','insetos e aranhas','répteis e anfíbios','animais do Brasil','filhotes, sons e coletivos','recordes da natureza']),
'espaco':('Espaço','🚀',['planetas','Lua e Sol','estrelas e galáxias','história da exploração espacial','cometas, asteroides e luas','vida dos astronautas','fenômenos do céu']),
'corpo':('Corpo humano','🫀',['ossos e músculos','coração e sangue','cérebro e sentidos','digestão','pele, cabelo e unhas','curiosidades do corpo','células e crescimento']),
'geografia':('Geografia','🌍',['rios, mares e lagos','montanhas, desertos e ilhas','continentes e países','cidades famosas','monumentos','Brasil: estados e biomas','clima e relevo']),
'historia':('História','🏛️',['Egito, Grécia e Roma','Idade Média','navegações','invenções e inventores','Brasil colônia e império','monumentos e construções','costumes de antigamente']),
'ciencia':('Ciência','🔬',['física do dia a dia','química e elementos','biologia e plantas','matemática e números','inventos','clima e Terra','cientistas famosos']),
'esportes':('Esportes','⚽',['regras do futebol','vôlei e basquete','Olimpíadas: história e símbolos','natação e atletismo','lutas','tênis e outros jogos','objetos e lugares dos esportes']),
'cinema':('Filmes e desenhos','🎬',['filmes clássicos','animações famosas','personagens e objetos marcantes','super-heróis','contos de fadas','como se faz um filme','trilogias e sagas']),
'comida':('Comidas','🍕',['frutas','pratos do mundo','pratos do Brasil','doces','temperos e grãos','bebidas','origem dos alimentos']),
'brasil':('Brasil','🥁',['estados e capitais','rios e natureza','bichos brasileiros','comidas regionais','história','festas e folclore','cidades e monumentos'])}
TEMAS['atual']=('Atualidades','📰',['notícias da semana'])
NOMES={'bandeiras':'Bandeiras','capitais':'Capitais','emojis':'Emojis',**{k:v[0] for k,v in TEMAS.items()}}
import moldes
NOMES.update(moldes.NOMES)
import bandeiras as bd,titulos as tl
NOMES.update(bd.VAR)
CORES=[['#2a0f6b','#7a1fa2','#ffd72e','#29e0c4'],['#062b6f','#0a78c9','#ffd72e','#ff5a8a'],['#5b0b3a','#c2255c','#ffe066','#4dd4ff'],['#04423c','#0b8a6f','#ffd72e','#ff7a45'],['#3b1206','#c2410c','#ffe066','#5fe0ff']]
ORD=['primeiro','segundo','terceiro','quarto','quinto','sexto','sétimo','oitavo','nono','décimo']
def _g():
    import gerar
    return gerar
def dic(j,k):
    'A IA às vezes devolve a lista solta ou dentro de outra lista.'
    if isinstance(j,list):j=j[0] if len(j)==1 and isinstance(j[0],dict) and k in j[0] else {k:j}
    return j if isinstance(j,dict) and isinstance(j.get(k),list) else {}
def usados():
    try:return _g().historico()
    except Exception:return []
def salva(P,titulo,cat,tipo,falas,dados,js,pag,cor,porque,fatos=(),capa=None,efeitos=(),legy=1560,sem=(),bpm=112,emojis=''):
    import convite;fala,placa,prox=convite.proximo(tipo,os.environ.get('UNIVERSO',''),usados()+[titulo]);falas.append({'cena':'fim','texto':fala,'dito':fala.replace(': ',', ')});pag['descricao']+='\n\n'+placa+'. Inscreva-se para não perder.'
    longo=medida.deitado();leve=medida.segundos()>100
    sem_=random.randrange(9973);nar={'narrador':{'tipo':'narrador','voz':random.choice(['Sadaltager','Charon','Puck']),'jeito':'como apresentador de programa de perguntas, animado, rápido e simpático'}}
    fig=figuras.figuras(emojis) if emojis else {}
    (P/'cenas.js').write_text((AQUI/'jogo.js').read_text()+f"\nliga({json.dumps({'cor':cor,**dados},ensure_ascii=False)},{json.dumps(fig,ensure_ascii=False)});\n{js}".replace('</','<\\/'))
    tons,mel=[([55,55,65.4,49],[4,6,4.76,6,4,7.13,6,4.76]),([49,58.27,65.4,58.27],[4,4.76,6,8,6,4.76,4,6]),([55,65.4,73.42,49],[4,6,8,6,7.13,6,4.76,4])][sem_%3]
    (P/'roteiro.json').write_text(json.dumps({'titulo':titulo,'cat':cat,'jogo':True,'convite':{'t':placa,'x':(480 if tipo!='escolha' else 960) if longo else 540,'y':({'quiz':820,'escolha':890}.get(tipo,900)) if longo else {'quiz':1530,'escolha':1610}.get(tipo,1500)},'vozreserva':True,**({'larg':1920,'alt':1080} if longo else {}),**({'leve':True,'volume':.17 if medida.segundos()>240 else .24} if leve else {}),'velocidade':1.14,'elenco':nar,'bpm':bpm,'tons':tons,'melodia':mel,'semente':sem_,'cores':[cor[1],cor[2],cor[3]],'destaque':cor[2],'legendaY':legy,'semLegenda':list(sem),'capa':capa or 1.2,'falas':falas,'efeitos':list(efeitos)},ensure_ascii=False,indent=1))
    pag['titulos']=tl.escolhe(pag['titulos'],tl.usados())
    (P/'ficha.json').write_text(json.dumps({'tema':{'titulo':titulo,'cat':cat,'tipo':tipo},'porque':porque,'proximo':prox,'pagina':pag,'comercial':{'fixado':pag.pop('fixado'),'respostas':pag.pop('respostas',[]),'autorizacao':'Este vídeo é todo original. Não precisa de autorização.'},'espiao':{'fatos':list(fatos)[:8],'ja_fizeram':[],'brecha':porque,'cuidado':'Assista antes de programar.'}},ensure_ascii=False,indent=1))
    (P/'jogo.json').write_text('1');print('  jogo:',titulo,len(falas),'falas')
# ---------- quiz ----------
def _opcoes(certa,erradas):
    o=[certa]+erradas;random.shuffle(o);return o,o.index(certa)
def _paises(modo,n):
    if modo in bd.VAR:
        r=[]
        for p,er,ex in bd.monta(modo,n):
            op,c=_opcoes(p['nome'],[x['nome'] for x in er]);r.append({'img':pa.bandeira(p['iso']),'texto':'','op':op,'certa':c,'dif':max(1,p['dif']),'res':p['nome']+'!','fato':f"A bandeira é {pa.de(p['nome'])} {p['nome']}.",**ex})
        return r
    if n!=5:n=min(n,100)
    ps=[p for p in pa.P if p['dif'] and not (modo=='capitais' and (p['nome'] in p['cap'] or p['nome']=='Uruguai'))];esc=[]
    if n!=5:esc=sorted(random.sample(ps,min(n,len(ps))),key=lambda p:p['dif'])
    else:
        for d,q in((1,2),(2,2),(3,1)):esc+=random.sample([p for p in ps if p['dif']==d],q)
    r=[];k='nome' if modo=='bandeiras' else 'cap'
    for p in esc[:n]:
        viz=[x for x in ps if x['iso']!=p['iso'] and abs(x['dif']-p['dif'])<=1 and not pa.parecido(p['iso'],x['iso'])];random.shuffle(viz);er=[]
        for x in viz:
            if len(er)<3 and not any(pa.parecido(x['iso'],y['iso']) for y in er):er.append(x)
        op,c=_opcoes(p[k],[x[k] for x in er]);r.append({'img':pa.bandeira(p['iso']),'texto':'' if modo=='bandeiras' else p['nome'],'op':op,'certa':c,'dif':max(1,p['dif']),'res':p[k]+'!','fato':f"A bandeira é {pa.de(p['nome'])} {p['nome']}." if modo=='bandeiras' else f"A capital {pa.de(p['nome'])} {p['nome']} é {p['cap']}."})
    return r
_at=None
def base_atual(aj=''):
    'Trechos de matérias lidas de verdade: do assunto pedido ou de tudo que está em alta agora.'
    global _at
    if _at is None:
        from concurrent.futures import ThreadPoolExecutor
        g=_g();ns=[]
        if aj:
            hp=g.do_hype(aj);ns=[{'url':x['u'],'titulo':x['t'],'fonte':x['f']} for x in (hp or {}).get('noticias',[])]+g.noticias(aj[:80],10)[:10]
            with ThreadPoolExecutor(6) as ex:ps=[p for p in ex.map(g.pagina,ns) if p][:9]
            ps+=[w for w in [g.wiki(aj)] if w]
            if len(ps)<2:raise g.Erro('Ainda há poucas fontes sobre este assunto. Escolha outro do termômetro ou gere um Short.')
            _at=g.AVISO+'\n'+g.dados([{'fonte':p['fonte'],'titulo':p['titulo'],'texto':p['texto'][:2600]} for p in ps]);g.diz(9,None,[f'{len(ps)} fontes lidas sobre {aj[:60]}'],ja=True);return _at
        for t in g.hype()[:8]:ns+=[{'url':x['u'],'titulo':x['t'],'fonte':x['f']} for x in t['noticias'][:2]]
        for m in ('espaco','ciencia','animais','cinema','esportes','brasil','historia'):
            ns+=g.quente(m)[0][:4]
        with ThreadPoolExecutor(6) as ex:ps=[p for p in ex.map(g.pagina,ns) if p][:24]
        if len(ps)<4:raise g.Erro('O noticiário não respondeu agora. Tente de novo em alguns minutos ou escolha outro tema.')
        _at=g.AVISO+'\n'+g.dados([{'fonte':p['fonte'],'titulo':p['titulo'],'texto':p['texto'][:900]} for p in ps]);g.diz(9,None,[f'{len(ps)} matérias desta semana lidas para o quiz'],ja=True)
    return _at
def _lote(modo,sub,aj,n,evita):
    """Uma leva de perguntas. Só passa a que dois robôs acertam sem ver o gabarito."""
    g=_g();nm=NOMES[modo];ctx=base_atual(aj) if modo=='atual' else '';ped='perguntas sobre '+(aj or 'as notícias desta semana')+'. Use só fatos escritos nas matérias abaixo; cada resposta precisa estar no texto. Escolha o que continua interessante daqui a um mês: história, recordes, origem, lugares, como funciona. Nada de onde assistir, horário, preço, placar parcial ou campanha de momento. Nada de morte, crime, tragédia, política eleitoral ou vida íntima. "emojis": 1 emoji do assunto' if ctx else 'adivinhas com emojis. Cada pergunta tem "emojis": 3 ou 4 emojis comuns que representam a resposta. Misture ditados populares brasileiros, filmes muito famosos, comidas e expressões. "pergunta" é curta, ex.: Que filme é esse?' if modo=='emojis' else f'perguntas de {nm.lower()}{f", só sobre: {sub}" if sub else ""}. Cada resposta é única, estável e fácil de conferir. Nada que mude com o tempo, recorde disputado, política, religião, conselho de saúde ou pessoa viva. "emojis": 1 emoji do assunto, que não entregue a resposta'
    j=dic(g.ia(f"""Crie um quiz brasileiro com {n} {ped}.
{ctx}
{('O dono do canal pediu este assunto: '+aj) if aj else ''}
Pergunta com até 65 letras, clara e curiosa. Exatamente 4 opções com até 22 letras: só uma certa, e três claramente erradas, porém plausíveis e do mesmo tipo. Vá do fácil ao difícil, sem repetir a mesma resposta. Não repita estes assuntos: {json.dumps(evita[:60],ensure_ascii=False)}
"curta": a resposta em até 5 palavras, seguida de um detalhe verdadeiro curto de até 6 palavras, para ser dita em voz alta.
JSON: {{"titulo":"tema em até 26 letras","perguntas":[{{"pergunta":"","emojis":"","opcoes":["","","",""],"certa":0,"dif":1,"curta":""}}]}}""",.95),'perguntas');qs=[]
    for q in j.get('perguntas') or []:
        try:
            op=[g.limpo(str(o))[:26] for o in q['opcoes']];c=int(q['certa']);em=''.join(e for e in figuras.RE.findall(str(q.get('emojis',''))) if figuras.nome(e)) or (TEMAS[modo][1] if modo in TEMAS else '')
            if len(op)==4 and len(set(o.lower() for o in op))==4 and 0<=c<4 and 5<len(q['pergunta'])<=80 and em:qs.append({'pergunta':g.limpo(q['pergunta']),'emojis':em,'op':op,'certa':c,'dif':max(1,min(3,int(q.get('dif') or 2))),'curta':g.limpo(str(q.get('curta') or op[c]))[:90]})
        except (KeyError,ValueError,TypeError):continue
    if not qs:return [],''
    def prova(n):
        r=dic(g.ia(f"Responda este quiz. {'Desconfie de pegadinha.' if n else ''} Se a pergunta tiver mais de uma resposta certa, nenhuma, ou se você não tiver certeza absoluta, use -1. Confira também o detalhe: \"detalhe_ok\" é false se ele não for comprovadamente verdadeiro.\n"+json.dumps([{'n':i,'pergunta':q['pergunta'],'emojis':q['emojis'] if modo=='emojis' else '','opcoes':q['op'],'detalhe':q['curta']} for i,q in enumerate(qs)],ensure_ascii=False)+(('\nResponda só com base nestas matérias, que são de hoje e desta semana:\n'+ctx) if ctx else '')+'\nJSON: {"respostas":[{"n":0,"opcao":0,"detalhe_ok":true}]}',.1),'respostas');return {int(x['n']):(int(x.get('opcao',-1)),x.get('detalhe_ok') is not False) for x in r.get('respostas') or [] if str(x.get('n')).isdigit()}
    a,b=prova(0),prova(1);ok=[]
    for i,q in enumerate(qs):
        x,y=a.get(i,(-1,0)),b.get(i,(-1,0))
        if x[0]==y[0]==q['certa']:ok.append(q if x[1] and y[1] else {**q,'curta':q['op'][q['certa']]+'!'})
    return ok,g.limpo(str(j.get('titulo') or ''))[:30]
def _ia(modo,aj,n=5,curto=True):
    from concurrent.futures import ThreadPoolExecutor
    import agentes;agentes.agente('checa','vez','respondendo o quiz sem ver o gabarito');sub=list(TEMAS[modo][2]) if modo in TEMAS else ['ditados populares','filmes e desenhos','comidas','expressões do dia a dia','lugares e viagens'];random.shuffle(sub);bom=[];tit='';ch=lambda t:re.sub(r'[^a-zà-ú0-9 ]','',t.lower());ant=[];erro=None
    def soma(ok):
        for q in ok:
            w=set(p for p in ch(q['pergunta']).split() if len(p)>3);r=ch(q['op'][q['certa']])
            if any(r==b['_r'] and (len(w&b['_w'])>1 or modo=='emojis') or len(w&b['_w'])>=.75*max(1,min(len(w),len(b['_w']))) and r==b['_r'] for b in bom):continue
            if ch(q['pergunta']) in ant and modo!='emojis':continue
            ant.append(ch(q['pergunta']));bom.append({**q,'_w':w,'_r':r})
    if n<=12:
        for v in range(3):
            try:ok,t=_lote(modo,'' if aj else random.choice(sub) if modo!='gerais' else '',aj,n+6 if n>5 else 9,usados()[:30]+[b['op'][b['certa']] for b in bom]);soma(ok);tit=tit or t
            except (ValueError,TypeError,KeyError):continue
            if len(bom)>=n:break
    else:
        # levas ao mesmo tempo, cada uma com um pedaço diferente do tema
        for v in range(4):
            fa=n-len(bom)
            if fa<=0:break
            k=min(4,-(-fa//18));pe=[(sub[(v*4+i)%len(sub)]+('' if (v*4+i)<len(sub) else ', perguntas menos conhecidas')) for i in range(k)]
            def vai(s):
                try:return _lote(modo,s,aj,25,[b['op'][b['certa']] for b in bom][-60:])
                except Exception as e:return e,''
            with ThreadPoolExecutor(3) as ex:rs=list(ex.map(vai,pe))
            for ok,t in rs:
                if isinstance(ok,Exception):erro=ok;print('  leva:',type(ok).__name__,ok)
                else:soma(ok)
            diz(8+v*4,None,[f'{min(n,len(bom))} de {n} perguntas aprovadas na prova cega'],ja=True)
    agentes.agente('checa','ok' if len(bom)>=min(n,5) else 'volta',f'{len(bom)} perguntas passaram na prova cega')
    if len(bom)<max(3,round(n*(.8 if n<=12 and not(modo=='atual' and aj) else .5))):raise erro if isinstance(erro,_g().Erro) else _g().Erro('As perguntas não passaram na conferência. Toque em Gerar de novo ou escolha Bandeiras ou Capitais.')
    r=[]
    for q in sorted(bom,key=lambda q:q['dif'])[:n] if n<=5 else sorted(bom[:n],key=lambda q:q['dif']):o,c=_opcoes(q['op'][q['certa']],[x for i,x in enumerate(q['op']) if i!=q['certa']]);r.append({'emojis':figuras.RE.findall(q['emojis'])[:4 if modo=='emojis' else 1],'texto':q['pergunta'],'op':o,'certa':c,'dif':q['dif'],'res':q['curta'] if curto else q['op'][q['certa']]+'!','fato':q['pergunta']+' '+q['curta']})
    return r,(tit if aj and tit else NOMES[modo])
def quiz(P,modo,aj):
    if moldes.eh(modo):return moldes.monta(P,modo)
    if modo not in NOMES:modo=random.choice(['bandeiras','capitais'])
    s=medida.segundos();pais=modo in('bandeiras','capitais') or modo in bd.VAR;ban=modo.startswith('bandeiras');va=modo[10:] if modo in bd.VAR else '';lg=s>75;n=100 if s>=720 else min(100,round((s-12)/(6.9 if ban else 8.1))) if lg else max(3,round((s-6)/(6.3 if pais else 8.2)));diz(5,'assunto',[f'montando o quiz: {NOMES[modo]}, {n} perguntas'],ja=True);ts=NOMES[modo]
    if modo=='atual' and aj and ((_g().do_hype(aj) or {}).get('yt')):modo='gerais'
    if modo=='atual':n=min(n,8 if aj and not lg else 18)
    if pais:qs=_paises(modo,n)
    else:
        qs,ts=_ia(modo,aj,n,not lg)
        if lg and modo in('gerais','geografia') and len(qs)<n:
            fa=n-len(qs)
            for q in _paises('capitais',100)[:fa]:qs.append({**q,'texto':f"Qual é a capital {pa.de(q['texto'])} {q['texto']}?"})
            qs.sort(key=lambda q:q['dif'])
    tb=ts if aj and ts not in NOMES.values() else ts.lower()
    n=len(qs);per={'bandeiras':['De que país é esta bandeira?','E esta aqui?','Agora ficou mais difícil.','Esta é bem difícil.','A última é para gênios.'],'bandeiras-zoom':['De que bandeira é este pedaço?','E este pedaço?','Olhe bem as cores.','Este é bem difícil.','O último é para gênios.'],'bandeiras-iguais':['Cuidado: qual é o país?','E esta aqui?','Não confunda.','Essa engana muita gente.','A última é para gênios.'],'bandeiras-pb':['Sem as cores, que país é este?','E esta aqui?','Repare no desenho.','Esta é bem difícil.','A última é para gênios.']}.get(modo if modo in('bandeiras-zoom','bandeiras-iguais','bandeiras-pb') else 'bandeiras' if ban else modo)
    ab=f'{n} perguntas de {tb}. Quatro alternativas e quatro segundos para cada uma. Pegue papel e caneta, conte seus acertos, e vamos começar!' if lg else random.choice({'bandeiras':[f'Você reconhece estas {n} bandeiras?',f'Duvido você acertar estas {n} bandeiras.'],'bandeiras-zoom':['Você só vai ver um pedaço da bandeira. Descubra o país!'],'bandeiras-iguais':['Estas bandeiras são muito parecidas. Duvido você não errar.'],'bandeiras-pb':['Tirei as cores das bandeiras. Você ainda reconhece?'],**{k:[f'Você conhece as {v[0].lower()+v[1:]}? São {n}.'] for k,v in bd.VAR.items() if v[:12]=='Bandeiras da'},'capitais':[f'Duvido você saber estas {n} capitais.'],'emojis':['Duvido você decifrar todos estes emojis.','Descubra a resposta só pelos emojis.']}.get(modo,[f'Duvido você acertar estas {n} perguntas.',f'{n} perguntas. Quantas você acerta?']))
    seg=4 if lg else 3;falas=[{'cena':'abre','texto':ab,'pausa':.25}];ef=[{'cena':'abre','som':'tcham','em':.1,'vol':.35}];js="CENAS.abre=abreQuiz;CENAS.fim=fimQuiz;"
    for i,q in enumerate(qs):
        c=f'q{i}';cap=q.get('img') and q['texto'] and not q['texto'].endswith('?')
        per_=((per[i] if n==5 else per[min(i,2)] if i<n-1 else per[4]) if not lg else random.choice(per[:3] if va in('zoom','iguais','pb') else ['Que bandeira é esta?','De que país é esta?','E esta bandeira?','Qual é este país?','E esta aqui?'])) if per else f"Qual é a capital {pa.de(q['texto'])} {q['texto']}?" if cap else q['texto']
        if n>=40 and i in(n//4,n//2,3*n//4):per_={n//4:'Um quarto do caminho. ',n//2:'Chegamos na metade! ',3*n//4:'Reta final. '}[i]+per_
        falas+=[{'cena':c,'texto':per_,'pausa':seg+.15},{'cena':c,'texto':q['res'],'pausa':.4 if lg else .55}];js+=f"CENAS.{c}=(x,u,d)=>pergunta(x,u,d,{i});"
        ef+=[{'cena':c,'som':'tique','fala':1,'em':-3+k,'vol':.5 if not lg else .35} for k in range(3)]+[{'cena':c,'som':'acerto','fala':1,'em':-.02,'vol':.6 if not lg else .45}]
        if cap:q['texto']=f"Qual é a capital {pa.de(q['texto'])} {q['texto']}?" if medida.deitado() else 'Capital: '+q['texto']
        elif medida.deitado() and not q['texto']:q['texto']={'zoom':'De que bandeira é este pedaço?','pb':'Sem as cores: que país é este?','iguais':'Cuidado, são parecidas. Que país é este?'}.get(va,'De que país é esta bandeira?')
    falas.append({'cena':'fim','texto':f'Fim! Quantas você acertou de {n}? Conta nos comentários.' if lg else random.choice(['Quantas você acertou? Conta nos comentários.','Acertou quantas? Comenta e desafia um amigo.'])});ef.append({'cena':'fim','som':'tcham','em':.05,'vol':.4})
    d5=qs[-1]['fato'];nq=sum('uiz' in str(t) or 'perguntas' in str(t) for t in usados())+1
    if va:tit={'europa':[f'Você conhece as bandeiras da EUROPA? {n} para acertar','Quiz da EUROPA: de que país é esta bandeira?',f'Só quem estudou acerta estas {n} bandeiras europeias'],'americas':[f'Bandeiras das AMÉRICAS: você acerta as {n}?','De que país da América é esta bandeira?',f'Do Canadá à Argentina: {n} bandeiras para adivinhar'],'asia':[f'Bandeiras da ÁSIA: você reconhece as {n}?','De que país da Ásia é esta bandeira?',f'Desafio asiático: {n} bandeiras e 4 opções'],'africa':[f'Bandeiras da ÁFRICA: quantas de {n} você acerta?','De que país da África é esta bandeira?',f'Desafio africano: {n} bandeiras para reconhecer'],'zoom':['Adivinhe o país só por um PEDAÇO da bandeira',f'De quem é este pedaço de bandeira? {n} desafios','ZOOM na bandeira: que país é este?'],'iguais':['Estas bandeiras são QUASE IGUAIS: você acerta?',f'Não confunda! {n} bandeiras parecidas','As bandeiras que mais confundem: teste seu olho'],'pb':['Você reconhece a bandeira SEM AS CORES?',f'{n} bandeiras em preto e branco: que países são?','Tirei a cor da bandeira. De que país é?']}[va];lg or random.shuffle(tit)
    elif lg:tit=[f'{n} PERGUNTAS de {ts} com 4 alternativas: quantas você acerta?',f'Quiz de {ts}: {n} perguntas e respostas',f'Você acerta metade? {n} perguntas de {tb}']
    else:
        tit={'bandeiras':[f'Você acerta as {n} BANDEIRAS? A última é a mais difícil','Quiz de bandeiras: de que país é esta?',f'Teste rápido: {n} bandeiras'],'capitais':[f'Você sabe estas {n} CAPITAIS? A última é difícil','Quiz de capitais: quantas você acerta?',f'Teste rápido: {n} capitais do mundo'],'emojis':['Adivinhe só pelos EMOJIS: quantos você acerta?','Quiz de emojis: a última é difícil',f'Você decifra estes {n} desafios de emojis?']}.get(modo,[f'Quiz: {ts}. Você acerta as {n}?',f'{n} perguntas de {tb}: quantas você ACERTA?']);random.shuffle(tit)
    # a própria pergunta vira título: cada vídeo fica diferente do outro
    alvo=[q['texto'] for q in reversed(qs) if str(q.get('texto','')).endswith('?') and 15<len(q['texto'])<=62 and not q.get('img')][:4]
    if alvo and modo!='emojis':tit=([f'{a} Quiz de {tb}' for a in alvo[:2]] if not lg else [])+tit+[f'{a} Teste seus conhecimentos' for a in alvo[2:]]
    tit+=[f'Desafio de {tb}: você passa de {round(n*.7)} acertos?',f'{ts}: quem acerta mais, você ou seu amigo?',f'Sem pesquisar: {n} de {tb} para responder agora']
    pag={'titulos':tit,'descricao':(f'Fatos das notícias até {time.strftime("%d/%m/%Y")}. ' if modo=='atual' else '')+f"Quiz de {tb} com {n} perguntas, 4 alternativas e {seg} segundos para responder cada uma. Conte nos comentários quantas você acertou e marque um amigo para tentar também."+('\n\n{capitulos}' if n>=40 else '')+('\n\nBandeiras: projeto flag-icons.' if pais else ''),'hashtags':['#quiz','#desafio',{modo if ban else 'bandeiras':'#bandeiras','capitais':'#geografia'}.get(modo,'#'+re.sub(r'\W','',tb)),'#curiosidades','#perguntaserespostas' if medida.deitado() or s>180 else '#shorts'],'busca':['quiz','quiz de '+tb,f'{n} perguntas' if lg else 'teste rápido','perguntas e respostas','conhecimentos gerais','quiz brasil','teste de conhecimento'],'fixado':f'Quantas você acertou de {n}? Seja sincero.','respostas':[{'cliente':'Acertei todas','resposta':'Muito bom! Qual tema você quer no próximo quiz?'},{'cliente':'Errei a última','resposta':'Ela era a mais difícil mesmo. '+d5}]}
    salva(P,f'Quiz {nq}: {n} perguntas de {tb}' if lg else f'Quiz {nq}: {ts}','curiosidades','quiz',falas,{'qs':qs,'tema':ts,'seg':seg},js,pag,random.choice(CORES),f'Quiz prende até o fim e gera comentário. Tema: {ts}.'+(' Vídeo longo soma muitas horas assistidas.' if lg else ''),[{'fato':q['fato'],'fonte':'lista de países' if q.get('img') else 'conferida por 2 robôs','url':''} for q in qs],capa={'cena':'abre','em':2.2} if medida.deitado() else {'cena':'q0','em':1.6},efeitos=ef,sem=['abre','fim']+[f'q{i}' for i in range(n)],bpm=100 if lg else 116,emojis=''.join(''.join(q.get('emojis',[])) for q in qs)+'🏆🤔🔥🧠😅🎯')
# ---------- isso ou aquilo ----------
DIL='''Viajar para o passado|🏛️|Viajar para o futuro|🚀;Nunca mais comer doce|🍫|Nunca mais comer salgado|🍟;Falar todas as línguas|💬|Falar com os animais|🐶;Morar na praia|🏖️|Morar na montanha|🏔️;Ter dinheiro infinito|💰|Ter tempo infinito|⏳;Voar|🦅|Ficar invisível|👻;Viver sem internet|📵|Viver sem música|🔇;Só pizza para sempre|🍕|Só hambúrguer para sempre|🍔;Verão o ano todo|☀️|Inverno o ano todo|❄️;Ler pensamentos|🧠|Ver o futuro|🔮;Ter um dragão|🐉|Ter um dinossauro|🦖;Acordar cedo sempre|🌅|Dormir tarde sempre|🌙;Ser famoso|🌟|Ser anônimo e rico|🕶️;Viver no espaço|🛸|Viver no fundo do mar|🐙;Perder o celular|📱|Perder a carteira|👛;Um milhão agora|💵|Mil por dia para sempre|📈;Nunca mais ver filmes|🎬|Nunca mais ver séries|📺;Ter 10 cachorros|🐕|Ter 10 gatos|🐈;Ser super forte|💪|Ser super rápido|⚡;Café para sempre|☕|Refrigerante para sempre|🥤;Nunca sentir frio|🧊|Nunca sentir calor|🔥;Saber tudo|📚|Ter tudo|🎁;Chocolate|🍫|Sorvete|🍦;Carro voador|🚗|Teletransporte|🌀;Rir em hora errada|😂|Chorar em hora errada|😭;Viver 200 anos|🎂|Voltar aos 10 anos|🧒;Férias em Paris|🗼|Férias na Disney|🎢;Nunca mais pegar fila|🚶|Nunca mais pegar trânsito|🚦'''
def escolha(P,modo,aj):
    modo=modo.replace('tema-','');aj=aj or (TEMAS[modo][0] if modo in TEMAS else '');n=max(3,min(48,round((medida.segundos()-6)/6.1)));diz(5,'assunto',[f'escolhendo {n} dilemas'],ja=True);ps=[];b=[d.strip().split('|') for d in DIL.split(';')];b=[d for d in b if figuras.nome(d[1]) and figuras.nome(d[3])];random.shuffle(b)
    for _ in range(1+(n>20)+(n>38) if len(aj)>3 or n>len(b) else 0):
        g=_g()
        try:j=dic(g.ia(f"""Crie {min(26,n+4)} dilemas divertidos de "o que você prefere" para um Short brasileiro{f' sobre: {aj}' if aj else ''}. As duas opções precisam ser igualmente tentadoras ou igualmente ruins, para dividir os comentários. Nada de política, religião, corpo, sexo, violência, crianças ou marca. Cada opção com até 26 letras e 1 emoji comum que a represente. Não repita: {json.dumps([p[0] for p in ps][:40],ensure_ascii=False)}. JSON: {{"dilemas":[{{"a":"","ea":"","b":"","eb":""}}]}}""",1),'dilemas')
        except Exception as e:print('  dilemas:',e);j={}
        for d in j.get('dilemas') or []:
            try:
                e=[next(x for x in figuras.RE.findall(str(d[k])) if figuras.nome(x)) for k in('ea','eb')];t=[g.limpo(re.sub(figuras.RE,'',str(d[k])))[:30] for k in('a','b')]
                if all(2<len(x) for x in t) and not any(t[0].lower()==p[0].lower() for p in ps):ps.append([t[0],e[0],t[1],e[1]])
            except (KeyError,StopIteration):continue
        if ps:
            import agentes
            try:pr=agentes.guardiao(g.ia,g.dados,{'dilemas':ps})
            except Exception:pr=None
            if pr and pr[1]:ps=[p for p in ps if not any(p[0].lower() in x.lower() or p[2].lower() in x.lower() for x in pr[1])]
    if len(ps)<n:ps+=[d for d in b if d not in ps][:n-len(ps)]
    ps=ps[:n];n=len(ps);falas=[{'cena':'abre','texto':random.choice(['O que você prefere? Você só tem três segundos.','Isso ou aquilo? Responda sem pensar.']),'pausa':.25}];ef=[{'cena':'abre','som':'tcham','em':.1,'vol':.35}];js='CENAS.abre=abreEscolha;CENAS.fim=fimEscolha;'
    for i,(a,_,b,_) in enumerate(ps):
        c=f'q{i}';falas+=[{'cena':c,'texto':a+'...','pausa':.18},{'cena':c,'texto':'ou '+b[0].lower()+b[1:]+'?','pausa':2.7}];js+=f"CENAS.{c}=(x,u,d)=>dilema(x,u,d,{i});";ef+=[{'cena':c,'som':'baque','fala':1,'em':0,'vol':.35}]+[{'cena':c,'som':'tique','fim':1,'em':.4+k*.75,'vol':.45} for k in range(3)]
    falas.append({'cena':'fim','texto':'Comente suas escolhas. Vamos ver se a gente combina.' if n<=6 else 'Qual foi a escolha mais difícil? Comente o número dela.'});ef.append({'cena':'fim','som':'tcham','em':.05,'vol':.4});a,b=ps[0][0],ps[0][2];nq=sum('Isso ou aquilo' in str(t) for t in usados())
    tit=[f'{a} ou {b[0].lower()+b[1:]}? Responda em 3 SEGUNDOS','O que você prefere? dilemas para responder rápido',f'Isso ou aquilo: {n} escolhas IMPOSSÍVEIS']
    tit+=[f"{x[0]} ou {x[2][0].lower()+x[2][1:]}? Só uma opção" for x in ps[1:4]]+['Você consegue escolher em 3 segundos?']
    pag={'titulos':tit,'descricao':f'{n} dilemas, três segundos para cada um. Comente suas escolhas na ordem e veja quem pensa igual a você.','hashtags':['#issoouaquilo','#oquevoceprefere','#desafio','#quiz',*(['#shorts'] if not medida.deitado() and medida.segundos()<=180 else ['#desafiobrasil'])],'busca':['o que você prefere','isso ou aquilo','dilemas','desafio de escolhas','você prefere'],'fixado':f'Primeira: {a} ou {b[0].lower()+b[1:]}?','respostas':[{'cliente':'Difícil demais','resposta':'Qual foi o mais difícil para você?'}]}
    salva(P,f'Isso ou aquilo {nq+1}: {a} ou {b[0].lower()+b[1:]}','curiosidades','escolha',falas,{'ds':ps},js,pag,random.choice(CORES),'Dilema rápido divide opiniões e enche os comentários.',capa={'cena':'q0','em':1.9},efeitos=ef,sem=['abre','fim']+[f'q{i}' for i in range(n)],bpm=120,emojis=''.join(p[1]+p[3] for p in ps)+'🤔🔥💬')
# ---------- corrida de dados ----------
IND={'populacao':('SP.POP.TOTL','População','pessoas','Os países com mais gente','quem tem mais gente',1960),'pib':('NY.GDP.MKTP.CD','Economia (PIB)','dólares','As maiores economias','quem produz mais riqueza',1970),'exporta':('TX.VAL.MRCH.CD.WT','Exportações','dólares','Os maiores exportadores','quem mais exporta',1970),'voos':('IS.AIR.PSGR','Viajantes de avião','passageiros','Os campeões de viagens de avião','quem mais transporta gente de avião',1973),'cidades':('SP.URB.TOTL','População nas cidades','pessoas','As maiores populações urbanas','quem tem mais gente morando em cidades',1960),'celular':('IT.CEL.SETS','Linhas de celular','linhas','Os países com mais celulares','quem tem mais celulares',1995)}
REG={'mundo':('','do mundo'),'latina':('LCN','da América Latina'),'africa':('SSF','da África Subsaariana'),'europa':('ECS','da Europa e Ásia Central')}
def ordinal(n):
    D=['','décimo','vigésimo','trigésimo','quadragésimo','quinquagésimo','sexagésimo','septuagésimo','octogésimo','nonagésimo']
    return ORD[n-1] if n<=10 else 'centésimo' if n==100 else 'lá embaixo' if n>100 else (D[n//10]+(' '+ORD[n%10-1] if n%10 else '')) 
def nomes():
    from babel import Locale
    t=dict(Locale('pt','BR').territories);t.update({p['iso'].upper():p['nome'] for p in pa.P});t.update(CD='RD do Congo',CG='Congo',HK='Hong Kong',MO='Macau',PS='Palestina',PR='Porto Rico',BA='Bósnia',TW='Taiwan');return t
def valor(v,un):
    for lim,s,p in((1e12,'trilhão','trilhões'),(1e9,'bilhão','bilhões'),(1e6,'milhão','milhões'),(1e3,'mil','mil')):
        if v>=lim:
            n=v/lim;t=f'{n:.2f}' if n<10 and lim>1e6 else f'{n:.0f}' if n>=10 else f'{n:.1f}';t=re.sub(r'\.?0+$','',t) if '.' in t else t;s_=s if float(t)<2 else p;return f"{t.replace('.',',')} {s_}"+(f' de {un}' if lim>=1e6 else f' {un}')
    return f'{v:.0f} {un}'
def baixa_wb(ind):
    g=_g();b='https://api.worldbank.org/v2/country/';ps=json.loads(g.tenta(g.baixa,b+'all?format=json&per_page=400',t=40))[1];reg={p['iso2Code']:p['region']['id'].strip() for p in ps if p['region']['id'].strip() not in('','NA')}
    d={}
    for x in json.loads(g.tenta(g.baixa,f'{b}all/indicator/{ind}?format=json&per_page=20000',t=90,lim=30_000_000))[1]:
        i=x['country']['id']
        if i in reg and x['value'] is not None:d.setdefault(i,{})[int(x['date'])]=float(x['value'])
    return d,reg
def corrida(P,modo,aj,fonte=None):
    g=_g();ja=' | '.join(map(str,usados()[:25]));op=[(i,r) for i in IND for r in REG];mo=(modo or '').split('-');cand=[(i,r) for i,r in op if (mo[0] in('',i)) and (len(mo)<2 or mo[1]==r)] or op;random.shuffle(cand);cand.sort(key=lambda c:(f"{IND[c[0]][3]} {REG[c[1]][1]}" in ja,c[1]!='mundo' and random.random()<.35));i,r=cand[0];cod,nm,un,tit,oq,y0=IND[i];cr,lug=REG[r]
    diz(5,'assunto',[f'corrida: {tit} {lug}','baixando os dados do Banco Mundial'],ja=True)
    try:d,reg=(fonte or globals()["baixa_wb"])(cod)
    except Exception as e:raise g.Erro(f'O Banco Mundial não respondeu agora ({type(e).__name__}). Tente de novo em alguns minutos ou escolha Quiz.')
    d={k:v for k,v in d.items() if not cr or reg.get(k)==cr};N=nomes();d={k:v for k,v in d.items() if (pa.B/f'{k.lower()}.svg').exists() and k in N}
    qt=lambda y:sum(y in v for v in d.values());mx=max(map(qt,range(1960,2031)),default=0);anos=[y for y in range(y0,2031) if qt(y)>=mx*.8]
    if len(d)<12 or len(anos)<15:raise g.Erro('Faltaram dados para esta corrida. Escolha outro tema.')
    y0,y1=anos[0],anos[-1];gr=sorted((k for k in d if y1 in d[k]),key=lambda k:-d[k][y1])[:10];y0=next((y for y in anos if y1-y>=14 and sum(y in d[k] for k in gr)>=9),y0)
    def val(k,y):
        v=d[k]
        if y in v:return v[y]
        a=[q for q in v if q<y];b=[q for q in v if q>y]
        if not a or not b or min(b)-max(a)>4:return None
        a,b=max(a),min(b);return v[a]+(v[b]-v[a])*(y-a)/(b-a)
    S={k:[val(k,y) for y in range(y0,y1+1)] for k in d};top=lambda n:sorted((k for k in S if S[k][n] is not None),key=lambda k:-S[k][n]);T=[top(n) for n in range(y1-y0+1)];quem={k for t in T for k in t[:11]}
    ev=[]
    for n in range(2,len(T)-2):
        for pos in range(6):
            a=T[n][pos]
            if pos+1>=len(T[n]) or a in T[n-1][:pos+1] or a not in T[n-1]:continue
            # só conta ultrapassagem que se mantém nos 2 anos seguintes, contra um país que já tinha dado
            b=next((x for x in T[n-1][:pos+1] if x in T[n] and T[n].index(x)>pos),None)
            if b and T[n+1][:pos+1].count(a) and T[n+2][:pos+1].count(a):ev.append((n,(60 if pos==0 else 22-pos*3)+(18 if 'BR' in(a,b) else 0)+random.random()*3,a,b,pos))
    ev.sort(key=lambda e:-e[1]);esc=[];sg=medida.segundos();qe=max(1,min(26,round((sg-19)/5.2)));mn=max(1,min((y1-y0)//9 if qe<6 else 99,round((y1-y0)/(qe*1.5+1))))
    for e in ev:
        if len(esc)<qe and all(abs(e[0]-x[0])>=mn for x in esc) and mn<=e[0]<=len(T)-1-mn//2 and not any({e[2],e[3]}=={x[2],x[3]} for x in esc):esc.append(e)
    esc.sort();pl=lambda k,v:v+('m' if k in('US','NL','PH','AE','MV','SC','KM') else '');l0=T[0][0];l1=T[-1][0];F=[(0,f'Em {y0}, {N[l0]} {pl(l0,'lidera')} com {valor(S[l0][0],un)}.')]
    for n,_,a,b,pos in esc:F.append((n,f'{y0+n}: {N[a]} {pl(a,'passa')} {N[b]} e {pl(a,'assume')} a liderança!' if pos==0 else random.choice([f'{y0+n}: {N[a]} {pl(a,'ultrapassa')} {N[b]} e {pl(a,'chega')} ao {ORD[pos]} lugar.',f'Em {y0+n}, {N[a]} {pl(a,'deixa')} {N[b]} para trás.'])))
    if len(F)<qe+1:
        k=max(3,min(12,qe))
        for n in [len(T)*i//k for i in range(1,k)]:
            if len(F)<qe+1 and all(abs(n-x[0])>=max(2,mn) for x in F) and n<len(T)-2:F.append((n,f'Em {y0+n}, o top 3 é {N[T[n][0]]}, {N[T[n][1]]} e {N[T[n][2]]}.'))
        F.sort()
    F.append((len(T)-1,f'{y1}: {N[l1]} {pl(l1,'termina')} em primeiro, com {valor(S[l1][-1],un)}.'))
    br=T[-1].index('BR')+1 if 'BR' in T[-1] and r!='europa' and r!='africa' else 0;falas=[{'cena':'abre','texto':f"{oq[0].upper()+oq[1:]}? A corrida {'do mundo todo' if r=='mundo' else lug}, ano a ano.",'pausa':.2}]
    falado=sum(len(t) for _,t in F)/14.5+8;pz=max(.9,min(6,(sg-falado)/len(F)))
    for k,(n,t) in enumerate(F):falas.append({'cena':'corre','texto':t,'dito':t.replace(':',','),'pausa':round(pz,2) if k<len(F)-1 else 1.1})
    fim=(f'O Brasil terminou em {ORD[br-1]}. ' if 1<br<=10 else ''  if br==1 else f'O Brasil terminou em {br}º. ' if 0<br<=100 else '')+'Qual país te surpreendeu?';falas.append({'cena':'fim','texto':fim,'dito':re.sub(r'(\d+)º',lambda m:ordinal(int(m[1])),fim)})
    dados={'tit':f'{tit} {lug}','nm':nm,'un':un,'y0':y0,'y1':y1,'v':{k:[None if v is None else float(f'{v:.5g}') for v in S[k]] for k in quem},'n':{k:N[k] for k in quem},'f':{k:pa.bandeira(k.lower()) for k in quem},'anc':[n for n,_ in F],'br':br,'fim':T[-1][:10]}
    ef=[{'cena':'abre','som':'tcham','em':.1,'vol':.35}]+[{'cena':'corre','som':'sino' if k else 'pop','fala':k,'em':-.05,'vol':.4} for k in range(1,len(F))]+[{'cena':'fim','som':'tcham','em':.05,'vol':.4}]
    pag={'titulos':[f'{tit} {lug}: {y0} a {y1}, a VIRADA surpreende',f'{y0} a {y1}: {tit.lower()} {lug}',f'Quem lidera? {tit} {lug} ano a ano',f'De {N[l0]} a {N[l1]}: {tit.lower()} {lug}' if l0!=l1 else f'Ninguém alcança {N[l1]}? {tit} {lug}',f'{tit} {lug} desde {y0}: veja quem subiu'],'descricao':f"A corrida de {nm.lower()} {lug}, de {y0} a {y1}, com dados abertos do Banco Mundial. {N[l0]} {pl(l0,'começa')} na frente e {N[l1]} {pl(l1,'termina')} em primeiro."+f"\n\nFonte: Banco Mundial, indicador {cod}.",'hashtags':['#dados','#curiosidades','#geografia','#ranking',*(['#shorts'] if not medida.deitado() and medida.segundos()<=180 else ['#desafiobrasil'])],'busca':[nm.lower()+' por país','ranking de países','corrida de barras','maiores países','dados do banco mundial'],'fixado':'Qual país mais te surpreendeu nesta corrida?','respostas':[{'cliente':'De onde são os dados?','resposta':f'Do Banco Mundial, indicador {cod}. São dados abertos.'}]}
    salva(P,f'{tit} {lug}: {y0} a {y1}','curiosidades','corrida',falas,dados,'CENAS.abre=abreCorrida;CENAS.corre=corrida;CENAS.fim=fimCorrida;',pag,random.choice(CORES[:2]+CORES[3:4]),f'Ranking em movimento, com dados do Banco Mundial de {y0} a {y1}.',[{'fato':t,'fonte':'Banco Mundial','url':'https://data.worldbank.org/indicator/'+cod} for _,t in F],capa={'cena':'corre','em':2.2},efeitos=ef,legy=1015 if medida.deitado() else 1530,sem=['abre','fim'],bpm=122,emojis='🏆🌎')
def monta(P):
    import agentes
    t=os.environ['TIPO'];m=os.environ.get('UNIVERSO','').strip();aj=_g().limpo(os.environ.get('AJUDA',''))[:300]
    {'quiz':quiz,'escolha':escolha,'corrida':corrida}[t](P,m,aj);R=json.loads((P/'roteiro.json').read_text());F=json.loads((P/'ficha.json').read_text())
    agentes.agente('pauta','ok',F['tema']['titulo']);agentes.agente('roteiro','ok',R['falas'][0]['texto'])
    if t=='corrida':agentes.agente('checa','ok','cada frase saiu direto dos dados do Banco Mundial')
    elif t=='quiz' and (moldes.eh(m) or m in('','bandeiras','capitais')):agentes.agente('checa','ok','respostas saíram de lista fixa, nada inventado na hora')
    diz(26,None,['escolhido: '+F['tema']['titulo'],F['porque']]+[f['texto'] for f in R['falas'][:6]],ja=True,titulo=F['tema']['titulo'],falas=[['',f['texto']] for f in R['falas']])
