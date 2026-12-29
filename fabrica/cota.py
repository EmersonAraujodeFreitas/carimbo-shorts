"""Pergunta minúscula à Cloudflare, só para saber se a cota grátis das imagens está liberada. Gasta quase nada."""
import os,json,urllib.request,urllib.error
lim=lambda k:os.environ.get(k,'').strip().strip('"\'')
c,t='',''
try:
    with urllib.request.urlopen(urllib.request.Request('https://api.cloudflare.com/client/v4/accounts/'+lim('CONTA')+'/ai/run/@cf/baai/bge-m3',data=json.dumps({'text':['oi']}).encode(),headers={'Authorization':'Bearer '+lim('CF'),'Content-Type':'application/json'}),timeout=30) as r:c=str(r.status)
except urllib.error.HTTPError as e:c=str(e.code);t=e.read(600).decode('utf-8','replace')
except Exception as e:t=type(e).__name__
open('/tmp/ia.cod','w').write(c);open('/tmp/ia.json','w').write(t)
