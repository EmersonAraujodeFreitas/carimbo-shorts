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
a=pega('https://huggingface.co/spaces/linoyts/LTX-2-3-sync/raw/main/app.py');i=a.find('def generate_video(');print(a[1500:i][:26000])
r=pega('https://huggingface.co/spaces/linoyts/LTX-2-3-sync/raw/main/requirements.txt');print(r[:800])
q='https://huggingface.co/spaces/techfreakworm/LTX2.3-Studio/raw/main/'
b=pega(q+'app.py');k=b.find('def _friendly_error');print('=====FRI',b[k:k+5000]);k=b.find('spaces.GPU');print('=====GPU',b[max(0,k-3000):k+1500])
b=pega(q+'modes.py');print('=====MODES',b[:9000])
Image.open('t.png').convert('RGB').resize((576,1024)).save('/tmp/t.jpg',quality=94)
sr=24000;t=np.arange(int(3*sr))/sr;x=(np.sin(2*np.pi*170*t)*np.abs(np.sin(2*np.pi*3*t))*9000).astype('<i2')
with wave.open('/tmp/t.wav','wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(x.tobytes())
def api(n):
    c=Client(n,verbose=False)
    for k,v in c.view_api(return_format='dict')['named_endpoints'].items():
        ps=v['parameters']
        if len(ps)>5:print(n,k,[(p['parameter_name'],p['python_type']['type'][:40],p.get('parameter_default')) for p in ps],'->',[q['python_type']['type'][:40] for q in v['returns']])
    return c
n='techfreakworm/LTX2.3-Studio'
for hd,args in (('/handler_3',['A woman talks to the camera, natural motion.','Fast',576,1024,3.0,24,1,False,handle_file('/tmp/t.jpg'),handle_file('/tmp/t.wav'),'blurry','none',.8,False,.5,'none',.5,False]),):
    try:
        c=Client(n,verbose=False);z=time.time();j=c.submit(*args,api_name=hd)
        try:r=j.result(timeout=400)
        except Exception as e:r=('EXC '+type(e).__name__+' '+str(e)[:500],None)
        for o in j.outputs()[-6:]:print('STUDIO parcial',re.sub(r'<[^>]+>|\s+',' ',str(o))[:500])
        print('STUDIO',hd,round(time.time()-z),re.sub(r'<[^>]+>|\s+',' ',str(r))[:900])
        v=r[1].get('video') if isinstance(r[1],dict) else None
        if v:shutil.copy(v,'/tmp/o/studio.mp4')
    except Exception as e:print('STUDIO erro',type(e).__name__,str(e)[:600])
