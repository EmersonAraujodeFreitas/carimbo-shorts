#!/usr/bin/env python3
"""Novelinha: cria a série (elenco, cenários, trama) e escreve cada capítulo com gancho. Uso: novela.py PASTA"""
import os,sys,json,re,time,urllib.request
from pathlib import Path
import gerar as g,figuras,imagem,agentes,ilustra,cena_viva;from andamento import diz
REAL=ilustra.ESTILO
ESTILOS={'epico':REAL+', high-budget fantasy series, intricate armor and fabrics, magical energy glow','drama':REAL+', high-budget contemporary romance drama series, elegant wardrobe, luxury interiors'}
ESTILOS['donghua']='Premium Chinese 3D donghua animation film still, semi-realistic stylized characters with beautiful detailed faces, individually rendered glossy hair, porcelain skin, intricate costumes and weapons, glowing energy ribbons and particles, epic rim light, deep blue and gold palette, ultra detailed, unreal engine cinematic, sharp focus'
REAIS={'epico','drama'}
UNIV={'donghua':'fantasia de evolução no estilo donghua: um jovem adulto pobre e desprezado, em um mundo que mede todos por níveis (F, E, D, C, B, A, S, SS, SSS), recebe um Sistema que só ele vê, faz a escolha que ninguém entende e desperta um dom de nível SSS. Provas, duelos, rivais arrogantes, mestres incrédulos, recompensas e evolução de armas ou feras','epico':'fantasia épica com pessoas adultas realistas: academias, arenas, reinos flutuantes, feras lendárias, cristais e poderes. A jornada é do desprezado que todos chamam de inútil e que desperta um dom raríssimo. Cada capítulo tem uma humilhação, um teste, uma virada de poder e um inimigo que subestima o herói','drama':'drama moderno com pessoas adultas realistas: empresas, mansões, casamento por contrato, herdeiro escondido, identidade secreta, traição e volta por cima','frutas':'frutas, legumes e outros alimentos com corpo e roupa de gente, em uma cidade luxuosa','pets':'gatos, cachorros e outros bichos com roupa de gente, em um bairro brasileiro','monstros':'monstrinhos fofos e coloridos em uma cidade de fantasia','objetos':'objetos da casa que ganham vida quando ninguém está olhando','gente':'pessoas adultas em animação 3D estilizada, em um drama romântico','herois':'heróis originais e desastrados em uma cidade grande'}
TIPOS=['mulher jovem','mulher madura','homem jovem','homem maduro','homem grave']
EF=['nenhum','poder','tremor','revelacao','raiva','choro','amor','suspense'];MOV=['entra','sai','esq','dir','sobe'];PL=['close','medio','geral','detalhe','cima','baixo']
REGRA="""- Tudo original. Nada de personagem, nome, bordão ou trama de obra existente, nem dos canais de novela de frutas famosos (proibido Moranguete, Abacatudo e parecidos). Nenhuma pessoa real, marca ou lugar comercial real.
- Todos os personagens humanos são adultos, de 25 anos ou mais, com rostos inventados que não lembram ninguém famoso. Em fantasia pode haver duelo de magia, sem sangue nem ferimento em cena. No resto, drama de novela leve: ciúme, segredo, herança, mentira, inveja, reconciliação. Sem sexo, nudez, violência física, sangue, morte em cena, droga, humilhação de aparência, preconceito ou religião."""
def T(v,n):return re.sub('[<>]','',g.limpo(str(v or '')))[:n]
def series():
    r=os.environ.get('GITHUB_REPOSITORY','EmersonAraujodeFreitas/carimbo-shorts')
    try:return json.loads(g.baixa(f'https://raw.githubusercontent.com/{r}/videos/novelas.json?t={int(time.time())}'))
    except Exception:return []
