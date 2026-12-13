"""Conferência retrospectiva das entradas experimentais preservadas (somente leitura)."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
BASELINE = (date(2026, 5, 1), date(2026, 5, 30))
REANALISE = (date(2026, 5, 31), date(2026, 6, 14))


def require(condition, description):
    if not condition:
        raise ValueError(description)


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def sha(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def period(value):
    day = date.fromisoformat(value[:10])
    for index, (start, end) in enumerate((BASELINE, REANALISE)):
        if start <= day <= end:
            return index
    raise ValueError(f'Data fora das janelas: {value}')


def messages(name, path, profiles, prefix=None):
    rows = load(path)
    counts = Counter(row['userId'] for row in rows)
    require(len(rows) == profiles * 200 and len(counts) == profiles,
            f'{name}: quantidade de mensagens ou perfis divergente')
    require(all(count == 200 for count in counts.values()), f'{name}: mensagens por perfil divergentes')
    require(len({row['messageId'] for row in rows}) == len(rows), f'{name}: IDs de mensagem duplicados')
    days = defaultdict(set)
    for row in rows:
        require(isinstance(row['text'], str) and row['text'].strip(), f'{name}: mensagem vazia')
        days[row['userId'], period(row['createdAt'])].add(row['createdAt'][:10])
    require(all(len(days[uid, 0]) == 20 and len(days[uid, 1]) == 10 for uid in counts),
            f'{name}: cobertura de dias divergente')
    if prefix:
        require(set(counts) == {f'{prefix}{i:03}' for i in range(1, profiles + 1)},
                f'{name}: IDs de perfil divergentes')
    print(f'{name}: OK | {profiles} perfis | {len(rows)} mensagens | 20 + 10 dias com mensagens por perfil')
    return set(counts)


def board(name, path, profiles, cards, actions, per_profile):
    data = load(path)
    members = {row['id'] for row in data['members']}
    require(len(members) == len(data['members']) == profiles, f'{name}: membros divergentes')
    require(len(data['cards']) == cards and len(data['actions']) == actions, f'{name}: cartões ou ações divergentes')
    require(len({row['id'] for row in data['cards']}) == cards, f'{name}: IDs de cartão duplicados')
    require(len({row['id'] for row in data['actions']}) == actions, f'{name}: IDs de ação duplicados')
    counts = Counter()
    for row in data['cards']:
        owners = row['idMembers']
        require(len(owners) == 1 and owners[0] in members, f'{name}: responsável de cartão inválido')
        counts[owners[0]] += 1
    require(set(counts) == members and all(n == per_profile for n in counts.values()),
            f'{name}: quantidade de cartões por perfil divergente')
    print(f'{name}: OK | {profiles} perfis | {cards} cartões | {actions} ações brutas')
    return members


def receipt(base, folder, freeze, profiles):
    record = load(folder + '/recibo_validacao.json')
    require(record['base'] == base and record['profiles'] == profiles and record['messages'] == profiles * 200,
            f'{base}: contagens do recibo divergentes')
    require(record['messages_sha256'] == sha(folder + '/mensagens.json'), f'{base}: SHA-256 das mensagens divergente')
    require(record['freeze_sha256'] == sha(freeze), f'{base}: SHA-256 do congelamento divergente')
    print(f'{base.upper()}: SHA-256 das mensagens e vínculo com congelamento OK')


def main():
    cal = 'Gerador/calibracao/validado/para_analise'
    tst = 'Gerador/teste/comunicacional/validado/para_analise'
    freeze_cal = 'Gerador/calibracao/congelamento_calibracao.json'
    freeze_tst = 'Gerador/teste/congelamento_integrado.json'
    log_tst = 'Gerador/teste/profissional/para_analise/trello_log.json'
    messages('DEV comunicacional', 'Logs/mensagens_simuladas_4perfis_v2.json', 4)
    board('DEV profissional', 'Logs/trello_log_simulado_4perfis.json', 4, 56, 659, 14)
    messages('Piloto V4 comunicacional', 'Gerador/piloto/estilo_cerebras_v4/validado/para_analise/mensagens.json', 4)
    board('Piloto V1 profissional', 'Gerador/piloto/profissional_v1/para_analise/trello_log.json', 12, 144, 1440, 12)
    messages('CAL comunicacional', cal + '/mensagens.json', 40, 'CAL')
    receipt('calibracao', cal, freeze_cal, 40)
    comm_ids = messages('TST comunicacional', tst + '/mensagens.json', 40, 'TST')
    receipt('teste', tst, freeze_tst, 40)
    prof_ids = board('TST profissional', log_tst, 40, 480, 4822, 12)
    require(comm_ids == prof_ids, 'TST: IDs comunicacionais e profissionais divergentes')
    record = load('Gerador/teste/profissional/validado/integridade.json')
    require(record['profiles'] == 40 and record['cards'] == 480, 'TST profissional: contagens do registro divergentes')
    require(record['log_sha256'] == sha(log_tst), 'TST profissional: SHA-256 do log divergente')
    require(record['freeze_sha256'] == sha(freeze_tst), 'TST profissional: SHA-256 do congelamento divergente')
    print('TST profissional: SHA-256 do log e vínculo com congelamento OK')
    print('TST: mesmos 40 IDs nas duas dimensões')
    print('Conferência das bases preservadas concluída. Nenhum arquivo alterado; rótulos não consultados.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'ERRO: {error}', file=sys.stderr)
        sys.exit(1)
