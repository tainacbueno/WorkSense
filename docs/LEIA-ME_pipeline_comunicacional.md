# Pipeline comunicacional do WorkSense

Este documento descreve a organização do processamento comunicacional, os controles utilizados na calibração e no teste independente e os registros da execução experimental. A geração de novas bases não é necessária para reproduzir as análises sobre os dados preservados.

O procedimento foi desenvolvido a partir do piloto V4, com reutilização das funções analíticas dos notebooks. O [protocolo comunicacional](protocolo_pipeline_comunicacional.md) registra o desenho metodológico anterior à geração oficial. As decisões posteriores e os registros de execução complementam esse protocolo.

## 1. Ambiente e reprodução

A configuração do ambiente, incluindo as versões de Python, bibliotecas e modelos, está documentada na [Etapa 01](../Reproducao/Etapa01/01_Configuracao.md). O registro experimental encontra-se em `docs/ambiente_pln_congelado.json`.

Os procedimentos de reprodução executam os scripts existentes, preservando os dados, parâmetros, resultados e registros de congelamento. Os comandos são executados na raiz do repositório, com o ambiente virtual ativo e diretórios de saída novos, externos ao repositório.

| Procedimento | Guia |
| --- | --- |
| Verificação das bases | [Etapa 02](../Reproducao/Etapa02/02_Bases_Experimentais.md) |
| Equivalência do pipeline com o piloto V4 | [Etapa 04](../Reproducao/Etapa04/04_Verificacoes_Tecnicas.md) |
| Calibração e congelamento | [Etapa 05](../Reproducao/Etapa05/05_Calibracao.md) |
| Processamento e avaliação da TST | [Etapa 06](../Reproducao/Etapa06/06_Teste_Independente.md) |

## 2. Verificações anteriores à geração oficial

O script `Gerador/testar_pipeline_comunicacional.py` contém três testes automatizados que utilizam dados fictícios de teste (fixtures), sem chamadas à API ou aos modelos de PLN. Os conjuntos de 40 perfis e 8.000 mensagens utilizados nesses testes não correspondem às bases oficiais.

```powershell
python -B Gerador/testar_pipeline_comunicacional.py
```

A verificação com dados do piloto V4 utilizou as 800 mensagens preservadas, os indicadores extraídos pelo notebook e os 120 scores de referência. O pré-processamento e o cálculo foram reexecutados pelo pipeline em modo piloto. A comparação apresentou três resultados `True`, confirmando igualdade dos indicadores e dos scores nesse conjunto.

| Registro | Localização |
| --- | --- |
| Mensagens do piloto | `Gerador/piloto/estilo_cerebras_v4/validado/para_analise/mensagens.json` |
| Indicadores anteriores | `Gerador/piloto/analise_piloto_estilo_v4/Logs/indicadores_chat.json` |
| Scores de referência | `Gerador/referencia_pipeline_v4/chat_scores.json` |
| Resultados do reprocessamento | `Gerador/piloto/verificacao_pipeline_v4/` |

A [Etapa 04](../Reproducao/Etapa04/04_Verificacoes_Tecnicas.md) descreve tanto a comparação a partir dos indicadores arquivados quanto o reprocessamento com os modelos de PLN. A equivalência verifica a implementação no piloto; não demonstra validade científica dos indicadores ou capacidade de detectar alterações em colaboradores reais.

## 3. Congelamento anterior à calibração

A revisão qualitativa V4 foi concluída conforme a [decisão registrada](decisao_revisao_v4.md), mantendo-se o gerador com as ressalvas documentadas. O comando `ambiente` de `Gerador/controle_comunicacional.py` registra o ambiente a partir da execução do piloto. O comando `congelar-calibracao` verifica a tag, o commit, os arquivos de método, os registros de ambiente e revisão e a confirmação da revisão V4.

O congelamento anterior à CAL está identificado pela tag `gerador-calibracao-congelado`, commit `c222db5dff6f899a52c0c4d17725e47f72149a26`. O arquivo [congelamento_calibracao.json](../Gerador/calibracao/congelamento_calibracao.json) contém os 19 arquivos protegidos e seus hashes SHA-256. A verificação exige correspondência de bytes com os arquivos versionados. Diferenças CRLF/LF devem ser investigadas sem desativar os controles ou modificar os hashes históricos.

## 4. Geração, validação e calibração (CAL)

A CAL contém 40 perfis planejados como comunicacionalmente estáveis, com 200 mensagens por perfil. A geração utiliza `Gerador/gerar_comunicacional_definitivo.py` e a API da Cerebras, após a autorização vinculada ao congelamento CAL. A validação estrutural utiliza `Gerador/validar_base_comunicacional_definitiva.py`.

O procedimento de geração prevê diretório privado com acesso restrito, credencial `CEREBRAS_API_KEY` fornecida ao processo, retomada de execuções interrompidas e, se necessário, seleção dos perfis ainda não concluídos por `--perfis`. A validação exige os 40 perfis. Planos privados, requisições, respostas brutas e credenciais não integram as entradas analíticas disponibilizadas. Esses controles não substituem a organização dos acessos pela equipe.

