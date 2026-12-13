"""Reexecuta verificações técnicas existentes, sem alterar as evidências arquivadas."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[2]
VC = 'Experimentos/verificacao_calculos/verificar_calculos.py'
IT = 'Experimentos/isolamento_temporal/'
PILOTO = 'Gerador/piloto/'
MENSAGENS = PILOTO + 'estilo_cerebras_v4/validado/para_analise/mensagens.json'
ANTERIOR = PILOTO + 'analise_piloto_estilo_v4/Logs/indicadores_chat.json'
ARQUIVADO = PILOTO + 'verificacao_pipeline_v4/indicadores_chat.json'


def executar(saida, nome, script, *args):
    print(f'\nExecutando {script} ({nome})...', flush=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1',
               HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    with (saida / f'{nome}.txt').open('x', encoding='utf-8') as log:
        with subprocess.Popen([sys.executable, '-B', str(ROOT / script), *map(str, args)],
                              cwd=ROOT, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, encoding='utf-8',
                              errors='replace') as proc:
            for linha in proc.stdout:
                log.write(linha)
                log.flush()
                print(linha, end='', flush=True)
            codigo = proc.wait()
    if codigo:
        raise RuntimeError(f'{nome}: código {codigo}; consulte {saida / (nome + ".txt")}')


def ler(path):
    return json.loads(path.read_text(encoding='utf-8'))


def equivalencia(saida, nome, indicadores):
    executar(saida, nome, 'Gerador/testar_pipeline_comunicacional.py',
             '--comparar', indicadores, '--referencia-indicadores', ANTERIOR)


def rapidas(saida):
    casos = [
        ('desenvolvimento_chat', 'chat', 'Logs/indicadores_chat.json', 'Logs/chat_scores.json'),
        ('piloto_v4_chat', 'chat', ANTERIOR, 'Gerador/referencia_pipeline_v4/chat_scores.json'),
        ('desenvolvimento_profissional', 'profissional', 'Logs/indicadores_profissional_periodos.json', 'Logs/professional_period_scores.json'),
        ('piloto_v1_profissional', 'profissional', PILOTO + 'profissional_v1/validado/indicadores_profissional_periodos.json', PILOTO + 'profissional_v1/validado/professional_period_scores.json'),
    ]
    relatorios = []
    for nome, tipo, indicadores, referencia in casos:
        destino = saida / (nome + '.json')
        executar(saida, nome, VC, '--tipo', tipo, '--indicadores', indicadores,
                 '--referencia', referencia, '--saida', destino)
        relatorios.append(ler(destino))
    finais = [r for rel in relatorios for r in rel['rows'] if r['field'] == 'score']
    iguais = sum(r['difference'] is not None and Decimal(r['difference']) == 0 for r in finais)
    print(f'Scores finais exatos: {iguais}/{len(finais)}', flush=True)
    print(f'Comparações exatas: {sum(r["exact"] for r in relatorios)}/{sum(r["comparisons"] for r in relatorios)}', flush=True)
    if iguais != len(finais) or len(finais) != 272:
        raise ValueError('Correspondência dos scores finais diferente da evidência arquivada.')
    executar(saida, 'isolamento_profissional', IT + 'testar_isolamento_profissional.py',
             '--logs', 'Logs/trello_log_simulado_4perfis.json',
             PILOTO + 'profissional_v1/para_analise/trello_log.json',
             '--saida', saida / 'isolamento_profissional.json')
    equivalencia(saida, 'equivalencia_arquivada', ARQUIVADO)
    print('\nVerificações rápidas concluídas. Nenhuma inferência PLN reexecutada.', flush=True)


def pln(saida):
    novo = saida / 'pipeline_v4'
    executar(saida, 'preprocessamento_v4', 'Gerador/preprocessar_comunicacional.py',
             '--base', 'piloto', '--mensagens', MENSAGENS, '--saida', novo)
    executar(saida, 'scores_v4', 'Gerador/calcular_score_comunicacional.py',
             '--base', 'piloto', '--indicadores', novo / 'indicadores_chat.json',
             '--saida', novo / 'chat_scores.json')
    equivalencia(saida, 'equivalencia_reprocessada', novo / 'indicadores_chat.json')
    if ler(novo / 'chat_scores.json') != ler(ROOT / 'Gerador/referencia_pipeline_v4/chat_scores.json'):
        raise ValueError('Scores reprocessados diferentes da referência V4.')
    print('\nEquivalência do reprocessamento V4 confirmada.', flush=True)


def isolamento(saida):
    executar(saida, 'isolamento_comunicacional', IT + 'testar_isolamento_comunicacional.py',
             '--mensagens', MENSAGENS, '--saida', saida / 'isolamento_comunicacional.json')
    print('\nIsolamento comunicacional concluído.', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--modo', choices=['rapidas', 'pln', 'isolamento'], default='rapidas')
    p.add_argument('--saida', type=Path, required=True, help='Nova pasta externa ao repositório')
    a = p.parse_args()
    try:
        saida = a.saida.resolve()
        if saida == ROOT or ROOT in saida.parents:
            raise ValueError('Use uma pasta de saída externa ao repositório.')
        saida.mkdir(parents=True, exist_ok=False)
        {'rapidas': rapidas, 'pln': pln, 'isolamento': isolamento}[a.modo](saida)
        return 0
    except Exception as erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
