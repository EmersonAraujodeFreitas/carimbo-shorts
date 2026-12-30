"""Conta ao site o que está acontecendo, ao vivo: grava status.json na branch "andamento" (sem histórico)."""
import os,json,time,subprocess,threading
from pathlib import Path
_t=threading.RLock();D=Path('/tmp/andamento');E=D/'status.json';_u=0
def _le():
    try:return json.loads(E.read_text())
    except Exception:return {'pedido':os.environ.get('PEDIDO',''),'tipo':os.environ.get('TIPO','short'),'pct':0,'etapa':'','linhas':[],'imgs':[]}
def diz(*a,**k):
    with _t:_diz(*a,**k)
def _diz(pct=None,etapa=None,linhas=(),img=None,ja=False,fala='',quem='',clipe=None,**k):
    """Nunca derruba a fábrica: se não der para avisar, segue em frente."""
    global _u
    try:
        s=_le()
        if pct is not None:s['pct']=max(s['pct'],int(pct))
        if etapa:s['etapa']=etapa
        for l in linhas:s['linhas'].append([int(time.time()),str(l)[:240]])
        s['linhas']=s['linhas'][-60:]
        if img is not None:
            t=img.convert('RGB').copy();t.thumbnail((640,640));D.mkdir(exist_ok=True);a=f"c{len(s['imgs'])}.jpg";t.save(D/a,'JPEG',quality=74);s['imgs'].append({'a':a,'t':str(fala)[:200],'q':str(quem)[:30]})
        if clipe:D.mkdir(exist_ok=True);s['nc']=s.get('nc',0)+1;s['clipe']=f"t{s['nc']}.mp4";(D/s['clipe']).write_bytes(Path(clipe).read_bytes())
        s.update(k);s['em']=int(time.time());D.mkdir(exist_ok=True);E.write_text(json.dumps(s,ensure_ascii=False))
        if not os.environ.get('GITHUB_ACTIONS') or s['pedido'].startswith('lote') or (not ja and time.time()-_u<7):return
        _u=time.time();g=lambda *a:subprocess.run(['git',*a],cwd=D,check=True,capture_output=True,timeout=40)
        if not (D/'.git').exists():g('init','-q','-b','andamento');g('config','user.name','Fabrica');g('config','user.email','fabrica@users.noreply.github.com')
        g('add','-A');subprocess.run(['git','commit','-q','--amend','-m','ao vivo'] if (D/'.git/refs/heads/andamento').exists() else ['git','commit','-q','-m','ao vivo'],cwd=D,capture_output=True)
        g('push','-qf','https://github.com/'+os.environ['GITHUB_REPOSITORY'],'andamento')
    except Exception as e:print('  andamento:',type(e).__name__)
