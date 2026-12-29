"""Reserva sem cota: cada imagem é criada em uma máquina do GitHub, várias ao mesmo tempo. Usa só o token da própria tarefa."""
import os,json,base64,time,uuid,subprocess,tempfile,urllib.request,threading
from pathlib import Path
SINAL=Path('/tmp/maquinas.txt');JUNTAS=10;_v=threading.Semaphore(JUNTAS)
def ligadas():return SINAL.exists()
def pode():return bool(os.environ.get('MAQUINAS_TOKEN') and os.environ.get('GITHUB_REPOSITORY'))
def liga():
    if not SINAL.exists():
        SINAL.write_text('1')
        from andamento import diz
        diz(None,None,['cota da Cloudflare esgotada: vou criar as imagens em várias máquinas do GitHub, uns 10 minutos por rodada'],ja=True,maquinas=True)
def tamanho(w,h):
    k=(432*768/(w*h))**.5;return max(256,round(w*k/16)*16),max(256,round(h*k/16)*16)
def cria(prompt,refs,w,h,seed):
    """refs: lista de bytes JPEG pequenos. Devolve os bytes da imagem."""
    r=os.environ['GITHUB_REPOSITORY'];tk=os.environ['MAQUINAS_TOKEN'];u=f'https://x-access-token:{tk}@github.com/{r}';W,H=tamanho(w,h);ult=''
    with _v:
        for v in range(2):
            i=uuid.uuid4().hex[:16];ped=json.dumps({'prompt':prompt[:3500],'w':W,'h':H,'seed':seed+v,'refs':[base64.b64encode(x).decode() for x in refs[:3]]})
            if len(ped)>60000:ped=json.dumps({**json.loads(ped),'refs':json.loads(ped)['refs'][:2]})
            for n in range(4):
                try:
                    urllib.request.urlopen(urllib.request.Request(f'https://api.github.com/repos/{r}/actions/workflows/imagem.yml/dispatches',data=json.dumps({'ref':'main','inputs':{'id':i,'pedido':ped}}).encode(),headers={'Authorization':'Bearer '+tk,'Accept':'application/vnd.github+json'},method='POST'),timeout=40);break
                except Exception as e:
                    ult=type(e).__name__+' '+str(getattr(e,'code',''))
                    if n==3:raise RuntimeError('o GitHub não liberou a máquina ('+ult+')')
                    time.sleep(8*(n+1))
            t=time.time();b='img-'+i
            while time.time()-t<1900:
                time.sleep(12)
                try:
                    if subprocess.run(['git','ls-remote','--heads',u,b],capture_output=True,text=True,timeout=40).stdout.strip():
                        with tempfile.TemporaryDirectory() as d:
                            subprocess.run(['git','clone','-q','--depth','1','-b',b,u,d+'/x'],check=True,capture_output=True,timeout=90);subprocess.run(['git','push','-q',u,'--delete',b],cwd=d+'/x',capture_output=True,timeout=60)
                            f=next((x for x in Path(d+'/x').iterdir() if x.suffix in('.jpg','.png')),None)
                            if f:print(f'  máquina: imagem em {time.time()-t:.0f}s',flush=True);return f.read_bytes()
                        ult='a máquina não devolveu imagem';break
                except Exception as e:ult=type(e).__name__
    raise RuntimeError('as máquinas não entregaram a imagem ('+ult+')')
