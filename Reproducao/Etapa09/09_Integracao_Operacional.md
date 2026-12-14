# Etapa 09 — Integração operacional

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa08/08_Analise_Sensibilidade.md">
        <strong>08 — Análise de sensibilidade</strong>
      </a>
    </td>
    <td width="300" align="center">
      <em>Índice de reprodução</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>Guia geral</strong>
      </a>
    </td>
    <td width="300" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa10/10_Rastreabilidade.md">
        <strong>10 — Reprodução centralizada e rastreabilidade</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Esta etapa apresenta a parte do WorkSense que recebe mensagens pelo Telegram, responde aos usuários, registra as interações e permite consultar, criar e movimentar tarefas no Trello. É possível conferir os registros dos testes já realizados ou configurar uma nova instância para repetir os testes funcionais. Essa integração funciona separadamente dos programas que calculam os scores e as sinalizações.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/09_Integracao_Operacional.mp4)**

A integração operacional do WorkSense recebe mensagens pelo Telegram, associa usuários a membros do Trello, encaminha comandos de tarefas por regras do workflow e responde a outras mensagens por meio de um modelo executado pelo Ollama. O PostgreSQL armazena vínculos, memória de conversa e registros das operações previstas no fluxo. Os módulos analíticos são executados separadamente; este workflow não calcula scores nem emite sinalizações.

Esta etapa possui dois procedimentos distintos: a conferência das evidências dos testes de 28/11/2026 e a configuração de uma instância para novos testes funcionais. A primeira pode ser executada sem credenciais ou acesso à rede. A segunda depende dos serviços externos e de um ambiente próprio.

## 1. Arquivos preservados

| Arquivo ou pasta | Finalidade |
|---|---|
| [workflow.json](../../Experimentos/integracao_operacional/configuracao/workflow.json) | Exportação sanitizada da configuração experimental do n8n (36 nós). |
| [schema.sql](../../Experimentos/integracao_operacional/configuracao/schema.sql) | Dump da estrutura efetivamente utilizada no PostgreSQL. |
| [ambiente.md](../../Experimentos/integracao_operacional/configuracao/ambiente.md) | Registro de versões, infraestrutura, credenciais necessárias e configuração. |
| [resultados_testes.md](../../Experimentos/integracao_operacional/resultados_testes.md) | Resultados, ressalvas e relação entre as evidências. |
| [execucoes_n8n](../../Experimentos/integracao_operacional/execucoes_n8n) | Sete execuções bem-sucedidas e quatro execuções auxiliares com erro. |
| [bot_interactions.json](../../Experimentos/integracao_operacional/dados_exportados/bot_interactions.json) | Nove linhas exportadas do PostgreSQL. |
| [trello_card_prelim_ws001.json](../../Experimentos/integracao_operacional/dados_exportados/trello_card_prelim_ws001.json) | Histórico do cartão do teste preliminar. |
| [trello_log_teste.json](../../Experimentos/integracao_operacional/dados_exportados/trello_log_teste.json) | Histórico de criação, atribuição e movimentação dos cartões de teste. |

A pasta [Integração](../../Integração/) contém outra exportação do fluxo e instruções gerais. Para a reprodução experimental, utilize o workflow e o dump da pasta `Experimentos/integracao_operacional/configuracao/`. O esquema descrito na documentação geral foi deduzido das consultas e não deve substituir o dump efetivamente exportado.

Os dados publicados foram sanitizados, preservando os vínculos entre pseudônimos e identificadores. Os valores substituídos por marcadores não são credenciais utilizáveis.

## 2. Conferência das evidências preservadas

Na raiz do repositório, com o ambiente da [Etapa 01](../Etapa01/01_Configuracao.md) ativado, execute:

```powershell
python -B Reproducao/Etapa09/verificar_integracao.py --saida "../WorkSense-Resultados/Etapa09/evidencias"
```

O script utiliza somente a biblioteca padrão do Python. A pasta de saída deve ser nova e estar fora do repositório. Nenhum arquivo de entrada é alterado.

