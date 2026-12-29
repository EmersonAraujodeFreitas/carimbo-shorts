"""Formato e duração escolhidos no site. MEDIDA: "deitado-180" ou "pe-60" (segundos). Vazio: o padrão de cada tipo."""
import os,re
def _m():
    if os.environ.get('DESENHO')=='sim':return None
    m=re.fullmatch(r'(deitado|pe)-(\d{2,3})',os.environ.get('MEDIDA','').strip());return (m[1]=='deitado',max(30,min(720 if m[1]=='deitado' or int(m[2])!=180 else 170,int(m[2])))) if m else None
def _padrao():
    t=os.environ.get('TIPO','short');l=os.environ.get('LONGA')=='sim'
    return (True,150) if t=='video' or l and t in('dia','novela') else (True,720) if l and t=='quiz' else (False,45 if t in('quiz','corrida','escolha') else 55)
def escolheu():return _m() is not None
def deitado():return (_m() or _padrao())[0]
def segundos():return (_m() or _padrao())[1]
