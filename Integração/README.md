# Integração: fluxo operacional (n8n)

Esta pasta contém o workflow do [n8n](https://n8n.io) que implementa a camada de **coleta de dados** do WorkSense: um bot do Telegram que conversa com um agente de IA local, gerencia tarefas no Trello e registra todas as interações no PostgreSQL.

O workflow não calcula scores nem emite sinalizações. Essas etapas pertencem aos módulos analíticos descritos no [README principal](../README.md).

> [!NOTE]
> Para reproduzir os testes funcionais documentados no TCC, consulte a [Etapa 09 — Integração operacional](../Reproducao/Etapa09/09_Integracao_Operacional.md), que utiliza a configuração experimental preservada e o esquema do banco de dados efetivamente utilizado nos testes.

## Fluxo no n8n

<img width="1455" height="699" alt="image" src="https://github.com/user-attachments/assets/e1a2b0a9-fa67-4260-a77e-1f460ff6e4bc" />

## Como funciona

1. O **Telegram Trigger** recebe a mensagem.
2. O fluxo consulta o PostgreSQL para verificar se o usuário já está vinculado a um membro do Trello. Se não estiver, pede o nome do usuário no Trello e faz o vínculo.
3. Com o usuário vinculado, a mensagem é classificada por regras de texto e segue para uma das ações:

| Ação | Exemplo de mensagem | O que faz |
| --- | --- | --- |
| Listar tarefas | `minhas tarefas` | Lista os cards atribuídos ao usuário |
| Listar passos | `listar a fazer`, `listar em andamento`, `listar concluido`, `meus passos` | Lista os passos por status ou em resumo geral |
| Criar passo | `Título: ...` e `Descrição: ...` | Cria um card em *A FAZER* (descrição com ao menos 20 caracteres) |
| Mover card | `mover Tela do carrinho para em andamento` | Move o card entre *A FAZER*, *EM ANDAMENTO* e *CONCLUÍDO* |
| Conversa | qualquer outra mensagem | Responde pelo agente de IA (Ollama, `qwen2.5:3b`), com memória das últimas 6 mensagens |

4. Mensagens, respostas e eventos de cards são gravados na tabela `bot_interactions`.

## Pré-requisitos

- n8n com os nós LangChain disponíveis
- Bot do Telegram criado pelo [@BotFather](https://t.me/BotFather)
- [Ollama](https://ollama.com) com o modelo baixado: `ollama pull qwen2.5:3b`
- PostgreSQL
- API Key e Token do Trello

## Banco de dados

As colunas abaixo foram deduzidas das queries do fluxo. A tabela `chat_memory` é criada automaticamente pelo nó de memória.

```sql
CREATE TABLE telegram_users (
  id               SERIAL PRIMARY KEY,
  telegram_id      TEXT,
  telegram_name    TEXT,
  trello_name      TEXT NOT NULL,
  trello_member_id TEXT NOT NULL
);

CREATE TABLE bot_interactions (
  id               SERIAL PRIMARY KEY,
  created_at       TIMESTAMPTZ DEFAULT now(),
  telegram_id      TEXT,
  telegram_name    TEXT,
  trello_name      TEXT,
  trello_member_id TEXT,
  direction        TEXT,
  action           TEXT,
  user_message     TEXT,
  bot_response     TEXT,
  trello_card_id   TEXT,
  trello_card_name TEXT,
  trello_list_to   TEXT,
  raw_payload      JSONB
);
```

Cada usuário precisa ser pré-cadastrado com `telegram_id` vazio. O vínculo é feito no primeiro contato com o bot:

```sql
INSERT INTO telegram_users (trello_name, trello_member_id)
VALUES ('nome.no.trello', 'ID_DO_MEMBRO_NO_TRELLO');
```

## Instalação

1. No n8n, importe o [`workflow.json`](workflow.json) (*Workflows → Import from file*).
2. Configure as credenciais nos nós: Telegram, Ollama, Postgres e Trello.
3. Substitua os IDs do Trello pelos do seu board: o ID do board nos nós HTTP *Buscar cards para mover* e *Buscar cards execução*, e os IDs das listas nos nós de código e nos nós HTTP *HTTP Request* e *HTTP Request2*. Para descobri-los, abra o board no Trello e acrescente `.json` ao final da URL.
4. Ative o workflow.

## Segurança

O `workflow.json` contém apenas referências a credenciais, sem tokens ou senhas. Antes de exportar novamente do n8n, confira que nenhum segredo foi colado diretamente nos parâmetros dos nós.
