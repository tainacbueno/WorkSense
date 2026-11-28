# Resultados dos testes de integração operacional do WorkSense

Data dos testes: 28/11/2026. Todos os horários estão em UTC (Brasil = UTC−3).
Usuário de teste: pseudônimo `trello_user_01` (ver `configuracao/ambiente.md`, seção Sanitização).
Versão do n8n: 2.18.4. Armazenamento de execuções: `saveDataSuccessExecution = all` e `saveDataErrorExecution = all`.

## 1. Teste preliminar (cartão `Teste WS-001`)

Solicitação enviada pelo Telegram:

```
Título: Teste WS-001
Descrição: Cartão criado para o teste preliminar de integração.
```

| Item exigido | Onde está o registro | Disponível |
|---|---|---|
| Solicitação do usuário | `Telegram Trigger`, `message.text` (`PRELIM_exec_582.json`) e `bot_interactions` id 236 (`user_message`) | Sim |
| Ferramenta acionada | Saída `criar_passos` do nó `Switch` e campo `action` do `Code in JavaScript3`. O agente de IA não participou (ver seção 4, item 1). | Sim |
| Parâmetros enviados | Saída de `Montar card do passo` (título, descrição, `trello_member_id`). O `idList` é fixo no nó `HTTP Request2`. | Sim, por derivação |
| Retorno da operação | Saída de `HTTP Request2` (JSON do cartão) e ação `createCard` em `trello_card_prelim_ws001.json` | Sim |
| Identificador do cartão | `6b0b1055fe824994c0ac3ebb` (saída de `HTTP Request2`, `bot_interactions` id 235 e Trello) | Sim |

- Execução n8n: **582**, modo `manual`, `success`, 17:33:08.493 a 17:33:09.773.
- Ação `createCard` no Trello: 17:33:09.114, lista "A fazer". Ação `addMemberToCard`: 17:33:09.172.
- Linhas em `bot_interactions`: 235 (`trello` / `criar_passo`) e 236 (`user` / `criar_passos`).
- Não foi necessário repetir o teste nem alterar o registro de execuções.

## 2. Resultados dos testes funcionais

| ID | Resultado obtido | Aprovado/Falhou | ID da execução n8n | Arquivo de evidência | Observações |
|---|---|---|---|---|---|
| TF01 | Mensagem `ola` de usuário sem vínculo: bot perguntou o nome no Trello. Em seguida, o nome do Trello foi enviado e o bot respondeu "Cadastro vinculado com sucesso". O `UPDATE ... RETURNING` retornou a linha vinculada. | Aprovado | 587 (pergunta) e 588 (vinculação), ambas `webhook` | `execucoes_n8n/TF01_exec_587.json`, `TF01_exec_588.json` | Teste feito desvinculando (`telegram_id = NULL`) e vinculando de novo o mesmo usuário. As mensagens do TF01 não geram linha em `bot_interactions`, pois o log só roda para usuários já vinculados. |
| TF02 | Pergunta "O que é um commit no Git?". O bot respondeu com uma explicação sobre commits no Git. | Aprovado | 583 (`webhook`) | `execucoes_n8n/TF02_exec_583.json` | O nó `AI Agent` levou 611.508 ms (cerca de 10 min 12 s) de 612.131 ms totais. A resposta contém imprecisões técnicas. O modelo recebeu o texto com um `=` no início (seção 4, item 2). |
| TF03 | Duas linhas gravadas para a interação do TF02, sem duplicatas: id 237 (`ai` / `ai_response`, com a resposta) e id 238 (`user` / `ai`, com a pergunta). | Aprovado | 583 | `dados_exportados/bot_interactions.json` | As duas linhas têm `created_at` 19:11:37, o fim da execução. A hora de chegada da mensagem é o `startedAt` da execução (19:01:25). |
| TF04 | Mensagem `listar a fazer`. O bot listou os cartões de A FAZER atribuídos ao usuário, incluindo `Teste WS-001` com a descrição "Cartão criado para o teste preliminar de integração.", conforme os dados do Trello. | Aprovado, com ressalva | 584 (`webhook`) | `execucoes_n8n/TF04_exec_584.json` | O sistema lista cartões por status e não consulta um cartão pelo nome. O comando "informações sobre o cartão Teste WS-001" cairia no agente de IA, que não tem acesso ao Trello. A interpretação do TF04 deve ser confirmada. Linha 239 de `bot_interactions` (`listar_execucao`), sem `bot_response`. |
| TF05 | Criação de `Teste WS-002` com a descrição "Cartão criado no teste funcional TF05.". Cartão criado em A FAZER e atribuído ao usuário. Bot respondeu "Passo criado em A FAZER". | Aprovado | 585 (`webhook`) | `execucoes_n8n/TF05_exec_585.json`, `dados_exportados/trello_log_teste.json` | ID do cartão `6b0b34ea6585c0521938c13a`. `createCard` às 20:09:14.663. Linhas 240 (`trello` / `criar_passo`) e 241 (`user` / `criar_passos`). A lista de destino é fixa (A FAZER). |
| TF06 | Mensagem `mover Teste WS-002 para em andamento`. Cartão movido de A fazer para Em andamento. Bot respondeu "Card movido com sucesso: Teste WS-002 → EM ANDAMENTO". | Aprovado | 586 (`webhook`) | `execucoes_n8n/TF06_exec_586.json`, `dados_exportados/trello_log_teste.json` | `updateCard` às 20:09:49.268, com `listBefore` "A fazer" e `listAfter` "Em andamento". Linhas 242 (`trello` / `mover_card`) e 243 (`user` / `mover_card`). |