A conferência relaciona os registros por identificadores da mensagem do Telegram, identificadores dos cartões, ações, conteúdo registrado e horários. Também verifica a presença das tabelas no dump SQL, a configuração de armazenamento de execuções, as conexões do agente e os estados registrados das execuções. O dump não é executado nesse modo. O resultado `conferencia_integracao.json` contém o resumo, as durações e os SHA-256 calculados dos arquivos preservados, para rastreabilidade da conferência atual. Esses hashes não são apresentados como um congelamento histórico da integração.

Resultado esperado:

```text
Workflow: 36 nós; registro de sucesso/erro; agente com modelo e memória, sem ferramentas.
Dump SQL: três tabelas identificadas (não executado).
TF01: solicitação de vínculo e confirmação localizadas nas duas execuções.
TF02/TF03: resposta e duas linhas relacionadas; agente: 611.508 s.
TF04: listagem por status localizada; ressalva original mantida.
Preliminar/TF05/TF06: criação, atribuição e movimentação relacionadas ao histórico Trello e ao banco.
4 falhas auxiliares preservadas; 7 execuções bem-sucedidas; 9 linhas de banco exportadas.
Conferência concluída. Nenhum serviço acessado ou arquivo original alterado.
```

### Relação dos testes e evidências

| Teste | Execução n8n | Linhas do banco | Evidência observada |
|---|---:|---|---|
| Preliminar | 582 | 235, 236 | Criação e atribuição do cartão Teste WS-001. |
| TF01 | 587, 588 | — | Solicitação de nome no Trello e confirmação de vínculo. |
| TF02 | 583 | 237, 238 | Resposta do agente à pergunta sobre commit no Git. |
| TF03 | 583 | 237, 238 | Duas linhas relativas à mesma interação, sem duplicação no conjunto exportado. |
| TF04 | 584 | 239 | Listagem de cartões em A FAZER, incluindo Teste WS-001. Aprovado com ressalva. |
| TF05 | 585 | 240, 241 | Criação e atribuição do cartão Teste WS-002. |
| TF06 | 586 | 242, 243 | Movimentação de Teste WS-002 para EM ANDAMENTO. |

TF02 e TF03 utilizam a mesma execução. As execuções 577, 579, 580 e 581 são falhas do nó auxiliar temporário `Buscar cards para mover1`, preservadas no repositório; não correspondem aos testes funcionais da tabela.

A conferência é retrospectiva. Ela demonstra a correspondência interna dos registros publicados, sem realizar novas chamadas às APIs ou verificar o estado atual dos serviços.

## 3. Configuração para novos testes funcionais

### 3.1. Ambiente necessário

A instalação original utilizou uma VPS com serviços em Docker. As versões registradas na documentação operacional são n8n 2.18.4 e PostgreSQL 16.13. O nó AI Agent utiliza typeVersion 3.1; o nó Postgres, 2.6; os nós Telegram e Telegram Trigger, 1.2. O modelo é `qwen2.5:3b`, executado no Ollama com opções padrão (`options = {}`). A memória utiliza a tabela `chat_memory` com janela de 6 mensagens.

A documentação operacional ainda possui campos pendentes para o hardware, a versão do Ollama e os nomes das variáveis de ambiente da instância original. Não é possível reconstruir integralmente a infraestrutura original somente com os arquivos publicados. Os passos abaixo orientam a configuração funcional em uma instância separada, não a restauração exata da VPS.

Disponibilize n8n com os nós LangChain, PostgreSQL e Ollama em uma rede na qual o n8n consiga acessar ambos os serviços. O Telegram Trigger precisa de um webhook público HTTPS. Configure o endereço externo e o proxy da nova instância de acordo com sua implantação; não reutilize endereços privados ou credenciais dos autores.

Utilize um bot, um quadro Trello, um usuário e um banco exclusivos para os testes. Isso evita modificar cartões, vínculos ou registros reais. Mantenha o workflow inativo até concluir a configuração.

### 3.2. Preparação do modelo e do banco

Na máquina ou no contêiner do Ollama, disponibilize o modelo:

```text
ollama pull qwen2.5:3b
ollama list
```

Registre a versão do Ollama e a identificação do modelo efetivamente instalado. A disponibilidade da mesma tag não comprova igualdade dos pesos do modelo entre instalações.

