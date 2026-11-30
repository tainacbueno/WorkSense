"""Reproduz tabelas exploratórias da base de desenvolvimento do WorkSense.
Executar: python Scripts/reproduzir_tabelas.py --saida resultados_reproducao
Reutiliza indicadores de PLN arquivados (não reexecuta inferência dos modelos),
recalcula scores com notebooks e reextrai indicadores a partir do log Trello.
Não gera CAL/TST, não usa rótulos privados e não modifica entradas.
"""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / 'Logs'
TESTES = ROOT / 'Testes'
sys.path.insert(0, str(TESTES))
sys.path.insert(0, str(ROOT / 'Experimentos/decomposicao_scores'))
import teste_sensibilidade_linguistica as sl
import teste_sensibilidade_profissional as sp
from recalcular_correcao10 import notebook_scope, compute_scores
from decompor_scores import aggregate, CHAT, PROF

PERIODOS = sp.PERIODS
CONTROLE = {'referencia': ('2026-05-04', '2026-05-15'),
            'controle': ('2026-05-18', '2026-05-29'),
            'reanalise': ('2026-06-01', '2026-06-12')}
PERFIS = 'ABCD'


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compare_scores(rows, reference, day=False):
    def index(items):
        result = {(r['userId'], r['period'], r['date'] if day else ''): r for r in items}
        require(len(result) == len(items), 'Scores duplicados')
        return result
    a, b = index(rows), index(reference)
    require(a.keys() == b.keys(), 'Chaves dos scores divergentes')
    for k, r in a.items():
        for field in ('score', 'components', 'evidenceCoverage', 'warnings'):
            require(r[field] == b[k][field], f'Score divergente: {k} {field}')


def table(title, headers, rows, out):
    rows = [[str(x) for x in r] for r in rows]
    with (out / (title + '.csv')).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(headers)
        w.writerows(rows)
    return '\n'.join(['## ' + title.replace('_', ' '), '',
        '| ' + ' | '.join(headers) + ' |',
        '| ' + ' | '.join(['---'] * len(headers)) + ' |',
        *['| ' + ' | '.join(r) + ' |' for r in rows], ''])