def cria(uni,ideia,ja):
    j=g.ia(f"""Você cria novelinhas verticais brasileiras que viralizam no YouTube Shorts. Universo: {UNIV[uni]}.
{('Ideia do dono do canal: '+ideia) if ideia else 'Invente uma premissa forte, fácil de entender em 5 segundos, com um segredo que todo mundo vai querer descobrir.'}
Não repita estas séries: {', '.join(ja) or 'nenhuma ainda'}.
{REGRA}
- 3 ou 4 personagens bem diferentes entre si em cor, silhueta e roupa: quem sofre, quem engana, quem sabe demais. Nomes brasileiros curtos e divertidos.
- "visual" em inglês, muito específico e fixo: o que ele é, cor, formato, olhos, roupa com cor, acessório. De 25 a 45 palavras. Sempre "adult". Se for gente, inclua idade aproximada, cabelo, olhos, tom de pele e traços marcantes, com variedade de origens.
- 3 ou 4 lugares marcantes. "en" é a descrição visual em inglês, com luz e hora do dia.
JSON: {{"titulo":"até 34 letras","sinopse":"1 frase que dá vontade de assistir","segredo":"a verdade escondida, que só aparece no capítulo 5 ou 6","elenco":[{{"nome":"","papel":"ex.: a noiva enganada","visual":"","tipo":"um de {'|'.join(TIPOS)}","jeito":"como a voz atua, ex.: doce e magoada"}}],"lugares":[{{"nome":"","en":""}}]}}""",1.0)
    el=[{'nome':T(e['nome'],18),'papel':T(e['papel'],34),'visual':T(e['visual'],420),'tipo':e['tipo'] if e.get('tipo') in TIPOS else 'mulher jovem','jeito':T(e.get('jeito'),90)} for e in j['elenco'][:4] if e.get('nome') and e.get('visual')]
    if len(el)<2 or not j.get('titulo'):raise g.Erro('A novelinha não saiu completa. Toque em Gerar de novo.')
    import vozes
    for e,v in zip(el,vozes.distribui([e['tipo'] for e in el])):e['voz']=v
    return {'id':f'{int(time.time()):x}','titulo':T(j['titulo'],40),'universo':uni,'sinopse':T(j.get('sinopse'),200),'segredo':T(j.get('segredo'),400),'elenco':el,'lugares':[{'nome':T(l['nome'],30),'en':T(l['en'],300)} for l in j['lugares'][:4]],'capitulos':[]}
def confere(j,nv,lg=False,tres=False):
    dh=nv['universo']=='donghua'
    A,B,MI,MA,NA=(26,36,270,460,12) if lg else (3,3,55,100,1) if tres else (8,12,75,140,4);er=[];nm={e['nome'] for e in nv['elenco']};lu={l['nome'] for l in nv['lugares']};qs=j.get('quadros') if isinstance(j,dict) and isinstance(j.get('quadros'),list) else [];out=[]
    if not A<=len(qs)<=B:er.append('são exatamente 3 quadros' if tres else f'são {len(qs)} quadros; use de {A+1} a {B-1}')
    for i,q in enumerate(qs):
        t=T(q.get('fala'),260 if tres else 170);n=i+1
        if not t:er.append(f'quadro {n}: sem fala');continue
        mx=33 if tres else 19
        if len(t.split())>mx:er.append(f'quadro {n}: fala com {len(t.split())} palavras; máximo {mx-1}')
        if tres and len(t.split())<15:er.append(f'quadro {n}: fala curta; use de 20 a 30 palavras')
        if figuras.RE.search(t) or re.search(r'[*_#(\[]',t):er.append(f'quadro {n}: tire símbolos e indicações da fala')
        if q.get('quem')!='narrador' and q.get('quem') not in nm:er.append(f'quadro {n}: "quem" precisa ser do elenco ou narrador')
        ps=[p for p in q.get('personagens') or [] if p in nm][:3]
        if q.get('quem') in nm and q['quem'] not in ps:er.append(f"quadro {n}: quem fala precisa aparecer em personagens")
        if len(T(q.get('imagem'),500).split())<8:er.append(f'quadro {n}: descreva melhor a imagem, em inglês')
        out.append({'id':f'i{i}','texto':t,'quem':q.get('quem'),'emocao':T(q.get('emocao'),40),'imagem':T(q.get('imagem'),420),'mostra':t,'sistema':T(q.get('sistema'),46).upper() if dh else '','plano':q.get('plano') if q.get('plano') in PL else 'medio','personagens':ps,'lugar':q.get('lugar') if q.get('lugar') in lu else nv['lugares'][0]['nome'],'mov':q.get('mov') if q.get('mov') in MOV else 'entra','efeito':q.get('efeito') if q.get('efeito') in EF and q.get('efeito')!='nenhum' else ''})
    n=sum(len(o['texto'].split()) for o in out);nar=sum(o['quem']=='narrador' for o in out)
    if out and not MI<=n<=MA:er.append(f'o capítulo tem {n} palavras; use de {MI+10} a {MA-10}')
    NA=round(len(out)*.7) if dh and not tres else NA
    if tres and len(out)==3 and [o['quem']=='narrador' for o in out]!=[False,True,False]:er.append('o quadro 2 é do narrador, com ação e sem ninguém falando; os quadros 1 e 3 são de personagens falando')
    if nar>NA:er.append(f'narrador demais ({nar}); a história anda pelos diálogos, no máximo {NA-1}')
    if sum(o['efeito']=='revelacao' for o in out)>(4 if lg else 2):er.append('poucos efeitos revelacao')
    if len([t for t in j.get('titulos',[]) if 10<=len(str(t))<=70])<3:er.append('dê 3 títulos de 15 a 60 letras')
    return er,out
