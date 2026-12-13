"""Reproduz as análises DEV sem alterar os dados e os notebooks de origem."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
LOGS = ROOT / 'Logs'
sys.path.insert(0, str(ROOT / 'Scripts'))
sys.path.insert(0, str(ROOT / 'Testes'))


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, data):
    with path.open('x', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def run(script, *args, registro):
    command = [sys.executable, '-B', str(ROOT / script), *map(str, args)]
    print(f'Executando {script}...', flush=True)
    with registro.open('x', encoding='utf-8') as f:
        subprocess.run(command, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT,
                       check=True, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    print(f'OK | {registro.name}', flush=True)


def compare(name, actual, expected, report):
    equal = actual == expected
    report[name] = {'conteudo_igual': equal}
    if isinstance(actual, list) and isinstance(expected, list) and actual and isinstance(actual[0], dict) and 'score' in actual[0]:
        keys = lambda row: (row['userId'], row['period'], row['date'])
        a, b = {keys(row): row for row in actual}, {keys(row): row for row in expected}
        if len(a) == len(actual) and len(b) == len(expected) and a.keys() == b.keys():
            report[name].update(quantidade=len(a),
                scores_finais_diferentes=sum(a[k]['score'] != b[k]['score'] for k in a),
                componentes_diferentes=sum(a[k]['components'] != b[k]['components'] for k in a),
                maior_diferenca_score=max((abs(a[k]['score'] - b[k]['score']) for k in a if a[k]['score'] is not None and b[k]['score'] is not None), default=0))
    print(f'{name}: {"IGUAL" if equal else "DIVERGENTE"}', flush=True)
    return equal


def tabelas(out):
    from reproduzir_tabelas import compare_scores
    from teste_sensibilidade_profissional import compile_cells, calculate

    run('Scripts/reproduzir_tabelas.py', '--saida', out / 'tabelas',
        registro=out / 'execucao_tabelas.txt')
    scope, metrics, events, stages = compile_cells(
        ROOT / 'Scripts/extrairInfosLogTrello.ipynb',
        ROOT / 'Scripts/calculosDeScore.ipynb', LOGS / 'trello_log_simulado_4perfis.json')
    prof = [{**r, 'period': p} for (p, _), r in calculate(scope, metrics).items()]
    report = {}
    compare('trello_events_normalizados.json', events, load(LOGS / 'trello_events_normalizados.json'), report)
    compare('indicadores_profissional_periodos.json', metrics, load(LOGS / 'indicadores_profissional_periodos.json'), report)
    compare_scores(prof, load(LOGS / 'professional_period_scores.json'))
    report['professional_period_scores'] = {'score_componentes_cobertura_avisos_iguais': True, 'quantidade': len(prof)}
    save(out / 'trello_events_normalizados.json', events)
    save(out / 'indicadores_profissional_periodos.json', metrics)
    save(out / 'professional_period_scores_recalculados.json', prof)
    save(out / 'conferencia_profissional.json', report)
    if not all(v.get('conteudo_igual', True) for v in report.values()):
        raise ValueError('Divergência na extração profissional. Consulte conferencia_profissional.json.')
    print(f'Extração profissional: {len(events)} eventos; {len(prof)} scores conferidos.', flush=True)
    run('Experimentos/decomposicao_scores/decompor_scores.py',
        '--chat', LOGS / 'chat_scores.json', '--profissional', LOGS / 'professional_period_scores.json',
        '--indicadores-profissionais', LOGS / 'indicadores_profissional_periodos.json',
        '--saida', out / 'decomposicao.md', registro=out / 'execucao_decomposicao.txt')
    run('Experimentos/estabilidade_semantica/analisar_semantica.py',
        '--scores', LOGS / 'chat_scores.json', '--indicadores', LOGS / 'indicadores_chat.json',
        '--peso-semantica', '0.25', registro=out / 'semantica.txt')
    run('Testes/teste_sinalizacoes_worksense.py', '--prof-sens', out / 'tabelas/sensibilidade_profissional_completa.csv',
        '--limiar-chat', '4', '--limiar-prof', '15', '--saida', out / 'sinalizacoes',
        registro=out / 'execucao_sinalizacoes.txt')
    print('DEV: tabelas, controle, decomposição, semântica diagnóstica e sinalizações exploratórias concluídos.', flush=True)
    print('PLN não foi reexecutado neste modo; foram utilizados indicadores arquivados.', flush=True)


def pln(out):
    # Ativar o modo offline antes de carregar qualquer biblioteca de modelos.
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    from recalcular_correcao10 import notebook_scope, group_by_user, compute_scores
    from reproduzir_tabelas import CONTROLE

    print('Carregando funções e modelos do notebook original...', flush=True)
    pre = notebook_scope('Pré-Processamento.ipynb', [2, 5, 8])
    scorer = notebook_scope('calculosDeScore.ipynb', [2, 3])
    messages = load(LOGS / 'mensagens_simuladas_4perfis_v2.json')
    print(f'Extraindo características linguísticas de {len(messages)} mensagens...', flush=True)
    results = pre.extract_many_text_metrics(messages)
    daily = pre.aggregate_by_day(results)
    print('Reexecutando análise de sentimento...', flush=True)
    sentiment = group_by_user(pre.aggregate_sentiment_by_day(pre.extract_many_sentiment_metrics(messages)))
    print('Reexecutando embeddings e similaridades semânticas...', flush=True)
    semantic = group_by_user(pre.calculate_semantic_shift(
        pre.extract_daily_semantic_embeddings(messages),
        baseline_start_date=pre.BASELINE_START_DATE, baseline_end_date=pre.BASELINE_END_DATE))
    report = {}
    for suffix, periods, baseline in (('', pre.PERIOD_WINDOWS, 'baseline'), ('_controle', CONTROLE, 'referencia')):
        start, end = periods[baseline]
        indicators = {
            'basicLinguistic': group_by_user(pre.add_linguistic_baseline_reference(daily, start, end)),
            'lexicalDiversityByPeriod': group_by_user(pre.aggregate_lexical_diversity_by_period(results, periods, baseline_period_name=baseline)),
            'sentimentAnalysis': sentiment,
            # O controle preserva a referência semântica diagnóstica do baseline oficial.
            'semanticShift': semantic,
        }
        scores = compute_scores(indicators, scorer, periods)
        for name, data in [('indicadores_chat', indicators), ('chat_scores', scores)]:
            filename = f'{name}{suffix}.json'
            save(out / filename, data)
            reference = load(LOGS / filename)
            if isinstance(data, dict):
                for key, value in data.items():
                    compare(f'{filename}/{key}', value, reference[key], report)
            else:
                compare(filename, data, reference, report)
    save(out / 'conferencia_pln.json', report)
    if not all(v['conteudo_igual'] for v in report.values()):
        raise ValueError('Há resultados de PLN diferentes dos arquivados. Os JSONs recalculados foram preservados para investigação.')
    print('PLN: indicadores e scores da DEV e do controle iguais aos registros arquivados.', flush=True)


def graficos(out):
    from contextlib import chdir
    from typing import Any
    import matplotlib
    matplotlib.use('Agg')
    notebook = load(ROOT / 'Scripts/calculosDeScore.ipynb')
    code = ''.join(notebook['cells'][4]['source'])
    print('Executando a célula de visualização do notebook original...', flush=True)
    with chdir(out):
        exec(compile(code, 'calculosDeScore.ipynb:4', 'exec'),
             {'LOG_DIR': LOGS, 'Any': Any, 'json': json, '__name__': '__main__'})
    print('Gráficos gerados a partir dos scores arquivados; não houve novo cálculo dos scores.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', type=Path, required=True, help='Diretório novo, fora do repositório.')
    parser.add_argument('--modo', choices=['tabelas', 'pln', 'graficos'], default='tabelas')
    args = parser.parse_args()
    out = args.saida.resolve()
    if out == ROOT or ROOT in out.parents or out.exists():
        parser.error('Escolha uma pasta de saída nova, fora do repositório.')
    out.mkdir(parents=True, exist_ok=False)
    sources = [p for p in LOGS.glob('*.json')] + [p for p in (ROOT / 'Scripts').glob('*.ipynb')]
    before = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(out / 'hashes_entradas.json', before)
    try:
        {'tabelas': tabelas, 'pln': pln, 'graficos': graficos}[args.modo](out)
    finally:
        after = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
        if before != after:
            raise RuntimeError('Algum arquivo de entrada foi alterado durante a execução.')
    print(f'Entradas preservadas. Resultados em {out}', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(f'ERRO: {error}', file=sys.stderr)
        sys.exit(1)
