"""Decomposição descritiva dos scores armazenados, sem recalcular o modelo."""
import argparse
from collections import defaultdict
from decimal import Decimal as D
import hashlib
import json
from pathlib import Path

P = ('baseline', 'reanalise')
CHAT = {'sentimentScore': 'Sentimento', 'linguisticInteractionScore': 'Interação linguística', 'messageLengthPatternScore': 'Extensão', 'lexicalDiversityMattrPatternScore': 'Diversidade lexical', 'sentencePatternScore': 'Sentenças'}
PROF = {'workflowProgressionScore': 'Progresso', 'deadlineScore': 'Prazo', 'qualityScore': 'Qualidade'}
CW = dict(zip(CHAT, (D(8)/15, D(7)/15)))
LW = dict(zip(list(CHAT)[2:], map(D, ('0.35','0.45','0.20'))))
PW = dict(zip(PROF, map(D, ('0.25','0.40','0.35'))))


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'), parse_float=D)


def num(x):
    if x is None or isinstance(x, bool):
        raise ValueError('Componente indisponível: decomposição com pesos fixos não aplicável.')
    x = D(x)
    if not x.is_finite() or not 0 <= x <= 100:
        raise ValueError('Score fora da escala esperada.')
    return x


def avg(xs):
    return sum(xs, D(0))/len(xs)


def aggregate(scores, dim):
    keys = CHAT if dim == 'comunicacional' else PROF
    w = CW if dim == 'comunicacional' else PW
    grouped = defaultdict(lambda: defaultdict(list)); seen = set()
    for r in scores:
        u,p = r['userId'],r['period']
        if p not in P: raise ValueError(f'Período inesperado: {p}')
        k=(u,p,r['date'] if dim == 'comunicacional' else '')
        if k in seen: raise ValueError(f'Registro duplicado: {k}')
        seen.add(k)
        v = {k:num(r['components'][k]) for k in keys}
        v['score']=num(r['score'])
        if abs(v['score']-sum(v[k]*x for k,x in w.items())) > D('0.010000001'):
            raise ValueError(f'Composição incompatível com os pesos: {u}/{p}')
        if dim=='comunicacional' and abs(v['linguisticInteractionScore']-sum(v[k]*x for k,x in LW.items())) > D('0.010000001'):
            raise ValueError(f'Parcelas linguísticas incompatíveis: {u}/{p}')
        grouped[u][p].append(v)
    if not grouped: raise ValueError('Sem scores.')
    result={}
    for u,g in sorted(grouped.items()):
        if set(g)!=set(P): raise ValueError(f'Períodos incompletos: {u}')
        if dim=='profissional' and any(len(g[p])!=1 for p in P): raise ValueError(f'Esperado um score por período: {u}')
        a,b=({k:avg([v[k] for v in g[p]]) for k in (*keys,'score')} for p in P)
        delta={k:b[k]-a[k] for k in a}
        contrib={k:delta[k]*x for k,x in w.items()}
        r={'reference':a,'comparison':b,'n':[len(g[p]) for p in P], 'delta':delta,'contributions':contrib,'residual':delta['score']-sum(contrib.values())}
        if dim=='comunicacional':
            l={k:delta[k]*x*CW['linguisticInteractionScore'] for k,x in LW.items()}
            r.update(linguistic_contributions=l,linguistic_residual=contrib['linguisticInteractionScore']-sum(l.values()))
        result[u]=r
    return result


def fmt(x, digits=4):
    return '—' if x is None else f'{x:.{digits}f}'.replace('.',',')


def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])


