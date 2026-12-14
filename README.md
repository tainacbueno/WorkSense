# WorkSense

**Ferramenta experimental de apoio à identificação de alterações nos padrões comunicacionais e nos registros profissionais de equipes.**

O WorkSense foi desenvolvido como Trabalho de Conclusão de Curso de Ciência da Computação do Centro Universitário FEI. Motivado pelas dificuldades de acompanhamento dos colaboradores em ambientes de trabalho remoto e híbrido, o projeto investiga a utilização de indicadores extraídos de mensagens e registros de tarefas, comparados ao histórico individual de cada perfil.

A avaliação experimental foi realizada com **dados simulados**, em etapas de desenvolvimento, calibração e teste independente. Os scores representam características dos registros analisados. Não medem diretamente desempenho, produtividade ou estado emocional e não devem ser utilizados para diagnósticos, classificação de colaboradores ou decisões punitivas.

**Reprodução dos experimentos:** [comece pelo guia geral (Etapa 00)](Reproducao/Etapa00/00_Guia_Geral.md).

## Artigo acadêmico

O artigo apresenta a fundamentação teórica, a metodologia, os experimentos, os resultados e as limitações do WorkSense.

[Consultar o artigo completo (PDF)](docs/TCC_WorkSense_2026.pdf)

## Como o projeto funciona

O WorkSense possui três camadas:

| Camada | Responsabilidade |
| --- | --- |
| Coleta de dados | Registro de interações pelo Telegram e de atividades no Trello, com automação pelo n8n e armazenamento no PostgreSQL. |
| Pré-processamento | Extração de indicadores comunicacionais e operacionais a partir de arquivos JSON. |
| Análise | Cálculo independente dos scores, comparação temporal e aplicação das regras de sinalização. |

O fluxo operacional verifica o vínculo entre o usuário do Telegram e o membro do Trello. As mensagens são encaminhadas ao agente conversacional ou interpretadas como comandos de tarefas, conforme as regras do workflow.

**Estado da implementação:** o fluxo operacional e os módulos analíticos foram implementados e verificados separadamente. A integração automatizada entre coleta e análise não foi concluída. Nos experimentos, os dados simulados foram fornecidos diretamente ao pré-processamento, e as sinalizações foram registradas em arquivos, sem envio automático de alertas.

### Tecnologias utilizadas

| Tecnologia | Uso no WorkSense |
| --- | --- |
| Telegram | Interface de mensagens e comandos |
| n8n | Automação das interações entre serviços |
| PostgreSQL | Armazenamento de interações, histórico e vínculos entre usuários |
| Trello | Registros de atividades e eventos de tarefas |
| Ollama e Qwen2.5-3B-Instruct | Agente conversacional do fluxo operacional |
| Python e spaCy (`pt_core_news_sm`) | Processamento linguístico |
| pysentimiento (`pysentimiento/bertweet-pt-sentiment`) | Estimativa de polaridade textual em português |
| Sentence Transformers (`paraphrase-multilingual-MiniLM-L12-v2`) | Representações vetoriais e análise semântica complementar |
| Pandas, NumPy, scikit-learn e Matplotlib | Processamento de dados, cálculos e visualizações |
| Cerebras (`gpt-oss-120b`) | Geração das mensagens simuladas das bases CAL e TST |

O agente conversacional não calcula os scores. A Cerebras foi utilizada na geração experimental e não integra o fluxo operacional da ferramenta.

## Delineamento experimental

O estudo utilizou três bases:

| Base | Perfis | Mensagens | Cartões do Trello | Finalidade |
| --- | ---: | ---: | ---: | --- |
| DEV — Desenvolvimento | 4 | 800 | 56 | Desenvolvimento e avaliação exploratória do método |
| CAL — Calibração | 40 | 8.000 | — | Estabelecimento do limiar comunicacional |
| TST — Teste independente | 40 | 8.000 | 480 | Avaliação da configuração congelada |

A DEV foi refinada durante o desenvolvimento, inclusive após a inspeção de resultados preliminares. Seus resultados possuem caráter exploratório. A CAL reúne perfis sem intervenção comunicacional planejada, e a TST foi gerada após o congelamento do método e dos limiares.

As condições experimentais da DEV e da TST foram definidas conforme duas dimensões:

