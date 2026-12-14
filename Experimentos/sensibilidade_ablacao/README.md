# Comparação de composições e indicadores isolados — correções 14 e 31

## Escopo e procedimento

A comparação com alternativas mais simples foi desenvolvida durante a revisão do método (correções 14 e 31), inicialmente sobre as bases DEV e piloto. Ela complementa as análises de sensibilidade de parâmetros, sem modificar os geradores, os pesos ou os limiares principais. A origem empírica dos pesos deve ser distinguida dos resultados obtidos posteriormente com as alternativas. Este documento diferencia o procedimento inicialmente proposto da comparação complementar efetivamente realizada na TST após a revelação dos rótulos.

O script `analisar_alternativas.py`, utilizado na etapa de desenvolvimento, confere os scores e componentes exportados contra os indicadores usando as funções do método, exige cobertura integral e as mesmas unidades por perfil (20/10 dias comunicacionais ou 1/1 janela profissional). Para pesos iguais calcula a média dos dois componentes antes do arredondamento diário, com a mesma função de arredondamento do algoritmo original. Sentimento e proximidade linguística isolados usam suas pontuações diárias arredondadas; quantidade de mensagens é a média por dia com mensagens, em mensagens/dia, sem transformação para 0–100. Redução nessa média é a direção de sinalização proposta, não qualquer mudança de frequência. No desenho atual, o número de mensagens não foi alvo direto da intervenção. Para cada alternativa, queda = média da referência − média da comparação (positivo significa redução). A pontualidade é 100 × `onTimeRate`, proporção entre cartões entregues, não entre todas as obrigações; a convenção do WorkSense é zero se houver obrigações e nenhuma entrega. Progresso, prazo e qualidade usam os componentes do score original. Não se excluem perfis por resultado; ausência de indicador exige investigação. Os JSONs guardam as médias, quedas e hashes dos insumos e módulos. Os quatro conjuntos de resultados desta etapa correspondem às duas dimensões da DEV e aos pilotos V4 e V1, sem ajuste de limiares ou inferência de acurácia.

## Reprodução das comparações de desenvolvimento e piloto

Os arquivos `desenvolvimento_chat.json`, `desenvolvimento_profissional.json`, `piloto_v4_chat.json` e `piloto_v1_profissional.json` preservam os resultados exploratórios. Os arquivos `reproducao_v4.json` e `reproducao_profissional_v1.json` registram as reproduções dos pilotos.

Na raiz do repositório, com o ambiente virtual ativo, os comandos abaixo produzem novos arquivos em uma pasta externa. O caminho de saída deve ser inédito.

```powershell
$a = 'Experimentos/sensibilidade_ablacao'
$saida = '../WorkSense-Resultados/alternativas_dev_pilotos'
New-Item -ItemType Directory -Path $saida
python -B "$a/testar_alternativas.py"
python -B "$a/analisar_alternativas.py" resumir --dimensao comunicacional --scores 'Logs/chat_scores.json' --indicadores 'Logs/indicadores_chat.json' --saida "$saida/desenvolvimento_chat.json"
python -B "$a/analisar_alternativas.py" resumir --dimensao profissional --scores 'Logs/professional_period_scores.json' --indicadores 'Logs/indicadores_profissional_periodos.json' --saida "$saida/desenvolvimento_profissional.json"
python -B "$a/analisar_alternativas.py" resumir --dimensao comunicacional --scores 'Gerador/referencia_pipeline_v4/chat_scores.json' --indicadores 'Gerador/piloto/analise_piloto_estilo_v4/Logs/indicadores_chat.json' --saida "$saida/reproducao_v4.json"
python -B "$a/analisar_alternativas.py" resumir --dimensao profissional --scores 'Gerador/piloto/profissional_v1/validado/professional_period_scores.json' --indicadores 'Gerador/piloto/profissional_v1/validado/indicadores_profissional_periodos.json' --saida "$saida/reproducao_profissional_v1.json"
```

A comparação deve considerar o conteúdo de `profiles`. O hash do JSON completo pode diferir em razão do registro de identidade do script (`script_sha256`) e dos finais de linha dos arquivos de entrada. Os resultados históricos não são sobrescritos.

## Critérios de comparação definidos durante o desenvolvimento

**Comunicacional.** Cada alternativa é calibrada separadamente sobre a mesma CAL de 40 perfis planejados como estáveis. O limiar corresponde ao máximo entre zero e a segunda maior queda, com regra estrita `queda > limiar`. A configuração principal deve reproduzir o limiar oficial. Cada limiar tem a unidade de sua respectiva medida. Empates podem reduzir a taxa de sinalização; a referência de 2/41 é marginal sob permutabilidade e sem empates, não uma garantia condicional ou uma taxa comprovada de falsos positivos.

**Profissional.** O critério `queda >= 7` é aplicado ao score composto, progresso, prazo, qualidade e pontualidade (sete pontos percentuais neste último caso). A calibração profissional auxiliar foi descartada para limitar o escopo. Embora as medidas tenham faixa nominal de 0 a 100, possuem distribuições, amplitudes e propensões a falsos alarmes distintas. A comparação descreve o comportamento sob um critério numérico fixo; não demonstra superioridade geral nem desempenho sob taxas de falsos alarmes equivalentes. Como a intervenção profissional é predominantemente de prazo, uma eventual vantagem desse componente não pode ser generalizada para outros tipos de alteração.

## Proposta inicial e procedimento efetivamente realizado

A proposta inicial previa versionar os scripts auxiliares antes da CAL, registrar os limiares alternativos no congelamento integrado e fixar os hashes das predições principais e alternativas antes da revelação dos rótulos. O script `analisar_alternativas.py` inclui os comandos `calibrar`, `predizer` e `avaliar` para esse desenho. O plano previa 40 IDs em CAL/TST, dez rótulos por grupo A–D e apresentação das matrizes de confusão, sensibilidade, especificidade e intervalos de Wilson de 95%. As verificações de hashes do script auxiliar não substituem os controles de proveniência e separação de acessos do pipeline principal.

Essa sequência não foi executada integralmente para as alternativas. O método principal e seus limiares foram congelados antes da TST, com as predições registradas antes da revelação. A comparação complementar com indicadores isolados foi realizada posteriormente, com os rótulos já revelados, pelo script `Gerador/comparar_indicadores_isolados.py`.

A comparação efetivamente realizada mantém as predições principais, utiliza a mesma regra de calibração da CAL para cada alternativa comunicacional e aplica o critério fixo de sete pontos às alternativas profissionais. Não houve seleção retrospectiva de uma nova configuração principal. Os resultados dessa comparação são exploratórios, não uma avaliação independente cega adicional.

Os registros estão em [`Gerador/teste/comparacao_indicadores/`](../../Gerador/teste/comparacao_indicadores/). A reprodução encontra-se na [Etapa 07 — Comparação com indicadores isolados](../../Reproducao/Etapa07/07_Indicadores_Isolados.md).

A análise de sensibilidade unifatorial da TST, que mantém os limiares principais fixos, está documentada separadamente na [Etapa 08](../../Reproducao/Etapa08/08_Analise_Sensibilidade.md). As análises não devem ser confundidas: a comparação com indicadores isolados aplica a regra de calibração por alternativa comunicacional, enquanto a sensibilidade de parâmetros mantém o limiar oficial.
