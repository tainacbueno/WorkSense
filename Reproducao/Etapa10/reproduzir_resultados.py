"""Executa os guias analíticos em sequência e registra a rastreabilidade da reprodução."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode('utf-8', errors='surrogateescape')


def inventario():
    # Inclui os arquivos rastreados e os guias/scripts de reprodução ainda não commitados.
    paths = {ROOT / p for p in git('ls-files', '-z').split('\0') if p}
    paths.update(p for p in (ROOT / 'Reproducao').rglob('*')
                 if p.is_file() and '__pycache__' not in p.parts)
    return {p.relative_to(ROOT).as_posix(): sha(p) if p.is_file() else None
            for p in sorted(paths)}


def plano(modo, saida):
    def item(etapa, nome, script, args=(), destino=None):
        comando = [sys.executable, '-B', str(ROOT / f'Reproducao/Etapa{etapa:02d}' / script), *args]
        if destino:
            comando += ['--saida', str(saida / f'Etapa{etapa:02d}' / destino)]
        return {'etapa': etapa, 'nome': nome, 'comando': comando, 'estado': 'pendente'}

    passos = [
        item(1, 'ambiente', 'verificar_ambiente.py',
             ('--somente-integridade',) if modo == 'rapido' else ()),
        item(2, 'bases', 'verificar_bases.py'),
        item(3, 'tabelas', 'reproduzir_dev.py', destino='tabelas'),
        item(3, 'graficos', 'reproduzir_dev.py', ('--modo', 'graficos'), 'graficos'),
    ]
    if modo == 'completo':
        passos.append(item(3, 'pln', 'reproduzir_dev.py', ('--modo', 'pln'), 'pln'))
    passos.append(item(4, 'rapidas', 'reproduzir_verificacoes.py', destino='rapidas'))
    if modo == 'completo':
        passos += [item(4, 'pln', 'reproduzir_verificacoes.py', ('--modo', 'pln'), 'pln'),
                   item(4, 'isolamento', 'reproduzir_verificacoes.py', ('--modo', 'isolamento'), 'isolamento')]
    for etapa, script in [(5, 'reproduzir_calibracao.py'), (6, 'reproduzir_tst.py')]:
        # A execução completa já recalcula os scores e o limiar/predições.
        if modo == 'completo':
            passos.append(item(etapa, 'pln', script, ('--modo', 'pln'), 'pln'))
        else:
            passos.append(item(etapa, 'arquivados', script, destino='arquivados'))
    passos += [item(7, 'indicadores', 'reproduzir_indicadores.py', destino='indicadores'),
               item(8, 'sensibilidade', 'reproduzir_sensibilidade.py', destino='sensibilidade')]
    return passos


def agora():
    return datetime.now(timezone.utc).isoformat()


def salvar(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def executar(passo, saida):
    nome = f"Etapa{passo['etapa']:02d}_{passo['nome']}"
    log = saida / 'logs' / f'{nome}.txt'
    passo.update(log=log.relative_to(saida).as_posix(), inicio_utc=agora(), estado='executando')
    print(f'\n=== {nome} ===', flush=True)
    inicio = time.monotonic()
    env = dict(os.environ, PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1',
               PYTHONDONTWRITEBYTECODE='1', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1')
    try:
        with log.open('x', encoding='utf-8') as f:
            with subprocess.Popen(passo['comando'], cwd=ROOT, env=env,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding='utf-8', errors='replace') as proc:
                try:
                    for linha in proc.stdout:
                        f.write(linha)
                        f.flush()
                        print(linha, end='', flush=True)
                    codigo = proc.wait()
                except BaseException:
                    proc.terminate()
                    proc.wait()
                    raise
        passo.update(codigo_saida=codigo, estado='ok' if codigo == 0 else 'falhou')
        if codigo:
            raise RuntimeError(f'{nome}: código de saída {codigo}; consulte {log}')
    except BaseException:
        passo['estado'] = 'falhou'
        raise
    finally:
        passo.update(fim_utc=agora(), duracao_s=round(time.monotonic()-inicio, 3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--modo', choices=['rapido', 'completo'], default='rapido')
    p.add_argument('--saida', type=Path, required=True, help='Pasta nova, externa ao repositório.')
    p.add_argument('--listar', action='store_true', help='Mostra a sequência sem executar nem criar arquivos.')
    a = p.parse_args()
    saida = a.saida.resolve()
    if saida == ROOT or ROOT in saida.parents:
        p.error('Escolha uma pasta fora do repositório.')
    passos = plano(a.modo, saida)
    for passo in passos:
        if not Path(passo['comando'][2]).is_file():
            p.error(f"Script ausente: {passo['comando'][2]}")
    if a.listar:
        for passo in passos:
            print(subprocess.list2cmdline(passo['comando']))
        return 0
    if saida.exists():
        p.error('Pasta de saída existente; escolha outro caminho.')
    antes = inventario()
    status = git('status', '--porcelain', '--untracked-files=normal')
    rel = {'modo': a.modo, 'inicio_utc': agora(), 'commit': git('rev-parse', 'HEAD').strip(),
           'git_status_inicial': status, 'python': sys.version, 'plataforma': platform.platform(),
           'escopo': 'Etapas analíticas 01 a 08; integração operacional não incluída.',
           'inclui_pln': a.modo == 'completo', 'passos': passos, 'estado': 'executando'}
    saida.mkdir(parents=True, exist_ok=False)
    (saida / 'logs').mkdir()
    salvar(saida / 'hashes_entradas.json', antes)
    erro = None
    try:
        for passo in passos:
            executar(passo, saida)
            salvar(saida / 'resumo_execucao.json', rel)
    except KeyboardInterrupt:
        erro = 'Execução interrompida pelo operador.'
    except Exception as exc:
        erro = str(exc)
    try:
        depois = inventario()
        rel['entradas_alteradas'] = sorted(k for k in antes.keys() | depois.keys()
                                           if antes.get(k) != depois.get(k) or (k in antes) != (k in depois))
        rel['git_status_final'] = git('status', '--porcelain', '--untracked-files=normal')
        if rel['entradas_alteradas'] or rel['git_status_final'] != status:
            erro = (erro + '; ' if erro else '') + 'Alteração detectada no repositório; investigar.'
    except Exception as exc:
        erro = (erro + '; ' if erro else '') + f'Falha na conferência final: {exc}'
    rel.update(fim_utc=agora(), estado='falhou' if erro else 'ok', erro=erro)
    salvar(saida / 'resumo_execucao.json', rel)
    hashes = {f.relative_to(saida).as_posix(): sha(f) for f in sorted(saida.rglob('*')) if f.is_file()}
    salvar(saida / 'hashes_saidas.json', hashes)
    print(f'\nRelatórios: {saida}', flush=True)
    if erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        return 1
    print(f'Concluído: {len(passos)} procedimentos; entradas preservadas. Modo {a.modo}.')
    if a.modo == 'rapido':
        print('Inferência PLN e verificação integral do ambiente não executadas neste modo.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