| Condição | Comunicacional | Operacional |
| --- | --- | --- |
| A | Estável | Estável |
| B | Alterada | Estável |
| C | Estável | Alterada |
| D | Alterada | Alterada |

A DEV possui um perfil por condição; a TST possui dez. A condição estável representa a ausência de intervenção planejada na dimensão correspondente, admitindo oscilações naturais nos dados simulados. Na TST, as alterações operacionais de C e D foram divididas em intensidades leve e acentuada, com cinco perfis de cada intensidade por condição.

Os [prompts e regras de geração](docs/prompts_e_regras_de_geracao.md) documentam o template comunicacional, as instruções de estabilidade e alteração utilizadas na CAL e na TST, e as regras programadas da dimensão profissional. Para a DEV, são apresentadas as orientações qualitativas preservadas e as limitações do registro original.

### Organização temporal

As três bases utilizam os mesmos períodos, no fuso `America/Sao_Paulo`:

- **Referência (baseline):** 1º a 30 de maio de 2026, com 30 dias corridos e 20 dias com mensagens por perfil.
- **Comparação:** 31 de maio a 14 de junho de 2026, com 15 dias corridos e dez dias com mensagens por perfil.

A referência individual mais ampla permite comparar o comportamento observado no período subsequente de aproximadamente duas semanas. Eventos operacionais também podem ocorrer nos fins de semana. As durações foram definidas para o delineamento experimental e não foram validadas como ideais para outras aplicações.

## Indicadores e cálculo dos scores

Os scores variam de 0 a 100 e são calculados separadamente para cada dimensão. Os pesos e parâmetros foram definidos empiricamente durante o desenvolvimento, e sua influência foi investigada nas análises complementares.

### Score comunicacional (SC)

| Componente | Peso | Descrição |
| --- | ---: | --- |
| Sentimento (S) | 8/15 (53,33%) | Polaridade média diária das mensagens |
| Proximidade Linguística (PL) | 7/15 (46,67%) | Proximidade das características linguísticas ao histórico individual |

O componente Sentimento utiliza as probabilidades médias diárias de polaridade positiva e negativa estimadas pelo pysentimiento:

`S = 50 + 50 × (p_positiva − p_negativa)`

Valores próximos de 50 podem representar neutralidade ou equilíbrio entre as probabilidades positiva e negativa. O componente expressa polaridade textual, sem normalização pelo baseline.

A Proximidade Linguística combina três indicadores:

| Indicador | Peso dentro da PL |
| --- | ---: |
| Extensão média das mensagens (palavras) | 35% |
| Diversidade lexical (MATTR) | 45% |
| Média de sentenças por mensagem | 20% |

A referência para palavras e sentenças utiliza a mediana e o desvio absoluto mediano (MAD). A diversidade lexical é calculada pela Moving-Average Type-Token Ratio (MATTR), com janela móvel de 20 lemas sobre mensagens concatenadas em blocos de cinco dias com registros. O valor de cada bloco é compartilhado pelos dias correspondentes. Amostras com menos de 20 lemas não possuem MATTR calculável.

No baseline, exclui-se o dia avaliado das referências de palavras e sentenças e o bloco avaliado da referência lexical. No período de comparação, utiliza-se o baseline completo.

| Parâmetro de normalização | Valor principal |
| --- | ---: |
| Escala mínima para palavras | 2 |
| Escala mínima para sentenças | 0,25 |
| Escala mínima para MATTR | 0,08 |
| Escala proporcional à referência | 20% |
| Multiplicador do MAD | 1,4826 |
| Divisor da distância normalizada | 3 |

Para palavras e sentenças, a escala de normalização corresponde ao maior valor entre o mínimo fixo, 20% do valor absoluto da referência e o MAD ajustado. Para a MATTR, aplica-se o maior valor entre o mínimo fixo e 20% da referência lexical, sem MAD.

A distância absoluta entre o indicador observado e a referência é dividida pela escala correspondente. A pontuação de proximidade diminui linearmente até zero quando essa distância normalizada alcança três. Assim, afastamentos em ambas as direções reduzem a pontuação de proximidade.

O SC diário combina os componentes pela expressão `SC = (8/15) × S + (7/15) × PL`. O score comunicacional do período corresponde à média dos scores dos dias com pontuação disponível. Os scores diários são retrospectivos, pois as referências e os blocos de MATTR podem incluir registros posteriores ao dia avaliado.

