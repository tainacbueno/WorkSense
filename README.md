# WorkSense

**Ferramenta experimental de apoio à identificação de alterações nos padrões comunicacionais e nos registros profissionais de equipes.**

O WorkSense foi desenvolvido como Trabalho de Conclusão de Curso de Ciência da Computação do Centro Universitário FEI, com foco nas dificuldades de acompanhamento de equipes em ambientes de trabalho remoto e híbrido.

A ferramenta analisa mensagens enviadas a um assistente conversacional e registros de tarefas, transforma essas informações em duas pontuações (scores) independentes e compara os resultados de cada perfil com seu próprio histórico. Quando uma queda atende aos critérios estabelecidos, é gerada uma sinalização para apoiar a análise humana.

A avaliação foi realizada com **dados simulados**. Os resultados demonstram a viabilidade técnica dos procedimentos examinados, mas não estabelecem a eficácia da ferramenta em ambientes profissionais reais.

**Acesso rápido:** [Artigo acadêmico (PDF)](docs/TCC_WorkSense_2026.pdf) · [Guia geral de reprodução](Reproducao/Etapa00/00_Guia_Geral.md) · [Vídeos demonstrativos](https://github.com/tainacbueno/WorkSense/releases/tag/videos-reproducao)

## Sumário

- [Problema e proposta](#problema-e-proposta)
- [Como o WorkSense funciona](#como-o-worksense-funciona)
- [O que os scores representam](#o-que-os-scores-representam)
- [Exemplo de sinalização](#exemplo-de-sinalização)
- [Arquitetura e implementação](#arquitetura-e-implementação)
- [Metodologia experimental](#metodologia-experimental)
- [Resultados experimentais](#resultados-experimentais)
- [Limitações e cuidados de uso](#limitações-e-cuidados-de-uso)
- [Como reproduzir os experimentos](#como-reproduzir-os-experimentos)
- [Documentação e evidências](#documentação-e-evidências)
- [Organização do repositório](#organização-do-repositório)
- [Autores](#autores)

## Problema e proposta

No trabalho presencial, parte da percepção que um gestor tem da rotina de sua equipe vem das interações informais e do contato cotidiano. No trabalho remoto ou híbrido, essas oportunidades de interação podem ser menores, dificultando a percepção de mudanças na comunicação ou na execução das atividades ao longo do tempo.

Ao mesmo tempo, parte das atividades profissionais passa por ferramentas digitais que registram informações sobre mensagens e tarefas. O WorkSense investiga se essas informações podem ser utilizadas para apoiar a identificação de alterações em relação ao histórico individual de cada colaborador.

A proposta é oferecer ao gestor um recurso para identificar períodos que podem merecer atenção e investigar possíveis mudanças considerando seu contexto. As sinalizações não atribuem causas às variações observadas nem classificam colaboradores.

## Como o WorkSense funciona

A proposta considera duas fontes de informação:

| Fonte | O que é analisado |
| --- | --- |
| Mensagens enviadas ao assistente pelo Telegram | Polaridade textual e características da escrita, como a extensão das mensagens e a diversidade do vocabulário. |
| Registros de tarefas do Trello | Movimentações dos cartões, cumprimento de prazos, reaberturas e pendências de checklist. |

O processamento analítico segue estas etapas:

1. **Extração de indicadores:** os registros são processados para obter informações que possam ser comparadas ao longo do tempo.
2. **Cálculo dos scores:** os indicadores são combinados em duas pontuações de 0 a 100, uma comunicacional e outra operacional.
3. **Comparação com o histórico:** os scores de um período de referência são comparados com os de um período posterior do mesmo perfil.
4. **Sinalização:** quando a queda de uma pontuação atende à regra definida para aquela dimensão, o método registra uma sinalização referente ao período avaliado.

Como as dimensões são independentes, as sinalizações podem ocorrer em uma delas, nas duas ou em nenhuma. Os componentes dos scores e a cobertura dos dados são preservados para auxiliar a interpretação.

## O que os scores representam

### Score comunicacional (SC)

Representa uma combinação da polaridade textual das mensagens e da proximidade de características da escrita em relação ao padrão individual.

| Componente | Informação considerada |
| --- | --- |
| Sentimento | Estimativas de polaridade positiva, negativa e neutra das mensagens. |
| Proximidade Linguística | Afastamento em relação ao histórico individual quanto à extensão das mensagens, à diversidade lexical e à quantidade média de sentenças. |

Uma redução pode ocorrer, por exemplo, quando as mensagens passam a apresentar polaridade mais negativa ou quando características da escrita se afastam do padrão de referência, mesmo que não haja mudança de polaridade.

A polaridade textual não mede diretamente emoções ou bem-estar. A frequência das mensagens e a estabilidade semântica são informações complementares e não participam do score final.

### Score operacional (SO)

Representa características observáveis nos registros de tarefas, considerando três componentes:

| Componente | Informação considerada |
| --- | --- |
| Progresso | Passagem dos cartões concluídos pelas etapas intermediárias esperadas do fluxo de trabalho. |
| Prazo | Entregas, pontualidade e duração dos atrasos. |
| Qualidade | Reaberturas, retornos de etapa e pendências de checklist. |

Uma redução pode ocorrer, por exemplo, quando aumenta a ocorrência de atrasos ou retrabalho registrado. O componente denominado Qualidade considera ocorrências no fluxo de tarefas e não mede diretamente a qualidade real das entregas.

Os pesos, as regras de normalização, o tratamento de dados ausentes e as fórmulas dos dois scores estão detalhados na [documentação do método analítico](docs/metodo_analitico.md).

## Exemplo de sinalização

> [!NOTE]
> O exemplo abaixo é hipotético e utiliza valores ilustrativos. Ele apresenta o funcionamento das regras adotadas na avaliação independente, sem representar resultados de um perfil real ou experimental.
>
> Considera-se que todos os componentes necessários ao cálculo estão disponíveis e que as condições de cobertura exigidas pelas regras de sinalização foram atendidas.

| Dimensão | Score de referência | Score de comparação | Queda | Sinalização |
| --- | ---: | ---: | ---: | --- |
| Comunicacional | 70 | 64 | 6 pontos | Sim |
| Operacional | 90 | 90 | 0 ponto | Não |

Na configuração utilizada no teste independente, uma queda comunicacional superior a 4,9915 pontos gera uma sinalização. Na dimensão operacional, a queda deve ser igual ou superior a 7 pontos.

Neste exemplo, apenas a dimensão comunicacional atende à regra. O resultado indica uma redução na pontuação calculada a partir das mensagens, sem uma redução correspondente no score operacional.

Uma nova atividade, uma mudança de assunto ou dificuldades na comunicação com o assistente podem afetar esses indicadores. Caberia ao gestor examinar os componentes e buscar compreender o contexto, sem atribuir uma causa à mudança com base apenas na sinalização.

## Arquitetura e implementação

O WorkSense foi organizado em três camadas:

| Camada | Responsabilidade |
| --- | --- |
| Coleta de dados | Receber interações, registrar informações e executar operações relacionadas às tarefas. |
| Pré-processamento | Extrair os indicadores comunicacionais e operacionais a partir dos registros em JSON. |
| Análise | Calcular os scores, comparar os períodos e aplicar as regras de sinalização. |

### Fluxo operacional

O colaborador interage com um bot pelo Telegram. O workflow do n8n verifica a vinculação do usuário a um membro do Trello e encaminha as mensagens conforme sua finalidade: comandos de tarefas são direcionados ao Trello, enquanto as demais interações são encaminhadas ao agente conversacional. O PostgreSQL armazena os vínculos, o histórico e os registros das interações.

### Fluxo analítico

Os módulos analíticos processam separadamente os registros de mensagens e tarefas fornecidos em arquivos JSON. Os resultados são armazenados em arquivos JSON e CSV, incluindo os indicadores, os scores, as variações e as sinalizações.

> [!IMPORTANT]
> O fluxo operacional e os módulos analíticos foram implementados e testados separadamente. A integração automatizada entre coleta e análise não foi concluída. Os experimentos utilizaram dados simulados fornecidos diretamente aos módulos de pré-processamento, e as sinalizações foram registradas em arquivos, sem envio automático de alertas.

A arquitetura é apresentada no [artigo acadêmico](docs/TCC_WorkSense_2026.pdf). A [Etapa 09](Reproducao/Etapa09/09_Integracao_Operacional.md) reúne a configuração e os testes do fluxo operacional.

### Tecnologias utilizadas

| Finalidade | Tecnologias |
| --- | --- |
| Interação e automação | Telegram, n8n, Trello |
| Armazenamento | PostgreSQL |
| Agente conversacional | Ollama e Qwen2.5-3B-Instruct |
| Processamento de texto | Python, spaCy, pysentimiento e Sentence Transformers |
| Cálculos e visualizações | Pandas, NumPy, scikit-learn e Matplotlib |
| Geração experimental das bases CAL e TST | Cerebras (`gpt-oss-120b`) |

O agente conversacional não calcula os scores. A Cerebras foi utilizada na geração experimental e não integra o fluxo operacional. Os modelos de PLN e demais detalhes técnicos estão na [documentação do método analítico](docs/metodo_analitico.md) e na [Etapa 01](Reproducao/Etapa01/01_Configuracao.md).

## Metodologia experimental

### Desenvolvimento, calibração e avaliação independente

| Base | Perfis | Mensagens | Cartões | Finalidade |
| --- | ---: | ---: | ---: | --- |
| DEV — Desenvolvimento | 4 | 800 | 56 | Desenvolver o método e examinar inicialmente os scores e as sinalizações. |
| CAL — Calibração | 40 | 8.000 | — | Definir o limiar comunicacional considerando oscilações em perfis sem alterações planejadas. |
| TST — Teste independente | 40 | 8.000 | 480 | Avaliar o método e as regras já fixados sobre uma nova base. |

A DEV participou dos refinamentos do método, inclusive após a análise de resultados preliminares. Seus resultados têm caráter exploratório. Os testes piloto auxiliaram a preparação dos procedimentos de geração e processamento.

O limiar comunicacional foi calibrado na CAL; o operacional foi definido empiricamente a partir de dois cenários controlados. O método e as regras foram fixados antes da geração da TST, e as predições foram registradas antes da revelação dos rótulos experimentais, com hashes para conferência de integridade.

### Condições experimentais

A DEV e a TST utilizam quatro combinações de estabilidade e alteração:

| Condição | Comunicação | Dimensão operacional |
| --- | --- | --- |
| A | Estável | Estável |
| B | Alterada | Estável |
| C | Estável | Alterada |
| D | Alterada | Alterada |

A DEV possui um perfil por condição; a TST, dez. A condição estável representa a ausência de intervenção planejada e admite oscilações nos registros. Na TST, as alterações operacionais de C e D foram divididas em intensidades leve e acentuada, com cinco perfis de cada intensidade por condição.

### Períodos analisados

As três bases utilizam um período de referência de 30 dias corridos (1º a 30 de maio de 2026) e um período de comparação de 15 dias corridos (31 de maio a 14 de junho de 2026). Há 20 dias com mensagens no primeiro período e dez no segundo. Os eventos de tarefas também podem ocorrer nos fins de semana.

As durações foram definidas para os experimentos e não foram validadas como ideais para outras aplicações.

Os procedimentos de geração estão descritos nos [prompts e regras de geração](docs/prompts_e_regras_de_geracao.md). Os critérios de cálculo, calibração e congelamento estão na [documentação do método analítico](docs/metodo_analitico.md) e nos [protocolos experimentais](docs/indice_protocolos.md).

## Resultados experimentais

### Verificação técnica e avaliação exploratória

As verificações técnicas sustentaram a consistência dos cálculos, o isolamento temporal e a equivalência entre notebooks e scripts nos casos examinados. Os testes funcionais também confirmaram operações do fluxo operacional, como vinculação de usuários, armazenamento de interações e criação e movimentação de tarefas.

Na DEV, as maiores quedas comunicacionais ocorreram nos perfis B e D, e as operacionais nos perfis C e D, em correspondência com as condições planejadas. Como a base foi utilizada no desenvolvimento e os limiares demonstrativos foram examinados após a observação dos resultados, essa correspondência não constitui uma avaliação independente.

### Avaliação independente

| Resultado | Comunicacional | Operacional |
| --- | ---: | ---: |
| Perfis com alteração planejada corretamente sinalizados | 2 de 20 | 11 de 20 |
| Perfis com alteração planejada não sinalizados | 18 de 20 | 9 de 20 |
| Perfis estáveis sinalizados | 1 de 20 | 0 de 20 |
| Perfis estáveis não sinalizados | 19 de 20 | 20 de 20 |
| Sensibilidade | 10% | 55% |
| Especificidade | 95% | 100% |

A sensibilidade indica a proporção de perfis com alteração planejada que foram sinalizados. A especificidade indica a proporção de perfis planejados como estáveis que não foram sinalizados.

A dimensão comunicacional apresentou baixa sensibilidade: apenas dois dos 20 perfis com alteração planejada foram sinalizados. A dimensão operacional apresentou maior separação entre as condições, com sinalização de três dos dez perfis com alteração leve e oito dos dez com alteração acentuada. Nenhum perfil operacionalmente estável foi sinalizado nessa base.

As decisões das duas dimensões corresponderam simultaneamente às condições planejadas em 16 dos 40 perfis (40%). Esses resultados mostram que o método ainda apresenta limitações para distinguir as alterações planejadas, especialmente na dimensão comunicacional.

### Análises complementares

A comparação com indicadores isolados não demonstrou superioridade dos scores compostos. A composição comunicacional com pesos iguais apresentou a mesma sensibilidade e especificidade do score original. Prazo e pontualidade isolados apresentaram maior sensibilidade operacional, acompanhada de menor especificidade.

A análise de sensibilidade examinou 28 configurações comunicacionais e 21 operacionais em cada base (DEV e TST), modificando um parâmetro por vez. Na TST, os limiares oficiais foram mantidos fixos:

| Métrica | Comunicacional | Operacional |
| --- | ---: | ---: |
| Sensibilidade mínima e máxima | 5–30% | 10–75% |
| Especificidade mínima e máxima | 85–100% | 95–100% |

Essas variações evidenciam a influência dos parâmetros nas decisões. Nenhuma configuração alternativa foi selecionada retrospectivamente para substituir o método avaliado.

## Limitações e cuidados de uso

- **Dados simulados:** as condições experimentais representam intervenções planejadas, não alterações confirmadas em colaboradores reais. A revisão qualitativa da CAL foi assistida por IA, com conhecimento da condição planejada e conferência humana direcionada. Na TST, essa revisão foi dispensada por restrições de prazo, o que limita a verificação de que as alterações comunicacionais pretendidas estejam efetivamente presentes nos textos.
- **Indicadores indiretos:** a polaridade textual não mede o estado emocional e os registros de tarefas não medem diretamente produtividade ou desempenho profissional. O classificador de polaridade foi treinado com textos de outro domínio e não foi validado especificamente nas mensagens profissionais simuladas.
- **Condições operacionais:** as intervenções se concentraram em atrasos, e o componente Progresso permaneceu constante na TST por construção. A ausência de falsos positivos operacionais nesta base não assegura o mesmo resultado em outras condições.
- **Dependência dos parâmetros:** os pesos e outros parâmetros foram definidos empiricamente durante o desenvolvimento. A avaliação está condicionada à configuração adotada, às características das bases e ao tamanho das amostras.
- **Escopo da implementação:** a integração automatizada entre coleta e análise e a clareza das sinalizações para usuários não foram avaliadas de ponta a ponta.

Ainda são necessárias avaliações em condições mais variadas e com dados reais. Qualquer utilização futura deve considerar a privacidade dos colaboradores, a finalidade do tratamento dos dados e a supervisão humana. As sinalizações não devem fundamentar diagnósticos ou decisões punitivas.

## Como reproduzir os experimentos

O [guia geral de reprodução (Etapa 00)](Reproducao/Etapa00/00_Guia_Geral.md) reúne os procedimentos, requisitos e links para todas as etapas. A reprodução utiliza os dados já preservados no repositório; não é necessário gerar novas mensagens ou cartões para repetir as análises.

🎥 **[Vídeos de reprodução experimental](https://github.com/tainacbueno/WorkSense/releases/tag/videos-reproducao)**

Para começar, siga a [configuração do ambiente (Etapa 01)](Reproducao/Etapa01/01_Configuracao.md). Depois, escolha a reprodução por etapas no guia geral ou a [reprodução centralizada (Etapa 10)](Reproducao/Etapa10/10_Rastreabilidade.md). Os testes da [integração operacional (Etapa 09)](Reproducao/Etapa09/09_Integracao_Operacional.md) podem ser consultados separadamente.

Após configurar o ambiente conforme a Etapa 01, execute a partir da raiz do repositório, com o ambiente virtual ativo:

```powershell
python -B Reproducao/Etapa10/reproduzir_resultados.py --saida "../WorkSense-Resultados/Etapa10/rapido"
```

O modo rápido utiliza os indicadores comunicacionais arquivados, recalcula os scores e reprocessa os logs profissionais nas etapas correspondentes, sem nova inferência de PLN. O modo `--modo completo` inclui o reprocessamento das mensagens e as verificações adicionais, conforme os requisitos de ambiente descritos na Etapa 01.

Utilize uma pasta de saída nova, externa ao repositório. A execução preserva os registros históricos e os parâmetros congelados. A reprodução centralizada não inclui a integração operacional.

Gerar novos dados constitui uma nova simulação. Reproduzir a avaliação com os rótulos já revelados não constitui um novo teste cego.

## Documentação e evidências

| Material | Acesso |
| --- | --- |
| Artigo acadêmico | [TCC_WorkSense_2026.pdf](docs/TCC_WorkSense_2026.pdf) |
| Método analítico, pesos, fórmulas e regras | [Documentação do método analítico](docs/metodo_analitico.md) |
| Geração, validação e decisões metodológicas | [Índice de protocolos experimentais](docs/indice_protocolos.md) |
| Instruções utilizadas para gerar os dados | [Prompts e regras de geração](docs/prompts_e_regras_de_geracao.md) |
| Verificação dos cálculos e isolamento temporal | [Relatório de verificações](Experimentos/README_verificacoes_20_28.md) |
| Limiar comunicacional | [limiar_comunicacional.json](Gerador/calibracao/resultados/limiar_comunicacional.json) |
| Revisão assistida da CAL | [Relatório de revisão](Gerador/calibracao/revisao_assistida_CAL/relatorio_revisao_assistida_CAL.md) |
| Avaliação independente | [avaliacao_integrada.json](Gerador/teste/avaliacao_integrada.json) |
| Registro anterior à revelação dos rótulos | [hashes_predicoes.txt](Gerador/teste/hashes_predicoes.txt) |
| Comparação com indicadores isolados | [comparacao_indicadores/](Gerador/teste/comparacao_indicadores/) |
| Análise de sensibilidade da TST | [sensibilidade/](Gerador/teste/sensibilidade/) |
| Dispensa da revisão qualitativa da TST | [Registro da decisão](docs/decisao_dispensa_revisao_TST.md) |
| Testes funcionais da integração | [Resultados dos testes](Experimentos/integracao_operacional/resultados_testes.md) |

### Versionamento experimental

As tags identificam os congelamentos metodológicos anteriores à geração da CAL e da TST. Os registros incluem os commits e os hashes SHA-256 dos arquivos correspondentes.

| Tag | Finalidade | Registro |
| --- | --- | --- |
| [`gerador-calibracao-congelado`](https://github.com/tainacbueno/WorkSense/tree/gerador-calibracao-congelado) | Congelamento anterior à geração da CAL | [congelamento_calibracao.json](Gerador/calibracao/congelamento_calibracao.json) |
| [`metodo-congelado-final`](https://github.com/tainacbueno/WorkSense/tree/metodo-congelado-final) | Congelamento do método e dos limiares anterior à TST | [congelamento_integrado.json](Gerador/teste/congelamento_integrado.json) |

A branch `main` reúne os materiais consolidados do estudo. Os commits dos congelamentos estão identificados na [documentação do método analítico](docs/metodo_analitico.md).

## Organização do repositório

| Caminho | Conteúdo |
| --- | --- |
| [`Reproducao/`](Reproducao/) | Guias e scripts de reprodução, conferência e rastreabilidade |
| [`Scripts/`](Scripts/) | Notebooks de processamento, cálculo dos scores e scripts auxiliares |
| [`Integração/`](Integra%C3%A7%C3%A3o/) | Workflow do n8n e documentação da integração operacional |
| [`Logs/`](Logs/) | Dados e resultados da base DEV |
| [`Testes/`](Testes/) | Testes e relatórios de desenvolvimento |
| [`Experimentos/`](Experimentos/) | Verificações técnicas, decomposição dos scores e análises complementares |
| [`Gerador/`](Gerador/) | Scripts de geração, validação, processamento e avaliação experimental |
| [`Gerador/piloto/`](Gerador/piloto/) | Dados e resultados dos pilotos |
| [`Gerador/calibracao/`](Gerador/calibracao/) | Dados, revisão assistida, resultados e congelamento da CAL |
| [`Gerador/teste/`](Gerador/teste/) | Dados e resultados arquivados da TST, predições e rótulos revelados |
| [`Historico/Gerador/`](Historico/Gerador/) | Scripts de etapas anteriores do desenvolvimento |
| [`docs/`](docs/) | Artigo, protocolos, registros de decisões e ambiente experimental |
| [`requirements.txt`](requirements.txt) | Dependências utilizadas no ambiente analítico |

## Autores

Caio Augusto Arnoni · Guilherme Matias Rodrigues de Souza · Tainá Cunha Bueno  
**Orientador:** Plinio Thomaz Aquino Junior  
**Instituição:** Centro Universitário FEI — Ciência da Computação, São Bernardo do Campo (2026).
