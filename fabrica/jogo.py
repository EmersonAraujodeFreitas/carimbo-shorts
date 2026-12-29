"""Formatos animados por código: quiz, corrida de dados e isso ou aquilo. Não usam imagem de IA nem atores."""
import os,json,random,re,time
from pathlib import Path
import paises as pa,figuras
from andamento import diz
AQUI=Path(__file__).parent
NOMES={'bandeiras':'Bandeiras','capitais':'Capitais','emojis':'Emojis','gerais':'Conhecimentos gerais'}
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
    sem_=random.randrange(9973);nar={'narrador':{'tipo':'narrador','voz':random.choice(['Sadaltager','Charon','Puck']),'jeito':'como apresentador de programa de perguntas, animado, rápido e simpático'}}
    fig=figuras.figuras(emojis) if emojis else {}
    (P/'cenas.js').write_text((AQUI/'jogo.js').read_text()+f"\nliga({json.dumps({'cor':cor,**dados},ensure_ascii=False)},{json.dumps(fig,ensure_ascii=False)});\n{js}".replace('</','<\\/'))
    tons,mel=[([55,55,65.4,49],[4,6,4.76,6,4,7.13,6,4.76]),([49,58.27,65.4,58.27],[4,4.76,6,8,6,4.76,4,6]),([55,65.4,73.42,49],[4,6,8,6,7.13,6,4.76,4])][sem_%3]
    (P/'roteiro.json').write_text(json.dumps({'titulo':titulo,'cat':cat,'jogo':True,'vozreserva':True,'velocidade':1.14,'elenco':nar,'bpm':bpm,'tons':tons,'melodia':mel,'semente':sem_,'cores':[cor[1],cor[2],cor[3]],'destaque':cor[2],'legendaY':legy,'semLegenda':list(sem),'capa':capa or 1.2,'falas':falas,'efeitos':list(efeitos)},ensure_ascii=False,indent=1))
    pag['titulos']=[t[:95] for t in pag['titulos']]
    (P/'ficha.json').write_text(json.dumps({'tema':{'titulo':titulo,'cat':cat,'tipo':tipo},'porque':porque,'pagina':pag,'comercial':{'fixado':pag.pop('fixado'),'respostas':pag.pop('respostas',[]),'autorizacao':'Este vídeo é todo original. Não precisa de autorização.'},'espiao':{'fatos':list(fatos)[:8],'ja_fizeram':[],'brecha':porque,'cuidado':'Assista antes de programar.'}},ensure_ascii=False,indent=1))
    (P/'jogo.json').write_text('1');print('  jogo:',titulo,len(falas),'falas')
# ---------- quiz ----------
def _opcoes(certa,erradas):
    o=[certa]+erradas;random.shuffle(o);return o,o.index(certa)
def _paises(modo,n):
    ps=[p for p in pa.P if p['dif'] and not (modo=='capitais' and (p['nome'] in p['cap'] or p['nome']=='Uruguai'))];esc=[]
    for d,q in((1,2),(2,2),(3,1)):esc+=random.sample([p for p in ps if p['dif']==d],q)
    r=[]
    for p in esc[:n]:
        viz=[x for x in ps if x['iso']!=p['iso'] and abs(x['dif']-p['dif'])<=1 and not pa.parecido(p['iso'],x['iso'])];random.shuffle(viz);er=[]
        for x in viz:
            if len(er)<2 and not any(pa.parecido(x['iso'],y['iso']) for y in er):er.append(x)
        k='nome' if modo=='bandeiras' else 'cap';op,c=_opcoes(p[k],[x[k] for x in er]);r.append({'img':pa.bandeira(p['iso']),'texto':'' if modo=='bandeiras' else p['nome'],'op':op,'certa':c,'dif':p['dif'],'res':p[k]+'!','fato':f"A bandeira é de {p['nome']}." if modo=='bandeiras' else f"A capital de {p['nome']} é {p['cap']}."})
    return r
