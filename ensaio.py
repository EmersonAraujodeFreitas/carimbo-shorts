import json
for f in('assunto.json','ficha.json','roteiro.json'):
    try:d=json.load(open('/tmp/p/'+f))
    except Exception:continue
    if f=='assunto.json':print('@@',d['tema'],d['angulo'][:200],'|',d['porque'],[p['fonte']+': '+p['titulo'][:60] for p in d['provas']])
    if f=='ficha.json':print('@@',d['pagina']['titulos'],[x['fato'] for x in d['espiao']['fatos']])
    if f=='roteiro.json':print('@@',[x['texto'] for x in d['falas']][:14])