def report(dim, rows, indicators=None):
    keys=CHAT if dim=='comunicacional' else PROF
    weights=CW if dim=='comunicacional' else PW
    lines=[f'## Dimensão {dim}', '',table(['Perfil (ID)','Período','N',*keys.values(),'Score'],[[u,label,r['n'][i],*[fmt(r[p][k]) for k in keys],fmt(r[p]['score'])] for u,r in rows.items() for i,(p,label) in enumerate(zip(('reference','comparison'),('Referência','Comparação')))]),'', '### Contribuições ponderadas à variação (comparação − referência)','',table(['Perfil (ID)',*[keys[k] for k in weights],'Delta score','Resíduo'],[[u,*[fmt(r['contributions'][k],6) for k in weights],fmt(r['delta']['score'],6),fmt(r['residual'],6)] for u,r in rows.items()]),'']
    if dim=='comunicacional':
        lines+=['### Contribuições das parcelas linguísticas ao score comunicacional','',table(['Perfil (ID)',*[keys[k] for k in LW],'Resíduo linguístico'],[[u,*[fmt(r['linguistic_contributions'][k],6) for k in LW],fmt(r['linguistic_residual'],6)] for u,r in rows.items()]),'']
    else:
        if set(indicators)!=set(P) or any(set(indicators[p])!=set(rows) for p in P): raise ValueError('IDs/períodos dos indicadores profissionais não correspondem aos scores.')
        ev=[]
        for u in rows:
            for p,label in zip(P,('Referência','Comparação')):
                m=indicators[p][u]['professionalMetrics']; d=m['deadline']; q=m['quality']
                # Conferir se os indicadores fornecidos reproduzem os componentes armazenados.
                severity = D(100) if d['lateCards']==0 else max(D(0), min(D(100), (1-D(d['avgLateHours'])/48)*100))
                expected = {
                    'workflowProgressionScore': D(m['workflowProgression']['workflowProgressionRate'])*100,
                    'deadlineScore': D('0.4')*D(d['deliveryRate'])*100+D('0.4')*D(d['onTimeRate'])*100+D('0.2')*severity,
                    'qualityScore': (D('0.6')*(1-D(q['reworkRate']))+D('0.4')*(1-D(q['checklistIssueRate'])))*100,
                }
                observed=rows[u]['reference' if p=='baseline' else 'comparison']
                if any(abs(v-observed[k]) > D('0.005000001') for k,v in expected.items()):
                    raise ValueError(f'Indicadores profissionais incompatíveis com scores: {u}/{p}')
                ev.append([u,label,d['deliveryEligibleCards'],d['deliveredCards'],d['onTimeCards'],d['lateCompletedCards'],d['overdueOpenCards'],fmt(d['avgLateHours'],2),q['qualityObservedCards'],q['reworkCards'],q['reopenedCards'],q['backwardWorkflowCards'],q['completedWithChecklist'],q['completedWithIncompleteChecklist']])
        lines+=['### Ocorrências operacionais por período','',table(['Perfil (ID)','Período','Elegíveis','Entregues','No prazo','Entregues em atraso','Vencidos abertos','Atraso médio (h)','Avaliáveis qualidade','Retrabalho','Reabertos','Retorno de etapa','Concluídos c/checklist','Checklist incompleto'],ev),'','Os denominadores de prazo e qualidade podem diferir. Reabertura e retorno de etapa podem ocorrer no mesmo cartão, portanto não devem ser somados como cartões distintos. A ausência de atraso médio é representada por —.','']
    return '\n'.join(lines)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--chat',type=Path); p.add_argument('--profissional',type=Path);p.add_argument('--indicadores-profissionais',type=Path);p.add_argument('--saida',type=Path,required=True)
    a=p.parse_args()
    if not a.chat and not a.profissional: p.error('Informe --chat e/ou --profissional.')
    if bool(a.profissional)!=bool(a.indicadores_profissionais):p.error('Informe scores e indicadores profissionais juntos.')
    paths=[x for x in (a.chat,a.profissional,a.indicadores_profissionais) if x]
    if a.saida.resolve() in [x.resolve() for x in paths]:p.error('Saída não pode sobrescrever entrada.')
    text=['# Decomposição dos scores','', 'Médias aritméticas dos scores diários armazenados (comunicação) e scores únicos por janela (profissional). Os pesos são os da composição principal. A decomposição utiliza os valores arredondados já registrados, não os valores intermediários de precisão integral; os resíduos são explicitados. A análise exige todos os componentes calculáveis; não substitui ausências por zero. N indica quantidade de scores, não unidades amostrais independentes.','', '## Rastreabilidade','']
    text += [f'- `{path.name}`: SHA256 `{hashlib.sha256(path.read_bytes()).hexdigest()}`' for path in paths]
    if a.chat:text+=['', report('comunicacional',aggregate(load(a.chat),'comunicacional'))]
    if a.profissional:text+=['',report('profissional',aggregate(load(a.profissional),'profissional'),load(a.indicadores_profissionais))]
    a.saida.parent.mkdir(parents=True,exist_ok=True);a.saida.write_bytes(('\n'.join(text)+'\n').encode('utf-8'));print(f'Relatório: {a.saida}')

if __name__=='__main__':main()