def capitulo(nv,pedido,lg=False,tres=False):
    epi=nv['universo'] in('epico','donghua');dh=nv['universo']=='donghua'
    agentes.agente('pauta','ok',nv['titulo']+': '+nv['sinopse']);n=len(nv['capitulos'])+1;hist='\n'.join(f"Cap. {c['n']}: {c['resumo']} Gancho: {c['gancho']}" for c in nv['capitulos'][-8:]) or 'É o primeiro.'
    base=f"""Você é o autor de uma novelinha vertical que faz o público implorar pelo próximo capítulo. Escreva o CAPÍTULO {n} de "{nv['titulo']}".
Sinopse: {nv['sinopse']}
Segredo (só você sabe; vá dando pistas): {nv['segredo']}
Elenco: {json.dumps([{k:e[k] for k in('nome','papel','jeito')} for e in nv['elenco']],ensure_ascii=False)}
Lugares: {', '.join(l['nome'] for l in nv['lugares'])}
Capítulos anteriores:
{hist}
{('O dono do canal pediu para este capítulo: '+pedido) if pedido else ''}
{REGRA}
{g.licoes()}
COMO PRENDER
- {'28 a 34 quadros, 300 a 430 palavras no total, 2 a 3 minutos, com 3 ou 4 cenas em lugares diferentes e uma virada em cada uma' if lg else 'Exatamente 3 quadros. Cada quadro é uma tomada contínua, sem corte, de 7 a 10 segundos, com 18 a 26 palavras. Quadros 1 e 3: UMA pessoa do elenco falando com intensidade para alguém ali perto. Quadro 2: "quem" é narrador, ninguém fala na tela, e a imagem é a grande cena de ação da história, com movimento forte do começo ao fim (correr, cair, lutar, algo se quebrar ou despertar). Os três quadros têm lugares ou enquadramentos diferentes e, juntos, contam começo, virada e gancho. A primeira frase de cada quadro prende na hora' if tres else '9 a 11 quadros, 90 a 130 palavras no total, 35 a 50 segundos. Cada quadro é uma tomada filmada de 3 a 6 segundos, com ator de verdade se mexendo e falando'}.
- Quadro 1: já no meio da briga ou da descoberta, em até 10 palavras. Nada de apresentação.
- Logo depois: quem são, o que cada um quer, mostrado no conflito. Cada quadro muda alguma coisa: informação nova, reação ou virada.
- Diálogo curto, brasileiro, com subtexto, humor e exagero de novela. Ninguém explica o que sente. {'O narrador conduz como quem conta a história para um amigo, com ritmo acelerado e suspense, em cerca de metade dos quadros. Os personagens falam nos momentos de confronto.' if dh and not tres else 'O narrador aparece só no quadro 2, com voz de suspense.' if tres else 'Narrador em no máximo '+str(11 if lg else 3)+' quadros, sempre com ação física forte na tela.'}
- Uma virada no meio. Uma revelação maior nos dois últimos quadros, cortada na hora exata. O último quadro é uma fala ou som que abre uma pergunta, sem resposta.
- Se for do capítulo 2 em diante, o quadro 1 retoma o gancho anterior sem resumo.
CÂMERA
- "imagem" em inglês, 20 a 45 palavras: ação, expressão, posição, objeto importante e luz. Chame os personagens pelo nome. Quem fala fica de frente ou três quartos, com a boca visível. Rosto grande no quadro: a câmera grava a boca se mexendo. No máximo 2 personagens por quadro.
- Alterne planos: {', '.join(PL)}. Efeitos com parcimônia: {', '.join(EF)}. "revelacao" é o zoom triplo de novela, só na virada e no gancho. {'"poder" solta raios e energia azul: use no despertar do dom e nos golpes. Mostre feras, multidão reagindo, objetos mágicos e escala grandiosa em planos gerais.' if epi else 'Não use poder.'}
{'- "sistema": texto curto da janela do Sistema, até 42 letras, ex.: TALENTO SSS DESPERTADO. Use em 2 a 4 quadros, nos momentos de escolha, recompensa e evolução. Nos outros, vazio.' if dh else ''} Movimentos: {', '.join(MOV)}.
JSON: {{"titulo_cap":"até 40 letras","quadros":[{{"quem":"nome ou narrador","fala":"","emocao":"ex.: sussurrando, com raiva","personagens":[""],"lugar":"","plano":"close","mov":"entra","efeito":"nenhum","sistema":"","imagem":""}}],"resumo":"2 frases do que aconteceu","gancho":"a pergunta que ficou","titulos":["","",""],"descricao":"2 frases sem contar o final","hashtags":["#"],"busca":[""],"fixado":"pergunta para o público escolher o que acontece","respostas":[{{"cliente":"","resposta":""}}]}}"""
    ped=base
    t0=__import__('time').time()
    for v in range(4):
        agentes.agente('roteiro','vez','escrevendo o capítulo' if not v else f'reescrevendo, versão {v+1}')
        j=g.ia(ped,1.0 if not v else .7);er,out=confere(j,nv,lg,tres)
        if not er:
            agentes.agente('roteiro','ok',f'versão {v+1} entregue: '+out[0]['texto']);leve=lambda:{'elenco':nv['elenco'],'capitulos_anteriores':hist,'segredo':nv['segredo'],'capitulo':[{'n':i+1,'quem':o['quem'],'fala':o['texto'],'lugar':o['lugar'],'personagens':o['personagens'],'imagem':o['imagem']} for i,o in enumerate(out)]}
            def _ch():c=g.ia(f"""Você é o editor-chefe mais exigente de novelinhas curtas. Avalie o capítulo como público que rola o feed.
{g.dados({'elenco':nv['elenco'],'capitulos_anteriores':hist,'capitulo':[{'n':i+1,'quem':o['quem'],'fala':o['texto'],'imagem':o['imagem']} for i,o in enumerate(out)],'titulos':j['titulos']})}
Regras obrigatórias:
{REGRA}
Dê nota de 0 a 10 para gancho, clareza de quem é quem, ritmo, diálogo natural e final. Liste em "problemas" só o que precisa mudar: quebra de regra, fala artificial ou que explica demais, quadro que não muda nada, história confusa, erro de continuidade, final fraco. Diga como corrigir.
JSON: {{"nota":0,"problemas":[""]}}""",.2);return agentes.nota(c),agentes.lista(c)
            def _ck():
                c=g.ia(f"""Você é o continuísta da novelinha. {g.dados(leve())}
Procure erro real de continuidade: personagem que sabe o que não podia saber, objeto ou lugar que muda sem motivo, contradição com capítulos anteriores, segredo entregue cedo demais, imagem que não mostra o que a fala diz, quem fala ausente do quadro.
JSON: {{"nota":0 a 10,"problemas":["quadro 3: erro e correção"]}}""",.1);return agentes.nota(c),agentes.lista(c)
            pr=agentes.junto({'chefe':_ch,'checa':_ck,'guarda':lambda:agentes.guardiao(g.ia,g.dados,{**leve(),'titulos':j['titulos']})})
            if not pr or v>=2 or time.time()-t0>300:
                if v<3 and any(p.startswith('(Guardião)') for p in pr):er=pr
                else:return n,j,out
            else:er=pr
        print('  volta',v+1,er[:5]);ped=base+'\n\nVersão anterior:\n'+g.dados(j)+'\nReescreva melhor e devolva o JSON completo. Corrija:\n- '+'\n- '.join(er[:12])
    raise g.Erro('O capítulo não ficou bom o bastante. Toque em Gerar de novo.')
