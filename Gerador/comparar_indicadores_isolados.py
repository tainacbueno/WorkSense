"""Comparacao complementar prevista no artigo, executada apos a revelacao TST.
Nao altera arquivos congelados, limiares principais nem resultados oficiais.
Executar na raiz do WorkSense: python -B Gerador/comparar_indicadores_isolados.py
"""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

from avaliar_sinalizacoes import load, save, sha, number, drops, threshold_calibration, predict, wilson
from avaliar_sinalizacoes_v2 import truth_from_profiles, verified_prediction
from preparar_experimento_v2 import require, verify_freeze

ROOT = Path(__file__).resolve().parent.parent
CAL = ROOT / 'Gerador/calibracao/resultados'
TST = ROOT / 'Gerador/teste'
COM = TST / 'comunicacional/resultados'
PROF = TST / 'profissional/validado'


def components(rows, kind, counts=None):
    result = []
    for row in rows:
        c = row['components']
        if kind == 'pesos_iguais':
            value = (number(c['sentimentScore']) + number(c['linguisticInteractionScore'])) / 2
        elif kind == 'frequencia':
            value = counts[row['userId'], row['date']]
        elif kind == 'original':
            value = number(row['score'])
        else:
            value = number(c[kind])
        result.append({**row, 'score': str(value)})
    return result


def daily_counts(path, rows):
    counts = {}
    for uid, days in load(path)['basicLinguistic'].items():
        for day in days:
            key = uid, day['date']
            n = day['basicLinguistic']['messageCount']
            require(key not in counts and type(n) is int and 4 <= n <= 10, 'Contagem diaria invalida')
            counts[key] = n
    require(set(counts) == {(r['userId'], r['date']) for r in rows}, 'Dias de frequencia divergem dos scores')
    totals = Counter()
    for (uid, _), n in counts.items():
        totals[uid] += n
    require(len(totals) == 40 and all(n == 200 for n in totals.values()), 'Contagem total por perfil invalida')
    return counts


