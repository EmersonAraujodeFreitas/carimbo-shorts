import wave,shutil,os,time
import numpy as np
from PIL import Image
from gradio_client import Client,handle_file
os.makedirs('/tmp/o',exist_ok=True)
Image.open('t.png').convert('RGB').resize((576,1024)).save('/tmp/t.jpg',quality=94)
sr=48000;t=np.arange(int(2*sr))/sr;x=(np.sin(2*np.pi*170*t)*np.abs(np.sin(2*np.pi*3*t))*9000).astype('<i2')
with wave.open('/tmp/t.wav','wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes(np.repeat(x[:,None],2,1).tobytes())
c=Client('linoyts/LTX-2-3-sync',token=os.environ['HF_TOKEN'].strip().strip('"\''),verbose=False);z=time.time()
try:
    r=c.submit(input_image=handle_file('/tmp/t.jpg'),input_video=None,prompt='A woman in a street market talks to the camera with natural lip movement, blinking, hair moving in the wind.',duration=2.0,conditioning_strength=.85,enhance_prompt=False,use_video_audio=False,seed=1,randomize_seed=False,height=1024,width=576,input_audio=handle_file('/tmp/t.wav'),api_name='/generate_video').result(timeout=420);print('SYNC',round(time.time()-z),'s',repr(r)[:400])
    v=r[0].get('video') if isinstance(r[0],dict) else r[0]
    if v:shutil.copy(v,'/tmp/o/sync.mp4')
except Exception as e:print('SYNC erro',type(e).__name__,str(e)[:600])