def _ia(modo,aj):
    g=_g();hist=usados()[:60];ped={'emojis':'adivinhas com emojis. Cada pergunta tem "emojis": 3 ou 4 emojis comuns que representam a resposta. Misture ditados populares brasileiros, filmes muito famosos, comidas e expressões. "pergunta" é curta, ex.: Que filme é esse?','gerais':'perguntas de conhecimentos gerais com resposta única, estável e fácil de conferir (ciência, natureza, geografia, corpo humano, história antiga, animais). Nada que mude com o tempo, recorde disputado, política, religião ou saúde. "emojis": 1 emoji do assunto'}[modo]
    base=f"""Crie um quiz brasileiro de YouTube Shorts com 9 {ped}.
{('O dono do canal pediu este tema: '+aj) if aj else ''}
Pergunta com até 60 letras. Exatamente 3 opções com até 22 letras, só uma certa e as outras claramente erradas, porém plausíveis. Vá do fácil ao difícil. Não repita: {json.dumps(hist[:30],ensure_ascii=False)}
"curta": a resposta em até 5 palavras, seguida de um detalhe verdadeiro curto de até 6 palavras, para ser dita em voz alta.
JSON: {{"titulo":"tema em até 26 letras","perguntas":[{{"pergunta":"","emojis":"","opcoes":["","",""],"certa":0,"dif":1,"curta":""}}]}}"""
    for v in range(3):
        j=dic(g.ia(base,.95),'perguntas');qs=[]
        for q in (j.get('perguntas') or [])[:12]:
            try:
                op=[g.limpo(str(o))[:26] for o in q['opcoes']];c=int(q['certa']);em=''.join(e for e in figuras.RE.findall(str(q.get('emojis',''))) if figuras.nome(e))
                if len(op)==3 and len(set(o.lower() for o in op))==3 and 0<=c<3 and 5<len(q['pergunta'])<=75 and em:qs.append({'pergunta':g.limpo(q['pergunta']),'emojis':em,'op':op,'certa':c,'dif':max(1,min(3,int(q.get('dif') or 2))),'curta':g.limpo(str(q.get('curta') or op[c]))[:90]})
            except (KeyError,ValueError,TypeError):continue
        if len(qs)<5:continue
        # dois robôs respondem sem ver o gabarito; só fica o que os dois acertam
        import agentes;agentes.agente('checa','vez','respondendo o quiz sem ver o gabarito')
        def prova(n):
            r=dic(g.ia(f"Responda este quiz. {'Desconfie de pegadinha.' if n else ''} Se a pergunta tiver mais de uma resposta certa, nenhuma, ou se você não tiver certeza absoluta, use -1. Confira também o detalhe: \"detalhe_ok\" é false se ele não for comprovadamente verdadeiro.\n"+json.dumps([{'n':i,'pergunta':q['pergunta'],'emojis':q['emojis'] if modo=='emojis' else '','opcoes':q['op'],'detalhe':q['curta']} for i,q in enumerate(qs)],ensure_ascii=False)+'\nJSON: {"respostas":[{"n":0,"opcao":0,"detalhe_ok":true}]}',.1),'respostas');return {int(x['n']):(int(x['opcao']),x.get('detalhe_ok') is not False) for x in r.get('respostas') or [] if str(x.get('n')).isdigit()}
        try:a,b=prova(0),prova(1)
        except (ValueError,TypeError,KeyError):continue
        ok=[]
        for i,q in enumerate(qs):
            x,y=a.get(i,(-1,0)),b.get(i,(-1,0))
            if x[0]==y[0]==q['certa']:ok.append(q if x[1] and y[1] else {**q,'curta':q['op'][q['certa']]+'!'})
        agentes.agente('checa','ok' if len(ok)>=5 else 'volta',f'{len(ok)} de {len(qs)} perguntas passaram na prova cega')
        if len(ok)>=5:
            ok=sorted(ok,key=lambda q:q['dif'])[:5];r=[]
            for q in ok:o,c=_opcoes(q['op'][q['certa']],[x for i,x in enumerate(q['op']) if i!=q['certa']]);r.append({'emojis':figuras.RE.findall(q['emojis'])[:4 if modo=='emojis' else 1],'texto':q['pergunta'],'op':o,'certa':c,'dif':q['dif'],'res':q['curta'],'fato':q['pergunta']+' '+q['curta']})
            return r,g.limpo(str(j.get('titulo') or NOMES[modo]))[:30]
    raise g.Erro('As perguntas não passaram na conferência. Toque em Gerar de novo ou escolha Bandeiras.')
