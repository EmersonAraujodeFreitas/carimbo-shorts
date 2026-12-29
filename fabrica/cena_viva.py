#!/usr/bin/env python3
"""Vídeo falado de verdade: cada cena vira uma tomada em que o ator se mexe e fala com a voz gravada.
Usa a GPU grátis da Hugging Face (demonstração pública LTX-2.3 Sync) com o segredo HF_TOKEN. Uso: cena_viva.py PASTA"""
import os,sys,json,re,time,wave,shutil,subprocess,tempfile,urllib.request,urllib.error
from pathlib import Path
import numpy as np
from andamento import diz
import agentes
ESTUDIO='linoyts/LTX-2-3-sync';SR=24000
class SemCota(Exception):pass
def chave():return os.environ.get('HF_TOKEN','').strip().strip('"\'')
def conta():
    """Devolve '' (sem chave), 'gratis' ou 'pro'. Levanta ValueError se a chave não vale."""
    k=chave()
    if not k:return ''
    for v in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request('https://huggingface.co/api/whoami-v2',headers={'Authorization':'Bearer '+k}),timeout=25) as r:return 'pro' if json.loads(r.read()).get('isPro') else 'gratis'
        except urllib.error.HTTPError as e:
            if e.code in(401,403):raise ValueError('A Hugging Face não aceitou a chave HF_TOKEN. Crie outra do tipo Read e salve de novo.')
        except Exception as e:print('  conta HF:',type(e).__name__)
        time.sleep(3)
    return 'gratis'
_c={}
def estudio(nome):
    if nome not in _c:
        from gradio_client import Client
        _c[nome]=Client(nome,token=chave(),verbose=False)
    return _c[nome]
RESERVA='techfreakworm/LTX2.3-Studio';ACAO='Lightricks/LTX-2-3';_uso=[ESTUDIO,RESERVA];_tipo={}
def acao(img,prompt,dur,w,h,seed):
    """Cena sem fala: o estúdio oficial reserva menos cota (75 s, contra 100 s do estúdio com som)."""
    from gradio_client import handle_file
    r=estudio(ACAO).submit(input_image=handle_file(str(img)),prompt=prompt[:1500],duration=float(min(10,dur)),enhance_prompt=False,seed=int(seed),randomize_seed=False,height=h,width=w,api_name='/generate_video').result(timeout=420);v=r[0] if isinstance(r,(list,tuple)) else r;v=(v.get('video') or v.get('path')) if isinstance(v,dict) else v
    if not v or not Path(str(v)).exists():raise RuntimeError('o estúdio de ação devolveu vazio')
    return Path(str(v))
def tomada(img,som,prompt,dur,w,h,seed):
    """Uma gravação. Tenta o estúdio principal e, se ele falhar sem ser por cota, o reserva. Devolve o caminho do mp4."""
    from gradio_client import handle_file
    ult=None
    for nome in list(_uso):
        if nome==RESERVA and _tipo.get('c')!='pro' and ult:continue # nesse estúdio, gravar com fala pede conta PRO
        try:
            I,S=handle_file(str(img)),handle_file(str(som))
            if nome==ESTUDIO:j=estudio(nome).submit(input_image=I,input_video=None,prompt=prompt[:1500],duration=float(dur),conditioning_strength=.85,enhance_prompt=False,use_video_audio=False,seed=int(seed),randomize_seed=False,height=h,width=w,input_audio=S,api_name='/generate_video')
            else:j=estudio(nome).submit(prompt[:1500],'Fast',w,h,float(dur),24,int(seed),False,I,S,'blurry, static, frozen, text, watermark, extra limbs','none',.8,False,.5,'none',.5,False,api_name='/handler_3')
            r=j.result(timeout=420);r=r if isinstance(r,(list,tuple)) else [r];v=next((x for x in r if isinstance(x,dict) or str(x).endswith('.mp4')),None)
            if isinstance(v,dict):v=v.get('video') or v.get('path')
            if not v or not Path(str(v)).exists():
                av=re.sub(r'<[^>]+>|\s+',' ',next((x for x in r if isinstance(x,str)),'')).strip()[:200];raise RuntimeError('o estúdio devolveu vazio'+(': '+av if av else ''))
            if _uso[0]!=nome:_uso.remove(nome);_uso.insert(0,nome)
            return Path(str(v))
        except Exception as e:
            if eh_cota(e):raise
            ult=e;_c.pop(nome,None);print('  estúdio',nome,type(e).__name__,str(e)[:160],flush=True)
    raise ult