def fmt(x, n=2):
    value = Decimal(str(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)
    if not value:
        value = abs(value)
    return f'{value:.{n}f}'.replace('.', ',')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', type=Path, required=True)
    args = parser.parse_args()
    out = args.saida.resolve()
    if out.exists():
        parser.error('Escolha uma pasta de saída que ainda não exista.')
    paths = {name: LOGS / (name + '.json') for name in (
        'indicadores_chat', 'chat_scores', 'indicadores_chat_controle',
        'chat_scores_controle', 'professional_period_scores',
        'indicadores_profissional_periodos', 'trello_log_simulado_4perfis',
        'mensagens_simuladas_4perfis_v2')}
    inputs = {k: load(p) for k, p in paths.items()}
    scorer = notebook_scope('calculosDeScore.ipynb', [2, 3])
    chat = compute_scores(inputs['indicadores_chat'], scorer, PERIODOS)
    ctrl = compute_scores(inputs['indicadores_chat_controle'], scorer, CONTROLE)
    compare_scores(chat, inputs['chat_scores'], day=True)
    compare_scores(ctrl, inputs['chat_scores_controle'], day=True)
    scope, metrics, events, stages = sp.compile_cells(
        ROOT / 'Scripts/extrairInfosLogTrello.ipynb',
        ROOT / 'Scripts/calculosDeScore.ipynb', paths['trello_log_simulado_4perfis'])
    require(metrics == inputs['indicadores_profissional_periodos'], 'Indicadores operacionais divergentes')
    prof = [{**r, 'period': p} for (p, _), r in sp.calculate(scope, metrics).items()]
    compare_scores(prof, inputs['professional_period_scores'])
    # Converter valores serializados para Decimal, sem artefatos de ponto flutuante.
    com = aggregate(json.loads(json.dumps(chat), parse_float=Decimal), 'comunicacional')
    op = aggregate(json.loads(json.dumps(prof), parse_float=Decimal), 'profissional')
    require(len(chat) == len(ctrl) == 120 and len(prof) == 8, 'Contagens inesperadas')
    msg = defaultdict(Counter)
    for m in inputs['mensagens_simuladas_4perfis_v2']:
        day = datetime.fromisoformat(m['createdAt']).date().isoformat()
        p = next(p for p, (a, b) in PERIODOS.items() if a <= day <= b)
        msg[m['userId'], p][day] += 1
    require(sum(sum(c.values()) for c in msg.values()) == 800, 'Contagem de mensagens inesperada')
    out.mkdir(parents=True, exist_ok=False)
    # Sensibilidade operacional: chamar a implementação existente, sem copiar fórmulas.
    csv_op = out / 'sensibilidade_profissional_completa.csv'
    cmd = [sys.executable, str(TESTES / 'teste_sensibilidade_profissional.py'),
           '--trello', str(paths['trello_log_simulado_4perfis']),
           '--extrator', str(ROOT / 'Scripts/extrairInfosLogTrello.ipynb'),
           '--scores-notebook', str(ROOT / 'Scripts/calculosDeScore.ipynb'),
           '--oficial', str(paths['professional_period_scores']), '--csv', str(csv_op)]
    subprocess.run(cmd, check=True, cwd=ROOT)
    principal = {'peso_prazo': 'Prazo 40%', 'peso_progressao': 'Progressão 25%',
                 'peso_qualidade': 'Qualidade 35%', 'limite_horas': '48 horas',
                 'peso_severidade': 'Severidade 20%', 'peso_retrabalho': 'Retrabalho 60%'}
    with csv_op.open(encoding='utf-8', newline='') as f:
        op_rows = list(csv.DictReader(f))
    op_sens = defaultdict(dict)
    for r in op_rows:
        k = (r['teste'], r['configuracao'])
        if principal.get(k[0]) == k[1]:
            continue
        op_sens[k][r['perfil']] = -Decimal(r['variacao'])
    require(len(op_sens) == 21 and all(set(v) == set(PERFIS) for v in op_sens.values()), 'Configurações operacionais incompletas')
    prepared = sl.prepare(inputs['indicadores_chat'], control=False)
    com_sens = {}
    for name, changes in sl.configs():
        rows, means, _ = sl.compute(prepared, **changes)
        if name == 'Atual':
            expected = {(r['userId'], r['date']): r['score'] for r in chat}
            require(expected == {(r['userId'], r['date']): r['score'] for r in rows}, 'Sensibilidade comunicacional não reproduziu scores')
        com_sens[name] = {p: -Decimal(str(v)) for p, v in sl.deltas(means, control=False).items()}
    require(len(com_sens) == 28, 'Configurações comunicacionais incompletas')
    with (out / 'sensibilidade_comunicacional_completa.csv').open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['Configuração', *PERFIS])
        w.writerows([[name, *[fmt(values[p], 4) for p in PERFIS]] for name, values in com_sens.items()])
    text = ['# Reprodução das tabelas da base de desenvolvimento', '',
            'Scores comunicacionais recalculados de indicadores PLN arquivados; indicadores e scores operacionais reextraídos do log simulado. Não reexecuta modelos de PLN nem gera novas bases.', '',
            'Queda = referência − comparação. Arredondamento de apresentação: half-up; médias dos scores diários registrados com duas casas. Limiar de 4/15 somente demonstrativo histórico; o operacional vigente é 7 e o comunicacional depende de CAL.', '']
    dist, decomp, controls, flags, amp = [], [], [], [], []
    ctrl_groups = defaultdict(list)
    for r in ctrl:
        ctrl_groups[r['userId'], r['period']].append(Decimal(str(r['score'])))
    for uid, p in sl.USER_NAMES.items():
        mid = next(k for k, v in sp.MEMBERS.items() if v == p)
        for period, label, key in [('baseline','Ref.','reference'), ('reanalise','Comp.','comparison')]:
            counts = msg[uid, period]
            require(len(counts) == (20 if period == 'baseline' else 10), 'Dias com mensagens divergentes')
            m = metrics[period][mid]['professionalMetrics']; d, q = m['deadline'], m['quality']
            dist.append([p, label, sum(counts.values()), len(counts), f'{min(counts.values())}--{max(counts.values())}',
                         d['deliveryEligibleCards'], d['deliveredCards'], d['lateCompletedCards'], d['overdueOpenCards'], q['reworkCards'], q['completedWithIncompleteChecklist']])
            c, o = com[uid][key], op[mid][key]
            decomp.append([p,label,*[fmt(c[k]) for k in (*CHAT,'score')],*[fmt(o[k]) for k in (*PROF,'score')]])
        a,b,c = (mean(ctrl_groups[uid, k]) for k in CONTROLE)
        controls.append([p,fmt(a,3),fmt(b,3),fmt(c,3),fmt(a-b),fmt(b-c)])
        qc,qo = -com[uid]['delta']['score'], -op[mid]['delta']['score']
        fc,fo = qc >= 4, qo >= 15
        state = 'Ambas' if fc and fo else 'Comunicacional' if fc else 'Operacional' if fo else 'Nenhuma'
        flags.append([p,fmt(qc),fmt(qo),state])
        cs,os = [r[p] for r in com_sens.values()], [r[p] for r in op_sens.values()]
        amp.append([p,fmt(min(cs)),fmt(qc),fmt(max(cs)),fmt(min(os)),fmt(qo),fmt(max(os))])
    comparisons = [['B','Escala proporcional','20%',f'{v}%',fmt(com_sens['Atual']['B']),fmt(com_sens[f'escala proporcional={v}%']['B'])] for v in (10,15,25,30)]
    comparisons.append(['D','Peso de Prazo','40%','20%',fmt(op_sens[('oficial','Atual (25/40/35;48h)')]['D']),fmt(op_sens[('peso_prazo','Prazo 20%')]['D'])])
    for title, headers, rows in [
        ('distribuicao_base',['Perfil','Período','Mensagens','Dias','Mensagens/dia','Elegíveis','Entregues','Entregues em atraso','Vencidos abertos','Retrabalho','Checklists incompletos'],dist),
        ('decomposicao_scores',['Perfil','Período','S','PL','Ext.','Lex.','Sent.','SC','PR','PZ','Q','SO'],decomp),
        ('controle_comunicacional',['Perfil','Ref.','Ctrl.','Comp.','q1','q2'],controls),
        ('sinalizacoes_demonstrativas_4_15',['Perfil','Queda SC','Queda SO','Sinalização'],flags),
        ('amplitudes_sensibilidade',['Perfil','SC mín.','SC princ.','SC máx.','SO mín.','SO princ.','SO máx.'],amp),
        ('comparacao_sensibilidade',['Perfil','Parâmetro','Valor princ.','Valor teste','Queda princ.','Queda teste'],comparisons)]:
        text.append(table(title, headers, rows, out))
    text.extend(['## Rastreabilidade', '', f'- Python: {sys.version.split()[0]}', f'- {len(chat)} scores comunicacionais; {len(prof)} operacionais; {len(events)} eventos normalizados.', '- 28 configurações comunicacionais e 21 operacionais distintas.', '- Scores oficiais e de controle conferidos integralmente contra os JSON arquivados.', ''])
    sources = list(paths.values()) + [ROOT/'Scripts/calculosDeScore.ipynb',ROOT/'Scripts/extrairInfosLogTrello.ipynb',ROOT/'Scripts/recalcular_correcao10.py',TESTES/'teste_sensibilidade_linguistica.py',TESTES/'teste_sensibilidade_profissional.py', ROOT/'Experimentos/decomposicao_scores/decompor_scores.py', Path(__file__).resolve()]
    text.extend(f'- `{p.relative_to(ROOT)}`: SHA-256 `{hashlib.sha256(p.read_bytes()).hexdigest()}`' for p in sources)
    (out / 'tabelas.md').write_text('\n'.join(text)+'\n', encoding='utf-8')
    print(f'Tabelas reproduzidas em {out}')


if __name__ == '__main__':
    main()
