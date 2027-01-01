"""Termômetro do hype: junta buscas do Google, notícias e Shorts em alta, dá nota a cada assunto e guarda a subida hora a hora.
Uso: python fabrica/hype.py PASTA   (lê e grava PASTA/hype.json)"""
import json,math,os,re,sys,time,unicodedata
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
H=3600e3
def chave(t):return ' '.join(sorted(set(re.findall(r'[a-z0-9]{3,}',unicodedata.normalize('NFD',str(t)).encode('ascii','ignore').decode().lower()))))
def buscas(s):
    'De "20 mil+", "2K+" ou "2000+ buscas" para número.'
    m=re.search(r'([\d.,]+)\s*(mil|mi|k|m)?\b',str(s).lower())
    if not m:return 0
    n=re.sub(r'[.,](?=\d{3}\b)','',m[1]).replace(',','.');
    try:return int(float(n)*{'mil':1e3,'k':1e3,'mi':1e6,'m':1e6}.get(m[2],1))
    except ValueError:return 0
def nota(b,fontes,videos,horas):
    'De 0 a 100. Busca pesa mais, depois quantos veículos falam, Shorts sobre o assunto e novidade.'
    return round(min(45,9*math.log10(b) if b>1 else 0)+min(24,6*fontes)+min(16,8*videos)+15*math.exp(-horas/12))
# Reserva para quando a IA não responde: na dúvida, fica de fora do automático.
RUIM=re.compile(r'(?i)\b(mort\w+|morre\w*|assassin\w+|homic\w+|estupr\w+|abus\w+|sequestr\w+|tirote\w+|acidente|velório|luto|suic\w+|preso|presa|prisão|polícia|crime|feminic\w+|guerra|ataque|câncer|internad\w+|eleiç\w+|lula|bolsonaro|deputad\w+|senador\w*|stf|aposta\w*|bet\w*|mega-sena|lotof\w+)\b')
def medir(cs,rd,ant,agora):
    'Junta os candidatos com a leitura anterior. Um assunto que continua em alta guarda a hora em que apareceu e a curva.'
    velho={t['k']:t for t in ant.get('temas',[]) if not t.get('yt')};r=[]
    for c in cs:
        k=chave(c['assunto'])
        if not k:continue
        ks={w for w in re.findall(r'\w{4,}',c['assunto'].lower())}
        v=velho.get(k) or next((t for t in velho.values() if len(set(k.split())&set(t['k'].split()))>=max(2,.7*len(set(k.split())))),None)
        b=buscas(c['sinal']) if 'busca' in c['sinal'] else 0;fo=list(dict.fromkeys(n['fonte'] for n in c['noticias'] if n.get('fonte')))
        vi=sum(len(ks&set(re.findall(r'\w{4,}',t.lower())))>=min(2,len(ks)) for t in rd) if ks else 0;ini=v['ini'] if v else agora;s=nota(b,len(fo),vi,(agora-ini)/H)
        r.append({'k':v['k'] if v else k,'nome':(v or {}).get('nome') or c['assunto'][:70],'assunto':c['assunto'][:120],'nota':s,'buscas':b,'fontes':fo[:5],'videos':vi,'ini':ini,'h':((v or {}).get('h') or [])[-23:]+[[agora,s]],'noticias':[{'t':n['titulo'][:160],'u':n['url'],'f':n.get('fonte','')} for n in c['noticias'][:5]],**{x:v[x] for x in('ok','cat','formato','gancho','motivo','ia') if v and x in v}})
    vistos=set();r=[t for t in sorted(r,key=lambda t:-t['nota']) if not(t['k'] in vistos or vistos.add(t['k']))]
    for t in r:t['sobe']=t['nota']-(t['h'][-2][1] if len(t['h'])>1 else t['nota'])
    return r[:40]
def julga(ts,g):
    'A IA separa o que dá vídeo do que não dá. Só olha o que ainda não foi julgado.'
    nv=[t for t in ts if not t.get('ia')][:30]
    if not nv:return
    j=g.ia(f"""Você é o editor de um canal brasileiro no YouTube. Estes assuntos estão em alta agora. Para cada um, diga se dá um vídeo bom e seguro para monetizar, qualquer que seja o tema: futebol, famosos, TV, música, jogos, tecnologia, ciência, clima, comida, datas, dinheiro do dia a dia.
"ok" é false se o centro do assunto for: {g.FORA}; resultado de loteria; só horário, canal ou link para assistir a algo, ou agenda local; ou se não der para entender do que se trata.
{g.AVISO}
{g.dados([{'n':i,'assunto':t['assunto'],'manchetes':[n['t'] for n in t['noticias'][:3]]} for i,t in enumerate(nv)])}
JSON: {{"temas":[{{"n":0,"ok":true,"nome":"nome claro do assunto em até 34 letras, que alguém entenda sozinho","cat":"uma de {'|'.join(g.CATS)}","formato":"short se é uma história para contar, quiz se rende pelo menos 8 perguntas de conhecimento sobre o assunto","gancho":"título curioso e verdadeiro em até 70 letras, só com o que as manchetes dizem","motivo":"se ok for false, o porquê em até 5 palavras"}}]}}""",.3)
    for x in (j.get('temas') if isinstance(j,dict) else j) or []:
        try:t=nv[int(x['n'])]
        except (KeyError,ValueError,IndexError,TypeError):continue
        t.update(ia=1,ok=x.get('ok') is True and not re.search(r'(?i)\b(morte|morre|assassin|estupr)',t['assunto']+' '.join(n['t'] for n in t['noticias'][:2])),cat=x['cat'] if x.get('cat') in g.CATS else 'geral',formato='quiz' if x.get('formato')=='quiz' else 'short',motivo=g.limpo(str(x.get('motivo') or ''))[:60],gancho=g.limpo(str(x.get('gancho') or ''))[:90]);n=g.limpo(str(x.get('nome') or ''))[:40]
        if n:t['nome']=n
