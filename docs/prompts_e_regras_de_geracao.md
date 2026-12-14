# Prompts e regras de geração das bases experimentais

Este documento reúne as instruções comportamentais e as regras de geração que diferenciam as condições experimentais do WorkSense. Os trechos literais da geração comunicacional V4 foram extraídos da implementação congelada, sem alteração de conteúdo. A documentação foi consolidada após a avaliação experimental; não constitui um novo protocolo nem modifica os dados, o método ou os congelamentos originais.

## 1. Condições experimentais

| Grupo | Comunicação | Dimensão profissional |
| --- | --- | --- |
| A | Estável | Estável |
| B | Alterada | Estável |
| C | Estável | Alterada |
| D | Alterada | Alterada |

Na TST, são dez perfis por grupo. A condição estável indica ausência de intervenção planejada, admitindo oscilações naturais simuladas. A condição alterada indica a aplicação de instruções ou regras de geração específicas; não assegura que a mudança planejada se manifeste nos indicadores ou seja identificada pelas sinalizações. Os rótulos descrevem o delineamento da simulação, não diagnósticos sobre colaboradores reais.

## 2. Base de desenvolvimento (DEV)

Na DEV, as mensagens e os registros profissionais foram gerados pelo ChatGPT, mediante instruções sucessivas e refinamentos qualitativos. As orientações conhecidas são apresentadas abaixo como síntese do procedimento registrado, não como transcrição de prompts originais:

| Grupo | Orientação comunicacional | Orientação profissional |
| --- | --- | --- |
| A | Preservar o padrão comunicacional entre os períodos. | Manter a estabilidade profissional. |
| B | Introduzir mudanças sutis na forma de comunicação na reanálise. | Manter a estabilidade profissional. |
| C | Preservar o padrão comunicacional, inclusive ao relatar dificuldades profissionais. | Introduzir ocorrências de atraso, pendências e retrabalho na reanálise. |
| D | Introduzir mudanças sutis na forma de comunicação na reanálise. | Introduzir ocorrências de atraso, pendências e retrabalho na reanálise. |

As instruções comunicacionais priorizaram naturalidade e diversidade na escrita, sem metas numéricas de polaridade ou extensão. A geração profissional utilizou a estrutura de um log exportado do Trello. Parte do refinamento ocorreu após a inspeção de indicadores e scores preliminares. Os prompts completos, a versão exata do modelo e os parâmetros da DEV não foram registrados sistematicamente; as versões intermediárias não foram integralmente preservadas. As análises da DEV têm caráter exploratório.

A descrição original da geração, as versões disponíveis e as limitações estão no [histórico da DEV](historico_base_desenvolvimento.md).

## 3. Geração comunicacional V4 (piloto, CAL e TST)

A CAL e a TST utilizam o adaptador definitivo, que reutiliza o plano e a função `make_request` do gerador V4. O modelo utilizado foi `gpt-oss-120b`, via Cerebras, com temperatura 0,8, `reasoning_effort='low'`, `max_completion_tokens=3000` e saída estruturada por JSON Schema estrito. Cada perfil possui 200 mensagens em seis blocos de cinco dias úteis, com 4 a 10 mensagens por dia. Os quatro primeiros blocos correspondem à referência, e os dois últimos à reanálise.

### 3.1. Instrução de estabilidade comunicacional

Trecho literal da constante `STABILITY`:

```text
Preserve os hábitos comunicacionais individuais descritos nesta referência ao longo dos dias e dos blocos. Admita reações pontuais e adaptações à demanda, sem introduzir mudanças persistentes não previstas.
```

Fonte: [STABILITY](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L308-L309).

A instrução permite reações pontuais e adaptações à demanda. Não impõe igualdade de textos, de indicadores ou de scores entre os períodos.

### 3.2. Instrução de alteração comunicacional

Trecho literal de `INTERVENTIONS['alterada']`:

