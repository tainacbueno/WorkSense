"""Executa somente a TST sob a emenda de dispensa da revisão qualitativa.

Reutiliza as funções congeladas de validação, PLN e cálculo dos scores.
Não substitui os scripts da CAL nem declara uma revisão inexistente.
"""
import argparse
import os
from pathlib import Path

from avaliar_sinalizacoes import load, save, sha
from controle_comunicacional import require, processing_environment, authorize
from preprocessar_comunicacional import validate_messages, process
from calcular_score_comunicacional import calculate


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('mensagens', 'recibo', 'congelamento', 'decisao', 'saida'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    base = 'teste'
    require(a.decisao.is_file() and a.decisao.stat().st_size > 0,
            'Registro da dispensa da revisão ausente')
    require(not a.saida.exists() or not any(a.saida.iterdir()),
            'Pasta de saída não vazia; não sobrescrever resultados')
    freeze_hash = sha(a.congelamento)
    decision_hash = sha(a.decisao)
    input_hash = sha(a.mensagens)
    receipt = load(a.recibo)
    require(receipt == {'base': base, 'messages': 8000, 'profiles': 40,
                        'messages_sha256': input_hash,
                        'freeze_sha256': freeze_hash}, 'Recibo divergente')
    rows = validate_messages(load(a.mensagens), base)
    env = processing_environment(base, a.congelamento)
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    indicators, identity = process(rows, env.get('model_identity'))
    env['model_identity'] = identity
    require(sha(a.decisao) == decision_hash and sha(a.mensagens) == input_hash
            and sha(a.congelamento) == freeze_hash, 'Entradas alteradas durante a execução')
    a.saida.mkdir(parents=True, exist_ok=True)
    path = a.saida / 'indicadores_chat.json'
    pln_record = a.saida / 'execucao_pln.json'
    save(path, indicators)
    save(pln_record, {'base': base, 'environment': env,
                      'input_sha256': input_hash, 'output_sha256': sha(path),
                      'freeze_sha256': freeze_hash,
                      'declared_review_fixed': False,
                      'qualitative_review': 'dispensada',
                      'review_decision_sha256': decision_hash,
                      'execution_adapter_sha256': sha(Path(__file__))})
    print('Indicadores SHA256', sha(path), flush=True)
    authorize(base, a.congelamento)
    scores = calculate(load(path), base)
    score_path = a.saida / 'chat_scores.json'
    save(score_path, scores)
    save(a.saida / 'chat_scores_execucao.json', {
        'base': base, 'indicators_sha256': sha(path),
        'scores_sha256': sha(score_path), 'pln_record_sha256': sha(pln_record),
        'freeze_sha256': freeze_hash, 'score_count': len(scores),
        'qualitative_review': 'dispensada', 'review_decision_sha256': decision_hash,
        'execution_adapter_sha256': sha(Path(__file__))})
    print(f'{len(scores)} scores; SHA256 {sha(score_path)}', flush=True)


if __name__ == '__main__':
    main()
