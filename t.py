import json,urllib.request,wave,re,shutil,os,time,traceback
import numpy as np
from PIL import Image
from gradio_client import Client,handle_file
os.makedirs('/tmp/o',exist_ok=True)
def pega(u):
    try:return urllib.request.urlopen(u,timeout=30).read().decode()
    except Exception as e:return f'!! {e}'
for s in('linoyts/LTX-2-3-sync','techfreakworm/LTX2.3-Studio','Lightricks/LTX-2-3','X-HighVoltage-X/LTX-2.3-turbo'):
    d=pega('https://huggingface.co/api/spaces/'+s)
    try:j=json.loads(d);print('\n#####',s,j.get('runtime',{}).get('stage'),j.get('runtime',{}).get('hardware'),j.get('lastModified'),[x['rfilename'] for x in j.get('siblings',[])][:40])
    except Exception:print('\n#####',s,d[:200])
a=pega('https://huggingface.co/spaces/linoyts/LTX-2-3-sync/raw/main/app.py');i=a.find('def generate_video(');print(a[i-200:i+9000])
r=pega('https://huggingface.co/spaces/linoyts/LTX-2-3-sync/raw/main/requirements.txt');print(r[:800])
Image.open('t.png').convert('RGB').resize((576,1024)).save('/tmp/t.jpg',quality=94)
sr=24000;t=np.arange(int(3*sr))/sr;x=(np.sin(2*np.pi*170*t)*np.abs(np.sin(2*np.pi*3*t))*9000).astype('<i2')
with wave.open('/tmp/t.wav','wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(x.tobytes())
def api(n):
    c=Client(n,verbose=False)
    for k,v in c.view_api(return_format='dict')['named_endpoints'].items():
        ps=v['parameters']
        if len(ps)>5:print(n,k,[(p['parameter_name'],p['python_type']['type'][:40],p.get('parameter_default')) for p in ps],'->',[q['python_type']['type'][:40] for q in v['returns']])
    return c
cs={}
for n in('linoyts/LTX-2-3-sync','techfreakworm/LTX2.3-Studio','X-HighVoltage-X/LTX-2.3-turbo'):
    try:cs[n]=api(n)
    except Exception as e:print('api',n,type(e).__name__,str(e)[:300])
try:
    z=time.time();j=cs['linoyts/LTX-2-3-sync'].submit(input_image=handle_file('/tmp/t.jpg'),input_video=None,prompt='A woman talks to the camera, natural motion.',duration=3.0,conditioning_strength=.85,enhance_prompt=False,use_video_audio=False,seed=1,randomize_seed=False,height=1024,width=576,input_audio=handle_file('/tmp/t.wav'),api_name='/generate_video')
    r=j.result(timeout=400);print('SYNC',round(time.time()-z),'s',repr(r)[:600])
    v=r[0].get('video') if isinstance(r[0],dict) else r[0]
    if v:shutil.copy(v,'/tmp/o/sync.mp4')
except Exception as e:print('SYNC erro',type(e).__name__,str(e)[:600])
