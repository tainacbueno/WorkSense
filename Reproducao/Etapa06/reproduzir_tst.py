"""Reproduz o processamento e a avaliação da TST preservada, sem alterar os originais."""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
G = ROOT / 'Gerador'
sys.path.insert(0, str(G))
from avaliar_sinalizacoes import load, save, sha
from avaliar_sinalizacoes_v2 import assess, prediction, verified_prediction, DIMS
from calcular_score_comunicacional import calculate
from controle_comunicacional import authorize, require, expected_ids
from preprocessar_comunicacional import validate_messages
from gerar_profissional_v1 import WINDOWS, write
from trello_funcoes_originais import (extract_trello_events, infer_workflow_intermediate_stages,
                                      aggregate_trello_indicators_by_user)
from score_funcoes_originais import calculate_professional_score

TST = G / 'teste'
FREEZE = TST / 'congelamento_integrado.json'
COM = TST / 'comunicacional/resultados'
MENSAGENS = TST / 'comunicacional/validado/para_analise/mensagens.json'
RECIBO = MENSAGENS.with_name('recibo_validacao.json')
PROF = TST / 'profissional/validado'
LOG = TST / 'profissional/para_analise/trello_log.json'
DECISAO = ROOT / 'docs/decisao_dispensa_revisao_TST.md'
ADAPTADOR = G / 'processar_tst_sem_revisao.py'
PRED_ORIG = [COM / 'pred_com.json', PROF / 'pred_prof.json']
ROTULOS = TST / 'rotulos_revelados.json'
AVALIACAO = TST / 'avaliacao_integrada.json'


def conferir(novo, original):
    return {'conteudo_igual': load(novo) == load(original),
            'sha256_igual': sha(novo) == sha(original),
            'sha256_reproducao': sha(novo), 'sha256_original': sha(original)}


