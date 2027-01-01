"""Variações do quiz de bandeiras: por continente, só um pedaço, parecidas e sem cor."""
import base64,random
import numpy as np
import paises as pa
VAR={'bandeiras-europa':'Bandeiras da Europa','bandeiras-americas':'Bandeiras das Américas','bandeiras-asia':'Bandeiras da Ásia','bandeiras-africa':'Bandeiras da África','bandeiras-zoom':'Bandeira pelo pedaço','bandeiras-iguais':'Bandeiras parecidas','bandeiras-pb':'Bandeiras sem cor'}
CONT={'europa':'pt es fr it de gb ch gr ru ie nl be at se no dk fi is pl cz hu ro ua hr rs bg sk si ee lv lt al mk md mt','americas':'br ar us ca mx uy cl jm co pe py ve cu ec pa cr ht do tt gt hn ni sv gy sr bo','asia':'jp cn kr in tr sa ae qa ir iq pk bd th vn ph id my np ge am az kz uz mn kh la bt om kw bh jo lb','africa':'eg ma ng ke gh sn cm ao mz cv tn dz et ug rw zm zw na bw mg mu za ci ml'}
_px=None
def pixels():
    'Cada bandeira em 80 x 60 pontos, para comparar umas com as outras.'
    global _px
    if _px is None:
        from playwright.sync_api import sync_playwright
        ps=[p for p in pa.P if p['dif']]
        with sync_playwright() as w:
            n=w.chromium.launch();g=n.new_page();r=g.evaluate("""async us=>Promise.all(us.map(u=>new Promise(f=>{const i=new Image();i.onload=()=>{const c=document.createElement('canvas');c.width=80;c.height=60;const x=c.getContext('2d');x.drawImage(i,0,0,80,60);const d=x.getImageData(0,0,80,60).data;let s='';for(let k=0;k<d.length;k++)if(k%4<3)s+=String.fromCharCode(d[k]);f(btoa(s))};i.onerror=()=>f('');i.src=u})))""",[pa.bandeira(p['iso']) for p in ps]);n.close()
        _px={p['iso']:np.frombuffer(base64.b64decode(s),np.uint8).reshape(60,80,3).astype(np.int16) for p,s in zip(ps,r) if s}
    return _px
cinza=lambda a:(a*[.299,.587,.114]).sum(2)
def difere(a,b,pb=False):
    A,B=pixels()[a],pixels()[b];return float(abs(cinza(A)-cinza(B)).mean()) if pb else float(abs(A-B).mean())
def _acha(pedaco,outra):
    'Menor diferença entre o pedaço e qualquer canto da outra bandeira.'
    h,w=pedaco.shape[:2];p=pedaco[::3,::3];return min(float(abs(outra[y:y+h:3,x:x+w:3]-p).mean()) for y in range(0,61-h,4) for x in range(0,81-w,4))
def corte(iso,outras):
    """Um pedaço que só existe nesta bandeira, entre as opções. Devolve (x, y, tamanho) de 0 a 1, ou None."""
    X=pixels();a=X[iso];w,h=34,26;c=[]
    for y in range(0,61-h,8):
        for x in range(0,81-w,8):
            p=a[y:y+h,x:x+w];v=float(p.reshape(-1,3).std(0).mean())
            if v>14:c.append((v,x,y))
    c.sort(key=lambda t:-t[0]);c=c[:10];random.shuffle(c)
    for v,x,y in c:
        if all(_acha(a[y:y+h,x:x+w],X[o])>16 for o in outras):return [x/80,y/60,w/80]
def monta(modo,n):
    'Lista de (país, erradas, campos a mais).'
    m=modo.split('-')[1];ps=[p for p in pa.P if p['dif']];por={p['iso']:p for p in ps};r=[]
    if m in CONT:ps=[por[i] for i in CONT[m].split() if i in por]
    if m=='iguais':ps=[p for p in ps if any(p['iso'] in g for g in pa.IGUAIS)]
    random.shuffle(ps);X=pixels()
    for p in ps:
        if len(r)>=n:break
        i=p['iso'];viz=[x for x in (ps if m in CONT else [q for q in pa.P if q['dif']]) if x['iso']!=i and x['iso'] in X];ex={}
        if i not in X:continue
        if m=='iguais':
            viz=sorted((x for x in viz if difere(i,x['iso'])>5),key=lambda x:difere(i,x['iso'])-(40 if pa.parecido(i,x['iso']) else 0))[:3];er=viz
        else:
            random.shuffle(viz);viz.sort(key=lambda x:abs(x['dif']-p['dif'])>1);er=[]
            for x in viz:
                if len(er)<3 and not pa.parecido(i,x['iso']) and not any(pa.parecido(x['iso'],y['iso']) for y in er) and (m!='pb' or difere(i,x['iso'],True)>22):er.append(x)
        if len(er)<3:continue
        if m=='zoom':
            z=corte(i,[x['iso'] for x in er])
            if not z:continue
            ex={'vz':'zoom','zo':z}
        if m=='pb':ex={'vz':'pb'}
        r.append((p,er,ex))
    return sorted(r,key=lambda t:t[0]['dif'])
