"""Confere as evidências preservadas da integração, sem acessar serviços externos."""
import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'Experimentos/integracao_operacional'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def runs(execution):
    return execution['data']['resultData']['runData']


def item(execution, node):
    output = [i['json'] for run in runs(execution)[node]
              for branch in run['data']['main'] if branch
              for i in branch if 'json' in i]
    require(len(output) == 1, f"{execution['id']}: saída inesperada em {node}")
    return output[0]


def reply(execution, node):
    result = item(execution, node)
    require(result['ok'] is True, f"{execution['id']}: envio sem confirmação")
    return result['result']['text']


def instant(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', type=Path, required=True, help='Nova pasta fora do repositório')
    args = parser.parse_args()
    dest = args.saida.resolve()
    require(not dest.is_relative_to(ROOT) and not dest.exists(), 'Use uma nova pasta de saída fora do repositório')
    config = BASE / 'configuracao'
    data = BASE / 'dados_exportados'
    execution_dir = BASE / 'execucoes_n8n'
    workflow = load(config / 'workflow.json')
    nodes = {n['name']: n for n in workflow['nodes']}
    require(len(nodes) == len(workflow['nodes']) == 36, 'Quantidade de nós divergente')
    require(all(workflow['settings'][key] == 'all' for key in ('saveDataSuccessExecution', 'saveDataErrorExecution')), 'Configuração de registro divergente')
    agent_links = {kind for connections in workflow['connections'].values()
                   for kind, branches in connections.items() if kind.startswith('ai_')
                   for branch in branches if branch for link in branch if link['node'] == 'AI Agent'}
    require(agent_links == {'ai_languageModel', 'ai_memory'}, 'Conexões do agente divergentes')
    schema = (config / 'schema.sql').read_text(encoding='utf-8-sig')
    require(all(f'CREATE TABLE public.{table} (' in schema for table in ('telegram_users','bot_interactions','chat_memory')), 'Tabelas esperadas ausentes do dump')
    print('Workflow: 36 nós; registro de sucesso/erro; agente com modelo e memória, sem ferramentas.')
    print('Dump SQL: três tabelas identificadas (não executado).')
    expected = {582:('PRELIM','manual'), 583:('TF02','webhook'), 584:('TF04','webhook'), 585:('TF05','webhook'), 586:('TF06','webhook'), 587:('TF01','webhook'), 588:('TF01','webhook'), 577:('falha','manual'), 579:('falha','manual'), 580:('falha','manual'), 581:('falha','manual')}
    executions = {}
    summaries = []
    for eid, (label, mode) in sorted(expected.items()):
        e = load(execution_dir / f'{label}_exec_{eid}.json')
        success = label != 'falha'
        require(str(e['id']) == str(eid) and e['mode'] == mode and e['status'] == ('success' if success else 'error') and e['finished'] == success, f'Execução {eid} divergente')
        if not success:
            require(e['data']['resultData']['lastNodeExecuted'] == 'Buscar cards para mover1', f'Falha {eid} fora do nó auxiliar')
        executions[eid] = e
        summaries.append({'id': eid, 'teste': label, 'status': e['status'], 'modo': mode, 'duracao_s': (instant(e['stoppedAt']) - instant(e['startedAt'])).total_seconds()})
    rows = load(data / 'bot_interactions.json')
    by_id = {r['id']: r for r in rows}
    require(len(rows) == 9 and set(by_id) == set(range(235,244)), 'Linhas exportadas divergentes')
    for rid, eid, action in [(236,582,'criar_passos'),(238,583,'ai'),(239,584,'listar_execucao'),(241,585,'criar_passos'),(243,586,'mover_card')]:
        row, trigger = by_id[rid], item(executions[eid], 'Telegram Trigger')
        payload = row['raw_payload']
        require(row['direction'] == 'user' and row['action'] == action and payload['update_id'] == trigger['update_id'] and payload['message']['message_id'] == trigger['message']['message_id'] and row['user_message'] == trigger['message']['text'], f'Vínculo de mensagem divergente: linha {rid}')
        require(item(executions[eid], 'Code in JavaScript3')['action'] == action, f'Roteamento divergente: {eid}')
    require('nome no Trello' in reply(executions[587], 'Send a text message1'), 'TF01: pergunta de vínculo ausente')
    linked = item(executions[588], 'Execute a SQL query1')
    trigger = item(executions[588], 'Telegram Trigger')
    require(str(linked['telegram_id']) == str(trigger['message']['from']['id']) and linked['trello_name'] == trigger['message']['text'] and 'Cadastro vinculado com sucesso' in reply(executions[588], 'Send a text message5'), 'TF01: vínculo divergente')
    require(not ({'Log mensagem usuário', 'Log resposta IA'} & set(runs(executions[587]))) and not ({'Log mensagem usuário', 'Log resposta IA'} & set(runs(executions[588]))), 'TF01: fluxo de log inesperado')
    print('TF01: solicitação de vínculo e confirmação localizadas nas duas execuções.')
    ai = item(executions[583], 'AI Agent')['output']
    row = by_id[237]
    require(bool(ai) and row['direction'] == 'ai' and row['action'] == 'ai_response' and row['bot_response'] == ai and row['raw_payload']['output'] == ai and row['user_message'] == by_id[238]['user_message'] and bool(reply(executions[583], 'Send a text message')), 'TF02/TF03: resposta ou registro divergente')
    require(sum(r['user_message'] == by_id[238]['user_message'] for r in rows) == 2, 'TF03: quantidade de linhas da interação divergente')
    agent_ms = runs(executions[583])['AI Agent'][0]['executionTime']
    print(f'TF02/TF03: resposta e duas linhas relacionadas; agente: {agent_ms / 1000:.3f} s.')
    listing = reply(executions[584], 'Send a text message10')
    require('Teste WS-001' in listing and 'Cartão criado para o teste preliminar de integração.' in listing and by_id[239]['bot_response'] is None, 'TF04: listagem ou registro divergente')
    print('TF04: listagem por status localizada; ressalva original mantida.')
    prelim = load(data / 'trello_card_prelim_ws001.json')
    actions = load(data / 'trello_log_teste.json')
    cards = {}
    for eid, rid, title, history in [(582,235,'Teste WS-001',prelim),(585,240,'Teste WS-002',actions)]:
        e = executions[eid]
        card = item(e, 'HTTP Request2')
        params = item(e, 'Montar card do passo')
        cid = card['id']
        row = by_id[rid]
        require(card['name'] == params['titulo'] == title and params['trello_member_id'] in card['idMembers'] and row['direction'] == 'trello' and row['action'] == 'criar_passo' and row['trello_card_id'] == row['raw_payload']['id'] == cid and row['trello_list_to'] == 'A FAZER', f'{eid}: criação divergente')
        create = [a for a in history if a['type'] == 'createCard' and a['data']['card']['id'] == cid]
        member = [a for a in history if a['type'] == 'addMemberToCard' and a['data']['card']['id'] == cid]
        require(len(create) == len(member) == 1 and create[0]['data']['list']['id'] == card['idList'] and create[0]['data']['list']['name'].casefold() == 'a fazer' and member[0]['data']['idMember'] == params['trello_member_id'], f'{eid}: histórico Trello divergente')
        require(instant(e['startedAt']) <= instant(create[0]['date']) <= instant(e['stoppedAt']), f'{eid}: data de criação fora da execução')
        require(title in reply(e, 'Send a text message6'), f'{eid}: resposta da criação divergente')
        cards[title] = cid
    e = executions[586]
    card = item(e, 'HTTP Request3')
    row = by_id[242]
    move = [a for a in actions if a['type'] == 'updateCard' and a['data']['card']['id'] == cards['Teste WS-002'] and 'listAfter' in a['data']]
    require(len(move) == 1 and card['id'] == row['trello_card_id'] == row['raw_payload']['id'] == cards['Teste WS-002'] and row['action'] == 'mover_card' and row['direction'] == 'trello' and row['trello_list_to'] == 'EM ANDAMENTO', 'TF06: movimentação divergente')
    require(move[0]['data']['listBefore']['name'].casefold() == 'a fazer' and move[0]['data']['listAfter']['name'].casefold() == 'em andamento' and move[0]['data']['listAfter']['id'] == card['idList'] and instant(e['startedAt']) <= instant(move[0]['date']) <= instant(e['stoppedAt']), 'TF06: histórico de movimentação divergente')
    require('Teste WS-002' in reply(e,'Send a text message9'), 'TF06: resposta divergente')
    print('Preliminar/TF05/TF06: criação, atribuição e movimentação relacionadas ao histórico Trello e ao banco.')
    print('4 falhas auxiliares preservadas; 7 execuções bem-sucedidas; 9 linhas de banco exportadas.')
    paths = sorted(p for p in BASE.rglob('*') if p.is_file() and p.suffix in ('.json','.sql','.md'))
    report = {'natureza':'conferencia retrospectiva de evidencias; nao reexecuta integracao', 'execucoes':summaries, 'linhas_banco':sorted(by_id), 'duracao_agente_ms':agent_ms, 'testes':{'PRELIM':'evidencias relacionadas','TF01':'evidencias relacionadas','TF02':'resposta localizada; qualidade nao avaliada','TF03':'duas linhas relacionadas','TF04':'listagem por status; ressalva original','TF05':'evidencias relacionadas','TF06':'evidencias relacionadas'}, 'sha256_arquivos_lidos_e_documentacao':{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    dest.mkdir(parents=True, exist_ok=False)
    (dest / 'conferencia_integracao.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
    print('Conferência concluída. Nenhum serviço acessado ou arquivo original alterado.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'ERRO: {exc}', file=sys.stderr)
        sys.exit(1)