def metrics(pred, truth):
    require(set(pred) == set(truth), 'IDs divergentes')
    c = Counter(('T' if x['flag'] == truth[i]['altered'] else 'F') + ('P' if x['flag'] else 'N') for i, x in pred.items())
    m = {k: c[k] for k in ('TP', 'FN', 'FP', 'TN')}
    return {'matrix': m, 'sensitivity': wilson(m['TP'], m['TP'] + m['FN']),
            'specificity': wilson(m['TN'], m['TN'] + m['FP'])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--saida', type=Path, default=TST/'comparacao_indicadores')
    a = p.parse_args()
    require(not a.saida.exists(), 'Pasta de saida existente: preserve resultados anteriores')
    freeze_path = TST/'congelamento_integrado.json'
    freeze = verify_freeze(load(freeze_path))
    official_path = TST/'avaliacao_integrada.json'
    labels_path = TST/'rotulos_revelados.json'
    official = load(official_path)
    labels = load(labels_path)
    require(official['freeze_sha256'] == labels['freeze_sha256'] == sha(freeze_path), 'Congelamento divergente')
    require(official['labels_sha256'] == sha(labels_path), 'Rotulos divergentes')
    hashes = official['prediction_hashes']
    require(hashes == labels['prediction_hashes'], 'Hashes de predicao divergentes')
    truth = truth_from_profiles(labels['profiles'])
    paths = {'cal_scores': CAL/'chat_scores.json', 'cal_indicators': CAL/'indicadores_chat.json',
             'tst_scores': COM/'chat_scores.json', 'tst_indicators': COM/'indicadores_chat.json',
             'prof_scores': PROF/'professional_period_scores.json'}
    source = {k: sha(v) for k, v in paths.items()}
    for key in ('cal_scores', 'cal_indicators'):
        require(source[key] == freeze['files'][paths[key].relative_to(ROOT).as_posix()], 'Entrada CAL divergente')
    record = load(COM/'chat_scores_execucao.json')
    require(record['scores_sha256'] == source['tst_scores'] and record['indicators_sha256'] == source['tst_indicators'] and record['freeze_sha256'] == sha(freeze_path), 'Registro TST comunicacional divergente')
    integrity = load(PROF/'integridade.json')
    require(integrity['freeze_sha256'] == sha(freeze_path) and integrity['files']['professional_period_scores.json'] == source['prof_scores'], 'Registro operacional divergente')
    for dim, pred_path, key in [('comunicacional', COM/'pred_com.json', 'tst_scores'), ('profissional', PROF/'pred_prof.json', 'prof_scores')]:
        verified_prediction(pred_path, hashes[dim], dim, freeze_path)
        require(load(pred_path)['source_sha256'] == source[key], 'Scores oficiais divergentes das predicoes')
    cal, tst, prof = (load(paths[k]) for k in ('cal_scores','tst_scores','prof_scores'))
    cal_counts = daily_counts(paths['cal_indicators'], cal)
    tst_counts = daily_counts(paths['tst_indicators'], tst)
    results = []
    for dim, configs in [('comunicacional', [('Score original','original'), ('Pesos iguais','pesos_iguais'), ('Sentimento','sentimentScore'), ('Proximidade Linguistica','linguisticInteractionScore'), ('Frequencia diaria','frequencia')]),
                         ('profissional', [('Score original','original'), ('Progresso','workflowProgressionScore'), ('Prazo','deadlineScore'), ('Qualidade','qualityScore'), ('Pontualidade','deadlineOnTimeScore')])]:
        for name, kind in configs:
            if dim == 'comunicacional':
                cal_alt = components(cal, kind, cal_counts)
                alt = components(tst, kind, tst_counts)
                t = threshold_calibration(cal_alt)
                cal_flags = sum(x['flag'] for x in predict(cal_alt, dim, str(t)).values())
            else:
                alt = components(prof, kind)
                t = Decimal(freeze['thresholds'][dim])
                cal_flags = None
            if kind == 'original':
                require(t == Decimal(freeze['thresholds'][dim]), 'Limiar principal divergente')
            pred = predict(alt, dim, str(t))
            m = metrics(pred, truth[dim])
            if kind == 'original':
                require(m['matrix'] == official['dimensions'][dim]['matrix'], 'Matriz principal nao reproduzida')
                require(pred == load(COM/'pred_com.json' if dim == 'comunicacional' else PROF/'pred_prof.json')['predictions'], 'Predicoes principais nao reproduzidas')
            results.append({'dimension':dim, 'configuration':name, 'threshold':str(t),
                            'rule':freeze['rules'][dim], 'unit':'messages/day' if kind=='frequencia' else 'points',
                            'cal_flags':cal_flags, **m, 'predictions':pred})
    a.saida.mkdir(parents=True, exist_ok=False)
    save(a.saida/'comparacao.json', {'analysis':'complementary_after_label_disclosure',
         'freeze_sha256':sha(freeze_path), 'official_evaluation_sha256':sha(official_path),
         'labels_sha256':sha(labels_path), 'prediction_hashes':hashes, 'source_sha256':source,
         'script_sha256':sha(Path(__file__)),
         'notes': 'Pesos iguais: media exata dos componentes exportados, sem arredondamento adicional. Frequencia: queda unilateral da media diaria de mensagens. CAL por alternativa; profissional: 7 pontos para todas as alternativas, sem equivalencia de falsos positivos garantida.',
         'results':results})
    with (a.saida/'comparacao.csv').open('x', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['dimensao','configuracao','limiar','regra','unidade','VP','FN','FP','VN','sensibilidade','especificidade'])
        for r in results:
            m=r['matrix']; s=r['sensitivity']['estimate']; e=r['specificity']['estimate']
            w.writerow([r['dimension'],r['configuration'],r['threshold'],r['rule'],r['unit'],m['TP'],m['FN'],m['FP'],m['TN'],s,e])
            print(f"{r['dimension']:14} {r['configuration']:24} limiar={r['threshold']:8} VP={m['TP']:2} FN={m['FN']:2} FP={m['FP']:2} VN={m['TN']:2} sens={s:.0%} esp={e:.0%}")
    print('SHA256', sha(a.saida/'comparacao.json'))


if __name__ == '__main__':
    main()