A frequência das mensagens e as classes gramaticais são indicadores complementares, sem peso no score principal. A estabilidade semântica, calculada com embeddings e similaridade de cosseno, também permanece como informação complementar. Sua retirada da composição ocorreu após a inspeção dos resultados da DEV.

### Score operacional (SO)

Os eventos do Trello são normalizados e ordenados cronologicamente para reconstruir atribuições, movimentações, prazos, conclusões, reaberturas e checklists, considerando apenas os eventos ocorridos até o encerramento do período avaliado.

| Componente | Peso | Descrição |
| --- | ---: | --- |
| Progresso (PR) | 25% | Proporção de etapas intermediárias percorridas pelos cartões com conclusão registrada no período |
| Prazo (PZ) | 40% | Entrega, pontualidade e duração dos atrasos |
| Qualidade (Q) | 35% | Retrabalho e pendências de checklist |

O componente Prazo combina entrega (40%), pontualidade (40%) e gravidade dos atrasos (20%). A entrega considera obrigações elegíveis com vencimento até o encerramento do período. A pontualidade considera as entregas realizadas; quando há obrigações elegíveis, mas nenhuma entrega, sua pontuação é zero. A média de atraso considera apenas atrasos positivos de cartões entregues ou vencidos e ainda abertos. A pontuação de gravidade diminui linearmente até zero ao atingir 48 horas de atraso médio.

O componente Qualidade combina retrabalho (60%) e pendências de checklist (40%). O retrabalho considera reaberturas e retornos de etapa, sem duplicação de cartões; as pendências são avaliadas nos cartões concluídos com checklist observável. Esses indicadores representam ocorrências registradas no fluxo de trabalho, sem estabelecer a qualidade real das entregas.

O score é calculado diretamente por período pela expressão `SO = 0,25 × PR + 0,40 × PZ + 0,35 × Q`. Nos arquivos e scripts do projeto, a dimensão operacional também é identificada como `profissional`.

### Dados ausentes e cobertura

Quando um componente não pode ser calculado, seu peso é redistribuído proporcionalmente entre os componentes disponíveis. Se todos estiverem indisponíveis, o score permanece indisponível.

As saídas registram os scores, seus componentes, a cobertura das evidências (`evidenceCoverage`) e advertências. A cobertura informa a disponibilidade dos dados utilizados; não representa precisão ou confiança estatística. Na avaliação independente, as regras de sinalização exigiram cobertura integral.

## Comparação temporal e regras de sinalização

Para cada dimensão, a queda é calculada pela diferença entre os scores de referência e de comparação:

`queda = score de referência − score de comparação`

Valores positivos representam reduções dos scores. Apenas reduções podem acionar as regras de sinalização adotadas.

| Dimensão | Limiar exploratório na DEV | Regra da avaliação independente |
| --- | ---: | --- |
| Comunicacional | 4 pontos | Queda superior a 4,9915 pontos (`>`) |
| Operacional | 15 pontos | Queda igual ou superior a 7 pontos (`>=`) |

Os limiares de 4 e 15 pontos foram examinados após a observação dos resultados da DEV. Para o teste independente, o limiar comunicacional foi determinado pela segunda maior queda entre os 40 perfis da CAL, com limite inferior de zero e excedência estrita. O limiar operacional de sete pontos foi definido empiricamente a partir de dois cenários controlados com seis cartões concluídos, progressão completa e qualidade inalterada.

As dimensões são avaliadas separadamente, permitindo sinalizações isoladas ou simultâneas. Cada sinalização se refere ao período avaliado e deve ser examinada com os indicadores de origem e seu contexto.

## Resultados experimentais

As verificações técnicas sustentaram a consistência dos cálculos, o isolamento temporal e a equivalência entre notebooks e scripts nos casos examinados. Os testes funcionais do fluxo operacional e os testes dos módulos analíticos foram realizados separadamente.

Na avaliação independente, foram obtidos os seguintes resultados:

| Indicador | Comunicacional | Operacional |
| --- | ---: | ---: |
| Verdadeiros positivos | 2 | 11 |
| Falsos negativos | 18 | 9 |
| Falsos positivos | 1 | 0 |
| Verdadeiros negativos | 19 | 20 |
| Sensibilidade | 10% | 55% |
| Especificidade | 95% | 100% |