def quiz(P,modo,aj):
    if modo not in NOMES:modo=random.choice(['bandeiras','capitais'])
    diz(5,'assunto',['montando o quiz: '+NOMES[modo]],ja=True);ts=NOMES[modo]
    if modo in('bandeiras','capitais'):qs=_paises(modo,5)
    else:qs,ts=_ia(modo,aj)
    per={'bandeiras':['De que país é esta bandeira?','E esta aqui?','Agora ficou mais difícil.','Esta é bem difícil.','A última é para gênios.'],'capitais':None}.get(modo)
    ab=random.choice({'bandeiras':['Só uma em cada dez pessoas acerta as cinco bandeiras.','Você reconhece estas cinco bandeiras?'][1:]+['Duvido você acertar estas cinco bandeiras.'],'capitais':['Duvido você saber estas cinco capitais.','Quantas capitais você acerta de cinco?'],'emojis':['Duvido você decifrar estes cinco emojis.','Descubra a resposta só pelos emojis.'],'gerais':['Duvido você acertar estas cinco perguntas.','Cinco perguntas. Quantas você acerta?']}[modo])
    falas=[{'cena':'abre','texto':ab,'pausa':.25}];ef=[{'cena':'abre','som':'tcham','em':.1,'vol':.35}];js="CENAS.abre=abreQuiz;CENAS.fim=fimQuiz;"
    for i,q in enumerate(qs):
        c=f'q{i}';per_=per[i] if per else f"Qual é a capital de {q['texto']}?" if modo=='capitais' else q['texto'];falas+=[{'cena':c,'texto':per_,'pausa':3.15},{'cena':c,'texto':q['res'],'pausa':.55}];js+=f"CENAS.{c}=(x,u,d)=>pergunta(x,u,d,{i});"
        ef+=[{'cena':c,'som':'tique','fala':1,'em':-3+k,'vol':.5} for k in range(3)]+[{'cena':c,'som':'acerto','fala':1,'em':-.02,'vol':.6}]
        if modo=='capitais':q['texto']='Capital: '+q['texto']
    falas.append({'cena':'fim','texto':random.choice(['Quantas você acertou? Conta nos comentários.','Acertou quantas? Comenta e desafia um amigo.'])});ef.append({'cena':'fim','som':'tcham','em':.05,'vol':.4})
    pp={'bandeiras':'bandeira','capitais':'capital','emojis':'emoji','gerais':'pergunta'}[modo];d5=qs[-1]['fato']
    tit={'bandeiras':['Você acerta as 5 BANDEIRAS? A última é a mais difícil','Quiz de bandeiras: de que país é esta?','Teste rápido: 5 bandeiras em 40 segundos'],'capitais':['Você sabe estas 5 CAPITAIS? A última é difícil','Quiz de capitais: quantas você acerta?','Teste rápido: 5 capitais do mundo em 40 segundos'],'emojis':['Adivinhe só pelos EMOJIS: quantos você acerta?','Quiz de emojis: a última é difícil','Você decifra estes 5 desafios de emojis?'],'gerais':[f'Quiz: {ts}. Você acerta as 5?','5 perguntas de conhecimentos gerais: quantas você ACERTA?','Teste rápido: a última pergunta é difícil']}[modo];n=sum('uiz' in str(t) for t in usados());random.shuffle(tit)
    pag={'titulos':tit,'descricao':f"Quiz de {ts.lower()} com 5 perguntas e 3 segundos para responder cada uma. Conte nos comentários quantas você acertou e marque um amigo para tentar também."+('\n\nBandeiras: projeto flag-icons.' if modo in('bandeiras','capitais') else ''),'hashtags':['#quiz','#desafio',{'bandeiras':'#bandeiras','capitais':'#geografia','emojis':'#emojis','gerais':'#conhecimentosgerais'}[modo],'#curiosidades','#shorts'],'busca':['quiz','quiz de '+ts.lower(),'teste de conhecimento','desafio','perguntas e respostas','quiz brasil'],'fixado':'Quantas você acertou de 5? Seja sincero.','respostas':[{'cliente':'Acertei todas','resposta':'Muito bom! Qual tema você quer no próximo quiz?'},{'cliente':'Errei a última','resposta':'Ela era a mais difícil mesmo. '+d5}]}
    salva(P,f'Quiz {n+1}: {ts}','curiosidades','quiz',falas,{'qs':qs,'tema':ts,'pp':pp},js,pag,random.choice(CORES),f'Quiz prende até o fim e gera comentário. Tema: {ts}.',[{'fato':q['fato'],'fonte':'lista de países' if modo in('bandeiras','capitais') else 'conferida por 2 robôs','url':''} for q in qs],capa={'cena':'q0','em':1.6},efeitos=ef,sem=['abre','fim']+[f'q{i}' for i in range(5)],bpm=116,emojis=''.join(''.join(q.get('emojis',[])) for q in qs)+'🏆🤔🔥🧠😅🎯')
