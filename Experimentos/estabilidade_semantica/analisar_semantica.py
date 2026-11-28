"""Conferência retrospectiva de semântica."""
import argparse
import hashlib
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

D = Decimal


def load(path):
    raw = Path(path).read_bytes()
    return json.loads(raw, parse_float=D), hashlib.sha256(raw).hexdigest()


def mean(values):
    return sum(values, D(0)) / len(values)


def component(value):
    return min(D(100), max(D(0), D(value) * 100))


def fmt(value):
    return f'{value:.4f}'


def analyze(scores, indicators, weight):
    if not 0 <= weight <= 1:
        raise ValueError('Peso fora de [0,1]')
    source = {}
    for user, rows in indicators['semanticShift'].items():
        for row in rows:
            key = (user, row['date'])
            if key in source:
                raise ValueError(f'Indicador duplicado: {key}')
            source[key] = row['semanticShift']
    seen, groups = set(), defaultdict(list)
    max_diff = D(0)
    for row in scores:
        key = (row['userId'], row['date'])
        if key in seen:
            raise ValueError(f'Score duplicado: {key}')
        seen.add(key)
        x = source[key]
        baseline = component(x['similarityToBaseline'])
        previous = x['similarityToPreviousDay']
        es = baseline if previous is None else D('.60') * baseline + D('.40') * component(previous)
        stored = D(row['components']['semanticScore'])
        diff = abs(es - stored)
        if diff > D('.005'):
            raise ValueError(f'Componente semântico divergente: {key}, {diff}')
        max_diff = max(max_diff, diff)
        if row['period'] not in ('baseline', 'reanalise'):
            raise ValueError(f'Período inesperado: {key}')
        groups[(key[0], row['period'])].append((stored, D(row['score'])))
    if seen != set(source):
        raise ValueError('Cobertura temporal dos scores e indicadores diferente')
    print(f'{len(seen)} scores; diferença máxima semântica antes do arredondamento: {max_diff}')
    print('Perfil | n_ref | n_comp | ES_ref | ES_comp | delta_ES | parcela_semantica | delta_SC_atual | delta_SC_recomposto')
    for user in sorted({u for u, _ in groups}):
        ref, comp = (groups[(user, period)] for period in ('baseline', 'reanalise'))
        sr, sc = (mean([r[0] for r in rows]) for rows in (ref, comp))
        delta_sem = sc - sr
        delta_score = mean([r[1] for r in comp]) - mean([r[1] for r in ref])
        vals = [sr, sc, delta_sem, weight * delta_sem, delta_score, (1-weight)*delta_score + weight*delta_sem]
        print(' | '.join([user, str(len(ref)), str(len(comp)), *map(fmt, vals)]))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scores', default='Logs/chat_scores.json')
    p.add_argument('--indicadores', default='Logs/indicadores_chat.json')
    p.add_argument('--peso-semantica', type=D, default=D('.25'), help='Hipótese de recomposição; não comprova o peso histórico.')
    args = p.parse_args()
    scores, sh = load(args.scores)
    indicators, ih = load(args.indicadores)
    print('SHA256 scores:', sh)
    print('SHA256 indicadores:', ih)
    print('Peso semântico hipotético:', args.peso_semantica)
    analyze(scores, indicators, args.peso_semantica)