def eh_cota(e):return bool(re.search(r'quota|runs limit|daily limit|exceeded your',str(e),re.I))
def movimento(v):
    """Quanto a imagem muda, de 0 (foto) para cima, em média, entre quadros separados por 1/4 de segundo."""
    b=subprocess.run(['ffmpeg','-v','error','-i',str(v),'-vf','fps=4,scale=72:128,format=gray','-f','rawvideo','-'],capture_output=True).stdout;n=len(b)//(72*128)
    if n<3:return 0.
    a=np.frombuffer(b[:n*72*128],np.uint8).reshape(n,-1).astype(np.float32);return float(np.abs(np.diff(a,axis=0)).mean())
def quadros(v,D,W,H,n):
    """Abre o clipe em imagens a 24 por segundo, no tamanho do vídeo final."""
    shutil.rmtree(D,ignore_errors=True);D.mkdir(parents=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(v),'-vf',f'fps=24,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.55:5:5:0','-frames:v',str(n+2),'-q:v','2',str(D/'%04d.jpg')],check=True);return len(list(D.glob('*.jpg')))
def dirige(ia,dados,Q,cenas,fala):
    """Pede à IA a atuação de cada tomada, em inglês."""
    qs={q['id']:q for q in Q['quadros']};el=Q.get('elenco',{});d={}
    try:
        j=ia(f"""Você é diretor de atores e de câmera de uma série de streaming. Cada item é uma tomada contínua que começa exatamente na imagem descrita. Escreva como ela se move.
{dados([{'id':c['id'],'segundos':round(c['fim']-c['ini'],1),'quem_fala':qs[c['id']].get('quem') or 'narrador','fala':fala[c['id']],'emocao':qs[c['id']].get('emocao',''),'imagem':qs[c['id']]['imagem']} for c in cenas])}
Para cada uma, "acao" em inglês, 35 a 60 palavras, tempo presente, em ordem cronológica: gesto do corpo, mãos, olhar, piscar, respiração, mudança de expressão, reação de quem escuta, o que se move no ambiente (tecido, cabelo, poeira, luz, magia) e um movimento de câmera suave e contínuo. Se for narrador, ninguém mexe a boca: descreva ação física forte. Nada de corte de cena, texto na tela ou pessoa nova.
JSON: {{"tomadas":[{{"id":"","acao":""}}]}}""",.7);d={str(t.get('id')):re.sub(r'\s+',' ',str(t.get('acao',''))) for t in j.get('tomadas') or []}
    except Exception as e:print('  direção:',type(e).__name__,e)
    r={}
    for c in cenas:
        q=qs[c['id']];quem=q.get('quem');ac=d.get(c['id']) or q['imagem']+'. Natural body movement, blinking, breathing, wind in hair and clothes, slow cinematic push-in.'
        if quem in el:
            o=[p for p in q.get('personagens',[]) if p!=quem and p in el];fa=f"{el[quem]['visual']} The speaking character talks out loud with clear, natural, precisely synchronized lip movement, full facial expression and matching gestures.{' The other person listens in silence with the mouth closed.' if o else ''}"
        else:fa='Nobody speaks, all mouths stay closed.'
        r[c['id']]=f"One continuous cinematic live-action shot. {ac} {fa} Real motion from the first to the last frame, realistic physics, stable identity, no cuts, no text."
    return r
def ordem(cenas,qs):
    """Abertura, falas de personagens, final e o resto: se a cota acabar, o que importa já ficou pronto."""
    u=len(cenas)-1;return sorted(cenas,key=lambda c:(0 if c is cenas[0] else 1 if c is cenas[u] else 2 if qs[c['id']].get('quem') not in(None,'','narrador') else 3,c['ini']))
