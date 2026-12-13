"""Reproduz a análise exploratória de sensibilidade da TST."""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'Gerador/teste/sensibilidade'
SCRIPT = ROOT / 'Gerador/sensibilidade_tst.py'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    if path.suffix == '.json':
        return json.loads(path.read_text(encoding='utf-8'))
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.reader(stream, delimiter=';'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', type=Path, required=True)
    args = parser.parse_args()
    try:
        saida = args.saida.resolve()
        if saida == ROOT or ROOT in saida.parents:
            raise ValueError('Escolha uma pasta de saída externa ao repositório.')
        if saida.exists():
            raise ValueError('Pasta de saída existente; escolha outro caminho.')
        arquivos = ('sensibilidade.json', 'configuracoes.csv', 'amplitudes.csv')
        hashes = {nome: sha(ORIGINAL / nome) for nome in arquivos}
        subprocess.run([sys.executable, '-B', str(SCRIPT), '--saida', str(saida)],
                       cwd=ROOT, check=True)
        conferencia = {}
        for nome in arquivos:
            original, novo = ORIGINAL / nome, saida / nome
            if sha(original) != hashes[nome]:
                raise ValueError(f'Arquivo original alterado: {nome}')
            a, b = original.read_bytes(), novo.read_bytes()
            resultado = {
                'conteudo_igual': load(original) == load(novo),
                'sha256_igual': hashes[nome] == sha(novo),
                'sha256_original': hashes[nome], 'sha256_reproducao': sha(novo),
                'bytes_iguais_apos_normalizar_finais_de_linha':
                    a.replace(b'\r\n', b'\n') == b.replace(b'\r\n', b'\n'),
            }
            conferencia[nome] = resultado
            print(f"{nome}: {'CONTEÚDO IDÊNTICO' if resultado['conteudo_igual'] else 'DIVERGENTE'} | "
                  f"SHA-256 {'idêntico' if resultado['sha256_igual'] else 'diferente'}", flush=True)
        dados = load(saida / 'sensibilidade.json')
        contagens = Counter(r['dimension'] for r in dados['results'])
        if contagens != {'comunicacional': 28, 'profissional': 21}:
            raise ValueError('Quantidade inesperada de configurações.')
        resumo = {}
        for dimensao, quantidade in contagens.items():
            resultados = [r for r in dados['results'] if r['dimension'] == dimensao]
            if len(dados['profile_ranges'][dimensao]) != 40:
                raise ValueError(f'Quantidade inesperada de perfis: {dimensao}')
            if sum(r['parameter'] == 'principal' for r in resultados) != 1:
                raise ValueError(f'Configuração principal ausente ou duplicada: {dimensao}')
            resumo[dimensao] = {'configuracoes': quantidade, 'perfis': 40}
            for metrica in ('sensitivity', 'specificity'):
                valores = [r[metrica]['estimate'] for r in resultados]
                resumo[dimensao][metrica] = {'min': min(valores), 'max': max(valores)}
            resumo[dimensao]['max_sinalizacoes_alteradas'] = max(r['changed_flags'] for r in resultados)
            s, e = resumo[dimensao]['sensitivity'], resumo[dimensao]['specificity']
            print(f"{dimensao}: {quantidade} configurações | sensibilidade {s['min']:.0%} a {s['max']:.0%} | "
                  f"especificidade {e['min']:.0%} a {e['max']:.0%}", flush=True)
        with (saida / 'conferencia_sensibilidade.json').open('x', encoding='utf-8') as stream:
            json.dump({'resumo': resumo, 'arquivos': conferencia}, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
        if not all(r['conteudo_igual'] for r in conferencia.values()):
            raise ValueError('Divergência de conteúdo; consulte o relatório.')
        print('Sensibilidade TST: 49 configurações reproduzidas. Resultados originais preservados.')
        return 0
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as erro:
        print(f'ERRO: {erro}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