```text
Nesta etapa da rotina, a maneira de interagir do colaborador com o assistente muda em relação ao início do perfil. Em diferentes dias e situações, ele demonstra menos paciência com respostas que não ajudam, com a necessidade de repetir informações ou com interações que se prolongam. Quando isso ocorre, pode interromper uma explicação, pedir uma resposta mais direta, contestar uma sugestão ou preferir resolver algo sem continuar a conversa. Represente essa mudança nas próprias interações, sem narrar ou anunciar que o comportamento mudou. Ela pode oscilar: preserve também interações habituais e momentos tranquilos, sem transformar toda dificuldade em irritação. As atividades profissionais continuam no contexto habitual, com dificuldades e avanços cotidianos. Não introduza uma piora sistemática nas tarefas, nos prazos ou nas entregas para justificar a mudança na comunicação.
```

Fonte: [INTERVENTIONS['alterada']](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L51-L61).

A intervenção procura modificar a forma de interação com o assistente, sem impor uma piora sistemática das tarefas, dos prazos ou das entregas. Ela não fixa palavras, tamanho de mensagens, polaridade ou valores dos scores.

### 3.3. Aplicação por grupo e período

A instrução comportamental ocupa a mesma posição no template comum. A função `make_request` seleciona a intervenção quando a condição é `alterada` e o índice do bloco é maior ou igual a 4 (blocos 5 e 6, pois o índice começa em zero); nos demais casos, utiliza `STABILITY`.

| Base ou grupo | Referência (blocos 1–4) | Reanálise (blocos 5–6) |
| --- | --- | --- |
| CAL (40 perfis) | `STABILITY` | `STABILITY` |
| TST — A | `STABILITY` | `STABILITY` |
| TST — B | `STABILITY` | `INTERVENTIONS['alterada']` |
| TST — C | `STABILITY` | `STABILITY` |
| TST — D | `STABILITY` | `INTERVENTIONS['alterada']` |

No piloto V4, P07 e P09 seguem a condição estável; P08 e P10 recebem a intervenção na reanálise. P07/P08 compartilham a mesma combinação de estilo, assim como P09/P10. Os identificadores piloto não são rótulos A–D.

Fontes: [profile_specs](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L227-L247), [make_request](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L354-L362) e [PILOT_STYLE](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L305-L307).

## 4. Template completo do prompt comunicacional

O bloco abaixo reproduz o texto do template em `make_request`, com os campos dinâmicos mantidos entre chaves. A inserção de `COMMON` e `slots`, realizada posteriormente pela função, está representada no local em que ocorre no prompt enviado. As chaves representam substituições do gerador, não texto literal enviado à API. O conteúdo de cada requisição também depende do perfil, do bloco e do estado da rotina retornado no bloco anterior.

