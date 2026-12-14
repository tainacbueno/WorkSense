# Histórico da base de desenvolvimento do WorkSense (DEV)

## 1. Delineamento e geração dos dados

A base de desenvolvimento foi construída para examinar o comportamento dos indicadores, scores e sinalizações do WorkSense em condições simuladas. Foram definidos quatro perfis, correspondentes às seguintes condições experimentais:

| Perfil | Dimensão comunicacional | Dimensão profissional |
| --- | --- | --- |
| A | Estável | Estável |
| B | Alterada | Estável |
| C | Estável | Alterada |
| D | Alterada | Alterada |

O período de referência (baseline) compreende 1 a 30 de maio de 2026, e o período de comparação, 31 de maio a 14 de junho de 2026. As condições experimentais foram estabelecidas antes da geração dos dados.

### Mensagens

As 800 mensagens foram geradas integralmente pelo ChatGPT, mediante instruções sucessivas. Não foram utilizados conjuntos de dados de conversas reais como referência para a geração. As instruções priorizaram interações naturais, diversidade nas formas de escrita e coerência com as condições de cada perfil.

Para os perfis B e D, buscou-se introduzir mudanças sutis na forma de comunicação no período de comparação. Nos perfis A e C, buscou-se manter o padrão comunicacional entre os períodos.

Evitou-se solicitar diretamente que as mensagens fossem mais positivas ou negativas ou utilizar frases com manifestações emocionais excessivamente explícitas. As alterações foram orientadas qualitativamente, sem metas numéricas de polaridade ou extensão das mensagens.

### Registros profissionais

Os eventos profissionais foram gerados pelo ChatGPT com base na estrutura de `Trello-base-log.json`, arquivo exportado de um quadro do Trello utilizado pelos integrantes do projeto.

O arquivo simulado `trello_log_simulado_4perfis.json` contém eventos de criação, atribuição, movimentação, conclusão e reabertura de cartões, além de alterações de prazos e checklists. Os cartões simulados foram representados em JSON, sem criação de cartões em um quadro real.

Para os perfis C e D, foram introduzidas ocorrências de atraso, pendências e retrabalho no período de comparação. A distribuição observada está apresentada na seção seguinte. Nos perfis A e B, os registros profissionais não apresentaram atrasos, retrabalho ou pendências de checklist nos períodos analisados.

## 2. Distribuição da base consolidada

### Registros comunicacionais

| Perfil | Período | Mensagens | Dias com mensagens | Mín.–máx./dia |
| --- | --- | ---: | ---: | --- |
| A | Referência | 133 | 20 | 4–10 |
| A | Comparação | 67 | 10 | 5–9 |
| B | Referência | 138 | 20 | 4–10 |
| B | Comparação | 62 | 10 | 5–9 |
| C | Referência | 132 | 20 | 4–10 |
| C | Comparação | 68 | 10 | 4–10 |
| D | Referência | 139 | 20 | 5–10 |
| D | Comparação | 61 | 10 | 4–8 |

Fonte: `Logs/mensagens_simuladas_4perfis_v2.json`.

### Registros profissionais

| Perfil | Período | Elegíveis | Entregues | Atrasados | Vencidos abertos | Retrabalho | Checklist incompleto |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Referência | 7 | 7 | 0 | 0 | 0 | 0 |
| A | Comparação | 6 | 6 | 0 | 0 | 0 | 0 |
| B | Referência | 7 | 7 | 0 | 0 | 0 | 0 |
| B | Comparação | 6 | 6 | 0 | 0 | 0 | 0 |
| C | Referência | 7 | 7 | 2 | 0 | 0 | 0 |
| C | Comparação | 6 | 4 | 3 | 2 | 1 | 0 |
| D | Referência | 7 | 7 | 0 | 0 | 0 | 0 |
| D | Comparação | 6 | 5 | 2 | 1 | 1 | 1 |

Fonte: `Logs/indicadores_profissional_periodos.json`.

Os cartões atrasados correspondem aos cartões entregues após o prazo. O retrabalho considera cartões com reabertura ou retorno no fluxo, conforme os indicadores profissionais. As pendências de checklist são consideradas nos cartões concluídos. Essas categorias não são mutuamente exclusivas.

O arquivo de eventos profissionais contém 56 cartões. A soma das contagens de cartões elegíveis por perfil e período é 52.

O retrabalho do perfil C no período de comparação corresponde a um cartão reaberto. O perfil D apresenta um cartão com retorno no fluxo, sem reabertura.

### Caracterização posterior das mensagens

| Perfil | Palavras/mensagem (ref.) | Palavras/mensagem (comp.) | Mensagens negativas (ref.) | Mensagens negativas (comp.) |
| --- | ---: | ---: | ---: | ---: |
| A | 22,69 | 21,87 | 1/133 (0,75%) | 2/67 (2,99%) |
| B | 21,60 | 19,26 | 2/138 (1,45%) | 7/62 (11,29%) |
| C | 20,56 | 19,91 | 2/132 (1,52%) | 0/68 (0,00%) |
| D | 20,60 | 19,18 | 3/139 (2,16%) | 5/61 (8,20%) |