def verificar_comunicacional():
    require(load(RECIBO) == {'base': 'teste', 'messages': 8000, 'profiles': 40,
                            'messages_sha256': sha(MENSAGENS), 'freeze_sha256': sha(FREEZE)},
            'Recibo TST divergente')
    validate_messages(load(MENSAGENS), 'teste')
    pln = load(COM / 'execucao_pln.json')
    scores = load(COM / 'chat_scores_execucao.json')
    comum = {'base': 'teste', 'freeze_sha256': sha(FREEZE), 'qualitative_review': 'dispensada',
             'execution_adapter_sha256': sha(ADAPTADOR)}
    require(all(pln.get(k) == v and scores.get(k) == v for k, v in comum.items()),
            'Registros TST incompatíveis')
    decision_original = pln['review_decision_sha256']
    decision_crlf = hashlib.sha256(DECISAO.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')).hexdigest()
    require(scores['review_decision_sha256'] == decision_original and decision_original in (sha(DECISAO), decision_crlf),
            'Conteúdo da decisão de dispensa divergente')
    if sha(DECISAO) != decision_original:
        print('Decisão de dispensa: SHA-256 original confirmado com finais de linha CRLF; arquivo local em LF.')
    require(pln['input_sha256'] == sha(MENSAGENS)
            and pln['output_sha256'] == sha(COM / 'indicadores_chat.json')
            and pln['environment'] == load(ROOT / 'docs/ambiente_pln_congelado.json')
            and pln['declared_review_fixed'] is False
            and scores['indicators_sha256'] == pln['output_sha256']
            and scores['scores_sha256'] == sha(COM / 'chat_scores.json')
            and scores['pln_record_sha256'] == sha(COM / 'execucao_pln.json')
            and scores['score_count'] == 1200, 'Cadeia de processamento TST divergente')
    print('TST comunicacional: recibo, 8000 mensagens e registros de execução conferidos.', flush=True)
    return {'sha256_registrado': decision_original, 'sha256_local': sha(DECISAO),
            'sha256_crlf': decision_crlf, 'sha256_exato': sha(DECISAO) == decision_original}


def verificar_profissional():
    registro = load(PROF / 'integridade.json')
    require(registro['freeze_sha256'] == sha(FREEZE) and registro['log_sha256'] == sha(LOG)
            and (registro['profiles'], registro['cards'], registro['scores']) == (40, 480, 80),
            'Registro de integridade profissional divergente')
    for nome, h in registro['files'].items():
        require(sha(PROF / nome) == h, f'Hash original divergente: {nome}')
    print('TST profissional: hashes do log e resultados originais conferidos.', flush=True)


def reproduzir_profissional(saida):
    board = load(LOG)
    require(board['id'] == 'board-profissional-teste' and len(board['cards']) == 480,
            'Quadro TST incompatível')
    # Mesma adaptação em memória utilizada pelo validador V2 original.
    board['id'] = 'board-profissional-piloto'
    events = extract_trello_events(board)
    stages = infer_workflow_intermediate_stages(board)
    metrics = {p: aggregate_trello_indicators_by_user(events, start_date=s, end_date=e,
                                                      workflow_intermediate_stages=stages)
               for p, (s, e) in WINDOWS.items()}
    scores = []
    for p, users in metrics.items():
        require(set(users) == expected_ids('teste'), 'IDs profissionais incompletos')
        for pid, data in users.items():
            scores.append({**calculate_professional_score({'userId': pid, **data}).to_dict(), 'period': p})
    require(len(scores) == 80 and all(x['evidenceCoverage'] == 1 and x['score'] is not None for x in scores),
            'Evidência profissional incompleta')
    saida.mkdir()
    for nome, data in [('trello_events_normalizados.json', events),
                       ('indicadores_profissional_periodos.json', metrics),
                       ('professional_period_scores.json', scores)]:
        write(saida / nome, data)
    print(f'{len(events)} eventos normalizados; {len(scores)} scores profissionais.', flush=True)
    return saida / 'professional_period_scores.json'


def hashes_registrados():
    texto = (TST / 'hashes_predicoes.txt').read_text(encoding='utf-8')
    hashes = []
    for nome in ('Comunicacional', 'Operacional'):
        m = re.search(rf'^{nome}: ([0-9a-f]{{64}})$', texto, re.M)
        require(m is not None, f'Hash registrado ausente: {nome}')
        hashes.append(m.group(1))
    for dim, p, h in zip(DIMS, PRED_ORIG, hashes):
        verified_prediction(p, h, dim, FREEZE)
    return hashes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--modo', choices=['arquivados', 'pln'], default='arquivados')
    p.add_argument('--saida', type=Path, required=True, help='Nova pasta fora do repositório')
    a = p.parse_args()
    out = a.saida.resolve()
    require(out != ROOT and ROOT not in out.parents and not out.exists(),
            'Use uma nova pasta de saída fora do repositório')
    freeze = authorize('teste', FREEZE)
    print(f'Congelamento integrado: OK ({len(freeze["files"])} arquivos)', flush=True)
    decisao = verificar_comunicacional()
    verificar_profissional()
    hashes = hashes_registrados()
    out.mkdir(parents=True)
    com = out / 'comunicacional'
    if a.modo == 'pln':
        subprocess.run([sys.executable, '-B', str(ADAPTADOR), '--mensagens', str(MENSAGENS),
                        '--recibo', str(RECIBO), '--congelamento', str(FREEZE), '--decisao', str(DECISAO),
                        '--saida', str(com)], cwd=ROOT, check=True)
    else:
        com.mkdir()
        save(com / 'chat_scores.json', calculate(load(COM / 'indicadores_chat.json'), 'teste'))
        print('1200 scores comunicacionais recalculados de indicadores arquivados; sem nova inferência.', flush=True)
    prof = out / 'profissional'
    score_prof = reproduzir_profissional(prof)
    scores = [com / 'chat_scores.json', score_prof]
    pred_novas = [out / 'pred_com.json', out / 'pred_prof.json']
    for dim, score, destino in zip(DIMS, scores, pred_novas):
        save(destino, prediction(score, dim, FREEZE))
    # Somente após as novas predições terem sido gravadas são lidos os rótulos.
    comparacoes = {f'comunicacional/{scores[0].name}': conferir(scores[0], COM / scores[0].name)}
    if a.modo == 'pln':
        comparacoes['comunicacional/indicadores_chat.json'] = conferir(com / 'indicadores_chat.json', COM / 'indicadores_chat.json')
    for nome in load(PROF / 'integridade.json')['files']:
        comparacoes[f'profissional/{nome}'] = conferir(prof / nome, PROF / nome)
    comparacoes_pred = {}
    for novo, original, score in zip(pred_novas, PRED_ORIG, scores):
        n, o = load(novo), load(original)
        comparacoes_pred[novo.name] = {**conferir(novo, original),
                                      'predicoes_e_parametros_iguais': {k: v for k, v in n.items() if k != 'source_sha256'} == {k: v for k, v in o.items() if k != 'source_sha256'},
                                      'vinculo_novo_score': n['source_sha256'] == sha(score)}
    mesmos_hashes = [sha(p) for p in pred_novas] == hashes
    conteudo_igual = (all(x['conteudo_igual'] for x in comparacoes.values())
                      and all(x['predicoes_e_parametros_iguais'] and x['vinculo_novo_score'] for x in comparacoes_pred.values()))
    # O avaliador oficial só aceita os hashes registrados antes da revelação.
    # Se diferirem, a avaliação histórica usa as predições preservadas, nunca rótulos adulterados.
    fonte = pred_novas if mesmos_hashes else PRED_ORIG
    resultado = assess(ROTULOS, FREEZE, fonte, hashes)
    save(out / 'avaliacao_integrada.json', resultado)
    avaliacao = conferir(out / 'avaliacao_integrada.json', AVALIACAO)
    rel = {'modo': a.modo, 'decisao_dispensa': decisao, 'comparacoes': comparacoes, 'predicoes': comparacoes_pred,
           'hashes_predicoes_registrados': dict(zip(DIMS, hashes)),
           'novas_predicoes_com_hashes_registrados': mesmos_hashes,
           'fonte_avaliacao': 'predicoes_recalculadas' if mesmos_hashes else 'predicoes_originais_preservadas',
           'avaliacao': avaliacao, 'conteudo_reproduzido': conteudo_igual and avaliacao['conteudo_igual']}
    save(out / 'conferencia_tst.json', rel)
    for nome, v in comparacoes.items():
        print(f'{nome}: conteúdo {"IGUAL" if v["conteudo_igual"] else "DIVERGENTE"}; SHA-256 {"IGUAL" if v["sha256_igual"] else "DIFERENTE"}')
    for nome, v in comparacoes_pred.items():
        print(f'{nome}: predições e parâmetros {"IGUAIS" if v["predicoes_e_parametros_iguais"] else "DIVERGENTES"}; SHA-256 {"IGUAL" if v["sha256_igual"] else "DIFERENTE"}')
    print('Fonte da avaliação:', rel['fonte_avaliacao'])
    for dim, r in resultado['dimensions'].items():
        print(f'{dim}: {r["matrix"]}; sensibilidade {r["sensitivity"]["estimate"]:.0%}; especificidade {r["specificity"]["estimate"]:.0%}')
    print('Ambas as dimensões corretas:', sum(r['ambas_corretas'] for r in resultado['joint_by_group'].values()), '/ 40')
    print('Relatório:', out / 'conferencia_tst.json')
    require(rel['conteudo_reproduzido'], 'Divergência de conteúdo: preserve as saídas e investigue; a avaliação histórica não valida novos resultados divergentes.')
    print('TST: conteúdo reproduzido; avaliação histórica conferida; originais preservados.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        sys.exit(1)