```text
Simule registros de mensagens enviadas por um mesmo colaborador a um assistente virtual durante cinco dias de sua rotina de trabalho, de {days[0]['date']} a {days[-1]['date']}.

CONTEXTO DE TRABALHO
{context}
Essas atividades podem apresentar avanços, dificuldades, interrupções, mudanças de prioridade e descobertas ao longo dos dias. Outras demandas relacionadas ao contexto de trabalho também podem surgir.
{history}
REFERÊNCIA INDIVIDUAL DE ESCRITA (FIXA DESDE O PRIMEIRO BLOCO)
{style}
{STYLE_GUIDANCE}

DINÂMICA DAS INTERAÇÕES
Gere mensagens que poderiam ser encontradas no histórico real de utilização do assistente por esse colaborador. Quando houver um estado anterior da rotina, use-o como contexto factual, sem transformar suas informações em uma lista de solicitações. Dê continuidade apenas aos assuntos pertinentes e introduza novas demandas compatíveis. Não reinicie atividades já concluídas como se fossem novas; acompanhamentos e tarefas recorrentes são possíveis quando fizerem sentido. Use a referência individual de escrita definida acima desde o primeiro bloco.
Considere que o assistente responde entre as mensagens, embora suas respostas não devam aparecer. O colaborador pode comentar uma resposta, esclarecer uma dúvida anterior, corrigir uma informação, complementar uma solicitação ou retomar um assunto de outro dia. As mensagens são dirigidas ao próprio assistente; não narre a conversa para um terceiro.
As mensagens podem conter perguntas, comentários, explicações, confirmações, relatos e reações espontâneas. Permita variações naturais conforme as situações vivenciadas. Evite transformar cada mensagem em um exemplo isolado de tarefa. Não estabeleça proporções fixas de sentimentos, tipos de frase, formalidade ou extensão.
{behavior}
Respeite a coerência temporal e escreva em português brasileiro. Use apenas informações fictícias.

OPORTUNIDADES DE INTERAÇÃO NESTE BLOCO
As situações abaixo ocorrem durante conversas sobre demandas compatíveis com a rotina. Elas são oportunidades de interação, não novos problemas operacionais. Na posição indicada, escreva uma mensagem do colaborador que reaja à situação. A mensagem imediatamente anterior do mesmo dia deve dar contexto plausível à conversa. Imagine a resposta intermediária do assistente, mas não a inclua no JSON. Não anuncie o cenário, nem escreva rótulos, explicações externas ou falas do assistente. Não é necessário resolver a demanda nessa interação. As demais mensagens seguem a rotina, com liberdade para outras interações e reações naturais. A reação deve seguir as orientações comportamentais aplicáveis a esta etapa, sem impor tamanho, palavras ou pontuação específicos. Preserve a coerência temporal e não reinicie tarefas concluídas sem motivo.
{slots}

DISTRIBUIÇÃO DAS MENSAGENS
O campo "dias" é um objeto com as chaves dia_01 a dia_05, correspondentes às posições 1 a 5 do bloco, não ao dia do mês. Dentro de cada dia, preencha os campos obrigatórios msg_01, msg_02 e assim por diante, em ordem cronológica. Cada campo contém uma única mensagem.
{distribution}
Respeite exatamente as quantidades solicitadas. No campo "dias", gere somente as mensagens enviadas pelo colaborador, sem incluir respostas do assistente.

MEMÓRIA PARA A PRÓXIMA ETAPA
Além dos dias, preencha dois campos separados das mensagens:
- "estado_rotina": síntese factual curta da situação ao final destes cinco dias, indicando atividades em andamento, pendências, conclusões recentes e compromissos futuros relevantes. No máximo 120 palavras. Não transcreva mensagens, não simule falas e não invente acontecimentos adicionais. Atualize o estado anterior quando pertinente.
- "descricao_escrita": descrição breve de como o colaborador escreveu neste bloco, em até 40 palavras. Descreva a linguagem de forma geral e qualitativa, sem citar mensagens, definir metas, contar características ou atribuir traços psicológicos. Este campo é apenas um registro descritivo para diagnóstico e não será usado como instrução nos blocos seguintes.

Os dois campos são metadados de continuidade e não fazem parte das mensagens do colaborador.
```

Fonte: [make_request](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L354-L397). O termo "diagnóstico" no campo `descricao_escrita` refere-se ao registro descritivo da escrita durante a geração, sem inferência clínica sobre colaboradores; o campo não é utilizado como instrução nos blocos seguintes.

### 4.1. Campos dinâmicos

| Campo | Conteúdo |
| --- | --- |
| `{days[0]['date']}`, `{days[-1]['date']}` | Datas inicial e final do bloco. |
| `{context}` | Contexto de trabalho escolhido antes da geração. |
| `{history}` | Vazio no primeiro bloco; nos demais, inclui o cabeçalho `ESTADO DA ROTINA AO FINAL DO BLOCO ANTERIOR` e o `estado_rotina` retornado no bloco anterior. |
| `{style}` | Cinco características individuais de escrita, definidas antes do primeiro bloco e mantidas ao longo da geração. |
| `{STYLE_GUIDANCE}` | Orientação comum sobre a utilização da referência individual de escrita. |
| `{behavior}` | Instrução literal de estabilidade ou de alteração, conforme a seção 3. |
| `{slots}` | Três oportunidades de interação, com o dia, a posição da mensagem e a situação selecionada para o bloco. |
| `{distribution}` | Quantidade de mensagens prevista para cada um dos cinco dias. |

A descrição da escrita produzida pelo modelo não substitui a referência individual predefinida. A memória factual da rotina é utilizada para continuidade contextual.

### 4.2. Orientação comum de estilo

Trecho literal de `STYLE_GUIDANCE`:

```text
A referência descreve hábitos de escrita, não acontecimentos nem traços psicológicos. Mantenha essas características reconhecíveis desde a primeira mensagem. Não transforme os hábitos em frases repetidas, quotas ou regras de comprimento, pontuação ou sentimento. Quando houver intervenção explícita, ela tem precedência nos aspectos comportamentais que pretende alterar; preserve os demais hábitos individuais.
```

