"""Imagens de IA (Cloudflare Workers AI, FLUX.2 klein) e recorte do personagem para dar profundidade.
Segredos: CLOUDFLARE_API_TOKEN e CLOUDFLARE_ACCOUNT_ID."""
import os,io,json,uuid,base64,time,urllib.request,urllib.error,subprocess
from pathlib import Path
import numpy as np
import maquinas
from PIL import Image,ImageFilter
C='https://api.cloudflare.com/client/v4/accounts/';MODELO='@cf/black-forest-labs/flux-2-klein-4b'
class ErroImagem(Exception):pass
def chaves():lim=lambda k:os.environ.get(k,'').strip().strip('"\'');return lim('CLOUDFLARE_ACCOUNT_ID'),lim('CLOUDFLARE_API_TOKEN')
def tem():return all(chaves()) and os.environ.get('DESENHO')!='sim'
def _multi(campos,arqs):
    b=uuid.uuid4().hex;o=b''
    for k,v in campos.items():o+=f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k,v in arqs.items():o+=f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{k}.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()+v+b'\r\n'
    return o+f'--{b}--\r\n'.encode(),'multipart/form-data; boundary='+b
def jpg(im,lado=None,q=90):
    im=im.convert('RGB')
    if lado:im=im.copy();im.thumbnail((lado,lado),Image.LANCZOS)
    b=io.BytesIO();im.save(b,'JPEG',quality=q);return b.getvalue()
def gera(prompt,refs=(),w=768,h=1344,seed=1,melhor=False):
    if not maquinas.ligadas():
        try:return _nuvem(prompt,refs,w,h,seed,melhor)
        except ErroImagem as e:
            if 'imagens grátis' not in str(e) or not maquinas.pode():raise
            maquinas.liga()
    try:im=Image.open(io.BytesIO(maquinas.cria(prompt,[jpg(r,320,78) for r in refs[:3]],w,h,seed))).convert('RGB')
    except Exception as e:raise ErroImagem('Não consegui criar a imagem: '+str(e)[:120]+'.')
    return im.resize((w,h),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2))
def _nuvem(prompt,refs,w,h,seed,melhor):
    if melhor:
        try:return _gera(prompt,refs,w,h,seed,MODELO.replace('4b','9b'),2)
        except ErroImagem as e:print('  modelo maior indisponível:',str(e)[:90])
    return _gera(prompt,refs,w,h,seed,MODELO,4)
def cota():
    """Imagem minúscula, só para saber já no começo se ainda há cota ou se a chave falhou. Outros erros não param nada."""
    try:_gera('a plain grey stone on a table',(),256,256,1,MODELO,1)
    except ErroImagem as e:
        if 'imagens grátis' in str(e) and maquinas.pode():return maquinas.liga()
        if 'imagens grátis' in str(e) or 'Confira' in str(e):raise
        print('  teste de imagem:',e)
def _gera(prompt,refs,w,h,seed,modelo,vezes):
    ac,tk=chaves()
    if not(ac and tk):raise ErroImagem('Faltam os segredos CLOUDFLARE_ACCOUNT_ID e CLOUDFLARE_API_TOKEN no GitHub. Eles ligam as imagens de IA.')
    corpo,ct=_multi({'prompt':prompt[:2000],'width':w,'height':h,'seed':seed},{f'input_image_{i}':jpg(r,500) for i,r in enumerate(refs[:4])});ult=''
    for v in range(vezes):
        try:
            with urllib.request.urlopen(urllib.request.Request(C+ac+'/ai/run/'+modelo,data=corpo,headers={'Authorization':'Bearer '+tk,'Content-Type':ct}),timeout=120) as r:b=r.read();tipo=r.headers.get_content_type()
            if tipo.startswith('image/'):return Image.open(io.BytesIO(b)).convert('RGB')
            j=json.loads(b);return Image.open(io.BytesIO(base64.b64decode((j.get('result') or j)['image']))).convert('RGB')
        except urllib.error.HTTPError as e:
            t=e.read(600).decode('utf-8','replace');ult=f'{e.code} {t[:160]}'
            if e.code in(401,403) or 'uthentication' in t:raise ErroImagem('A Cloudflare não aceitou a chave. Confira CLOUDFLARE_API_TOKEN (permissão Workers AI) e CLOUDFLARE_ACCOUNT_ID.')
            if '4006' in t or 'daily free allocation' in t:raise ErroImagem('A Cloudflare ainda não liberou as imagens grátis. Elas acabaram e podem levar até 24 horas depois do último uso para voltar.')
            if e.code==404:raise ErroImagem('A Cloudflare não achou a conta. Confira CLOUDFLARE_ACCOUNT_ID.')
            if e.code==400:raise ErroImagem('recusada: '+t[:200])
        except (KeyError,ValueError,OSError) as e:ult=type(e).__name__
        time.sleep(4*(v+1))
    raise ErroImagem('A Cloudflare não respondeu agora ('+ult[:80]+').')
