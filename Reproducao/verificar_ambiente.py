"""Verifica os congelamentos, o ambiente analítico e os modelos de PLN."""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Gerador"))

from avaliar_sinalizacoes import load
from controle_comunicacional import environment, verify_calibration
from preparar_experimento_v2 import verify_freeze


def verificar_congelamentos():
    cal = verify_calibration(load(ROOT / "Gerador/calibracao/congelamento_calibracao.json"))
    print(f"Congelamento CAL: OK ({len(cal['files'])} arquivos)", flush=True)

    tst = verify_freeze(load(ROOT / "Gerador/teste/congelamento_integrado.json"))
    print(f"Congelamento integrado: OK ({len(tst['files'])} arquivos)", flush=True)


def comparar(atual, esperado, caminho=""):
    """Identifica os campos divergentes em registros de ambiente e modelos."""
    if isinstance(atual, dict) and isinstance(esperado, dict):
        for chave in sorted(atual.keys() | esperado.keys()):
            campo = f"{caminho}.{chave}" if caminho else chave
            if chave not in atual or chave not in esperado:
                yield f"{campo}: campo ausente em um dos registros"
            else:
                yield from comparar(atual[chave], esperado[chave], campo)
    elif atual != esperado:
        yield f"{caminho}: esperado {esperado!r}; encontrado {atual!r}"


def verificar_registro(atual, esperado, descricao):
    divergencias = list(comparar(atual, esperado))
    if divergencias:
        raise ValueError(descricao + " divergente:\n  " + "\n  ".join(divergencias))
    print(f"{descricao}: OK", flush=True)


def verificar_modelos(esperado, preparar):
    # As variáveis devem ser definidas antes da importação das bibliotecas de PLN.
    if preparar:
        os.environ.pop("HF_HUB_OFFLINE", None)
        os.environ.pop("TRANSFORMERS_OFFLINE", None)
        print("Carregando modelos com acesso à rede permitido...", flush=True)
    else:
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        print("Carregando modelos a partir do cache (modo offline)...", flush=True)

    import pln_funcoes_originais as pln
    from preprocessar_comunicacional import model_identity

    verificar_registro(model_identity(pln), esperado, "Identidade dos modelos")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--somente-integridade", action="store_true",
                      help="Verifica apenas os congelamentos, sem carregar dependências de PLN.")
    modo.add_argument("--preparar-modelos", action="store_true",
                      help="Permite baixar os modelos ausentes no cache.")
    args = parser.parse_args()

    try:
        verificar_congelamentos()
        if args.somente_integridade:
            return 0

        esperado = load(ROOT / "docs/ambiente_pln_congelado.json")
        modelos = esperado.pop("model_identity")
        verificar_registro(environment(), esperado, "Ambiente de PLN")
        verificar_modelos(modelos, args.preparar_modelos)

        if args.preparar_modelos:
            print("Modelos preparados. Execute novamente sem argumentos para verificar o cache offline.")
        else:
            print("Ambiente de PLN compatível com o registro experimental; modelos carregados offline.")
        return 0
    except Exception as erro:
        print(f"Falha na verificação: {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