def filma(P,so=None,motivo=None):
    """Cria as tomadas que faltam. Devolve (prontas, total, acabou_a_cota)."""
    import gerar as g
    R=json.loads((P/'roteiro.json').read_text());T=json.loads((P/'tempo.json').read_text());Q=json.loads((P/'quadros.json').read_text());qs={q['id']:q for q in Q['quadros']};W,H=R.get('larg',1080),R.get('alt',1920);_tipo['c']=conta();pro=_tipo['c']=='pro';V=P/'vivo';V.mkdir(exist_ok=True);(V/'cota.txt').unlink(missing_ok=True)
    A=json.loads((V/'clipes.json').read_text()) if (V/'clipes.json').exists() else {}
    cs=[c for c in T['cenas'] if c['id'] in qs and R['palco'].get(c['id'],{}).get('tipo')=='foto'];fala={c['id']:' '.join(f['texto'] for f in T['falas'] if c['ini']-.1<=f['ini']<c['fim']) for c in cs};faz=[c for c in ordem(cs,qs) if (c['id'] in so if so else c['id'] not in A)]
    if not faz:return len(A),len(cs),False
    diz(None,None,['ensaiando a atuação de cada cena'],ja=True);pr=dirige(g.ia,g.dados,Q,faz,fala)
    w,h=((768,1344) if pro else (576,1024)) if H>W else ((1344,768) if pro else (1024,576))
    with wave.open(str(P/'voz.wav')) as f:voz=np.frombuffer(f.readframes(f.getnframes()),'<i2')
    t0=time.time();falhas=0;fim=False;semfala=False
    for n,c in enumerate(faz):
        i=c['id'];d=c['fim']-c['ini'];dur=min(15,max(1.5,np.ceil(d*4)/4+.25));fl=qs[i].get('quem') not in(None,'','narrador');a=np.zeros(int(dur*SR),'<i2');s=voz[int(c['ini']*SR):int(min(c['fim'],c['ini']+dur)*SR)]
        if fl:a[:len(s)]=s[:len(a)]
        else:a[:]=(np.random.default_rng(3).standard_normal(len(a))*6).astype('<i2')
        if semfala and fl:continue
        som=V/f'{i}.wav'
        # o modelo só aceita som em dois canais; com um canal ele falha calado e devolve vazio
        with wave.open(str(som),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes(np.repeat(a[:,None],2,1).tobytes())
        for v in range(2):
            if time.time()-t0>(2400 if pro else 1300):fim=True;break
            diz(None,None,[f"{'gravando' if not v else 'repetindo'} a tomada {n+1} de {len(faz)}: {(qs[i].get('quem') or 'narrador') if fl else 'ação'}"],ja=True)
            try:
                z=time.time();pp=pr[i]+(f' Fix from the previous take: {motivo[i]}.' if motivo and motivo.get(i) else '');sd=71+n*13+v*1000+(500 if so else 0);m=None
                if not fl and dur<=10.3 and not v:
                    aw,ah=((768,1344) if pro else (640,1152)) if H>W else ((1344,768) if pro else (1152,640))
                    try:m=acao(P/f'{i}.jpg',pp,dur,aw,ah,sd)
                    except Exception as e:
                        if eh_cota(e):raise
                        _c.pop(ACAO,None);print('  estúdio de ação',type(e).__name__,str(e)[:160],flush=True)
                m=m or tomada(P/f'{i}.jpg',som,pp,dur,w,h,sd);mv=movimento(m);print(f'  tomada {i}: {time.time()-z:.0f}s, movimento {mv:.2f}',flush=True)
                if mv<.35 and pro and not v:continue
                shutil.copy(m,V/f'{i}.mp4');k=quadros(m,V/i,W,H,int(d*24)+1);A[i]={'n':k,'mov':round(mv,2),'fala':fl};(V/'clipes.json').write_text(json.dumps(A));falhas=0
                diz(58+int((n+1)/len(faz)*7),None,[f'tomada {n+1} pronta'],ja=True,clipe=_mini(V/f'{i}.mp4',som if fl else None,V/f'{i}-p.mp4'));break
            except Exception as e:
                print('  tomada',i,type(e).__name__,str(e)[:220],flush=True)
                if eh_cota(e):
                    (V/'cota.txt').write_text(str(e)[:300])
                    # a cena de ação pede menos cota: ainda pode caber quando a falada não cabe mais
                    if fl and not semfala and any(qs[x['id']].get('quem') in(None,'','narrador') for x in faz[n+1:]):semfala=True
                    else:fim=True
                    break
                falhas+=1;time.sleep(6)
        if fim or falhas>=4:break
    return len(A),len(cs),fim or semfala
def _mini(v,som,o):
    try:subprocess.run(['ffmpeg','-v','error','-y','-i',str(v)]+(['-i',str(som)] if som else [])+['-map','0:v']+(['-map','1:a'] if som else [])+['-vf','scale=360:-2','-c:v','libx264','-preset','veryfast','-crf','26','-pix_fmt','yuv420p','-c:a','aac','-shortest','-movflags','+faststart',str(o)],check=True);return o
    except Exception:return None
def copiao(P):
    """Montagem rápida e pequena, só para o RH assistir."""
    T=json.loads((P/'tempo.json').read_text());V=P/'vivo';A=json.loads((V/'clipes.json').read_text()) if (V/'clipes.json').exists() else {};L=V/'lista';shutil.rmtree(L,ignore_errors=True);L.mkdir(parents=True);x=[]
    for k,c in enumerate(T['cenas']):
        d=c['fim']-c['ini'];o=L/f'{k:03d}.mp4';vf='scale=360:640:force_original_aspect_ratio=increase,crop=360:640,fps=12,tpad=stop_mode=clone:stop_duration=20'
        src=['-i',str(V/f"{c['id']}.mp4")] if c['id'] in A else ['-loop','1','-i',str(P/f"{c['id']}.jpg")] if (P/f"{c['id']}.jpg").exists() else None
        if not src:return None
        subprocess.run(['ffmpeg','-v','error','-y',*src,'-an','-t',f'{d:.3f}','-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','27','-pix_fmt','yuv420p',str(o)],check=True);x.append(f"file '{o}'")
    (L/'l.txt').write_text('\n'.join(x));o=V/'copiao.mp4';subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(L/'l.txt'),'-i',str(P/'voz.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','64k','-shortest',str(o)],check=True);return o if o.stat().st_size<15e6 else None
