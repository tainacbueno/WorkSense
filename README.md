# WorkSense

**Ferramenta experimental de apoio à identificação de alterações nos padrões comunicacionais e nos registros profissionais de equipes.**

O WorkSense foi desenvolvido como Trabalho de Conclusão de Curso de Ciência da Computação do Centro Universitário FEI. Motivado pelas dificuldades de acompanhamento dos colaboradores em ambientes de trabalho remoto e híbrido, o projeto investiga a utilização de indicadores extraídos de mensagens e registros de tarefas, comparados ao histórico individual de cada perfil.

A avaliação experimental foi realizada com **dados simulados**, em etapas de desenvolvimento, calibração e teste independente. Os scores representam características dos registros analisados. Não medem diretamente desempenho, produtividade ou estado emocional e não devem ser utilizados para diagnósticos, classificação de colaboradores ou decisões punitivas.

## Artigo acadêmico

O artigo apresenta a fundamentação teórica, a metodologia, os experimentos, os resultados e as limitações do WorkSense.

[Consultar o artigo completo (PDF)](docs/TCC_WorkSense__2026.pdf)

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

### Ambiente e preparação

O ambiente analítico utilizado no estudo foi Python 3.15.2, no Windows 10 de 64 bits, com inferência em CPU. As versões das dependências estão em [`requirements.txt`](requirements.txt), e o registro do ambiente congelado está em [`docs/ambiente_pln_congelado.json`](docs/ambiente_pln_congelado.json).

Clone o repositório, incluindo o histórico e as tags, e prepare um ambiente Python compatível com o registro experimental. Os comandos abaixo são exemplos para execução a partir da raiz do repositório:

```powershell
git clone https://github.com/tainacbueno/WorkSense.git
cd WorkSense
git fetch --tags
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

A reexecução do PLN requer os modelos utilizados no estudo e acesso aos respectivos arquivos de modelo. Consulte o registro de ambiente e os protocolos antes de executar o processamento. O agente Qwen2.5-3B-Instruct e a API da Cerebras não são necessários para recalcular scores e métricas a partir dos arquivos arquivados.

### Base de desenvolvimento (DEV)

Os notebooks principais estão em `Scripts/` e utilizam os arquivos de `Logs/`:

| Ordem | Notebook | Entrada principal | Saída principal |
| --- | --- | --- | --- |
| 1 | `Pré-Processamento.ipynb` | `mensagens_simuladas_4perfis_v2.json` | `indicadores_chat.json` |
| 2 | `extrairInfosLogTrello.ipynb` | `trello_log_simulado_4perfis.json` | Eventos normalizados e indicadores operacionais |
| 3 | `calculosDeScore.ipynb` | Arquivos de indicadores | Scores comunicacionais e operacionais |

Para reproduzir as tabelas exploratórias sem reexecutar a inferência dos modelos de PLN, utilize os indicadores arquivados e o script:

```powershell
python -B Scripts/reproduzir_tabelas.py --saida reproducao_dev
```

A pasta de saída deve ser nova. Se executar os notebooks, trabalhe em uma cópia do repositório para evitar sobrescrever os resultados arquivados em `Logs/`.

### Calibração e avaliação independente (CAL e TST)

É possível recalcular o limiar comunicacional e a avaliação integrada utilizando os scores, as predições e os rótulos arquivados, sem gerar novas bases.

Os comandos a seguir utilizam PowerShell e gravam os resultados em uma pasta nova. Os hashes informados são os valores registrados antes da revelação dos rótulos em [`Gerador/teste/hashes_predicoes.txt`](Gerador/teste/hashes_predicoes.txt).

```powershell
New-Item -ItemType Directory reproducao_tst

python -B Gerador/avaliar_sinalizacoes_v2.py calibrar `
  --scores Gerador/calibracao/resultados/chat_scores.json `
  --saida reproducao_tst/limiar_comunicacional.json

$hc = 'b1ef538d99d563f18c6b1a4b9c8552224f775c4c778fbe8a208b3958b54cd23f'
$hp = '798b6c8ec788f89c93623a856b39af9473e145c896813340a6d830a32cefc83e'

python -B Gerador/avaliar_sinalizacoes_v2.py avaliar `
  --rotulos Gerador/teste/rotulos_revelados.json `
  --congelamento Gerador/teste/congelamento_integrado.json `
  --pred-com Gerador/teste/comunicacional/resultados/pred_com.json `
  --pred-prof Gerador/teste/profissional/validado/pred_prof.json `
  --sha-com $hc --sha-prof $hp `
  --saida reproducao_tst/avaliacao_integrada.json
```

Para reproduzir as análises complementares a partir dos dados arquivados:

```powershell
python -B Gerador/comparar_indicadores_isolados.py --saida reproducao_tst/comparacao_indicadores
python -B Gerador/sensibilidade_tst.py --saida reproducao_tst/sensibilidade
```

Utilize caminhos de saída ainda inexistentes. Os scripts verificam a integridade das entradas e dos registros de congelamento aplicáveis. Em caso de divergência de hashes, confira a versão dos arquivos e a configuração dos finais de linha, preservando os arquivos originais e as verificações do código.

### Geração de dados e processamento de PLN

Os procedimentos de geração e processamento estão documentados nos [protocolos experimentais](docs/indice_protocolos.md). A geração comunicacional utiliza a API da Cerebras e requer credenciais próprias, parâmetros e registros do experimento. A geração de novas mensagens constitui uma nova simulação; não deve ser confundida com a reprodução das análises sobre as bases arquivadas.

Os documentos elaborados durante as etapas anteriores devem ser lidos em conjunto com as decisões posteriores, incluindo a revisão assistida da CAL e a [dispensa da revisão qualitativa da TST](docs/decisao_dispensa_revisao_TST.md). O script `Gerador/processar_tst_sem_revisao.py` foi utilizado para o processamento comunicacional da TST sob essa decisão, reutilizando as funções analíticas congeladas.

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
