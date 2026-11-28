# Ambiente de execução do WorkSense

Itens marcados com **A PREENCHER** dependem de dados do servidor que ainda não foram coletados.

## 1. Infraestrutura

- Servidor: VPS (Hostinger), com os serviços em Docker.
- Contêineres: `n8n-n8n-1` (`n8nio/n8n`), `n8n-traefik-1` (`traefik:v2.11`, proxy HTTPS), `tcc-postgres` (`postgres:16`), `ollama` (`ollama/ollama`), além do backend e do frontend do sistema.
- Hardware (CPU, memória, GPU): **A PREENCHER**.
- Versão do Ollama: **A PREENCHER**.

## 2. Versões

| Componente | Versão |
|---|---|
| n8n | 2.18.4 |
| PostgreSQL | 16.13 (`pg_dump` 16.13) |
| Nó AI Agent | typeVersion 3.1 |
| Nó Postgres | typeVersion 2.6 |
| Nó Telegram / Telegram Trigger | typeVersion 1.2 |

## 3. Modelo de IA do agente

- Provedor: Ollama (nó `Ollama Chat Model`).
- Modelo: `qwen2.5:3b`.
- Opções do modelo: nenhuma (`options = {}`), ou seja, parâmetros padrão do Ollama (temperatura, contexto e demais).
- Memória: `Postgres Chat Memory`, tabela `chat_memory`, janela de 6 mensagens, chave de sessão derivada do ID do Telegram do usuário.
- Prompt do sistema: está em `workflow.json`, no nó `AI Agent`.
- O agente não tem ferramentas conectadas. As operações do Trello são feitas por regras no workflow (nó `Code in JavaScript3` e `Switch`).

## 4. Credenciais necessárias (sem valores)

Crie estas credenciais no n8n com os nomes que o `workflow.json` usa:

| Credencial no n8n | Tipo | O que é preciso |
|---|---|---|
| Telegram account 2 | Telegram API | Token do bot, criado no BotFather |
| Postgres account | Postgres | Host, porta, banco, usuário e senha do banco do WorkSense |
| Ollama account | Ollama | URL do serviço Ollama acessível pelo n8n |
| Trello account | Trello API | API key e token do Trello, com acesso ao quadro |

No `workflow.json` exportado, os IDs das credenciais estão como `REDACTED`. Ao importar, reassocie cada nó à credencial correspondente.

## 5. Configurações e variáveis de ambiente

- O Telegram Trigger precisa de uma URL pública em HTTPS para o webhook. No n8n isso costuma ser configurado com a variável `WEBHOOK_URL` e o proxy reverso (**a confirmar na instância**).
- Variáveis de ambiente do n8n usadas na instância (somente nomes): **A PREENCHER**.
- O workflow define no próprio arquivo `saveDataSuccessExecution = all` e `saveDataErrorExecution = all`. Não depende do padrão da instância.
- Por padrão, o n8n apaga execuções antigas (limpeza automática). Exporte as execuções antes disso.

## 6. Banco de dados

1. Crie o banco e aplique `schema.sql` (tabelas `telegram_users`, `bot_interactions` e `chat_memory`).
2. Cadastre cada usuário na tabela `telegram_users` **sem** `telegram_id`, que é preenchido na vinculação pelo Telegram:

```sql
INSERT INTO telegram_users (trello_name, trello_member_id)
VALUES ('<nome_de_usuario_no_trello>', '<id_do_membro_no_trello>');
```

O `trello_name` deve ter de 4 a 30 caracteres, só com letras minúsculas, números, ponto, hífen ou sublinhado. O `telegram_id` é único.

## 7. Trello

O workflow usa IDs fixos no código. Ao reproduzir com outro quadro, troque os valores abaixo:

| Nó | O que trocar |
|---|---|
| `HTTP Request` ("minhas tarefas") | ID da lista TAREFAS, na URL |
| `Buscar cards para mover` | ID do quadro, na URL |
| `Buscar cards execução` | ID do quadro, na URL |
| `HTTP Request2` | Parâmetro `idList` (lista A FAZER) |
| `Encontrar card e destino` | Objeto `LISTAS` (A FAZER, EM ANDAMENTO, CONCLUÍDO) |
| `Listar cards execução` | Objeto `LISTAS` (A FAZER, EM ANDAMENTO, CONCLUÍDO) |

Os IDs podem ser obtidos pela API do Trello (`GET /1/boards/{id}/lists`). O quadro precisa ter as listas A FAZER, EM ANDAMENTO, CONCLUÍDO e TAREFAS, e o usuário de teste precisa ser membro dele.

## 8. Comandos aceitos pelo bot (validados nos testes)

| Operação | Mensagem |
|---|---|
| Vincular usuário | Qualquer mensagem de um usuário sem vínculo, e depois o nome de usuário do Trello |
| Pergunta ao agente | Qualquer texto que não corresponda aos comandos abaixo |
| Listar por status | `listar a fazer`, `listar em andamento`, `listar concluido`, `listar geral` |
| Minhas tarefas | `minhas tarefas` (lista TAREFAS) |
| Criar cartão | `Título: ...` e `Descrição: ...` (descrição com 20 caracteres ou mais). O cartão sempre é criado em A FAZER. |
| Mover cartão | `mover <nome do cartão> para a fazer`, `para em andamento` ou `para concluido` |

## 9. Alterações feitas para os testes

1. Armazenamento de execuções: `saveDataSuccessExecution` e `saveDataErrorExecution` definidos como `all` no workflow.
2. Foi criado temporariamente o nó auxiliar `Buscar cards para mover1`, para listar as listas de um quadro. Ele não estava ligado ao fluxo e foi removido. Suas execuções com erro (577, 579, 580 e 581) estão em `execucoes_n8n/`. A comparação entre a versão do teste preliminar e o `workflow.json` final mostra que a única diferença é a remoção desse nó.
3. Nenhum ID do Trello foi trocado. Os testes usaram o quadro que o workflow já utiliza ("Teste Movimentação com Bot").
4. TF01: o `telegram_id` do usuário de teste foi definido como `NULL` no banco e o usuário foi vinculado de novo pelo Telegram.
5. As execuções foram baixadas pela API pública do n8n, o banco foi exportado com `psql` e o histórico do Trello pela API do Trello.

## 10. Sanitização

Os arquivos deste repositório são cópias sanitizadas pelo script `sanitizar.py`, com os originais guardados localmente.

- Nomes, usuários e IDs de pessoas e do bot foram trocados por pseudônimos, sempre os mesmos em todos os arquivos, para manter a relação entre eles. Exemplos: `trello_user_01` (usuário de teste), `1000000001` (ID do Telegram do usuário), `worksense_bot` (bot).
- Avatares foram removidos e IDs de credenciais, `webhookId` e `instanceId` foram trocados por `REDACTED`.
- Parâmetros `key=` e `token=` em URLs, JWTs, tokens do Trello e chaves hexadecimais longas foram substituídos por marcadores.
- Foram mantidos o ID do quadro e das listas do Trello e o ID do workflow, que não são segredos.
- O texto das respostas do modelo também passa pela sanitização. Um exemplo de código com `key=` escrito pelo modelo pode aparecer com `***`.
