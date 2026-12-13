"""Reproduz a CAL preservada e confere os congelamentos originais."""
import argparse
import csv
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GERADOR = ROOT / 'Gerador'
sys.path.insert(0, str(GERADOR))
from avaliar_sinalizacoes import drops, load, sha
from controle_comunicacional import authorize, verify_calibration
from preprocessar_comunicacional import validate_messages

CAL = GERADOR / 'calibracao'
ARQUIVO = CAL / 'resultados'
MENSAGENS = CAL / 'validado/para_analise/mensagens.json'
RECIBO = MENSAGENS.with_name('recibo_validacao.json')
FREEZE_CAL = CAL / 'congelamento_calibracao.json'
FREEZE_FINAL = GERADOR / 'teste/congelamento_integrado.json'


def executar(script, *args):
    print(f'Executando {script}...', flush=True)
    subprocess.run([sys.executable, '-B', str(GERADOR / script), *map(str, args)],
                   cwd=ROOT, check=True)


def conferir(novo, original):
    return {'conteudo_igual': load(novo) == load(original),
            'sha256_igual': sha(novo) == sha(original),
            'sha256_reproducao': sha(novo), 'sha256_original': sha(original)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modo', choices=['arquivados', 'pln'], default='arquivados')
    parser.add_argument('--saida', type=Path, required=True, help='Nova pasta fora do repositorio')
    args = parser.parse_args()
    saida = args.saida.resolve()
    if saida == ROOT or ROOT in saida.parents or saida.exists():
        raise ValueError('Use uma nova pasta de saida fora do repositorio.')
    cal = verify_calibration(load(FREEZE_CAL))
    final = authorize('teste', FREEZE_FINAL)
    if load(RECIBO) != {'base': 'calibracao', 'messages': 8000, 'profiles': 40,
                        'messages_sha256': sha(MENSAGENS), 'freeze_sha256': sha(FREEZE_CAL)}:
        raise ValueError('Recibo CAL divergente.')
    validate_messages(load(MENSAGENS), 'calibracao')
    print(f'Congelamento CAL: OK ({len(cal["files"])} arquivos)')
    print(f'Congelamento integrado: OK ({len(final["files"])} arquivos)')
    print('CAL: 40 perfis, 8000 mensagens, recibo e estrutura conferidos.', flush=True)
    saida.mkdir(parents=True)
    origem = ARQUIVO
    if args.modo == 'pln':
        origem = saida / 'pln'
        executar('preprocessar_comunicacional.py', '--base', 'calibracao',
                 '--mensagens', MENSAGENS, '--recibo', RECIBO,
                 '--congelamento', FREEZE_CAL, '--confirmar-revisao-base', '--saida', origem)
    else:
        print('Modo arquivados: utiliza indicadores e registro de PLN preservados; sem nova inferencia.', flush=True)
    scores = saida / 'chat_scores.json'
    executar('calcular_score_comunicacional.py', '--base', 'calibracao',
             '--indicadores', origem / 'indicadores_chat.json', '--execucao-pln', origem / 'execucao_pln.json',
             '--congelamento', FREEZE_CAL, '--saida', scores)
    limiar = saida / 'limiar_comunicacional.json'
    executar('avaliar_sinalizacoes_v2.py', 'calibrar', '--scores', scores, '--saida', limiar)
    t, original = load(limiar), load(ARQUIVO / limiar.name)
    valor = Decimal(t['threshold'])
    linhas = sorted(drops(load(scores), 'comunicacional').items(),
                    key=lambda item: (-Decimal(item[1]['drop']), item[0]))
    n_flags = sum(Decimal(v['drop']) > valor for _, v in linhas)
    with (saida / 'quedas_calibracao.csv').open('x', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['perfil', 'referencia', 'comparacao', 'queda', 'sinalizacao'])
        for perfil, v in linhas:
            w.writerow([perfil, v['reference'], v['comparison'], v['drop'], Decimal(v['drop']) > valor])
    comparacoes = {scores.name: conferir(scores, ARQUIVO / scores.name)}
    if args.modo == 'pln':
        comparacoes['indicadores_chat.json'] = conferir(origem / 'indicadores_chat.json', ARQUIVO / 'indicadores_chat.json')
    regra_igual = all(t[k] == original[k] for k in ('n', 'k', 'rule'))
    limiar_igual = valor == Decimal(original['threshold'])
    vinculo = t['source_sha256'] == sha(scores)
    registros = {'congelamento_cal_sha256': sha(FREEZE_CAL), 'congelamento_integrado_sha256': sha(FREEZE_FINAL),
                 'modo': args.modo, 'comparacoes': comparacoes, 'limiar': str(valor),
                 'limiar_original': original['threshold'], 'limiar_igual': limiar_igual,
                 'regra_igual': regra_igual, 'vinculo_novo_score': vinculo,
                 'registro_limiar_integral_igual': t == original,
                 'sha256_limiar_igual': sha(limiar) == sha(ARQUIVO / limiar.name),
                 'perfis': len(linhas), 'scores': len(load(scores)),
                 'perfis_acima_limiar': n_flags,
                 'maior_queda': linhas[0][1]['drop'], 'segunda_maior_queda': linhas[1][1]['drop'],
                 'limiar_profissional_fixado': final['thresholds']['profissional']}
    registros['conteudo_reproduzido'] = (all(v['conteudo_igual'] for v in comparacoes.values())
                                         and limiar_igual and regra_igual and vinculo)
    with (saida / 'conferencia_calibracao.json').open('x', encoding='utf-8') as f:
        json.dump(registros, f, ensure_ascii=False, indent=2)
    for nome, resultado in comparacoes.items():
        print(f'{nome}: conteudo {"IGUAL" if resultado["conteudo_igual"] else "DIVERGENTE"}; '
              f'SHA-256 {"IGUAL" if resultado["sha256_igual"] else "DIFERENTE"}')
    print(f'40 perfis; {registros["scores"]} scores; maior queda {registros["maior_queda"]}; '
          f'segunda maior queda {registros["segunda_maior_queda"]}.')
    print(f'Limiar comunicacional: {valor} (original: {original["threshold"]}); regra: {t["rule"]}')
    print(f'Perfis CAL acima do limiar: {n_flags}/40; limiar profissional fixado: {final["thresholds"]["profissional"]}.')
    print('Relatorio: ' + str(saida / 'conferencia_calibracao.json'))
    if not registros['conteudo_reproduzido']:
        raise ValueError('Divergencia de conteudo ou regra; preserve os arquivos e investigue antes de interpretar.')
    print('CAL: reproducao do conteudo e limiar concluida. Congelamentos originais preservados.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        sys.exit(1)