# ---------- isso ou aquilo ----------
DIL='''Viajar para o passado|🏛️|Viajar para o futuro|🚀;Nunca mais comer doce|🍫|Nunca mais comer salgado|🍟;Falar todas as línguas|💬|Falar com os animais|🐶;Morar na praia|🏖️|Morar na montanha|🏔️;Ter dinheiro infinito|💰|Ter tempo infinito|⏳;Voar|🦅|Ficar invisível|👻;Viver sem internet|📵|Viver sem música|🔇;Só pizza para sempre|🍕|Só hambúrguer para sempre|🍔;Verão o ano todo|☀️|Inverno o ano todo|❄️;Ler pensamentos|🧠|Ver o futuro|🔮;Ter um dragão|🐉|Ter um dinossauro|🦖;Acordar cedo sempre|🌅|Dormir tarde sempre|🌙;Ser famoso|🌟|Ser anônimo e rico|🕶️;Viver no espaço|🛸|Viver no fundo do mar|🐙;Perder o celular|📱|Perder a carteira|👛;Um milhão agora|💵|Mil por dia para sempre|📈;Nunca mais ver filmes|🎬|Nunca mais ver séries|📺;Ter 10 cachorros|🐕|Ter 10 gatos|🐈;Ser super forte|💪|Ser super rápido|⚡;Café para sempre|☕|Refrigerante para sempre|🥤;Nunca sentir frio|🧊|Nunca sentir calor|🔥;Saber tudo|📚|Ter tudo|🎁;Chocolate|🍫|Sorvete|🍦;Carro voador|🚗|Teletransporte|🌀;Rir em hora errada|😂|Chorar em hora errada|😭;Viver 200 anos|🎂|Voltar aos 10 anos|🧒;Férias em Paris|🗼|Férias na Disney|🎢;Nunca mais pegar fila|🚶|Nunca mais pegar trânsito|🚦'''
def escolha(P,modo,aj):
    diz(5,'assunto',['escolhendo os dilemas'],ja=True);ps=[]
    if len(aj)>3:
        g=_g()
        try:j=dic(g.ia(f"""Crie 9 dilemas divertidos de "o que você prefere" para um Short brasileiro{f' sobre: {aj}' if aj else ''}. As duas opções precisam ser igualmente tentadoras ou igualmente ruins, para dividir os comentários. Nada de política, religião, corpo, sexo, violência, crianças ou marca. Cada opção com até 26 letras e 1 emoji comum que a represente. JSON: {{"dilemas":[{{"a":"","ea":"","b":"","eb":""}}]}}""",1),'dilemas')
        except Exception as e:print('  dilemas:',e);j={}
        for d in j.get('dilemas') or []:
            try:
                e=[next(x for x in figuras.RE.findall(str(d[k])) if figuras.nome(x)) for k in('ea','eb')];t=[g.limpo(re.sub(figuras.RE,'',str(d[k])))[:30] for k in('a','b')]
                if all(2<len(x) for x in t):ps.append([t[0],e[0],t[1],e[1]])
            except (KeyError,StopIteration):continue
        if ps:
            import agentes
            try:pr=agentes.guardiao(g.ia,g.dados,{'dilemas':ps})
            except Exception:pr=None
            if pr and pr[1]:ps=[p for p in ps if not any(p[0].lower() in x.lower() or p[2].lower() in x.lower() for x in pr[1])]
    if len(ps)<6:
        b=[d.strip().split('|') for d in DIL.split(';')];b=[d for d in b if figuras.nome(d[1]) and figuras.nome(d[3])];random.shuffle(b);ps+=[d for d in b if d not in ps][:6-len(ps)]
    ps=ps[:6];falas=[{'cena':'abre','texto':random.choice(['O que você prefere? Você só tem três segundos.','Isso ou aquilo? Responda sem pensar.']),'pausa':.25}];ef=[{'cena':'abre','som':'tcham','em':.1,'vol':.35}];js='CENAS.abre=abreEscolha;CENAS.fim=fimEscolha;'
    for i,(a,_,b,_) in enumerate(ps):
        c=f'q{i}';falas+=[{'cena':c,'texto':a+'...','pausa':.18},{'cena':c,'texto':'ou '+b[0].lower()+b[1:]+'?','pausa':2.7}];js+=f"CENAS.{c}=(x,u,d)=>dilema(x,u,d,{i});";ef+=[{'cena':c,'som':'baque','fala':1,'em':0,'vol':.35}]+[{'cena':c,'som':'tique','fim':1,'em':.4+k*.75,'vol':.45} for k in range(3)]
    falas.append({'cena':'fim','texto':'Comente suas seis escolhas. Vamos ver se a gente combina.'});ef.append({'cena':'fim','som':'tcham','em':.05,'vol':.4});a,b=ps[0][0],ps[0][2];n=sum('Isso ou aquilo' in str(t) for t in usados())
    tit=[f'{a} ou {b[0].lower()+b[1:]}? Responda em 3 SEGUNDOS','O que você prefere? 6 dilemas para responder rápido','Isso ou aquilo: 6 escolhas IMPOSSÍVEIS']
    pag={'titulos':tit,'descricao':'Seis dilemas, três segundos para cada um. Comente suas escolhas na ordem e veja quem pensa igual a você.','hashtags':['#issoouaquilo','#oquevoceprefere','#desafio','#quiz','#shorts'],'busca':['o que você prefere','isso ou aquilo','dilemas','desafio de escolhas','você prefere'],'fixado':f'Primeira: {a} ou {b[0].lower()+b[1:]}?','respostas':[{'cliente':'Difícil demais','resposta':'Qual foi o mais difícil para você?'}]}
    salva(P,f'Isso ou aquilo {n+1}: {a} ou {b[0].lower()+b[1:]}','curiosidades','escolha',falas,{'ds':ps},js,pag,random.choice(CORES),'Dilema rápido divide opiniões e enche os comentários.',capa={'cena':'q0','em':1.9},efeitos=ef,sem=['abre','fim']+[f'q{i}' for i in range(6)],bpm=120,emojis=''.join(p[1]+p[3] for p in ps)+'🤔🔥💬')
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
    ev.sort(key=lambda e:-e[1]);esc=[];mn=max(3,(y1-y0)//9)
    for e in ev:
        if len(esc)<5 and all(abs(e[0]-x[0])>=mn for x in esc) and mn<=e[0]<=len(T)-1-mn//2 and not any({e[2],e[3]}=={x[2],x[3]} for x in esc):esc.append(e)
    esc.sort();pl=lambda k,v:v+('m' if k in('US','NL','PH','AE','MV','SC','KM') else '');l0=T[0][0];l1=T[-1][0];F=[(0,f'Em {y0}, {N[l0]} {pl(l0,'lidera')} com {valor(S[l0][0],un)}.')]
    for n,_,a,b,pos in esc:F.append((n,f'{y0+n}: {N[a]} {pl(a,'passa')} {N[b]} e {pl(a,'assume')} a liderança!' if pos==0 else random.choice([f'{y0+n}: {N[a]} {pl(a,'ultrapassa')} {N[b]} e {pl(a,'chega')} ao {ORD[pos]} lugar.',f'Em {y0+n}, {N[a]} {pl(a,'deixa')} {N[b]} para trás.'])))
    if len(F)<4:
        for n in(len(T)//3,len(T)*2//3):
            if all(abs(n-x[0])>=mn for x in F):F.append((n,f'Em {y0+n}, o top 3 é {N[T[n][0]]}, {N[T[n][1]]} e {N[T[n][2]]}.'))
        F.sort()
    F.append((len(T)-1,f'{y1}: {N[l1]} {pl(l1,'termina')} em primeiro, com {valor(S[l1][-1],un)}.'))
    br=T[-1].index('BR')+1 if 'BR' in T[-1] and r!='europa' and r!='africa' else 0;falas=[{'cena':'abre','texto':f"{oq[0].upper()+oq[1:]}? A corrida {'do mundo todo' if r=='mundo' else lug}, ano a ano.",'pausa':.2}]
    for k,(n,t) in enumerate(F):falas.append({'cena':'corre','texto':t,'dito':t.replace(':',','),'pausa':1.5 if k<len(F)-1 else 1.1})
    fim=(f'O Brasil terminou em {ORD[br-1]}. ' if 1<br<=10 else ''  if br==1 else f'O Brasil terminou em {br}º. ' if 0<br<=100 else '')+'Qual país te surpreendeu?';falas.append({'cena':'fim','texto':fim,'dito':re.sub(r'(\d+)º',lambda m:ordinal(int(m[1])),fim)})
    dados={'tit':f'{tit} {lug}','nm':nm,'un':un,'y0':y0,'y1':y1,'v':{k:[None if v is None else float(f'{v:.5g}') for v in S[k]] for k in quem},'n':{k:N[k] for k in quem},'f':{k:pa.bandeira(k.lower()) for k in quem},'anc':[n for n,_ in F],'br':br,'fim':T[-1][:10]}
    ef=[{'cena':'abre','som':'tcham','em':.1,'vol':.35}]+[{'cena':'corre','som':'sino' if k else 'pop','fala':k,'em':-.05,'vol':.4} for k in range(1,len(F))]+[{'cena':'fim','som':'tcham','em':.05,'vol':.4}]
    pag={'titulos':[f'{tit} {lug}: {y0} a {y1}, a VIRADA surpreende',f'{y0} a {y1}: {tit.lower()} {lug}',f'Quem lidera? {tit} {lug} ano a ano'],'descricao':f"A corrida de {nm.lower()} {lug}, de {y0} a {y1}, com dados abertos do Banco Mundial. {N[l0]} {pl(l0,'começa')} na frente e {N[l1]} {pl(l1,'termina')} em primeiro."+f"\n\nFonte: Banco Mundial, indicador {cod}.",'hashtags':['#dados','#curiosidades','#geografia','#ranking','#shorts'],'busca':[nm.lower()+' por país','ranking de países','corrida de barras','maiores países','dados do banco mundial'],'fixado':'Qual país mais te surpreendeu nesta corrida?','respostas':[{'cliente':'De onde são os dados?','resposta':f'Do Banco Mundial, indicador {cod}. São dados abertos.'}]}
    salva(P,f'{tit} {lug}: {y0} a {y1}','curiosidades','corrida',falas,dados,'CENAS.abre=abreCorrida;CENAS.corre=corrida;CENAS.fim=fimCorrida;',pag,random.choice(CORES[:2]+CORES[3:4]),f'Ranking em movimento, com dados do Banco Mundial de {y0} a {y1}.',[{'fato':t,'fonte':'Banco Mundial','url':'https://data.worldbank.org/indicator/'+cod} for _,t in F],capa={'cena':'corre','em':2.2},efeitos=ef,legy=1530,sem=['abre','fim'],bpm=122,emojis='🏆🌎')
def monta(P):
    import agentes
    t=os.environ['TIPO'];m=os.environ.get('UNIVERSO','').strip();aj=_g().limpo(os.environ.get('AJUDA',''))[:300]
    {'quiz':quiz,'escolha':escolha,'corrida':corrida}[t](P,m,aj);R=json.loads((P/'roteiro.json').read_text());F=json.loads((P/'ficha.json').read_text())
    agentes.agente('pauta','ok',F['tema']['titulo']);agentes.agente('roteiro','ok',R['falas'][0]['texto'])
    if t=='corrida':agentes.agente('checa','ok','cada frase saiu direto dos dados do Banco Mundial')
    elif m in('','bandeiras','capitais') and t=='quiz':agentes.agente('checa','ok','respostas saíram da lista conferida de países')
    diz(26,None,['escolhido: '+F['tema']['titulo'],F['porque']]+[f['texto'] for f in R['falas'][:6]],ja=True,titulo=F['tema']['titulo'],falas=[['',f['texto']] for f in R['falas']])
