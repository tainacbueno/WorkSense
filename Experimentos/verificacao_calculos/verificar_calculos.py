"""Segunda implementação matemática: não importa módulos do WorkSense.
Escopo: indicadores agregados -> componentes principais -> scores, não PLN/extração.
"""
import argparse, json, hashlib, math
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_EVEN


def read(p): return json.loads(p.read_text(encoding='utf-8'), parse_float=D)
def num(x): return D(str(x)) if x is not None else None
def sat(x): return max(D(0), min(D(100), x))
def pct(x): return None if x is None else sat(100*num(x))
def inverse(x): return None if x is None else sat(100*(1-num(x)))
def mix(*terms):
    present=[(num(v), D(w)) for v,w in terms if v is not None]
    return sum(v*w for v,w in present)/sum(w for _,w in present) if present else None

def near(x,center,minimum,mad=0):
    if x is None or center is None: return None
    center=num(center); scale=max(D(minimum), abs(center)/5, D('1.4826')*num(mad or 0))
    return sat(100-100*abs(num(x)-center)/(3*scale))

def chat(b,s,l):
    r=b.get('baselineReference',{}); rw=r.get('avgWordsPerMessage',{}); rs=r.get('avgSentencesPerMessage',{})
    w=near(b.get('avgWordsPerMessage'),rw.get('median'),'2',rw.get('mad'))
    t=near(b.get('avgSentencesPerMessage'),rs.get('median'),'.25',rs.get('mad'))
    m=near(l.get('lexicalDiversityMattr'),l.get('baselineLexicalDiversityMattr'),'.08')
    p,n=s.get('avgPositiveScore'),s.get('avgNegativeScore')
    v=sat(50+50*(num(p)-num(n))) if p is not None and n is not None else None
    il=mix((w,35),(m,45),(t,20))
    return {'sentimentScore':v,'linguisticInteractionScore':il,'messageLengthPatternScore':w,'lexicalDiversityMattrPatternScore':m,'sentencePatternScore':t,'score':mix((v,8),(il,7))}

def professional(m):
    p=m['workflowProgression']; d=m['deadline']; q=m['quality']
    pr=pct(p.get('workflowProgressionRate'))
    e=o=a=None
    if d.get('deliveryEligibleCards'):
        e=pct(d.get('deliveryRate'));o=pct(d.get('onTimeRate'))
        a=D(100) if d.get('lateCards')==0 else (None if d.get('avgLateHours') is None else sat(100*(1-num(d['avgLateHours'])/48)))
    prazo=mix((e,40),(o,40),(a,20))
    re=inverse(q.get('reworkRate'));ch=inverse(q.get('checklistIssueRate'));quality=mix((re,60),(ch,40))
    return {'workflowProgressionScore':pr,'deliveryScore':e,'deadlineOnTimeScore':o,'deadlineLateSeverityScore':a,'deadlineScore':prazo,'reworkScore':re,'checklistScore':ch,'qualityScore':quality,'score':mix((pr,25),(prazo,40),(quality,35))}

def rows_chat(data):
    def daily(k):
        result={}
        for u,rows in data[k].items():
            for row in rows:
                key=(u,row['date'])
                if key in result: raise ValueError(f'Duplicado: {k} {key}')
                result[key]=row[k]
        return result
    b=daily('basicLinguistic'); s=daily('sentimentAnalysis'); l={}
    for u,rows in data['lexicalDiversityByPeriod'].items():
        for row in rows:
            for day in row['dates']:
                if (u,day) in l: raise ValueError('MATTR sobreposta')
                l[u,day]=row
    if set(b)!=set(s) or set(b)!=set(l): raise ValueError('Chaves divergentes entre indicadores')
    return {k:chat(b[k],s[k],l[k]) for k in b}, (b,s,l)

def rows_prof(data): return {(u,p):professional(row['professionalMetrics']) for p,users in data.items() for u,row in users.items()}

