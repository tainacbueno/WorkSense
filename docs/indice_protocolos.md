# Índice dos protocolos experimentais — WorkSense

Este índice reúne os protocolos e os registros de decisão que descrevem a evolução do método e a execução experimental. Os protocolos elaborados durante o desenvolvimento devem ser interpretados considerando a etapa em que foram produzidos e as decisões posteriores. Os arquivos protegidos pelos congelamentos permanecem inalterados.

## 1. Documentos de referência

| Documento | Conteúdo |
| --- | --- |
| [Histórico da DEV](historico_base_desenvolvimento.md) | Geração, distribuição, refinamento e limitações da base de desenvolvimento. |
| [Prompts e regras de geração](prompts_e_regras_de_geracao.md) | Template comunicacional V4, instruções de estabilidade e alteração, aplicação por grupo e regras profissionais. |
| [Protocolo comunicacional](protocolo_pipeline_comunicacional.md) | Geração, revisão, calibração e teste comunicacional; registro metodológico congelado. |
| [Protocolo profissional V2](protocolo_profissional_v2.md) | Geração profissional, condições de intervenção e limiar de sete pontos, definido pelos autores sem aprovação específica do orientador. |
| [Pipeline comunicacional](LEIA-ME_pipeline_comunicacional.md) | Organização do pipeline e procedimentos efetivamente realizados. |
| [Pipeline profissional V2](LEIA-ME_profissional_v2.md) | Geração, validação, predição e avaliação integrada. |
| [Revisão do piloto V4](decisao_revisao_v4.md) | Decisão de manutenção do gerador com as ressalvas da revisão. |
| [Revisão assistida da CAL](../Gerador/calibracao/revisao_assistida_CAL/relatorio_revisao_assistida_CAL.md) | Procedimento e evidências da revisão da base de calibração. |
| [Decisão inicial de revisão TST](decisao_revisao_TST.md) | Registro de decisão anterior à geração e ao processamento da TST. |
| [Dispensa da revisão qualitativa TST](decisao_dispensa_revisao_TST.md) | Alteração operacional decidida antes do processamento da TST, mantendo o método congelado. |

## 2. Histórico do desenvolvimento

Os registros iniciais abrangem a condição única, a geração contextual, a migração para Cerebras, os pilotos de estilo V2/V3/V4 e o piloto profissional V1. A versão contextual utilizava Groq e caracterização inicial após B1; o gerador V4 adotou Cerebras e cinco eixos de estilo predefinidos antes de B1. A V2 profissional preservou a política da V1 e integrou a atribuição das condições do plano comunicacional.

As implementações anteriores estão preservadas em [`Historico/Gerador/`](../Historico/Gerador/). Nem todos os protocolos, prompts e versões intermediárias foram recuperados. Propostas anteriores de intensidade, parâmetros, provedor ou liberação não representam as regras finais do método.

### Estado registrado em 28/11/2026

Após a organização dos módulos, foram aprovados sete testes da V4, seis da profissional V1, três da profissional V2 e três testes adicionais do pipeline comunicacional. O pré-processamento das 800 mensagens do piloto V4 e o cálculo dos 120 scores foram reexecutados. A comparação com os indicadores e scores anteriores retornou três resultados `True` e a mensagem “Equivalência integral confirmada: 120 scores e indicadores.” A equivalência é específica ao piloto e não demonstra a validade do classificador ou a capacidade de detecção independente.

No momento desse registro, a revisão qualitativa V4 estava pendente, a geração oficial de CAL/TST ainda não estava autorizada e o limiar comunicacional ainda não havia sido obtido. A trilha histórica da base inicial permanecia incompleta quanto aos prompts e versões não recuperados, conforme documentado no histórico da DEV.

## 3. Encerramento da avaliação experimental (atualização de 30/11/2026)

- A revisão qualitativa do piloto V4 foi concluída, mantendo a configuração do gerador com as ressalvas documentadas.
- A CAL foi gerada e processada após o congelamento metodológico identificado pela tag `gerador-calibracao-congelado`.
- A revisão qualitativa da CAL foi realizada com assistência de IA e conferência humana direcionada.
- O limiar comunicacional foi estabelecido em 4,9915 pontos, com excedência estrita.
- O método e os limiares foram congelados antes da geração da TST, conforme a tag `metodo-congelado-final`.
- A revisão qualitativa da TST foi dispensada por restrição de prazo, conforme a decisão documentada.
- As predições foram registradas antes da revelação dos rótulos, e a avaliação independente foi concluída.
- As análises complementares de comparação com indicadores isolados e de sensibilidade foram realizadas após a revelação dos rótulos, sem substituir a configuração principal.

Os registros de congelamento e os resultados estão disponíveis em [`Gerador/calibracao/`](../Gerador/calibracao/), [`Gerador/teste/`](../Gerador/teste/) e [`Experimentos/`](../Experimentos/).

## 4. Acesso e versionamento

O delineamento previa a preservação dos planos, prompts, respostas, tentativas e resultados intermediários dos pilotos, bem como a separação dos registros de geração e dos arquivos destinados à análise. Os planos privados e as condições atribuídas à TST deveriam permanecer restritos até o registro das predições; os registros dos pilotos não deveriam interferir em revisões cegas ainda não concluídas. Os controles de acesso dependem da organização do experimento, e não apenas da implementação dos scripts. Credenciais, tokens e arquivos de ambiente sensíveis não integram a documentação publicada.

Os registros históricos e os hashes dos congelamentos preservam a sequência do método e das decisões. A organização documental não substitui a descrição das distribuições observadas, do refinamento e das limitações experimentais.

## 5. Reprodução

O [guia geral de reprodução](../Reproducao/Etapa00/00_Guia_Geral.md) reúne os procedimentos atuais para reproduzir as análises sobre as bases preservadas. Os comandos dos guias utilizam os registros oficiais sem sobrescrever os resultados originais. A reprodução não constitui nova geração de dados nem novo teste independente cego.
