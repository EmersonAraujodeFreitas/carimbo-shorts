"""Os modelos de desafio que estão em alta: complete a palavra, adivinhe o país, diga com a letra, de A a Z, soma de emojis, português, encontre o diferente e quantos há.
Todas as respostas saem das listas daqui ou de conta feita por código. Nada é inventado na hora."""
import json,os,random,re,time,unicodedata
import figuras,medida,paises as pa
from andamento import diz
NOMES={'palavra':'Complete a palavra','pais':'Adivinhe o país','letra':'Diga com a letra','az':'De A a Z','soma':'Soma de emojis','escrita':'Português certo','olho':'Ache o diferente','conta':'Quantos tem aqui?'}
B={'animais':('o animal','um animal','animais','🐾','''abelha 🐝,águia 🦅,anta,arara,avestruz,baleia 🐋,besouro 🪲,borboleta 🦋,búfalo 🐃,cachorro 🐶,camelo 🐫,capivara,cavalo 🐴,cobra 🐍,coelho 🐰,coruja 🦉,dromedário 🐪,elefante 🐘,ema,esquilo 🐿️,flamingo 🦩,foca 🦭,formiga 🐜,galinha 🐔,gato 🐱,girafa 🦒,golfinho 🐬,gorila 🦍,hiena,hipopótamo 🦛,iguana,jacaré 🐊,jaguatirica,javali 🐗,lagosta 🦞,leão 🦁,leopardo 🐆,lhama 🦙,lobo 🐺,lontra 🦦,macaco 🐒,minhoca 🪱,morcego 🦇,naja,narval,onça,orangotango 🦧,ornitorrinco,ovelha 🐑,panda 🐼,pato 🦆,pavão 🦚,pinguim 🐧,polvo 🐙,quati,quero-quero,raposa 🦊,rato 🐀,rinoceronte 🦏,sapo 🐸,siri 🦀,tamanduá,tartaruga 🐢,tatu,tigre 🐯,tubarão 🦈,tucano,urso 🐻,urubu,vaca 🐮,veado 🦌,vespa,xaréu,xexéu,zangão,zebra 🦓'''),
'frutas':('a fruta','uma fruta','frutas','🍓','''abacate 🥑,abacaxi 🍍,açaí,acerola,ameixa,amora,banana 🍌,butiá,cacau,caju,caqui,carambola,cereja 🍒,coco 🥥,cupuaçu,damasco,figo,framboesa,goiaba,graviola,groselha,guaraná,ingá,jabuticaba,jaca,jambo,kiwi 🥝,laranja 🍊,lichia,limão 🍋,maçã 🍎,mamão,manga 🥭,maracujá,melancia 🍉,melão 🍈,mexerica,mirtilo 🫐,morango 🍓,nectarina,nêspera,oiti,pequi,pera 🍐,pêssego 🍑,pitanga,pitaya,romã,sapoti,seriguela,tamarindo,tangerina 🍊,tâmara,umbu,uva 🍇,uvaia'''),
'objetos':('o objeto','um objeto','objetos','🔑','''agulha,almofada,apito,balde 🪣,bola ⚽,borracha,bússola 🧭,cadeira 🪑,caneta 🖊️,chave 🔑,colher 🥄,dado 🎲,dominó,escada 🪜,escova,espelho 🪞,faca 🔪,fita 🎀,fogão,garfo,garrafa 🍾,geladeira,giz,harpa,hélice,ímã 🧲,isqueiro,janela 🪟,jarra,jornal 📰,lâmpada 💡,lanterna 🔦,lápis ✏️,livro 📖,lupa 🔍,mala 🧳,martelo 🔨,mesa,mochila 🎒,navalha,novelo 🧶,óculos 👓,oratório,panela 🍳,pente,pincel 🖌️,quadro 🖼️,régua 📏,relógio ⏰,robô 🤖,sabonete 🧼,sino 🔔,sofá 🛋️,tambor 🥁,tesoura ✂️,toalha,uniforme,urna,vaso 🏺,vassoura 🧹,vela 🕯️,violão 🎸,xale,xícara ☕,zíper'''),
'comidas':('a comida','uma comida','comidas','🍽️','''acarajé,arroz 🍚,batata 🥔,bolo 🍰,brigadeiro,canjica,churrasco 🥩,coxinha,dobradinha,empada,esfirra,estrogonofe,farofa,feijoada 🫘,frango 🍗,gelatina 🍮,goiabada,hambúrguer 🍔,inhame,iogurte,jiló,lasanha,lentilha,linguiça 🌭,macarrão 🍝,mandioca,moqueca,nhoque,omelete 🍳,ovo 🥚,pamonha 🌽,pão 🍞,pipoca 🍿,pizza 🍕,queijo 🧀,quiabo,quibe,quindim,rabanada,rapadura,risoto,salada 🥗,sopa 🍲,tapioca,torta 🥧,vatapá,vinagrete,xinxim'''),
'profissoes':('a profissão','uma profissão','profissões','🧰','''advogado,arquiteto,ator,barbeiro 💈,bibliotecário,bombeiro 🚒,cantor 🎤,carpinteiro 🪚,carteiro ✉️,cozinheiro 🍳,dentista 🦷,desenhista,eletricista 🔌,enfermeiro,engenheiro,faxineiro 🧹,ferreiro,fotógrafo 📷,garçom,geólogo,guia,historiador,horticultor,ilustrador,intérprete,jardineiro 🌻,jornalista 📰,juiz ⚖️,locutor 🎙️,lutador 🥊,médico 🩺,motorista 🚌,músico 🎵,nadador 🏊,nutricionista,oculista 👓,ourives 💍,padeiro 🥖,pedreiro 🧱,piloto ✈️,pintor 🎨,professor,químico 🧪,recepcionista,repórter,sapateiro 👞,soldador,taxista 🚕,tradutor,urbanista,vendedor,veterinário 🐾,violinista 🎻,xilógrafo,zelador 🔑,zootecnista'''),
'cidades':('a cidade do Brasil','uma cidade do Brasil','cidades do Brasil','🏙️','''Aracaju,Arapiraca,Belém,Blumenau,Brasília,Campinas,Cuiabá,Curitiba,Diamantina,Dourados,Erechim,Eunápolis,Feira de Santana,Florianópolis,Fortaleza,Goiânia,Gramado,Guarulhos,Horizonte,Hortolândia,Ilhéus,Ipatinga,Itabuna,João Pessoa,Joinville,Juazeiro,Lages,Limeira,Londrina,Maceió,Manaus,Marília,Natal,Niterói,Olinda,Osasco,Ouro Preto,Palmas,Petrópolis,Porto Alegre,Queimados,Quixadá,Recife,Ribeirão Preto,Rio Branco,Salvador,Santos,Sorocaba,Taubaté,Teresina,Uberaba,Uberlândia,Varginha,Vitória,Volta Redonda,Xanxerê,Xique-Xique,Zé Doca'''),
'nomes':('o nome','um nome de pessoa','nomes de pessoa','🙋','''Ana,André,Beatriz,Bruno,Carlos,Clara,Daniel,Débora,Eduardo,Elisa,Fábio,Fernanda,Gabriel,Gisele,Helena,Hugo,Igor,Isabela,João,Júlia,Larissa,Lucas,Marcos,Maria,Natália,Nelson,Olívia,Otávio,Patrícia,Paulo,Quirino,Quitéria,Rafael,Renata,Samuel,Sofia,Tatiana,Tiago,Ubiratan,Úrsula,Vanessa,Vítor,Xavier,Ximena,Zeca,Zilda'''),
'paises':('o país','um país','países','🌍','')}
CATS=list(B)
SOMA='''💂🌧️guarda-chuva,💂☀️guarda-sol,💂👗guarda-roupa,💋🌸beija-flor,🐴🌊cavalo-marinho,⭐🌊estrela-do-mar,🐶🔥cachorro-quente,🐟🗡️peixe-espada,🐟🎈peixe-balão,🐟🤡peixe-palhaço,🐟🐂peixe-boi,🦶🦆pé de pato,🦶🐰pé de coelho,🦶👦pé de moleque,🌙🍯lua de mel,🌹💨rosa dos ventos,🔫💧pistola de água,🍎❤️maçã do amor,🍞🧀pão de queijo,🍞🍯pão de mel,🎂🥕bolo de cenoura,🎂🌽bolo de milho,🍬🥛doce de leite,🥚🐰ovo de Páscoa,🥤🍊suco de laranja,🍦🍓sorvete de morango,🥧🍎torta de maçã,💧🥥água de coco,👨🐺lobisomem,🏠🌳casa na árvore,🏠🐝colmeia,🛏️🐱cama de gato,🐱👢Gato de Botas,🪑🛞cadeira de rodas,💣⏰bomba-relógio,🚗🏁carro de corrida,⚽🔥bola de fogo,⚽❄️bola de neve,🦷🧚fada do dente,🦷🦁dente-de-leão,👅👵língua de sogra,👁️🐱olho de gato,🐍🔔cascavel,✈️📄avião de papel,⛵📄barco de papel,🖐️🐄mão de vaca,🍌🥛vitamina de banana,🌽💥pipoca,🥔🔥batata quente,☕🥛café com leite,☕🌅café da manhã,🍫🔥chocolate quente,🥩🔥churrasco,⭐🎄estrela de Natal,🚀🌕viagem à Lua,🦁👑rei da selva,🐕🦯cão-guia,🪙🐷cofrinho,🌧️💰chuva de dinheiro,🌧️⭐chuva de estrelas,💍👰casamento,🎂🎈aniversário,☀️🌻girassol,🧴☀️protetor solar,🪥🦷escovar os dentes,🍚🫘arroz com feijão,🐮🤠vaqueiro,🌊🏄surfe,🎬🍿cinema,📚🏠biblioteca,🔥🚒bombeiro,🌳🍎macieira,🌳🥥coqueiro,🐔🏠galinheiro,🚗🏠garagem,🍞🏠padaria,💊🏠farmácia,🧊🏔️geleira'''
ESC='''exceção|excessão|esceção|excesão;ansioso|ancioso|anssioso|ançioso;privilégio|previlégio|privilégeo|previlégeo;beneficente|beneficiente|benificente|benificiente;empecilho|impecilho|empecílio|impecílio;mortadela|mortandela|martadela|mortandéla;mendigo|mendingo|mindigo|mindingo;cabeleireiro|cabelereiro|cabeleleiro|cabelelereiro;reivindicar|reinvindicar|reivindincar|reinvidicar;asterisco|asterístico|asteristico|asterico;companhia|compania|companía|conpanhia;obsessão|obcessão|obseção|obsesão;paralisar|paralizar|parelisar|paraliçar;analisar|analizar|analizár|análizar;atrás|atraz|atráz|atrais;através|atravez|atravéz|atravéis;xícara|chícara|xicara|chicara;enxurrada|enchurrada|enxurada|enchurada;enxada|enchada|inxada|inchada d'água;chuchu|xuxu|chuxu|xuchu;mochila|moxila|muchila|muxila;bochecha|boxexa|bochexa|buchecha;piscina|picina|pisina|pissina;descanso|descanço|discanso|descansso;majestade|magestade|magestáde|majestáde;gorjeta|gorgeta|gorjéta|gorgéta;jiboia|jibóia|giboia|gibóia;ideia|idéia|idéa|ideía;heroico|heróico|eroico|heroíco;coincidência|coencidência|conhecidência|coinsidência;meteorologia|metereologia|meteriologia|meteorolojia;supersticioso|superticioso|superstisioso|supersticiozo;prazeroso|prazeiroso|praseroso|prazerozo;problema|poblema|pobrema|probrema;lagartixa|largatixa|lagarticha|largaticha;salsicha|salchicha|salcicha|salxicha;iogurte|iorgute|iogute|yorgute;sobrancelha|sombrancelha|sobrançelha|sombrançelha;advogado|adevogado|adivogado|advorgado;caranguejo|carangueijo|carangejo|caramguejo;bandeja|bandeija|bandega|bandeiga;umbigo|imbigo|embigo|umbígo;fizer|fiser|fizér|fisér;menos pessoas|menas pessoas|menas pessoa|menos pessoa;seja feliz|seje feliz|séje feliz|ceja feliz;perda de tempo|perca de tempo|perda de tenpo|perca de tenpo;meio-dia e meia|meio-dia e meio|meia-dia e meio|meia-dia e meia;há dois anos|a dois anos|à dois anos|á dois anos;para eu fazer|para mim fazer|para me fazer|pra mim fazer;houve festas|houveram festas|ouve festas|ouveram festas;de repente|derrepente|derepente|de rrepente;com certeza|concerteza|comcerteza|con certeza;por isso|porisso|por iço|porisço;a partir de|apartir de|à partir de|a partí de'''
PLU='''arroz-doce=arrozes-doces|arroz-doces|arrozes-doce|arrozis-doce;guarda-chuva=guarda-chuvas|guardas-chuvas|guardas-chuva|guardam-chuvas;beija-flor=beija-flores|beijas-flores|beijas-flor|beija-flors;cidadão=cidadãos|cidadões|cidadães|cidadans;pão=pães|pãos|pões|pãoes;degrau=degraus|degrais|degrales|degraos;chapéu=chapéus|chapéis|chapeis|chapéos;troféu=troféus|troféis|trofeis|troféos;caráter=caracteres|caráteres|caráters|caracters;cônsul=cônsules|cônsuis|cônsuls|consuis;mão=mãos|mães|mões|mãoes;alemão=alemães|alemões|alemãos|alemans;segunda-feira=segundas-feiras|segunda-feiras|segundas-feira|segunda-feira;pé de moleque=pés de moleque|pé de moleques|pés de moleques|pé de moleque;fóssil=fósseis|fóssils|fóssiles|fossis;item=itens|ítens|items|ítems;raiz=raízes|raizes|raíses|raizs;júnior=juniores|júniors|júniores|juniors;capitão=capitães|capitões|capitãos|capitans;irmão=irmãos|irmões|irmães|irmans'''
COL='''lobos=alcateia|cardume|pomar|frota;peixes=cardume|matilha|alcateia|bando de asas;abelhas=enxame|cardume|rebanho|pomar;ilhas=arquipélago|constelação|cordilheira|frota;estrelas=constelação|arquipélago|enxame|cardume;chaves=molho|cardume|enxame|frota;cães=matilha|cardume|enxame|pomar;árvores frutíferas=pomar|cardume|matilha|enxame;montanhas=cordilheira|arquipélago|cardume|matilha;navios de guerra=esquadra|matilha|pomar|enxame;ovelhas=rebanho|cardume|enxame|esquadra'''
PAR='🐶🐺,🦊🐺,🐻🐨,🦁🐯,🍊🍑,🌲🌳,🍩🥯,🌹🌷,🚗🚕,🍓🍒,😀😃,😺😸,🍋🍐,🐸🐢,🐧🦆,🐝🐞,🐔🐤,🍎🍅,🐱🐭,🌕🌝,⏰🕰️,🏀🎾,🐬🐋,🐴🦄,🍔🌮,😎🤓,🍪🍘,🐮🐷,🌻🌼,🍇🫐,🎈🏮,🥐🥖'
LET={'A':'á','B':'bê','C':'cê','D':'dê','E':'éh','F':'efe','G':'gê','H':'agá','I':'i','J':'jota','K':'cá','L':'ele','M':'eme','N':'ene','O':'ó','P':'pê','Q':'quê','R':'erre','S':'esse','T':'tê','U':'u','V':'vê','W':'dáblio','X':'xis','Y':'ípsilon','Z':'zê'}
sa=lambda t:unicodedata.normalize('NFD',t).encode('ascii','ignore').decode().upper()
def banco(c):
    'Lista de (palavra, emoji ou vazio).'
    if c=='paises':return [(p['nome'],'') for p in pa.P if p['dif']]
    r=[]
    for w in B[c][4].split(','):
        w=w.strip();e=(figuras.RE.findall(w) or [''])[0];r.append((w.replace(e,'').strip() if e else w,e if e and figuras.nome(e) else ''))
    return r