def principal(P):
    """Filma, passa pelo diretor de cena e termina no RH."""
    tem=(P/'quadros.json').exists();nov=os.environ.get('TIPO')=='novela';n=t=0;fim=False
    # na conta grátis a cota não cobre um Short inteiro; ela fica para as novelinhas, que saem 100% em vídeo
    if tem and chave() and not nov and conta()!='pro':tem=False;diz(None,None,['cota de atores guardada para as novelinhas'],ja=True)
    if tem and chave():
        diz(58,'atores',['os atores entraram em cena'],ja=True);agentes.agente('cena','vez','gravando as tomadas com movimento e fala')
        try:
            n,t,fim=filma(P)
            if n:
                mal={}
                try:mal=agentes.cena(P)
                except Exception as e:print('  diretor de cena:',type(e).__name__,e);agentes.agente('cena','ok',f'{n} de {t} cenas em vídeo de verdade')
                if mal and not fim and _tipo.get('c')=='pro':agentes.agente('cena','volta',f'{len(mal)} tomada(s) para repetir');n,t,fim=filma(P,set(mal),mal);agentes.agente('cena','ok',f'{n} de {t} cenas em vídeo de verdade')
            else:agentes.agente('cena','volta','a cota grátis de vídeo de hoje já acabou' if fim else 'o estúdio de vídeo não respondeu')
            if n<t:diz(None,None,[f'{t-n} cena(s) ficaram paradas'+(': a cota de vídeo de hoje acabou' if fim else '')],ja=True)
        except Exception as e:print('  tomadas:',type(e).__name__,e);agentes.agente('cena','volta','o estúdio de vídeo não respondeu')
    if nov and _tipo.get('c')!='pro':(P/'vivo').mkdir(exist_ok=True);(P/'vivo/poupa.txt').write_text('1')
    if nov and (not n or n<t):
        c=P/'vivo/cota.txt';h=re.search(r'in (\d+):(\d\d):\d\d',c.read_text()) if c.exists() else None
        ja=f'{n} de {t} cenas já estão filmadas. ' if n else ''
        raise SemCota(ja+'A cota de vídeo de hoje acabou na Hugging Face. '+(f'Ela volta em {int(h[1])} h {h[2]} min.' if h else 'Ela volta em até 24 horas.')+' Está tudo guardado: depois é só continuar de onde parou.' if c.exists() else ja+'O estúdio de vídeo da Hugging Face falhou agora. As imagens estão guardadas: você pode continuar de onde parou.')
    agentes.rh(P)
if __name__=='__main__':
    try:principal(Path(sys.argv[1]))
    except SemCota as e:diz(None,'erro',[str(e)],ja=True,erro=str(e));print('::error title=Aviso::'+str(e));sys.exit(1)
    except Exception as e:print('  cena viva:',type(e).__name__,e);diz(66,None,['a filmagem não terminou, seguindo com o que ficou pronto'],ja=True)