# ---------- recorte: separa o personagem do fundo ----------
_s=None
def mascara(im):
    global _s
    m=Path.home()/'.cache/kokoro/isnet-general-use.onnx'
    if _s is None:
        import onnxruntime as o
        if not m.exists() or m.stat().st_size<1e8:m.parent.mkdir(parents=True,exist_ok=True);subprocess.run(['curl','-fsSL','-o',str(m),'https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx'],check=True)
        _s=o.InferenceSession(str(m),providers=['CPUExecutionProvider'])
    a=np.asarray(im.convert('RGB').resize((1024,1024),Image.LANCZOS),np.float32);a=(a/max(1,a.max())-.5).transpose(2,0,1)[None]
    r=_s.run(None,{_s.get_inputs()[0].name:a})[0][0,0];r=(r-r.min())/(r.max()-r.min()+1e-6);return Image.fromarray((r*255).astype('uint8')).resize(im.size,Image.LANCZOS)
def camadas(im,P,nome):
    """Salva o fundo (sem o personagem) e o personagem recortado. Devolve True se o recorte ficou bom."""
    try:m=mascara(im)
    except Exception as e:print('  sem recorte:',type(e).__name__);m=None
    im.save(P/f'{nome}.jpg',quality=90)
    if m is None:return False
    k=np.asarray(m,np.float32)/255;meio=float(((k>.2)&(k<.8)).sum())/max(1.,float((k>.5).sum()))
    if meio>.16:return False
    m=Image.fromarray((np.clip((k-.35)/.3,0,1)*255).astype('uint8'));k=np.asarray(m,np.float32)/255;ar=float((k>.5).mean());bo=max(float((k[:,:4]>.5).mean()),float((k[:,-4:]>.5).mean()),float((k[:6]>.5).mean()))
    if not .06<ar<.72 or bo>.75:return False
    # fundo: espalha as cores de volta para dentro do buraco
    k2=np.asarray(m.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(6)),np.float32)[...,None]/255;a=np.asarray(im,np.float32);w,h=im.size;p=1-k2;fu=np.zeros_like(a);so=np.zeros(p.shape,np.float32)
    B=lambda q,r:np.stack([np.asarray(Image.fromarray(q[...,c].astype('float32'),'F').resize((max(2,w//r),max(2,h//r)),Image.BOX).resize((w,h),Image.BICUBIC)) for c in range(q.shape[2])],2)
    for r in(8,24,64,160,400):n=B(a*p,r);d=np.clip(B(p,r),0,1);g=np.clip(d*3,0,1)*(1-so);fu+=g*n/np.maximum(d,.02);so+=g
    fu/=np.maximum(so,1e-3);Image.fromarray(np.clip(a*p+fu*(1-p),0,255).astype('uint8')).save(P/f'{nome}-fundo.jpg',quality=86)
    c=im.convert('RGBA');c.putalpha(m.filter(ImageFilter.GaussianBlur(.8)));c.save(P/f'{nome}-frente.webp',quality=90);return True
