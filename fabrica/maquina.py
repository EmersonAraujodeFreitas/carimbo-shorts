"""Roda dentro de uma máquina do GitHub: baixa o motor e o modelo FLUX.2 klein 4B (licença Apache 2.0) e cria uma imagem na CPU."""
import os,json,base64,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O=Path('/tmp/o');M=Path('/tmp/m');O.mkdir(exist_ok=True);M.mkdir(exist_ok=True);H='https://huggingface.co/'
p=json.loads(os.environ['PEDIDO']);cpu=Path('/proc/cpuinfo').read_text();b='amx' if 'amx_int8' in cpu and 'avx512_bf16' in cpu else 'avx512' if 'avx512_bf16' in cpu and 'avx512_vnni' in cpu and 'avx512_vbmi' in cpu else 'avx2'
L=[('sd',f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/motor/sd-{b}"),('d.gguf',H+'leejet/FLUX.2-klein-4B-GGUF/resolve/main/flux-2-klein-4b-Q4_0.gguf'),('t.gguf',H+'unsloth/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf'),('v.safetensors',H+'Comfy-Org/vae-text-encorder-for-flux-klein-4b/resolve/main/split_files/vae/flux2-vae.safetensors')]
t=time.time()
with ThreadPoolExecutor(4) as ex:list(ex.map(lambda x:subprocess.run(['curl','-fsSL','--retry','4','--retry-all-errors','-o',str(M/x[0]),x[1]],check=True),L))
(M/'sd').chmod(0o755);print(b,next((l.split(':')[1] for l in cpu.splitlines() if 'model name' in l),''),f'preparo {time.time()-t:.0f}s',flush=True)
c=[str(M/'sd'),'--diffusion-model',str(M/'d.gguf'),'--vae',str(M/'v.safetensors'),'--llm',str(M/'t.gguf'),'--cfg-scale','1.0','--steps',str(int(p.get('passos',4))),'--sampling-method','euler','--diffusion-fa','-t',str(os.cpu_count()),'-W',str(int(p['w'])),'-H',str(int(p['h'])),'-s',str(int(p['seed'])),'-p',str(p['prompt']),'-o',str(M/'i.png')]
for n,r in enumerate(p.get('refs',[])[:3]):f=M/f'r{n}.jpg';f.write_bytes(base64.b64decode(r));c+=['-r',str(f)]
aj=subprocess.run([str(M/'sd'),'--help'],capture_output=True,text=True).stdout;print('\n'.join(l for l in aj.splitlines() if 'ref' in l.lower())[:1500])
if p.get('refs'):c+=next(([f] for f in('--disable-auto-resize-ref-image','--no-auto-resize-ref-image') if f in aj),[])
t=time.time();r=subprocess.run(c,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace');print('\n'.join(r.stdout.splitlines()[-12:]));print(f'imagem em {time.time()-t:.0f}s, saída {r.returncode}')
if (M/'i.png').exists():(O/'i.png').write_bytes((M/'i.png').read_bytes())
else:(O/'erro.txt').write_text('o motor não devolveu imagem')
