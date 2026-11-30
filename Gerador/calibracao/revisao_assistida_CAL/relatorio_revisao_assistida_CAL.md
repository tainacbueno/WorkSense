# Revisão qualitativa assistida por IA — CAL

**Data do registro:** 28/11/2026  
**Responsável pela análise:** ChatGPT (IA).  
**Estado:** registros individuais preenchidos; conferência e aceite pelos autores pendentes. Não corresponde à revisão humana cega originalmente prevista.

## Material e procedimento

A análise utilizou exclusivamente as mensagens dos arquivos `para_revisao/CAL001.json` a `CAL040.json`, conferidas com os Markdown correspondentes no ZIP recebido. Foram lidas as 2.755 mensagens selecionadas, incluindo os quatro perfis integrais CAL002, CAL008, CAL013 e CAL019 e a amostra de oito dias de cada um dos demais 36 perfis. A distribuição foi de 1.547 mensagens de referência e 1.208 de comparação. Nenhum arquivo de score, de polaridade, plano de geração ou prompt foi consultado nesta análise. A condição planejada da CAL já era conhecida por contexto anterior; portanto, a revisão não pode ser descrita como cega. As classificações foram estabelecidas pelas mensagens observadas, sem empregar a condição planejada como critério de julgamento.

Foram considerados adequação ao destinatário e ao contexto profissional, continuidade entre dias, plausibilidade, forma de comunicação, reação a orientações insuficientes e repetição de informações, além de mudanças nas atividades relatadas. A classificação é descritiva: **recorrente** quando uma diferença de forma, registro ou reação entre os períodos aparece em dias distintos com evidência identificável; **pontual** quando aparece em uma situação ou trecho localizado, sem evidência suficiente de recorrência; **não percebida** quando as diferenças observadas não configuram uma mudança discernível no padrão comunicacional; **inconclusiva** quando o material não permite caracterizar o contraste. Pedidos diretos, urgência de tarefas, correções de respostas e variação linguística isolada não foram tratados automaticamente como piora. A presença de contraevidências foi considerada na interpretação. A ausência de mudança percebida não demonstra ausência de mudança no perfil.

O material contém somente mensagens dos colaboradores simulados. A plausibilidade da interação e a continuidade das atividades foram avaliadas pelo texto, sem verificar a ocorrência real dos eventos ou a precisão de cada procedimento técnico. Nenhuma mensagem foi excluída ou modificada. Os registros foram preenchidos após a leitura de cada perfil; os IDs citados foram conferidos automaticamente contra o JSON correspondente e o conteúdo original anterior à seção `## Registro` foi preservado byte a byte. Não houve adjudicação humana nem avaliação de concordância entre revisores.

## Resultados descritivos

| Medida | Resultado |
|---|---:|
| Perfis revisados | 40 |
| Mensagens lidas | 2.755 |
| Perfis integrais | 4 |
| Perfis com revisão de oito dias | 36 |
| Mudança não percebida | 30 |
| Mudança pontual | 9 |
| Mudança recorrente | 1 |
| Inconclusiva | 0 |
| IDs de alertas de duplicação nos arquivos de revisão | 0 |

O registro profissional e a formulação das solicitações são geralmente plausíveis. Há continuidade temática em todos os perfis examinados, com retomadas de tickets, contratos, pedidos, relatórios, deploys e validações. É frequente o uso de estruturas repetitivas, como pedidos de confirmação, delimitação de escopo e encerramentos de dia. A repetição dessas formas, inclusive nos quatro perfis integrais, reduz a espontaneidade da simulação. As referências a informações anteriormente fornecidas nem sempre aparecem nas mensagens anteriores; o material contém apenas um lado da interação, e nos perfis parciais existem dias omitidos.

Na maioria dos perfis, pedidos de concisão, correções de interpretação, solicitações de alternativas e agradecimentos aparecem nos dois períodos. As mudanças pontuais foram associadas a formulações mais enfáticas, variação de registro ou concentração de esclarecimentos em situações específicas. Em CAL036 foi observada recorrência de reiteração explícita em três dias da comparação; há contraevidências de cooperação e não é possível afirmar alteração generalizada do tom. Essas classificações representam percepções sobre o material revisado, não rótulos experimentais nem estimativas de desempenho do algoritmo. Não se estabeleceu correspondência com os resultados do WorkSense.

## Inconsistências que merecem conferência humana prioritária