A dimensão comunicacional apresentou baixa capacidade de distinguir as condições planejadas pela ordenação das quedas. A dimensão operacional apresentou maior separação entre os grupos, com três dos dez perfis de alteração leve e oito dos dez de alteração acentuada sinalizados. As duas decisões foram simultaneamente corretas em 16 dos 40 perfis (40%).

A comparação com indicadores isolados não demonstrou superioridade dos scores compostos. Pesos iguais reproduziram a sensibilidade e a especificidade do SC original; Prazo e pontualidade isolados apresentaram maior sensibilidade operacional, acompanhada de menor especificidade.

### Análise de sensibilidade

Foram examinadas 28 configurações comunicacionais e 21 operacionais em cada base (DEV e TST), incluindo a configuração principal. Os parâmetros foram variados isoladamente e, ao modificar um peso, os demais foram redistribuídos proporcionalmente dentro da mesma composição.

Na TST, os limiares permaneceram fixos nas configurações alternativas:

| Métrica | Comunicacional | Operacional |
| --- | ---: | ---: |
| Sensibilidade mínima e máxima | 5–30% | 10–75% |
| Especificidade mínima e máxima | 85–100% | 95–100% |

As variações demonstram a dependência das sinalizações em relação aos parâmetros. As análises foram exploratórias e não foram utilizadas para substituir retrospectivamente a configuração principal.

## Organização do repositório

| Caminho | Conteúdo |
| --- | --- |
| [`Reproducao/`](Reproducao/) | Guias e scripts de reprodução, conferência e rastreabilidade |
| [`Scripts/`](Scripts/) | Notebooks de processamento, cálculo dos scores e scripts auxiliares |
| [`Logs/`](Logs/) | Dados e resultados da base DEV |
| [`Testes/`](Testes/) | Testes e relatórios de desenvolvimento |
| [`Experimentos/`](Experimentos/) | Verificações técnicas, decomposição dos scores e análises complementares |
| [`Gerador/`](Gerador/) | Scripts de geração, validação, processamento e avaliação experimental |
| [`Gerador/piloto/`](Gerador/piloto/) | Dados e resultados dos pilotos |
| [`Gerador/calibracao/`](Gerador/calibracao/) | Dados, revisão assistida, resultados e congelamento da CAL |
| [`Gerador/teste/`](Gerador/teste/) | Dados e resultados arquivados da TST, predições e rótulos revelados |
| [`Historico/`](Historico/) | Scripts de etapas anteriores do desenvolvimento |
| [`docs/`](docs/) | Protocolos, registros de decisões e ambiente experimental |
| [`requirements.txt`](requirements.txt) | Dependências utilizadas no ambiente analítico |

### Resultados e evidências

| Material | Arquivo ou diretório |
| --- | --- |
| Verificações matemáticas e isolamento temporal | [Relatório de verificações](Experimentos/README_verificacoes_20_28.md) |
| Limiar comunicacional | [limiar_comunicacional.json](Gerador/calibracao/resultados/limiar_comunicacional.json) |
| Revisão assistida da CAL | [Relatório de revisão](Gerador/calibracao/revisao_assistida_CAL/relatorio_revisao_assistida_CAL.md) |
| Avaliação independente | [avaliacao_integrada.json](Gerador/teste/avaliacao_integrada.json) |
| Registro anterior à revelação dos rótulos | [hashes_predicoes.txt](Gerador/teste/hashes_predicoes.txt) |
| Comparação com indicadores isolados | [comparacao_indicadores/](Gerador/teste/comparacao_indicadores/) |
| Análise de sensibilidade da TST | [sensibilidade/](Gerador/teste/sensibilidade/) |
| Dispensa da revisão qualitativa da TST | [decisao_dispensa_revisao_TST.md](docs/decisao_dispensa_revisao_TST.md) |

## Como consultar e reproduzir as análises

O [guia geral de reprodução (Etapa 00)](Reproducao/Etapa00/00_Guia_Geral.md) organiza a execução dos experimentos a partir das bases preservadas e reúne os links para cada etapa.