O protocolo original previa a fixação da revisão antes do processamento. Na CAL, a revisão foi realizada com assistência de IA e conferência humana direcionada, conforme os [registros da revisão](../Gerador/calibracao/revisao_assistida_CAL/relatorio_revisao_assistida_CAL.md) e a [minuta de alteração](../Gerador/calibracao/revisao_assistida_CAL/minuta_alteracao_procedimento_CAL.md). A condição estável era conhecida durante a revisão assistida. Não se trata de revisão humana integral, independente ou cega.

A sequência analítica utiliza os seguintes scripts:

| Script | Função |
| --- | --- |
| `Gerador/preprocessar_comunicacional.py` | Verifica o recibo, o congelamento e a confirmação da revisão; extrai os indicadores com os modelos em cache. |
| `Gerador/calcular_score_comunicacional.py` | Calcula os scores e registra a proveniência dos indicadores e da execução de PLN. |
| `Gerador/avaliar_sinalizacoes_v2.py calibrar` | Determina o limiar comunicacional a partir das quedas observadas na CAL. |

As entradas estão em `Gerador/calibracao/validado/para_analise/`; os indicadores, scores, registros de execução e limiar estão em `Gerador/calibracao/resultados/`. O limiar estabelecido foi 4,9915 pontos, com excedência estrita, a partir da segunda maior queda entre os 40 perfis e limite inferior zero. A reprodução utiliza as entradas e os registros preservados, conforme a Etapa 05.

## 5. Congelamento integrado anterior à TST

O congelamento integrado reúne os arquivos de método comunicacional e profissional, os registros do congelamento CAL, seus dados e resultados, os registros da revisão assistida e a decisão prevista para a revisão TST. O comando `congelar` de `Gerador/preparar_experimento_v2.py` verifica o commit, a tag e os arquivos de método. A interface de geração do plano comunicacional utiliza o gerador V4 original (`Gerador/gerar_comunicacional_estilo_v4.py`), cuja identidade é verificada pelo procedimento integrado.

O congelamento oficial está identificado pela tag `metodo-congelado-final`, commit `dee93687d58ab3d83807adc6b535568248cd414e`. O [registro integrado](../Gerador/teste/congelamento_integrado.json) contém 77 arquivos protegidos, além dos limiares e regras. O limiar profissional permaneceu em sete pontos, com regra de queda maior ou igual a sete; não foi recalibrado na CAL.

O registro do commit e dos hashes permite verificar a sequência do experimento. O script não realiza envio ao orientador nem certifica aprovação externa.

## 6. Geração e processamento da TST

A TST foi gerada separadamente após o congelamento integrado. O gerador comunicacional utiliza uma semente privada de atribuição A–D definida previamente. O plano pode ser produzido com `--planejar` antes das chamadas à API; a geração utiliza a mesma semente e o mesmo plano. O procedimento profissional utiliza esse plano e uma semente própria, conforme a [documentação profissional](LEIA-ME_profissional_v2.md). A validação comunicacional utiliza `Gerador/validar_base_comunicacional_definitiva.py` com `--base teste`.

O protocolo inicial previa revisão qualitativa antes do processamento oficial. Em 29/11/2026, após a geração e antes da análise, decidiu-se dispensá-la por restrição de prazo, mantendo a validação estrutural e os 40 perfis com 8.000 mensagens. A [decisão de dispensa](decisao_dispensa_revisao_TST.md) registra a alteração e sua limitação. O script complementar `Gerador/processar_tst_sem_revisao.py` reutiliza as funções congeladas sem exigir a declaração de revisão qualitativa.

O processamento oficial utiliza o ambiente registrado e os modelos em modo offline. Os resultados comunicacionais estão em `Gerador/teste/comunicacional/resultados/`. O comando `predizer` de `Gerador/avaliar_sinalizacoes_v2.py` aplica a regra congelada e produz `pred_com.json`.

Os hashes das duas predições foram registrados antes da revelação dos rótulos, conforme [hashes_predicoes.txt](../Gerador/teste/hashes_predicoes.txt). A revelação e a avaliação integrada utilizam os comandos `revelar` e `avaliar`, com verificação dos hashes das predições. Os rótulos e o resultado da avaliação encontram-se em `Gerador/teste/rotulos_revelados.json` e `Gerador/teste/avaliacao_integrada.json`.

## 7. Limites da reprodução

Os guias atuais reproduzem a análise das bases preservadas e não recriam a geração sintética. O repositório não contém todos os insumos privados originais, sementes e planos necessários para repetir integralmente a geração e a validação contra esses planos. Os controles de identidade dos modelos utilizam os metadados disponíveis; não equivalem à verificação de todos os pesos dos modelos. As revisões exatas dos modelos de polaridade e embeddings não foram registradas.

A ausência de revisão qualitativa específica da TST limita a confirmação de que as alterações comunicacionais planejadas foram efetivamente reproduzidas nas mensagens. Os rótulos representam as condições atribuídas na simulação. A reprodução com os rótulos já revelados não constitui nova avaliação cega, e os resultados não demonstram eficácia em ambientes profissionais reais.
