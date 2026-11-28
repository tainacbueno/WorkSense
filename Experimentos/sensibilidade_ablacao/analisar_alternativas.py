"""Sensibilidade dos pesos e ablação."""
import argparse, hashlib, json, sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ('baseline','reanalise')
C = ('composto','pesos_iguais','sentimento','linguistica','mensagens')
F = ('composto','progresso','prazo','qualidade','pontualidade')
PROFESSIONAL_THRESHOLD = D('7')

def require(ok,msg):
    if not ok: raise ValueError(msg)

def load(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f: json.dump(data,f,ensure_ascii=False,indent=2,allow_nan=False)
def num(v):
    require(not isinstance(v,bool) and v is not None,'Valor ausente/inválido')
    x=D(str(v)); require(x.is_finite() and x>=0,'Valor fora da faixa'); return x

def aggregate(dim,scores,ind):
    from avaliar_sinalizacoes import drops
    from score_funcoes_originais import (calculate_chat_score,calculate_professional_score,calculate_sentiment_score,calculate_linguistic_interaction_score,round_score)
    main=drops(scores,dim); groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    if dim=='comunicacional':
        def daily(name):
            out={(u,r['date']):r for u,rs in ind[name].items() for r in rs}
            require(len(out)==sum(map(len,ind[name].values())),f'Duplicata {name}');return out
        basic,sent,sem=map(daily,('basicLinguistic','sentimentAnalysis','semanticShift'))
        lex={(u,d):r for u,rs in ind['lexicalDiversityByPeriod'].items() for r in rs for d in r['dates']}
        require(len(lex)==sum(len(r['dates']) for rs in ind['lexicalDiversityByPeriod'].values() for r in rs),'Blocos sobrepostos')
        keys={(r['userId'],r['date']) for r in scores};require(all(set(m)==keys for m in (basic,sent,sem,lex)),'Dias/IDs divergentes')
        for r in scores:
            u,d,p=r['userId'],r['date'],r['period'];k=(u,d)
            b,s,m,l=({**basic[k],'userId':u},{**sent[k],'userId':u},{**sem[k],'userId':u},lex[k]); expected=calculate_chat_score(b,s,m,l).to_dict()
            require(all(expected[z]==r[z] for z in ('score','components','evidenceCoverage')),f'Score original divergente {k}')
            s0,_,_=calculate_sentiment_score(s['sentimentAnalysis']);l0,_,_,_=calculate_linguistic_interaction_score(b['basicLinguistic'],l)
            require(s0 is not None and l0 is not None,'Componente ausente')
            vals={'composto':r['score'],'pesos_iguais':round_score((s0+l0)/2),'sentimento':round_score(s0),'linguistica':round_score(l0),'mensagens':b['basicLinguistic']['messageCount']}
            require(type(vals['mensagens']) is int and vals['mensagens']>0,'Contagem inválida')
            for name,v in vals.items():groups[u][p][name].append(num(v))
    else:
        require(set(ind)==set(P) and all(set(ind[p])==set(main) for p in P),'Períodos/IDs divergentes')
        for r in scores:
            u,p=r['userId'],r['period']; b=ind[p][u]; expected=calculate_professional_score({'userId':u,**b}).to_dict()
            require(all(expected[z]==r[z] for z in ('score','components','evidenceCoverage')),f'Score original divergente {u}/{p}')
            x=r['components'];d=b['professionalMetrics']['deadline']; require(d['onTimeRate'] is not None,'Pontualidade ausente')
            vals={'composto':r['score'],'progresso':x['workflowProgressionScore'],'prazo':x['deadlineScore'],'qualidade':x['qualityScore'],'pontualidade':num(d['onTimeRate'])*100}
            for name,v in vals.items():groups[u][p][name].append(num(v))
    result={}
    for u,p in sorted(groups.items()):
        result[u]={}
        for name in (C if dim=='comunicacional' else F):
            a,b=(p[k][name] for k in P);x,y=sum(a)/len(a),sum(b)/len(b)
            result[u][name]={'reference':str(x),'comparison':str(y),'drop':str(x-y)}
        require(result[u]['composto']==main[u],'Agregação principal divergente')
    return result

def threshold(values):
    require(len(values)==40,'Calibração exige 40 perfis estáveis');return max(D(0),sorted(values,reverse=True)[1])

def calibrate(dim,rows):
    require(dim=='comunicacional','Calibração exclusiva da dimensão comunicacional')
    require(set(rows)=={f'CAL{i:03}' for i in range(1,41)},'IDs CAL inválidos')
    return {n:str(threshold([D(r[n]['drop']) for r in rows.values()])) for n in C}

def predictions(dim,rows,thresholds=None):
    require(set(rows)=={f'TST{i:03}' for i in range(1,41)},'IDs TST inválidos')
    require(dim in ('comunicacional','profissional'),'Dimensão inválida')
    names=C if dim=='comunicacional' else F
    if dim=='comunicacional':
        require(thresholds is not None and set(thresholds)==set(names),'Limiares incompletos')
        rule='>'
    else:
        require(thresholds is None,'A dimensão profissional usa limiar fixo, sem calibração auxiliar')
        thresholds={n:PROFESSIONAL_THRESHOLD for n in names}
        rule='>='
    def one(r,t):
        d=D(r['drop']);t=num(t);return {**r,'threshold':str(t),'rule':rule,'margin':str(d-t),'flag':d>t if rule=='>' else d>=t}
    return {n:{u:one(r[n],thresholds[n]) for u,r in rows.items()} for n in names}

def evaluate(dim,pred,labels):
    from avaliar_sinalizacoes import wilson
    from collections import Counter
    profiles=labels['profiles'];require(set(profiles)=={f'TST{i:03}' for i in range(1,41)} and Counter(v['group'] for v in profiles.values())==Counter({g:10 for g in 'ABCD'}),'Rótulos inválidos')
    truth={u:v['group'] in ('BD' if dim=='comunicacional' else 'CD') for u,v in profiles.items()};result={}
    require(set(pred)==set(C if dim=='comunicacional' else F),'Alternativas divergentes')
    for n,rows in pred.items():
        require(set(rows)==set(truth),'IDs divergentes')
        if dim=='profissional':
            require(all(D(r['threshold'])==PROFESSIONAL_THRESHOLD and r['rule']=='>=' and r['flag']==(D(r['drop'])>=PROFESSIONAL_THRESHOLD) for r in rows.values()),'Predições profissionais incompatíveis com limiar fixo')
        c=Counter(('T' if r['flag']==truth[u] else 'F')+('P' if r['flag'] else 'N') for u,r in rows.items())
        result[n]={'matrix':{k:c[k] for k in ('TP','FN','FP','TN')},'sensitivity':wilson(c['TP'],20),'specificity':wilson(c['TN'],20)}
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--modulos',type=Path,default=ROOT/'Gerador');sub=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('resumir','calibrar','predizer','avaliar'):
        a=sub.add_parser(cmd);a.add_argument('--dimensao',choices=['comunicacional','profissional'],required=True);a.add_argument('--saida',type=Path,required=True)
        if cmd in ('resumir','calibrar','predizer'):a.add_argument('--scores',type=Path,required=True);a.add_argument('--indicadores',type=Path,required=True)
        if cmd=='calibrar':a.add_argument('--confirmar-base-estavel-congelada',action='store_true')
        if cmd=='predizer':a.add_argument('--limiares',type=Path);a.add_argument('--sha-limiares')
        if cmd=='avaliar':a.add_argument('--predicoes',type=Path,required=True);a.add_argument('--sha-predicoes',required=True);a.add_argument('--rotulos',type=Path,required=True)
    a=p.parse_args();sys.path.insert(0,str(a.modulos.resolve()));d=a.dimensao
    if a.cmd=='calibrar':require(d=='comunicacional','Calibração exclusiva da dimensão comunicacional')
    if a.cmd=='predizer':
        if d=='comunicacional':require(a.limiares is not None and a.sha_limiares,'Informe --limiares e --sha-limiares')
        else:require(a.limiares is None and a.sha_limiares is None,'Predição profissional dispensa arquivo de limiares')
    if a.cmd=='avaliar':
        require(sha(a.predicoes)==a.sha_predicoes,'Hash das predições divergente');r=load(a.predicoes);require(r['dimension']==d,'Dimensão divergente');out={'dimension':d,'prediction_sha256':sha(a.predicoes),'labels_sha256':sha(a.rotulos),'results':evaluate(d,r['predictions'],load(a.rotulos))}
    else:
        rows=aggregate(d,load(a.scores),load(a.indicadores));out={'dimension':d,'scores_sha256':sha(a.scores),'indicators_sha256':sha(a.indicadores),'script_sha256':sha(Path(__file__)),'modules_sha256':{n:sha(a.modulos/n) for n in ('score_funcoes_originais.py','avaliar_sinalizacoes.py')}}
        if a.cmd=='resumir':out['profiles']=rows
        elif a.cmd=='calibrar':
            require(a.confirmar_base_estavel_congelada,'Exige confirmação de base estável e método congelado');out.update({'n':40,'k':2,'rule':'>','thresholds':calibrate(d,rows)})
        elif d=='profissional':
            out.update({'threshold_mode':'fixed','threshold':str(PROFESSIONAL_THRESHOLD),'rule':'>=','predictions':predictions(d,rows)})
        else:
            require(sha(a.limiares)==a.sha_limiares,'Hash dos limiares divergente');t=load(a.limiares);require(t['dimension']==d and t['n']==40 and t['k']==2 and t['rule']=='>' and t['script_sha256']==out['script_sha256'] and t['modules_sha256']==out['modules_sha256'],'Calibração incompatível');out.update({'threshold_sha256':sha(a.limiares),'predictions':predictions(d,rows,t['thresholds'])})
    save(a.saida,out);print(f'{a.cmd}: {d}; SHA256 {sha(a.saida)}')
if __name__=='__main__':main()