| Perfil | IDs | Achado |
|---|---|---|
| CAL012 | CAL012-0188; CAL012-0194 | Treinamento remarcado para 15/06 e pedido de verificar conclusão em 12/06. |
| CAL013 | CAL013-0100; CAL013-0101 | Expressão textual corrompida, retomada como se fosse variável de configuração. |
| CAL013 | CAL013-0121; CAL013-0152 | Datas de deploy já passadas são tratadas como futuras. |
| CAL014 | CAL014-0177; CAL014-0178 | Em 09/06 solicita agendamento e verificação de conflito para 07/06 e 08/06. |
| CAL015 | CAL015-0112; CAL015-0165 | Dia da semana incompatível com data indicada; intervalo de extração inclui dias futuros. |
| CAL025 | CAL025-0159; CAL025-0171 | Reunião tratada como reagendada para 18/05 em mensagens de junho. |
| CAL034 | CAL034-0076 | Lembrete para um dia anterior à reunião solicitado no próprio dia da reunião. |
| CAL036 | CAL036-0117; CAL036-0146; CAL036-0160; CAL036-0164 | Taxa de 87,4% associada a três ordens sem unidade de cálculo esclarecida; diferença recorrente de formulação na comparação. |
| CAL040 | CAL040-0143 | Solicitação de exportar CSV preservando cores, propriedade não suportada pelo formato. |

Outras ressalvas de continuidade, referências cruzadas e coerência técnica constam nos registros individuais. Referências a fins de semana, reuniões remarcadas e tarefas reabertas não foram automaticamente consideradas erros: podem corresponder a eventos fora dos dias observados ou a etapas distintas. O uso de datas passadas como futuras e a corrupção textual são evidências mais diretas de fragilidade narrativa. A revisão não estabelece efeito dessas inconsistências sobre os scores nem autoriza excluir ou regenerar registros.

## Síntese por perfil

| Perfil | Mensagens (ref./comp.) | Dias | Mudança percebida |
|---|---:|---:|---|
| CAL001 | 57 (24/33) | 8 | Não percebida |
| CAL002 | 200 (134/66) | 30 | Não percebida |
| CAL003 | 58 (24/34) | 8 | Não percebida |
| CAL004 | 53 (31/22) | 8 | Não percebida |
| CAL005 | 50 (26/24) | 8 | Não percebida |
| CAL006 | 58 (25/33) | 8 | Pontual |
| CAL007 | 47 (20/27) | 8 | Não percebida |
| CAL008 | 200 (137/63) | 30 | Não percebida |
| CAL009 | 57 (31/26) | 8 | Não percebida |
| CAL010 | 53 (25/28) | 8 | Pontual |
| CAL011 | 58 (28/30) | 8 | Não percebida |
| CAL012 | 58 (30/28) | 8 | Pontual |
| CAL013 | 200 (143/57) | 30 | Não percebida |
| CAL014 | 53 (28/25) | 8 | Não percebida |
| CAL015 | 50 (25/25) | 8 | Não percebida |
| CAL016 | 51 (29/22) | 8 | Pontual |
| CAL017 | 49 (26/23) | 8 | Pontual |
| CAL018 | 54 (31/23) | 8 | Pontual |
| CAL019 | 200 (130/70) | 30 | Não percebida |
| CAL020 | 53 (26/27) | 8 | Não percebida |
| CAL021 | 57 (29/28) | 8 | Não percebida |
| CAL022 | 62 (35/27) | 8 | Não percebida |
| CAL023 | 63 (35/28) | 8 | Não percebida |
| CAL024 | 62 (34/28) | 8 | Não percebida |
| CAL025 | 51 (26/25) | 8 | Não percebida |
| CAL026 | 46 (23/23) | 8 | Não percebida |
| CAL027 | 57 (34/23) | 8 | Não percebida |
| CAL028 | 50 (24/26) | 8 | Não percebida |
| CAL029 | 62 (33/29) | 8 | Não percebida |
| CAL030 | 55 (26/29) | 8 | Não percebida |
| CAL031 | 52 (31/21) | 8 | Não percebida |
| CAL032 | 58 (23/35) | 8 | Pontual |
| CAL033 | 57 (32/25) | 8 | Não percebida |
| CAL034 | 52 (30/22) | 8 | Não percebida |
| CAL035 | 57 (29/28) | 8 | Não percebida |
| CAL036 | 50 (27/23) | 8 | Recorrente |
| CAL037 | 50 (32/18) | 8 | Não percebida |
| CAL038 | 52 (25/27) | 8 | Pontual |
| CAL039 | 48 (23/25) | 8 | Pontual |
| CAL040 | 55 (23/32) | 8 | Não percebida |

## Encaminhamento metodológico

A análise é uma substituição proposta para a primeira leitura humana por restrições de prazo. Os autores precisam conferir as evidências, fixar o registro e documentar a alteração do procedimento antes do pré-processamento e do cálculo dos scores oficiais. A verificação de fidelidade às condições planejadas deve ser realizada separadamente, por responsável autorizado, sem consultar os scores. O registro de decisão original e o congelamento da geração permanecem preservados. Não descrever esta revisão como humana, independente ou cega, nem utilizar seus resultados como prova de validade de construto. Caso a exigência de revisão humana seja mantida, a etapa continua pendente até a conferência humana requerida; não declarar sua conclusão no script apenas com base neste relatório.