Crie um banco vazio e aplique o dump. Por exemplo, a partir da raiz do repositório, com o cliente `psql` instalado e um banco `worksense_reproducao` previamente criado:

```powershell
psql -h localhost -p 5432 -U USUARIO_TESTE -d worksense_reproducao -v ON_ERROR_STOP=1 -f Experimentos/integracao_operacional/configuracao/schema.sql
```

Substitua host, porta e usuário conforme sua instalação. A senha deve ser fornecida pelo mecanismo de autenticação do cliente, sem incluí-la no comando ou no repositório. O usuário precisa ter permissão para criar as tabelas e sequências no banco de teste.

O dump cria `telegram_users`, `bot_interactions` e `chat_memory`. Não contém os dados experimentais. Cadastre um usuário de teste com o nome e o identificador reais do membro no quadro de teste, deixando `telegram_id` inicialmente nulo:

```sql
INSERT INTO public.telegram_users (trello_name, trello_member_id)
VALUES ('nome_usuario_teste', 'ID_MEMBRO_TRELLO_TESTE');
```

Use o nome de usuário do Trello aceito pelo workflow (4 a 30 caracteres; letras minúsculas, números, ponto, hífen ou sublinhado). Não utilize os pseudônimos das evidências como se fossem credenciais ou membros reais.

### 3.3. Importação do workflow e credenciais

Importe o arquivo `Experimentos/integracao_operacional/configuracao/workflow.json` pelo n8n. A exportação original indica `active: true`; confirme que a cópia importada permanece inativa antes de reconfigurar os nós.

Crie ou reassocie as credenciais dos seguintes tipos:

| Nome registrado | Tipo | Dados necessários |
|---|---|---|
| Telegram account 2 | Telegram API | Token de um bot de teste criado no BotFather. |
| Postgres account | Postgres | Host, porta, banco, usuário e senha do banco de teste. |
| Ollama account | Ollama | URL do Ollama acessível a partir do n8n. |
| Trello account | Trello API | API key e token com acesso ao quadro de teste. |

Os nomes podem ser diferentes na nova instância, desde que todos os nós sejam reassociados às credenciais corretas. Não inclua valores de credenciais no Git, nos relatórios ou nas gravações. Em contêineres distintos, o endereço do serviço geralmente não é `localhost` do n8n; utilize o endereço resolvível na rede de implantação.

### 3.4. Configuração do quadro Trello

Crie um quadro com as listas A FAZER, EM ANDAMENTO, CONCLUÍDO e TAREFAS. Adicione o membro de teste ao quadro. Obtenha os IDs de quadro e listas com a API do Trello (endpoint `GET /1/boards/{id}/lists`), utilizando credenciais próprias.

Substitua os IDs fixos nos seguintes nós da cópia importada:

| Nó | Alteração |
|---|---|
| `HTTP Request` | ID da lista TAREFAS na URL. |
| `Buscar cards para mover` | ID do quadro na URL. |
| `Buscar cards execução` | ID do quadro na URL. |
| `HTTP Request2` | `idList` da lista A FAZER. |
| `Encontrar card e destino` | IDs no objeto `LISTAS`. |
| `Listar cards execução` | IDs no objeto `LISTAS`. |

Mantenha as demais regras e opções do workflow para reproduzir o comportamento registrado. Confira a conectividade, o modelo, o banco e as credenciais. Mantenha `saveDataSuccessExecution = all` e `saveDataErrorExecution = all`. Ative o workflow somente após essa conferência. Use um bot exclusivo para evitar que outro workflow substitua o webhook da instância de teste.

## 4. Roteiro de novos testes

Os comandos abaixo reproduzem as operações exercitadas historicamente. Execute em uma instância de teste e registre os novos IDs e horários. Os cartões não devem existir antes do teste de criação.

1. **TF01 — Vinculação.** Com o usuário pré-cadastrado e sem vínculo, envie `ola`. Após a solicitação de nome, envie o nome de usuário real do Trello. Verifique a confirmação do bot e a linha de `telegram_users` com o identificador Telegram preenchido.
2. **Preliminar — Criação de cartão.** Envie as duas linhas abaixo em uma única mensagem. Verifique o cartão em A FAZER, sua atribuição ao membro, a resposta do bot e as duas linhas de log.

   ```text
   Título: Teste WS-001
   Descrição: Cartão criado para o teste preliminar de integração.
   ```