def rounded(v): return None if v is None else v.quantize(D('.01'),rounding=ROUND_HALF_EVEN)
def compare(ind,ref,kind):
    data=read(ind); r=read(ref)
    calculated, detail=rows_chat(data) if kind=='chat' else (rows_prof(data),None)
    targets={(row['userId'],row['date' if kind=='chat' else 'period']):row for row in r}
    if not calculated or len(targets)!=len(r) or set(targets)!=set(calculated):raise ValueError('Referência vazia, duplicada ou chaves divergentes')
    comparisons=[]
    for key,vals in sorted(calculated.items()):
        for name,v in vals.items():
            expected=num(targets[key]['score'] if name=='score' else targets[key]['components'][name]); observed=rounded(v)
            diff=abs(observed-expected) if observed is not None and expected is not None else (D(0) if observed==expected else None)
            comparisons.append({'userId':key[0],'date_or_period':key[1],'field':name,'independent_unrounded':str(v) if v is not None else None,'independent':str(observed) if observed is not None else None,'original':str(expected) if expected is not None else None,'difference':str(diff) if diff is not None else None,'within_cent':diff is not None and diff<=D('.01')})
    differences=[D(x['difference']) for x in comparisons if x['difference'] is not None]; failed=[x for x in comparisons if not x['within_cent']]
    example=None
    if kind=='chat':
        key=next((k for k in sorted(calculated) if k==('user-002','2026-05-04')),sorted(calculated)[0]); b,s,l=detail
        example={'key':key,'linguistic':b[key],'sentiment':s[key],'lexical':l[key],'calculated':calculated[key],'original':targets[key]}
    return {'kind':kind,'inputs':{'indicators_sha256':hashlib.sha256(ind.read_bytes()).hexdigest(),'reference_sha256':hashlib.sha256(ref.read_bytes()).hexdigest()},'units':len(calculated),'comparisons':len(comparisons),'exact':sum(x['difference'] is not None and D(x['difference'])==0 for x in comparisons),'max_difference':str(max(differences,default=D(0))),'outside_tolerance':len(failed),'passed':not failed,'example':example,'rows':comparisons}

def selftest():
    # Casos construídos, verificáveis por aritmética simples, sem resultados originais.
    b={'avgWordsPerMessage':16,'avgSentencesPerMessage':1,'baselineReference':{'avgWordsPerMessage':{'median':10,'mad':0},'avgSentencesPerMessage':{'median':1,'mad':0}}}
    s={'avgPositiveScore':'.2','avgNegativeScore':'.4'};l={'lexicalDiversityMattr':'.8','baselineLexicalDiversityMattr':'.8'}
    x=chat(b,s,l); assert x['messageLengthPatternScore']==0 and x['linguisticInteractionScore']==65 and x['sentimentScore']==40 and rounded(x['score'])==D('51.67')
    m={'workflowProgression':{'workflowProgressionRate':1},'deadline':{'deliveryEligibleCards':4,'deliveryRate':'.75','onTimeRate':'.5','lateCards':2,'avgLateHours':24},'quality':{'reworkRate':'.25','checklistIssueRate':0}}
    x=professional(m);assert x['deadlineScore']==60 and x['qualityScore']==85 and x['score']==D('78.75')
    assert mix((None,35),(D(80),45),(None,20))==80 and mix((None,8),(None,7)) is None
    assert near(10,10,'2',0)==100 and near(4,10,'2',0)==0
    assert professional({'workflowProgression':{},'deadline':{},'quality':{}})['score'] is None
    return 5

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--tipo',choices=['chat','profissional'],required=True);p.add_argument('--indicadores',type=Path,required=True);p.add_argument('--referencia',type=Path,required=True);p.add_argument('--saida',type=Path,required=True);a=p.parse_args()
    if a.saida.exists():raise SystemExit('Saída já existe; escolha outro arquivo.')
    n=selftest();out=compare(a.indicadores,a.referencia,a.tipo);out['manual_cases_groups']=n
    a.saida.parent.mkdir(parents=True,exist_ok=True);a.saida.write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str)+'\n',encoding='utf-8')
    print(f"{out['units']} unidades; {out['comparisons']} comparações; {out['exact']} exatas; diferença máxima {out['max_difference']}; fora da tolerância {out['outside_tolerance']}")
    if not out['passed']:raise SystemExit(1)
if __name__=='__main__':main()