🎥 **[Vídeos de reprodução experimental](https://github.com/tainacbueno/WorkSense/releases/tag/videos-reproducao)**

1. Configure o ambiente conforme a [Etapa 01](Reproducao/Etapa01/01_Configuracao.md), incluindo as dependências complementares. Para nova inferência de PLN, prepare também os modelos e confira a compatibilidade com o ambiente experimental.
2. Escolha entre a reprodução por etapas, descrita no guia geral, e a [execução centralizada (Etapa 10)](Reproducao/Etapa10/10_Rastreabilidade.md).

Com o ambiente virtual ativo, execute a partir da raiz do repositório:

```powershell
python -B Reproducao/Etapa10/reproduzir_resultados.py --saida "../WorkSense-Resultados/Etapa10/rapido"
```

Esse modo recalcula os resultados a partir dos indicadores comunicacionais arquivados e reprocessa os logs profissionais nas etapas correspondentes, sem nova inferência de PLN. O modo `--modo completo` inclui a reexecução do PLN e os testes comunicacionais adicionais. Consulte a Etapa 10 para os requisitos, comandos e relatórios de cada modo.

Utilize uma pasta de saída nova, externa ao repositório. Os procedimentos preservam os arquivos históricos e não substituem os parâmetros congelados. A execução centralizada não inclui a integração operacional.

Os [protocolos experimentais](docs/indice_protocolos.md) documentam a geração e validação das bases. Gerar novos dados constitui uma nova simulação; reproduzir as análises utiliza os dados arquivados. A avaliação atual com rótulos já revelados não constitui um novo teste cego.

## Versionamento experimental

Duas tags identificam os congelamentos metodológicos anteriores às respectivas etapas:

| Tag | Commit | Finalidade |
| --- | --- | --- |
| [`gerador-calibracao-congelado`](https://github.com/tainacbueno/WorkSense/tree/gerador-calibracao-congelado) | `c222db5dff6f899a52c0c4d17725e47f72149a26` | Congelamento anterior à geração da CAL |
| [`metodo-congelado-final`](https://github.com/tainacbueno/WorkSense/tree/metodo-congelado-final) | `dee93687d58ab3d83807adc6b535568248cd414e` | Congelamento do método e dos limiares anterior à TST |

Os registros de congelamento incluem os commits e os hashes SHA-256 dos arquivos correspondentes:

- [congelamento_calibracao.json](Gerador/calibracao/congelamento_calibracao.json)
- [congelamento_integrado.json](Gerador/teste/congelamento_integrado.json)

As predições da TST tiveram seus hashes registrados antes da revelação dos rótulos. As tags preservam os marcos metodológicos, enquanto a branch `main` reúne os materiais consolidados do estudo após a entrega do artigo.

## Limitações da avaliação

- A DEV participou do desenvolvimento e do refinamento do método; seus resultados não constituem avaliação independente.
- A revisão qualitativa da CAL foi assistida por IA, com conhecimento da condição planejada e conferência humana direcionada.
- A revisão qualitativa da TST foi dispensada por restrições de prazo. Os rótulos representam as intervenções planejadas e não confirmam que as alterações comunicacionais pretendidas tenham sido reproduzidas nas mensagens.
- O classificador de polaridade foi treinado a partir de textos de outro domínio e não foi validado especificamente nas mensagens profissionais simuladas.
- As intervenções operacionais concentram-se em atrasos, e o componente Progresso permaneceu constante na TST por construção. Os resultados não demonstram capacidade de avaliar desempenho profissional real.
- A avaliação depende dos parâmetros adotados, das condições de simulação e do tamanho das amostras. A ausência de falsos positivos operacionais na TST não implica sua ausência em novas bases.
- A integração completa entre coleta e sinalização e a clareza dos resultados para usuários não foram avaliadas.

Os resultados sustentam a viabilidade técnica do processamento nos casos examinados, mas não estabelecem a eficácia da ferramenta em ambientes profissionais reais. As sinalizações destinam-se à interpretação humana, sem atribuição de causas às variações observadas.

## Autores

Caio Augusto Arnoni · Guilherme Matias Rodrigues de Souza · Tainá Cunha Bueno  
**Orientador:** Plinio Thomaz Aquino Junior  
**Instituição:** Centro Universitário FEI — Ciência da Computação, São Bernardo do Campo (2026).