def monta(P):
    if not imagem.tem():raise g.Erro('Faltam as chaves da Cloudflare para criar as imagens da novelinha.')
    try:imagem.cota()
    except imagem.ErroImagem as e:raise g.Erro(str(e))
    try:ct=cena_viva.conta()
    except ValueError as e:raise g.Erro(str(e))
    if not ct:raise g.Erro('Falta a chave dos atores (HF_TOKEN). Sem ela a novelinha sairia com fotos paradas. O passo a passo está em Ajustes.')
    ss=series();sid=os.environ.get('NOVELA','').strip();ideia=g.limpo(os.environ.get('AJUDA',''))[:600];nv=next((s for s in ss if s['id']==sid),None)
    if sid and not nv:raise g.Erro('Não achei esta novelinha. Crie uma nova.')
    if nv:
        r=os.environ.get('GITHUB_REPOSITORY','EmersonAraujodeFreitas/carimbo-shorts')
        for i in range(len(nv['elenco'])):
            try:urllib.request.urlretrieve(f'https://raw.githubusercontent.com/{r}/videos/novela-{sid}-{i}.jpg',P/f'novela-{sid}-{i}.jpg')
            except Exception as e:print('  sem referência',i,e)
        diz(6,'roteiro',[f"série: {nv['titulo']}",'relendo os capítulos anteriores'],ja=True)
    else:
        u=os.environ.get('UNIVERSO') or 'epico';diz(4,'roteiro',[],ja=True);agentes.agente('pauta','vez','inventando a série, o elenco e o segredo');nv=cria(u if u in UNIV else 'epico',ideia,[s['titulo'] for s in ss])
        diz(10,None,[f"série: {nv['titulo']}",nv['sinopse']]+[f"{e['nome']}: {e['papel']}" for e in nv['elenco']],ja=True,titulo=nv['titulo'],falas=[['',nv['sinopse']]]+[[e['nome'],e['papel']] for e in nv['elenco']])
    import medida;lg=os.environ.get('LONGA')=='sim';dt=medida.deitado()
    if lg and ct!='pro':raise g.Erro('O episódio longo em vídeo falado precisa da conta PRO da Hugging Face. Na conta grátis, escolha o capítulo de 1 minuto.')
    tres=ct!='pro';diz(None,None,['modo grátis: 3 tomadas longas, todas em vídeo' if tres else 'modo PRO: todas as cenas filmadas'],ja=True);n,j,out=capitulo(nv,ideia if sid else '',lg,tres);real=nv['universo'] in REAIS;diz(26,None,[f"{o['quem']}: {o['texto']}" for o in out],ja=True,titulo=f"{nv['titulo']} | Cap. {n}",falas=[['' if o['quem']=='narrador' else o['quem'],o['texto']] for o in out])
    vis=set();ult=len(out)-1;palco={};falas=[]
    el={e['nome']:e for e in nv['elenco']};novos=not nv['capitulos']
    for i,o in enumerate(out):
        p={'tipo':'foto','img':o['id'],'mov':o['mov'],'efeito':o['efeito'],'fala':o['quem']!='narrador','real':real}
        if o['sistema']:p['sistema']=o['sistema']
        if i==1:p['logo']=nv['titulo']
        if novos and o['quem'] in el and o['quem'] not in vis and i!=1:p.update(nome=o['quem'],papel=el[o['quem']]['papel'])
        if i!=1:vis.add(o['quem'])
        if i==ult:p.update(placa='Continua...',fim=True);p['efeito']=p['efeito'] or 'suspense'
        palco[o['id']]=p;falas.append({'cena':o['id'],'texto':o['texto'],'quem':o['quem'],'emocao':o['emocao'],'pausa':1.5 if i==ult else .42 if o['efeito']=='revelacao' else .2})
    ef=[{'cena':o['id'],'som':'tcham' if o['efeito']=='revelacao' else 'coracao','em':.02 if o['efeito']=='revelacao' else .3,'vol':.75 if o['efeito']=='revelacao' else .6} for o in out if o['efeito'] in('revelacao','suspense')]+[{'cena':o['id'],'som':'baque','em':.1,'vol':.9} for o in out if o['efeito']=='poder']+[{'cena':o['id'],'som':'sino','em':.35,'vol':.5} for o in out if o['sistema']]+[{'cena':out[ult]['id'],'som':'tcham','em':.15,'vol':.7}]
    (P/'roteiro.json').write_text(json.dumps({'titulo':nv['titulo'],'cat':'tv','corte':True,'selo':f"CAP. {n}",'convite':{'t':'Para ver o próximo capítulo','mudo':True,'x':960 if dt else 540,'y':200 if dt else 330},'trilha':'drama',**({'larg':1920,'alt':1080} if dt else {}),'semente':n+7,'velocidade':1.08,'cores':['#ff5a3c','#ffd72e','#17b3a3'],'destaque':'#ffd72e','capa':{'cena':out[1]['id'],'em':1.1},'elenco':{**{e['nome']:{'tipo':e['tipo'],'voz':e['voz'],'jeito':f"como {e['nome']}, {e['papel']}, com voz {e['jeito']}, em uma novela dramática e divertida"} for e in nv['elenco']},'narrador':{'tipo':'narrador','voz':'Sadaltager','jeito':'como narrador de novela, envolvente, com suspense e um toque de humor'}},'falas':falas,'efeitos':ef,'palco':palco},ensure_ascii=False,indent=1))
    (P/'quadros.json').write_text(json.dumps({'sid':nv['id'],'vert':not dt,'estilo':ESTILOS.get(nv['universo'],ilustra.DESENHO),'elenco':el,'lugares':{l['nome']:l['en'] for l in nv['lugares']},'quadros':out},ensure_ascii=False,indent=1))
    nv['capitulos'].append({'n':n,'titulo':T(j.get('titulo_cap'),50),'resumo':T(j.get('resumo'),400),'gancho':T(j.get('gancho'),200)});(P/'novela.json').write_text(json.dumps(nv,ensure_ascii=False,indent=1))
    tit=[f"{T(t,68)} | {nv['titulo']} Cap. {n}"[:98] for t in j['titulos'][:3]]
    (P/'ficha.json').write_text(json.dumps({'tema':{'titulo':f"{nv['titulo']}, capítulo {n}",'cat':'tv','tipo':'novelinha'},'porque':T(j.get('gancho'),280),'novela':{'id':nv['id'],'titulo':nv['titulo'],'cap':n},'realista':real,'pagina':{'titulos':tit,'descricao':T(j.get('descricao'),700)+f"\n\n{nv['titulo']}, capítulo {n}. História original, com imagens e vozes criadas com inteligência artificial.",'hashtags':g.etiquetas((['#novela','#fantasia'] if nv['universo'] in('epico','donghua') else ['#novelinha','#novelaia'])+list(j.get('hashtags') or [])),'busca':[T(b,40) for b in (j.get('busca') or [])[:7]]+['novelinha','novela de ia']},'comercial':{'fixado':T(j.get('fixado'),200),'respostas':[{'cliente':T(r.get('cliente'),160),'resposta':T(r.get('resposta'),200)} for r in (j.get('respostas') or [])[:3] if isinstance(r,dict)],'autorizacao':'História original. Não precisa de autorização.'}},ensure_ascii=False,indent=1));print('  pronto:',tit[0])