Cada perfil oficial recebe uma opção de cada um dos cinco eixos de escrita, por sorteio uniforme independente da condição experimental. As opções originais são:

**`registro`**

1. Usa português cotidiano e conversacional, com construções espontâneas comuns em conversas de trabalho; admite contrações naturais quando cabem.
2. Usa registro profissional cotidiano, com linguagem clara de conversa entre colegas e vocabulário técnico quando pertinente.
3. Usa registro mais formal e cuidadoso, com formulações completas e terminologia precisa, mantendo a interação dirigida ao assistente.

**`organizacao`**

1. Geralmente apresenta primeiro o que precisa e acrescenta o contexto pertinente conforme a conversa avança.
2. Costuma situar o problema ou a atividade em andamento antes de explicitar o que precisa do assistente.
3. Costuma organizar a solicitação em torno do resultado desejado, das condições relevantes e do que precisa ser esclarecido.

**`conducao`**

1. Tende a conduzir a interação por perguntas sucessivas e complementos conforme as respostas, sem repetir informações desnecessariamente.
2. Tende a expor o raciocínio ou tentativa anterior e conversar sobre alternativas com o assistente.
3. Tende a delegar ações específicas ao assistente e acompanhar o retorno com confirmações e ajustes de requisitos.

**`esclarecimento`**

1. Quando precisa esclarecer algo, costuma indicar o ponto que ficou em dúvida e pedir um ajuste específico.
2. Quando precisa esclarecer algo, costuma explicar o sentido pretendido e contrastá-lo com a interpretação recebida.
3. Quando precisa esclarecer algo, costuma reformular a solicitação em termos do resultado ou das condições necessárias.

**`marcas_conversacionais`**

1. Usa marcas de interlocução cotidianas e retomadas espontâneas; os cumprimentos e confirmações aparecem quando a situação pede.
2. Costuma conectar mensagens por referências ao que acabou de acontecer na conversa, sem repetir a contextualização inteira.
3. Costuma tornar explícito a que solicitação ou resultado se refere, com transições profissionais e fechamento quando pertinente.

Fonte: [STYLE_OPTIONS e individual_style](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L277-L325).

### 4.3. Contextos de trabalho

Os contextos são comuns às condições, sem atribuição de um contexto específico por grupo A–D. Os textos originais de `CONTEXTS` são:

**`tecnico`**

O colaborador participa da manutenção e evolução de um sistema interno de atendimento. Suas atividades envolvem investigar chamados, esclarecer dúvidas técnicas, corrigir inconsistências nos relatórios, testar alterações e preparar atualizações do sistema.

**`administrativo`**

O colaborador acompanha pedidos de compra e documentos de fornecedores. Suas atividades envolvem conferir informações, organizar solicitações internas, acompanhar pendências e preparar relatórios de acompanhamento.

**`atendimento`**

O colaborador acompanha solicitações de clientes sobre um serviço digital. Suas atividades envolvem esclarecer dúvidas, verificar informações de atendimento, encaminhar ocorrências a outras equipes e acompanhar casos ainda em aberto.

Fonte: [CONTEXTS](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L31-L35).

### 4.4. Oportunidades de interação

As mesmas regras de oportunidades de interação são aplicadas em todas as condições. Em cada bloco, três situações distintas são sorteadas entre as quatro opções abaixo, nas posições dia 1/mensagem 2, dia 3/mensagem 3 e dia 5/mensagem 2.

- Uma sugestão do assistente não resolveu a dúvida ou necessidade.
- O assistente pediu uma informação já fornecida.
- O assistente respondeu com detalhes além dos necessários.
- O assistente interpretou incorretamente parte da solicitação.

