# Método analítico do WorkSense

[← Voltar ao README principal](../README.md) · [Artigo acadêmico](TCC_WorkSense_2026.pdf) · [Guia de reprodução](../Reproducao/Etapa00/00_Guia_Geral.md)

Este documento reúne os detalhes de cálculo, normalização, parâmetros e critérios de sinalização anteriormente apresentados no README principal. Os procedimentos e valores permanecem os mesmos. Para o delineamento completo, as justificativas metodológicas e os resultados, consulte o artigo e os [protocolos experimentais](indice_protocolos.md).

## Modelos de processamento de linguagem natural

| Biblioteca | Modelo | Finalidade |
| --- | --- | --- |
| spaCy | `pt_core_news_sm` | Extração de características linguísticas |
| pysentimiento | `pysentimiento/bertweet-pt-sentiment` | Estimativa de polaridade textual em português |
| Sentence Transformers | `paraphrase-multilingual-MiniLM-L12-v2` | Representações vetoriais e análise semântica complementar |

As versões e a preparação dos modelos estão descritas no [guia de configuração](../Reproducao/Etapa01/01_Configuracao.md).

## Organização temporal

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

## Análises complementares

A comparação com indicadores isolados está descrita na [Etapa 07](../Reproducao/Etapa07/07_Indicadores_Isolados.md). A comparação tem caráter exploratório; não substitui a avaliação independente do método original.

Na análise de sensibilidade, foram examinadas 28 configurações comunicacionais e 21 operacionais em cada base (DEV e TST), incluindo a configuração principal. Os parâmetros foram variados isoladamente e, ao modificar um peso, os demais foram redistribuídos proporcionalmente dentro da mesma composição. Na TST, os limiares permaneceram fixos nas configurações alternativas. As análises não foram utilizadas para substituir retrospectivamente a configuração principal.

Consulte a [Etapa 03](../Reproducao/Etapa03/03_Desenvolvimento.md) para a análise da DEV e a [Etapa 08](../Reproducao/Etapa08/08_Analise_Sensibilidade.md) para a análise da TST.

## Versionamento experimental

Duas tags identificam os congelamentos metodológicos anteriores às respectivas etapas:

| Tag | Commit | Finalidade |
| --- | --- | --- |
| [`gerador-calibracao-congelado`](https://github.com/tainacbueno/WorkSense/tree/gerador-calibracao-congelado) | `c222db5dff6f899a52c0c4d17725e47f72149a26` | Congelamento anterior à geração da CAL |
| [`metodo-congelado-final`](https://github.com/tainacbueno/WorkSense/tree/metodo-congelado-final) | `dee93687d58ab3d83807adc6b535568248cd414e` | Congelamento do método e dos limiares anterior à TST |

Os registros de congelamento incluem os commits e os hashes SHA-256 dos arquivos correspondentes:

- [congelamento_calibracao.json](../Gerador/calibracao/congelamento_calibracao.json)
- [congelamento_integrado.json](../Gerador/teste/congelamento_integrado.json)

As predições da TST tiveram seus hashes registrados antes da revelação dos rótulos. As tags preservam os marcos metodológicos, enquanto a branch `main` reúne os materiais consolidados do estudo após a entrega do artigo.