def ondas(rd,ant,agora,g):
    'As ondas do próprio YouTube: ideias que aparecem em vários Shorts que crescem ao mesmo tempo.'
    vs=rd.get('videos',[])[:70];velhas={t['k']:t for t in ant.get('temas',[]) if t.get('yt')}
    if ant.get('radar')==rd.get('at') and velhas:r=list(velhas.values())
    else:
        j=g.ia(f"""Estes são os Shorts que mais crescem no Brasil agora, com views por hora. Ache até 8 ondas: uma ideia, um assunto ou um formato que se repete em 2 ou mais vídeos de canais diferentes, ou um assunto único que está disparado. O dono do canal faz vídeo original com narração, desenhos ou quiz: nunca cópia.
"ok" é false se o centro for: {g.FORA}; se depender de mostrar uma pessoa real, um trecho de outro vídeo, uma música ou um personagem protegido; ou se for só humor pessoal do dono do vídeo.
{g.AVISO}
{g.dados([{'n':i,'titulo':v['titulo'],'canal':v['canal'],'views_por_hora':v['hora']} for i,v in enumerate(vs)])}
JSON: {{"ondas":[{{"n":[0,1],"ok":true,"nome":"a onda em até 34 letras","cat":"uma de {'|'.join(g.CATS)}","formato":"short ou quiz","gancho":"título original e verdadeiro, em até 70 letras, para um vídeo novo nesta onda","motivo":"se ok for false, o porquê em até 5 palavras"}}]}}""",.5);r=[]
        for x in (j.get('ondas') if isinstance(j,dict) else j) or []:
            try:q=[vs[int(i)] for i in (x['n'] if isinstance(x['n'],list) else [x['n']])][:12];n=g.limpo(str(x['nome']))[:40]
            except (KeyError,ValueError,IndexError,TypeError):continue
            if not q or not n:continue
            v=velhas.get(chave(n));r.append({'k':chave(n),'yt':1,'nome':n,'assunto':n,'buscas':0,'fontes':list(dict.fromkeys(y['canal'] for y in q))[:5],'videos':len(q),'hora':sum(y['hora'] for y in q),'ini':v['ini'] if v else agora,'h':v['h'] if v else [],'noticias':[],'ex':[{'id':y['id'],'t':y['titulo'][:120],'hora':y['hora']} for y in sorted(q,key=lambda y:-y['hora'])[:4]],'ia':1,'ok':x.get('ok') is True,'cat':x['cat'] if x.get('cat') in g.CATS else 'geral','formato':'quiz' if x.get('formato')=='quiz' else 'short','gancho':g.limpo(str(x.get('gancho') or ''))[:90],'motivo':g.limpo(str(x.get('motivo') or ''))[:60]})
    for t in r:t['nota']=round(min(50,12*math.log10(max(1,t['hora'])))+min(24,8*t['videos'])+15*math.exp(-(agora-t['ini'])/H/18));t['h']=t['h'][-23:]+[[agora,t['nota']]];t['sobe']=t['nota']-(t['h'][-2][1] if len(t['h'])>1 else t['nota'])
    return r
def quente(t):return t['nota']>=65 and (len(t['fontes'])>=2)
def main(P):
    import gerar as g;sys.modules['gerar']=g;P=Path(P);arq=P/'hype.json';agora=int(time.time()*1000)
    try:ant=json.loads(arq.read_text())
    except Exception:ant={}
    cs,_,rd,_=g.candidatos();ts=medir(cs,rd,ant,agora)
    try:julga(ts,g)
    except Exception as e:print('sem IA agora:',type(e).__name__,str(e)[:120])
    try:radar=json.loads((g.RAIZ/'radar.json').read_text())
    except Exception:radar={}
    try:ts+=ondas(radar,ant,agora,g)
    except Exception as e:print('ondas do YouTube:',type(e).__name__,str(e)[:120]);ts+=[t for t in ant.get('temas',[]) if t.get('yt')]
    ts.sort(key=lambda t:-t['nota'])
    for t in ts:
        if not t.get('ia'):t['ok']=None if not RUIM.search(t['assunto']+' '+' '.join(n['t'] for n in t['noticias'][:3])) else False
        t['quente']=bool(t.get('ok') and quente(t))
    arq.write_text(json.dumps({'em':agora,'radar':radar.get('at'),'temas':ts},ensure_ascii=False,indent=1))
    for t in ts[:16]:print(t['nota'],f"{t['sobe']:+d}",t.get('ok'),t['nome'],'|',t['buscas'],'buscas,',len(t['fontes']),'veículos')
if __name__=='__main__':main(sys.argv[1])