3. **TF02 e TF03 — Conversa e registro.** Envie `O que é um commit no Git?`. Verifique a resposta, a passagem pelo AI Agent e as duas linhas relacionadas (`ai` / `ai_response` e `user` / `ai`). Registre a latência. O texto exato e o tempo podem variar; a qualidade factual da resposta não está validada por esses testes.
4. **TF04 — Listagem.** Envie `listar a fazer`. Verifique se a listagem inclui o cartão de teste e sua descrição. Essa operação lista cartões por status e não consulta um cartão individual pelo nome.
5. **TF05 — Criação.** Envie as duas linhas em uma única mensagem:

   ```text
   Título: Teste WS-002
   Descrição: Cartão criado no teste funcional TF05.
   ```

   Verifique a criação em A FAZER, a atribuição ao usuário e os registros de criação.
6. **TF06 — Movimentação.** Envie `mover Teste WS-002 para em andamento`. Verifique o mesmo identificador de cartão na lista EM ANDAMENTO e os registros da movimentação.

A ordem acima inicia pela vinculação para possibilitar uma nova execução em banco vazio. Historicamente, o teste preliminar e TF02–TF06 foram realizados antes do TF01, que envolveu desvincular e vincular novamente o usuário. Não é necessário reproduzir essa ordem histórica para demonstrar cada operação em um ambiente novo.

No banco de teste, consulte os registros, por exemplo:

```sql
SELECT id, telegram_id, trello_name, trello_member_id
FROM public.telegram_users ORDER BY id;

SELECT id, direction, action, trello_card_id, trello_list_to, created_at
FROM public.bot_interactions ORDER BY id;
```

Para relacionar cada linha do usuário à execução, compare `raw_payload.update_id` e `raw_payload.message.message_id` com os dados do Telegram Trigger. Para as operações do Trello, compare `trello_card_id` com o retorno do nó HTTP e o histórico do cartão. Exporte as novas execuções antes da limpeza automática do n8n e preserve as falhas que ocorrerem. Armazene os novos registros separadamente e sanitize identificadores pessoais e credenciais antes de compartilhar qualquer exportação.

## 5. Resultados e limites da integração

- O agente possui modelo e memória, sem ferramentas conectadas. As operações Trello são roteadas por regras de texto e pelo Switch. Não se demonstrou uso autônomo de ferramentas pelo modelo.
- O TF02 registrou uma resposta com imprecisões técnicas e 611,508 segundos de execução do agente. A expressão do prompt contém um `=` adicional, documentado nas evidências. O teste confirma a geração e entrega de resposta, não sua correção factual.
- O TF04 foi aprovado com ressalva: listagem por status, sem consulta individual por nome. A resposta da listagem não é armazenada em `bot_response`.
- As interações do TF01 não passam pelo log de mensagens dos usuários vinculados. O comportamento de vinculação com nome inexistente não foi testado originalmente.
- Os horários `created_at` das linhas de usuário representam a gravação ao final do fluxo, não necessariamente a chegada da mensagem. A data e o horário da execução original são registrados em UTC.
- Os testes operacionais verificam a coleta e as operações implementadas. Não demonstram capacidade de identificar alterações comunicacionais ou profissionais em pessoas reais. Os experimentos analíticos utilizam as bases sintéticas descritas na [Etapa 02](../Etapa02/02_Bases_Experimentais.md).

A conferência do modo de evidências pode ser repetida sem a infraestrutura original. Uma nova execução funcional exige configuração própria e deve ser registrada como nova execução, preservando os resultados históricos. Nenhuma correção do comportamento do workflow original é aplicada por esta etapa.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa08/08_Analise_Sensibilidade.md">
        <strong>08 — Análise de sensibilidade</strong>
      </a>
    </td>
    <td width="300" align="center">
      <em>Índice de reprodução</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>Guia geral</strong>
      </a>
    </td>
    <td width="300" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa10/10_Rastreabilidade.md">
        <strong>10 — Reprodução centralizada e rastreabilidade</strong>
      </a>
    </td>
  </tr>
</table>
