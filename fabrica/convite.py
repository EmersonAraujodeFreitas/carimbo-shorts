"""O convite do fim: pede a inscrição e diz o que vem depois. O site guarda o que foi prometido e produz primeiro."""
import os,random
def proximo(t,uni='',ja=()):
    'Devolve (fala, o que aparece na tela, promessa).'
    import jogo;ja=' | '.join(map(str,list(ja)[:12])).lower();u=uni.replace('tema-','').split('-')[0]
    def sorteia(xs):
        ys=[x for x in xs if x[1].lower() not in ja] or xs;return random.choice(ys)
    if t=='quiz':
        k,n=sorteia([(k,n) for k,n in jogo.NOMES.items() if k not in(u,'atual')]);return f'Se inscreve! O próximo quiz é: {n}.','Próximo quiz: '+n,{'tipo':t,'uni':k,'nome':'Quiz: '+n}
    if t=='corrida':
        k,n=sorteia([(k,v[3]) for k,v in jogo.IND.items() if k!=u.split('-')[0]]);return f'Se inscreve! Na próxima corrida: {n[0].lower()+n[1:]}.','Próxima: '+n,{'tipo':t,'uni':k+'-mundo','nome':'Corrida: '+n}
    tem=[(k,v[0]) for k,v in jogo.TEMAS.items() if k not in(u,'gerais','atual')]
    if t=='escolha':
        k,n=sorteia(tem);return f'Se inscreve! Os próximos dilemas são sobre: {n.lower()}.','Próximo tema: '+n,{'tipo':t,'uni':'tema-'+k,'nome':'Isso ou aquilo: '+n}
    if t in('short','video') and uni.startswith('tema-'):
        k,n=sorteia(tem);return f'Se inscreve! O próximo é sobre: {n.lower()}.','Próximo tema: '+n,{'tipo':t,'uni':'tema-'+k,'nome':'Curiosidade: '+n}
    return ('Se inscreve para não perder o próximo resumo.' if t=='dia' else 'Se inscreve para não perder o próximo.'),'Inscreva-se no canal',None