def base(modo):return (modo or '').split('-')[0]
def eh(modo):return base(modo) in NOMES
def _mostra(w,todas,ini=1):
    """Quais letras já aparecem: o começo e só o que falta para existir uma resposta só na lista."""
    v=[i for i,c in enumerate(w) if not c.isalpha()]+[i for i,c in enumerate(w) if c.isalpha()][:ini];lv=[i for i,c in enumerate(w) if c.isalpha() and i not in v];random.shuffle(lv);n=sum(c.isalpha() for c in w)
    outras=[x for x in todas if len(x)==len(w) and sa(x)!=sa(w)];bate=lambda:any(all(sa(x)[i]==sa(w)[i] for i in v) for x in outras)
    while lv and len(v)<len(w)-1 and (bate() or sum(w[i].isalpha() for i in v)<ini+(n>=7)*(ini==1)+(n>=11)*(ini==1)):v.append(lv.pop())
    return sorted(v)
def itens(m,cat,s,lg):
    """Devolve (itens, segundos para pensar). Cada item: tp, faixa, fala, dito, res, resd e o que desenhar."""
    seg=5 if lg else 4;q=[]
    n=lambda por:max(3,min(100,round((s-(12 if lg else 7))/por)))
    if m=='palavra':
        k=n(8.6 if lg else 7.4);cs=[cat] if cat else [c for c in CATS if c not in('nomes',)];bs={c:banco(c) for c in cs};
        for c in cs:random.shuffle(bs[c])
        L=[];fila=[c for c in cs]
        while len(L)<k and any(bs.values()):
            random.shuffle(fila)
            for c in fila:
                if bs[c] and len(L)<k:L.append((c,bs[c].pop()))
        todas={c:[w for w,_ in banco(c)] for c in cs}
        L.sort(key=lambda x:len(x[1][0]))
        for c,(w,e) in L:q.append({'tp':'caixas','faixa':'QUE CIDADE É ESTA?' if c=='cidades' else f'QUAL É {B[c][0].upper()}?','fala':'Que cidade do Brasil é esta?' if c=='cidades' else f'Qual é {B[c][0]}?','pal':w.upper(),'ve':_mostra(w,todas[c]),'em':e or B[c][3],'res':w[0].upper()+w[1:]+'!'})
    elif m=='pais':
        ps=[p for p in pa.P if p['dif'] and len(p['nome'])>3];k=min(len(ps),n(8.4 if lg else 7.2));ps=sorted(random.sample(ps,k),key=lambda p:p['dif'])
        try:
            import jogo;todas=list(set(jogo.nomes().values()))
        except Exception:todas=[]
        todas+=[p['nome'] for p in pa.P]
        for p in ps:q.append({'tp':'caixas','faixa':'ADIVINHE O PAÍS','fala':random.choice(['Que país é este?','E este país?','Qual é o país?','E este aqui?']),'pal':p['nome'].upper(),'ve':_mostra(p['nome'],todas,2),'img':pa.bandeira(p['iso']),'dif':p['dif'],'res':p['nome']+'!'})
    elif m=='letra':
        k=n(9.2 if lg else 8);cs=[cat] if cat else CATS;ops=[]
        for c in cs:
            por={}
            for w,_ in banco(c):por.setdefault(sa(w)[0],[]).append(w)
            ops+=[(c,l,ws) for l,ws in por.items()]
        random.shuffle(ops);esc=[];
        while len(esc)<k and ops:
            i=next((i for i,o in enumerate(ops) if not esc or o[0]!=esc[-1][0] and o[1]!=esc[-1][1]),0);esc.append(ops.pop(i))
        esc.sort(key=lambda o:min(3,-(-6//len(o[2]))) if len(o[2])<3 else 1)
        for c,l,ws in esc:
            ex=random.sample(ws,min(3 if lg else 2,len(ws)));q.append({'tp':'letra','faixa':f'DIGA {B[c][1].upper()}...','fala':f'{B[c][1][0].upper()+B[c][1][1:]} com a letra {l}!','dito':f'{B[c][1][0].upper()+B[c][1][1:]} com a letra {LET[l]}!','letra':l,'ex':[x[0].upper()+x[1:] for x in ex],'em':B[c][3],'res':', '.join(ex[:-1])+(' ou ' if len(ex)>1 else '')+ex[-1]+'.'})
    elif m=='az':
        cs=[cat] if cat else random.sample(['animais','frutas','objetos','comidas','profissoes','cidades','nomes','paises'],8);rod=max(1,round((s-8)/200)) if not cat else 1;lt=[]
        for c in cs[:rod]:
            por={}
            for w,_ in banco(c):por.setdefault(sa(w)[0],[]).append(w)
            lt+=[(c,l,por[l]) for l in sorted(por)]
        seg=max(1.7,min(7,(s-8)/len(lt)-.75));lt=lt[:max(5,int((s-8)/(seg+.75)))]
        for c,l,ws in lt:
            ex=random.sample(ws,min(3 if lg else 2,len(ws)));q.append({'tp':'letra','faixa':B[c][2].upper()+' DE A A Z','fala':l,'dito':LET[l],'letra':l,'ex':[x[0].upper()+x[1:] for x in ex],'em':B[c][3],'res':'','cat':c})
    elif m=='soma':
        L=[]
        for t in SOMA.split(','):
            e=figuras.RE.findall(t);w=t
            for x in e:w=w.replace(x,'')
            if len(e)==2 and all(figuras.nome(x) for x in e):L.append((e,w.strip()))
        L=random.sample(L,min(len(L),n(8.2 if lg else 7)))
        for e,w in L:q.append({'tp':'soma','faixa':'ADIVINHE A PALAVRA','fala':random.choice(['O que dá esta soma?','E esta soma?','Junte os dois!','Que palavra é esta?']),'es':e,'pal':w.upper(),'res':w[0].upper()+w[1:]+'!'})
    elif m=='escrita':
        L=[('Qual está escrito certo?',t.split('|'),'') for t in ESC.split(';')]
        for t in PLU.split(';'):a,o=t.split('=');L.append((f'Qual é o plural de {a}?',o.split('|'),a))
        for t in COL.split(';'):a,o=t.split('=');L.append((f'Coletivo de {a}?',o.split('|'),a))
        random.shuffle(L);L=L[:n(9 if lg else 8)];seg=4 if lg else 3
        for p,o,a in L:
            c=o[0];o=o[:];random.shuffle(o);q.append({'tp':'op','emojis':['✏️' if 'escrito' in p else '📚'],'texto':p,'op':o,'certa':o.index(c),'dif':2,'fala':p,'res':c[0].upper()+c[1:]+'!'})
    elif m=='olho':
        k=n(8.2 if lg else 7.2);ps=[figuras.RE.findall(t) for t in PAR.split(',')];ps=[p for p in ps if len(p)==2 and all(figuras.nome(x) for x in p)];d=medida.deitado();ord_=[]
        while len(ord_)<k:random.shuffle(ps);ord_+=ps
        for i,p in enumerate(ord_[:k]):
            f=i/max(1,k-1);c,l=((round(7+f*5),round(3+f*2)) if d else (round(4+f*3),round(5+f*3)));a,b=random.sample(p,2);pos=random.randrange(c*l);q.append({'tp':'grade','faixa':'ACHE O DIFERENTE','fala':random.choice(['Ache o diferente!','Onde está o diferente?','E aqui?','Mais um!']) if i else 'Ache o diferente!','a':a,'b':b,'c':c,'l':l,'pos':pos,'dif':1+round(f*2),'res':f'Linha {pos//c+1}, coluna {pos%c+1}.'})
    elif m=='conta':
        k=n(11 if lg else 10);seg=6 if lg else 5;gr=[(2,2),(2,3),(3,3),(2,4),(3,4),(4,4),(3,5),(4,5),(5,5)];random.shuffle(gr);bl=[p for t in PAR.split(',') if not any(z in t for z in '😀😺🌕😎⏰') for p in [figuras.RE.findall(t)] if len(p)==2 and all(figuras.nome(x) for x in p)];random.shuffle(bl);tr=[3,4,5,6];random.shuffle(tr)
        for i in range(k):
            g=i%3
            if g==0 and gr:
                l,c=gr.pop();ps=[(j,(l-j+1)*(c-j+1)) for j in range(1,min(l,c)+1)];t=sum(x for _,x in ps);q.append({'tp':'quad','faixa':'QUANTOS QUADRADOS?','fala':'Quantos quadrados tem aqui?','l':l,'c':c,'n':t,'ps':[f'{x} de {j}x{j}' for j,x in ps],'peso':t,'res':f'São {t} quadrados!'})
            elif g==1 and tr:
                b=tr.pop();t=b*(b+1)//2;q.append({'tp':'tri','faixa':'QUANTOS TRIÂNGULOS?','fala':'Quantos triângulos você vê?','b':b,'n':t,'ps':[str(b-j) for j in range(b)],'peso':t,'res':f'São {t} triângulos!'})
            else:
                e=bl[i%len(bl)];t=random.randint(7,13+i//4);o=random.randint(6,12);cel=random.sample([z for z in range(48) if z not in(5,11)],t+o);q.append({'tp':'solto','faixa':'QUANTOS DESTE TEM?','fala':'Conte só este aqui!','a':e[0],'b':e[1],'sa':cel[:t],'sb':cel[t:],'n':t,'ps':[],'peso':t,'res':f'São {t}!'})
        q.sort(key=lambda x:x['peso'])
    return q,seg
def capa(m,q=None,n=0):
    'O que a miniatura mostra: a própria charada, grande, sem a resposta.'
    if not q:
        random.seed(7);q=itens(m,'',60,False)[0];random.seed();q=q[len(q)//2]
    r={'faixa':q.get('faixa','').rstrip('.') or 'QUAL É O CERTO?','n':n,'tp':q['tp']};
    if m=='az':r.update(tp='az',faixa=q['faixa'].replace(' DE A A Z',''),em=q['em'])
    if m=='escrita':r['faixa']='QUAL É O CERTO?' if 'escrito' in q['texto'] else q['texto'].upper()
    r.update({k:q[k] for k in('pal','ve','es','letra','em','op','a','b','c','l','sa','sb','img') if k in q});
    return r
def monta(P,modo):
    import jogo;m=base(modo);cat=(modo.split('-')+[''])[1];cat=cat if cat in B else '';s=medida.segundos();lg=s>75;diz(5,'assunto',['montando o desafio: '+NOMES[m]],ja=True)
    qs,seg=itens(m,cat,s,lg);n=len(qs);cn=B[cat][2] if cat else '';az=m=='az';ca=qs[0].get('cat') if az else ''
    ab={'palavra':f'Complete a palavra! São {n} desafios{" de "+cn if cn else ""}. Vale antes do relógio acabar.','pais':f'Só com as duas primeiras letras, você descobre {n} países?','letra':f'Eu digo a letra, você fala {B[cat][1] if cat else "uma palavra"}. Valendo!','az':f'{B[ca][2][0].upper()+B[ca][2][1:]} de A a Z! Fale um para cada letra.' if az and n>18 else 'Fale uma palavra para cada letra. Valendo!','soma':f'Junte os dois emojis e descubra a palavra. São {n} desafios!','escrita':f'Você manda bem em português? São {n} perguntas.','olho':f'Teste seu olho! Ache o diferente em {n} telas.','conta':f'Olhe com calma e conte. São {n} desafios!'}[m]
    if az and B[ca][2] in('frutas','comidas','profissões','cidades do Brasil'):ab=ab.replace('Fale um para','Fale uma para')
    falas=[{'cena':'abre','texto':ab,'pausa':.2}];ef=[{'cena':'abre','som':'tcham','em':.1,'vol':.35}];js='CENAS.abre=abreMolde;CENAS.fim=fimQuiz;'
    for i,q in enumerate(qs):
        c=f'q{i}';f=q.pop('fala');dt=q.pop('dito','');rs=q.pop('res');pre={n//2:'Metade! ',3*n//4:'Reta final. '}.get(i,'') if n>=24 and not az else '';js+=f'CENAS.{c}=(x,u,d)=>{"pergunta" if q["tp"]=="op" else "molde"}(x,u,d,{i});'
        falas.append({'cena':c,'texto':pre+f,**({'dito':pre+dt} if dt else {}),'pausa':seg+.15 if rs else seg})
        if rs:falas.append({'cena':c,'texto':rs,'pausa':.45});ef+=[{'cena':c,'som':'tique','fala':1,'em':-3+k,'vol':.42} for k in range(3)]+[{'cena':c,'som':'acerto','fala':1,'em':-.02,'vol':.5}]
        else:ef.append({'cena':c,'som':'acerto','fim':1,'em':seg-min(1.6,seg*.42),'vol':.32})
    fecha='Travou em qual letra? Conta nos comentários.' if az or m=='letra' else random.choice([f'Quantas você acertou de {n}? Conta nos comentários.','Acertou quantas? Comenta e desafia um amigo.']);falas.append({'cena':'fim','texto':fecha});ef.append({'cena':'fim','som':'tcham','em':.05,'vol':.4})
    ct=(cn or 'palavras').upper();CT=B[ca][2].upper() if az else ct;rr=round(n*.7)
    T={'palavra':[f'Complete a palavra: {n} desafios{" de "+cn if cn else ""}. Quantas você acerta?',f'QUAL É A PALAVRA? Só com algumas letras',f'{n} {ct if cn else "PALAVRAS"} para adivinhar antes do tempo'],'pais':[f'Adivinhe o PAÍS só com as DUAS PRIMEIRAS LETRAS',f'{n} países para adivinhar: quantos você acerta?','Você sabe geografia? Descubra o país pelas letras'],'letra':[f'Diga {B[cat][1] if cat else "uma palavra"} com a letra... {n} desafios rápidos',f'DESAFIO DA LETRA: você responde em {seg} segundos?','Jogo da letra: fale antes do relógio acabar'],'az':[f'{CT} DE A A Z: você consegue falar todos?' if n>18 else f'{CT} por letra: você consegue?',f'Desafio do alfabeto: {CT.lower()}','Uma palavra para cada letra: em qual você trava?'],'soma':[f'Adivinhe a PALAVRA pelos EMOJIS: {n} desafios','Junte os emojis: que palavra é esta?',f'Soma de emojis: quantas de {n} você acerta?'],'escrita':[f'TESTE DE PORTUGUÊS: você acerta {rr} de {n}?','Qual está escrito CERTO? Teste de português',f'{n} erros de português que muita gente comete'],'olho':[f'Ache o DIFERENTE: {n} telas, uma mais difícil que a outra','Teste de atenção: onde está o emoji diferente?',f'Você acha os {n} diferentes antes do tempo?'],'conta':['Quantos QUADRADOS tem na imagem? Conte direito','Quantos você conta? Teste de atenção',f'{n} desafios de contar: a resposta engana']}[m]
    x=qs[min(n-1,n//2)];pz=' '.join(c if i in x.get('ve',[]) or c in ' -' else '_' for i,c in enumerate(x.get('pal','')))
    novo=''
    if m=='palavra':novo=f'{x["faixa"]} {pz}'
    elif m=='pais':novo=f'Que país é este? {pz}'
    elif m=='letra':novo=f'{x["faixa"].rstrip(".").capitalize()} com {x["letra"]}: você pensa em quantos?'
    elif m=='soma':novo=f'{" + ".join(x["es"])} = ? Que palavra é esta?'
    elif m=='escrita':o=[x['op'][x['certa']],next(t for i,t in enumerate(x['op']) if i!=x['certa'])];random.shuffle(o);novo=f'{o[0][0].upper()+o[0][1:]} ou {o[1]}? Qual é o certo?'
    T=[novo]+T+[f'{NOMES[m]}: você passa de {rr} acertos?',f'{NOMES[m]}: {n} desafios para jogar com a família',f'Sem pausar o vídeo: {NOMES[m].lower()}']
    ini=T[:4];random.shuffle(ini);T=ini+T[4:]
    tg={'escrita':'#portugues','pais':'#geografia','conta':'#raciocinio','olho':'#atencao'}.get(m,'#jogodepalavras');curto=not medida.deitado() and s<=180
    pag={'titulos':T,'descricao':f'{NOMES[m]}: {n} {"letras" if az else "desafios"} com relógio correndo. Responda em voz alta e conte nos comentários como você foi.'+('\n\nBandeiras: projeto flag-icons.' if m=='pais' else ''),'hashtags':['#quiz','#desafio',tg,'#testederaciocinio' if not curto else '#shorts','#adivinhe'],'busca':['quiz','desafio',NOMES[m].lower(),'jogo de adivinhar','teste de conhecimento','quiz brasil'],'fixado':'Em qual letra você travou?' if az or m=='letra' else f'Quantas você acertou de {n}? Seja sincero.','respostas':[{'cliente':'Acertei todas','resposta':'Muito bom! Qual desafio você quer no próximo?'}]}
    k=sum(NOMES[m] in str(t) for t in jogo.usados())+1;tm=NOMES[m] if not cn else f'{NOMES[m]}: {cn}';fl=[q.get('em') or q.get('a') or (q.get('es') or q.get('emojis') or [''])[0] for q in qs];fl=[e for e in dict.fromkeys(fl) if e and figuras.nome(e)][:6];fl+=[e for e in ['🤔','🔥','🧠','🎯','⏰','🏆'] if e not in fl][:6-len(fl)]
    todos=''.join(str(q.get(c) or '') for q in qs for c in('em','a','b')if isinstance(q.get(c),str))+''.join(''.join(q.get('es') or q.get('emojis') or []) for q in qs)+''.join(fl)+'🏆🤔🔥🧠😅🎯'
    mt=qs[min(n-1,n//2)]
    jogo.salva(P,f'{tm}, desafio {k}','curiosidades','quiz',falas,{'qs':qs,'tema':tm,'seg':seg,'ab':{'palavra':['COMPLETE','A PALAVRA'],'pais':['ADIVINHE','O PAÍS'],'letra':['DIGA COM','A LETRA'],'az':['DE A','ATÉ Z'],'soma':['JUNTE OS','EMOJIS'],'escrita':['QUAL É','O CERTO?'],'olho':['ACHE O','DIFERENTE'],'conta':['QUANTOS','TEM AQUI?']}[m],'fl':fl,'sub':(CT.title() if az else cn[0].upper()+cn[1:] if cn else f'{n} desafios'),'rv':min(1.6,seg*.42)},js,pag,random.choice(jogo.CORES),'Modelo em alta: quem assiste responde em voz alta, fica até a resposta e comenta quantas acertou.',[{'fato':q.get('pal') or q.get('texto') or q.get('faixa'),'fonte':'lista conferida da fábrica','url':''} for q in qs],capa={'cena':f'q{min(n-1,n//2)}' if not medida.deitado() else 'abre','em':1.6},efeitos=ef,sem=['abre','fim']+[f'q{i}' for i in range(n)],bpm=100 if lg else 118,emojis=todos)
    f=json.loads((P/'ficha.json').read_text());f['molde']=capa(m,mt,n);(P/'ficha.json').write_text(json.dumps(f,ensure_ascii=False,indent=1))