Fonte: `Logs/indicadores_chat.json`, na versão posterior à correção do baseline.

A extensão média corresponde à soma de `totalWords` dividida pelo número de mensagens no período. A proporção de mensagens classificadas como negativas corresponde à soma de `sentimentLabelCounts.NEG` dividida pelo número de mensagens.

Esses valores foram obtidos durante o processamento e não correspondem a metas estabelecidas na geração dos dados ou a rótulos independentes.

## 3. Refinamento e versões da base

A geração das mensagens envolveu sucessivas revisões qualitativas. Entre os problemas identificados estavam a repetição de frases e estruturas entre usuários, inclusive mensagens que se diferenciavam pela substituição de poucas palavras, e a pouca diferenciação das formas de escrita. As revisões procuraram tornar as interações mais naturais e preservar as condições experimentais planejadas.

Parte do refinamento ocorreu após a inspeção dos indicadores e scores preliminares. No perfil C, mensagens sobre dificuldades na execução de tarefas apresentavam alterações comunicacionais incompatíveis com a estabilidade planejada. A redação dessas mensagens foi revista para preservar os relatos de dificuldades profissionais, evitando alterações excessivas no tom e na forma de comunicação.

As duas versões preservadas apresentam as seguintes diferenças:

| Característica | `mensagens_simuladas_4perfis.json` | `mensagens_simuladas_4perfis_v2.json` |
| --- | --- | --- |
| Mensagens | 800 | 800 |
| Mensagens por perfil | 200 | 200 |
| Dias com mensagens por perfil | 45 | 30 |
| Mensagens nos fins de semana | Sim | Não |

A comparação dos registros pelo identificador da mensagem mostra que o texto, a data e o horário foram modificados nos 800 registros. Os identificadores das mensagens e dos usuários, os nomes registrados, os cenários e os períodos experimentais foram preservados.

A versão `mensagens_simuladas_4perfis_v2.json` corresponde à base consolidada utilizada nas análises da DEV.

## 4. Limitações do registro e finalidade da base

Os prompts completos, a versão exata do modelo e os parâmetros de geração não foram registrados sistematicamente. Durante o refinamento, os arquivos intermediários foram substituídos para manter os nomes utilizados pelo código.

Por esse motivo, não foi possível recuperar todas as etapas, determinar quantas mensagens e cartões foram alterados especificamente após a inspeção dos resultados preliminares ou reproduzir os scores imediatamente anteriores e posteriores a cada ajuste.

As diferenças entre as duas versões preservadas representam o conjunto de modificações observáveis, sem permitir atribuí-las integralmente à inspeção dos resultados preliminares.

A DEV foi utilizada para desenvolver e refinar o método, explorar parâmetros e examinar o comportamento dos indicadores, scores e sinalizações. A utilização dos resultados preliminares durante esse processo caracteriza suas análises como exploratórias.

Os resultados permitem examinar a coerência interna do método e sua sensibilidade aos parâmetros, mas não constituem uma avaliação independente da capacidade de sinalização.

Os dados consolidados foram mantidos inalterados durante os testes de sensibilidade. A calibração formal do limiar comunicacional e a avaliação independente foram realizadas posteriormente, utilizando as bases CAL e TST, respectivamente.

## 5. Identificação dos arquivos

Os hashes SHA-256 abaixo identificam as versões dos arquivos utilizadas na documentação original da base de desenvolvimento. O hash dos indicadores comunicacionais corresponde à saída posterior à correção do baseline.

| Arquivo | SHA-256 |
| --- | --- |
| `mensagens_simuladas_4perfis.json` | `6ae5f3aa45c5a5d6cd1ede266db56aa3783f301993a67a00be77c4ddec267707` |
| `mensagens_simuladas_4perfis_v2.json` | `6b5379e1a7dbd55802901ccb808888817b676831d544660ac39b2729d0985e01` |
| `trello_log_simulado_4perfis.json` | `6f88d96c5ec8a6a55531dd4176047825f861296c25105bcc2abec5153d062f1f` |
| `indicadores_chat.json` | `22ee3a9ea9d432eb643e3cd5a2b9a38bcb42c337242f4b8ab938811d7eb219c7` |
| `indicadores_profissional_periodos.json` | `01a17351e959b2e9c87edbae5a4425e150be22fa4b58c65aa5f4af2e77e24bb1` |

## 6. Reprodução das análises

A conferência dos arquivos de entrada está documentada na [Etapa 02 — Bases experimentais](../Reproducao/Etapa02/02_Bases_Experimentais.md).

Os procedimentos para reproduzir o processamento, os cálculos, as análises exploratórias e as visualizações da base consolidada estão disponíveis na [Etapa 03 — Desenvolvimento e avaliação exploratória](../Reproducao/Etapa03/03_Desenvolvimento.md).
