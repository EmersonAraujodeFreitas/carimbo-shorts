"""Reserva sem cota: cada imagem é criada em uma máquina do GitHub, várias ao mesmo tempo. Usa só o token da própria tarefa."""
import os,json,base64,time,uuid,subprocess,tempfile,urllib.request,threading
from pathlib import Path
SINAL=Path('/tmp/maquinas.txt');JUNTAS=18;PASSOS=4;_v=threading.Semaphore(JUNTAS)
def ligadas():return SINAL.exists()
def pode():return bool(os.environ.get('MAQUINAS_TOKEN') and os.environ.get('GITHUB_REPOSITORY'))
def liga():
    if not SINAL.exists():
        SINAL.write_text('1')
        from andamento import diz
        diz(None,None,['cota da Cloudflare esgotada: vou criar as imagens em várias máquinas do GitHub, até 18 ao mesmo tempo'],ja=True,maquinas=True)
def tamanho(w,h):
    k=(432*768/(w*h))**.5;return max(256,round(w*k/16)*16),max(256,round(h*k/16)*16)
def _api(rota,corpo=None,metodo=None):
    q=urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{rota}",data=json.dumps(corpo).encode() if corpo is not None else None,headers={'Authorization':'Bearer '+os.environ['MAQUINAS_TOKEN'],'Accept':'application/vnd.github+json'},method=metodo)
    with urllib.request.urlopen(q,timeout=40) as r:b=r.read();return json.loads(b) if b else {}
def _chama(prompt,refs,W,H,seed):
    i=uuid.uuid4().hex[:16];d={'prompt':prompt[:3500],'w':W,'h':H,'seed':seed,'passos':PASSOS,'refs':[base64.b64encode(x).decode() for x in refs[:3]]};ped=json.dumps(d)
    if len(ped)>60000:d['refs']=d['refs'][:2];ped=json.dumps(d)
    for n in range(4):
        try:_api('actions/workflows/imagem.yml/dispatches',{'ref':'main','inputs':{'id':i,'pedido':ped}},'POST');return i
        except Exception as e:
            if n==3:raise RuntimeError('o GitHub não liberou a máquina ('+type(e).__name__+' '+str(getattr(e,'code',''))+')')
            time.sleep(8*(n+1))
def _para(ids):
    """Desliga as máquinas que perderam a corrida, para liberar vaga."""
    try:
        for x in _api('actions/workflows/imagem.yml/runs?per_page=60').get('workflow_runs',[]):
            if x['status']!='completed' and x['display_title'].split()[-1] in ids:_api(f"actions/runs/{x['id']}/cancel",{},'POST')
    except Exception as e:print('  parar máquina:',type(e).__name__)
def cria(prompt,refs,w,h,seed):
    """refs: lista de bytes JPEG pequenos. Devolve os bytes da imagem. Com vaga sobrando, duas máquinas disputam a mesma imagem."""
    u=f"https://x-access-token:{os.environ['MAQUINAS_TOKEN']}@github.com/{os.environ['GITHUB_REPOSITORY']}";W,H=tamanho(w,h);ult='';t=time.time();vagas=1;_v.acquire();vivas=[]
    try:
        vivas=[_chama(prompt,refs,W,H,seed)];mais=2
        while time.time()-t<2700:
            time.sleep(10)
            if len(vivas)==1 and mais and time.time()-t>25 and _v.acquire(blocking=False):
                vagas+=1;mais-=1
                try:vivas.append(_chama(prompt,refs,W,H,seed))
                except RuntimeError:_v.release();vagas-=1;mais=0
            try:
                tem=subprocess.run(['git','ls-remote','--heads',u]+['img-'+i for i in vivas],capture_output=True,text=True,timeout=40).stdout
                for i in [i for i in vivas if 'img-'+i in tem]:
                    b='img-'+i
                    with tempfile.TemporaryDirectory() as d:
                        subprocess.run(['git','clone','-q','--depth','1','-b',b,u,d+'/x'],check=True,capture_output=True,timeout=90);subprocess.run(['git','push','-q',u,'--delete',b],cwd=d+'/x',capture_output=True,timeout=60)
                        f=next((x for x in Path(d+'/x').iterdir() if x.suffix in('.jpg','.png')),None);dados=f.read_bytes() if f else b''
                    vivas.remove(i)
                    if dados:
                        print(f'  máquina: imagem em {time.time()-t:.0f}s',flush=True)
                        if vivas:_para(set(vivas))
                        return dados
                    ult='a máquina não devolveu imagem'
            except Exception as e:ult=type(e).__name__
            if not vivas:
                if not mais:break
                mais-=1;vivas=[_chama(prompt,refs,W,H,seed+1)]
    finally:
        for _ in range(vagas):_v.release()
    raise RuntimeError('as máquinas não entregaram a imagem ('+ult+')')