## 3. Relação entre os registros

| Teste | Execução n8n (início, fim) | Linhas em `bot_interactions` | Ação no Trello |
|---|---|---|---|
| Preliminar | 582 (17:33:08.493 a 17:33:09.773) | 235, 236 | `createCard` 17:33:09.114 (WS-001) |
| TF02 e TF03 | 583 (19:01:25.186 a 19:11:37.317) | 237, 238 | |
| TF04 | 584 (20:07:48.784 a 20:07:49.510) | 239 | |
| TF05 | 585 (20:09:14.376 a 20:09:15.291) | 240, 241 | `createCard` 20:09:14.663 (WS-002) |
| TF06 | 586 (20:09:48.814 a 20:09:49.857) | 242, 243 | `updateCard` 20:09:49.268 (WS-002) |

Como relacionar os registros:

- Nas linhas `user`, o `update_id` e o `message_id` do Telegram, dentro de `raw_payload`, são iguais aos do `Telegram Trigger` da execução. Isso foi conferido para as linhas 238, 239, 241 e 243.
- Nas linhas `trello`, o `raw_payload` é a resposta do Trello. A relação com a execução é feita por `trello_card_id` e pelo horário.
- Não existe uma coluna com o ID da execução n8n em `bot_interactions`.

## 4. Falhas e comportamentos inesperados

1. **O agente não aciona ferramentas.** O `AI Agent` só tem o modelo e a memória. A escolha da operação do Trello é feita por palavras-chave no nó `Code in JavaScript3` e pelo `Switch`. A opção `Return Intermediate Steps` não se aplica, e o registro da "ferramenta" é o valor de `action` e o ramo do `Switch`. O system prompt manda "usar Trello", mas não existe ferramenta, então um pedido em linguagem natural cai no modelo.
2. **Prompt com `=` extra.** O texto enviado ao modelo foi `=O que é um commit no Git?`. O campo do agente e a chave de sessão da memória estão como `=={{ ... }}`. Isso aparece em `TF02_exec_583.json`.
3. **Latência da IA.** O modelo `qwen2.5:3b` levou cerca de 10 minutos para responder no TF02. As demais operações levaram entre 0,4 e 1,3 s.
4. **Horário das linhas `user`.** O `Log mensagem usuário` roda por último na execução, então o `created_at` dessas linhas é o fim da execução e não a chegada da mensagem.
5. **Nome da ação inconsistente.** A linha do usuário grava `criar_passos` e a linha do cartão grava `criar_passo`.
6. **Respostas de listagem não são registradas.** `bot_response` fica vazio nas ações `listar_execucao` e `listar_tarefas`.
7. **Execuções com erro: 577, 579, 580 e 581.** Todas `manual`, de um nó auxiliar temporário (`Buscar cards para mover1`) usado para listar as listas do quadro. Erro `NodeApiError: The resource you are requesting could not be found`. Não fazem parte dos testes funcionais, e foram preservadas como pede o roteiro. O nó foi removido do workflow depois, e as demais execuções não foram afetadas.
8. **Não testado.** Vinculação com um nome do Trello inexistente. Há risco de o usuário não receber resposta, porque o `UPDATE ... RETURNING` pode não devolver linhas.
