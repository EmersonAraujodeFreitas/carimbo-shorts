"""Acha no acervo Fluent Emoji (Microsoft, MIT) os desenhos citados num texto. Instale: npm i --prefix ~/.cache/figuras @iconify-json/fluent-emoji-flat"""
import json,re,functools
from pathlib import Path
P=Path.home()/'.cache/figuras/node_modules/@iconify-json/fluent-emoji-flat'
@functools.lru_cache
def acervo():return json.loads((P/'icons.json').read_text())['icons'],json.loads((P/'chars.json').read_text())
RE=re.compile('(?:[\U0001F1E6-\U0001F1FF]{2}|[\u2190-\u2bff\u3030\u303d\u3297\u3299\u00a9\u00ae\U0001F000-\U0001FAFF][\ufe0f\U0001F3FB-\U0001F3FF]*(?:\u200d[\u2190-\u2bff\U0001F000-\U0001FAFF][\ufe0f\U0001F3FB-\U0001F3FF]*)*|[0-9#*]\ufe0f?\u20e3)')
def nome(e):
    ic,ch=acervo();c='-'.join(f'{ord(q):x}' for q in e)
    for k in(c,c.replace('-fe0f',''),re.sub('-1f3f[b-f]','',c).replace('-fe0f',''),c.split('-')[0]):
        if ch.get(k) in ic:return ch[k]
def figuras(t):
    ic,_=acervo();r={}
    for e in set(RE.findall(t)):
        n=nome(e)
        if n:r[e]=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 32 32" width="720" height="720">{ic[n]["body"]}</svg>'
    return r