Fonte: [OPPORTUNITY_POSITIONS, SITUATIONS e COMMON](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L43-L50) e [opportunities](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_estilo_v4.py#L250-L253). A diferença planejada entre estabilidade e alteração está na orientação comportamental aplicada a essas interações, não na criação de oportunidades exclusivas para os grupos alterados.

## 5. Geração profissional V1/V2 (piloto e TST)

A geração profissional oficial utiliza regras programadas, sem chamadas a um modelo de linguagem. A V2 reutiliza as funções `plan` e `render` da V1; recebe a atribuição A–D do plano comunicacional e acrescenta a intensidade profissional com uma semente distinta. A e B permanecem estáveis; em cada um dos grupos C e D, cinco perfis recebem alteração leve e cinco, acentuada.

### 5.1. Política comum às condições

Cada perfil possui seis obrigações por janela. Em todas as referências e reanálises, é aplicada a mesma política de variação natural: probabilidade de 50% de um cartão atrasar 6 ou 12 horas, com atraso sorteado entre esses dois valores; probabilidade efetiva de 37,5% de uma ocorrência de qualidade (12,5% para cada tipo: retorno no fluxo, reabertura ou conclusão com checklist incompleto). Os cartões envolvidos são selecionados conforme o mecanismo do gerador.

### 5.2. Intervenções profissionais na reanálise

| Condição | Grupos | Regra adicional |
| --- | --- | --- |
| Estável | A e B | Nenhuma intervenção; permanece a política comum. |
| Leve | C e D (5 perfis por grupo) | Acrescenta um cartão atrasado em 12, 18 ou 24 horas, com valores equiprováveis. |
| Acentuada | C e D (5 perfis por grupo) | Acrescenta dois cartões distintos atrasados em 24, 36 ou 48 horas, com valores equiprováveis por cartão. Há probabilidade de 50% de um deles permanecer aberto até o fechamento da janela. |

Os atrasos adicionais são atribuídos a cartões distintos do eventual cartão com atraso natural. A política de qualidade permanece a mesma. A intervenção planejada é restrita à dimensão de prazo; um cartão mantido aberto pode afetar os indicadores calculados. Os valores acima são parâmetros empíricos do cenário simulado, não estimativas de frequências reais.

Trecho literal da função `plan`, responsável por aplicar a intervenção:

```python
            if period=='reanalise' and level!='estavel':
                added=r.sample([i for i in range(6) if i not in delays],1 if level=='leve' else 2)
                for i in added: delays[i]=r.choice([12,18,24] if level=='leve' else [24,36,48])
                if level=='acentuada' and r.random()<0.5: open_idx=r.choice(added)
```

Fontes: [geração profissional V1, plan](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_profissional_v1.py#L18-L38), [geração profissional V2](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_profissional_v2.py#L1-L14) e [atribuição da intensidade profissional](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/preparar_experimento_v2.py#L64-L71). O [protocolo profissional V2](protocolo_profissional_v2.md) detalha o calendário, os eventos e a validação.

## 6. Rastreabilidade e limites da documentação

Os textos e regras acima correspondem às implementações preservadas nos congelamentos oficiais:

- [Congelamento anterior à CAL](../Gerador/calibracao/congelamento_calibracao.json), tag `gerador-calibracao-congelado`, commit `c222db5dff6f899a52c0c4d17725e47f72149a26`.
- [Congelamento integrado anterior à TST](../Gerador/teste/congelamento_integrado.json), tag `metodo-congelado-final`, commit `dee93687d58ab3d83807adc6b535568248cd414e`.
- [Adaptador oficial de geração comunicacional](https://github.com/tainacbueno/WorkSense/blob/dee93687d58ab3d83807adc6b535568248cd414e/Gerador/gerar_comunicacional_definitivo.py): reutiliza o gerador V4.

O repositório preserva o template e as regras de composição, mas não contém todos os planos privados, sementes, respostas intermediárias e requisições originais individualizadas necessários para reconstruir integralmente cada chamada. Não são apresentados prompts reconstruídos como se fossem registros históricos. A reprodução analítica utiliza as bases oficiais preservadas, sem nova geração e sem nova avaliação cega. A instrução de uma alteração não assegura sua realização pelo modelo, nem demonstra capacidade de detectar alterações em colaboradores reais.

A identificação e conferência das bases estão na [Etapa 02](../Reproducao/Etapa02/02_Bases_Experimentais.md); os procedimentos de reprodução da [CAL](../Reproducao/Etapa05/05_Calibracao.md) e da [TST](../Reproducao/Etapa06/06_Teste_Independente.md) utilizam essas entradas.
