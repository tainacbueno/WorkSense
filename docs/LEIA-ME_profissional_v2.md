# Pipeline profissional V2 do WorkSense

A versão V2 do procedimento profissional utiliza o mecanismo de geração e processamento desenvolvido na V1, integrando-o ao delineamento da TST comunicacional. As regras, condições de intervenção e níveis de intensidade estão descritos no [protocolo profissional V2](protocolo_profissional_v2.md). Os dados são simulados e representados no formato de exportação do Trello; a geração profissional não utiliza uma API externa.

## 1. Ambiente e verificações

O procedimento utiliza Python, Git e o fuso IANA `America/Sao_Paulo`. O ambiente experimental e as dependências estão documentados na [Etapa 01](../Reproducao/Etapa01/01_Configuracao.md).

Os testes automatizados da V1 e da V2 utilizam diretórios temporários e não modificam os dados arquivados:

```powershell
python -B Gerador/testar_profissional_v1.py
python -B Gerador/testar_profissional_v2.py
```

A V1 permanece como dependência da V2. Os registros do piloto profissional V1 encontram-se em `Gerador/piloto/profissional_v1/`. As verificações matemáticas e de isolamento temporal estão descritas na [Etapa 04](../Reproducao/Etapa04/04_Verificacoes_Tecnicas.md).

O limiar profissional de sete pontos foi definido empiricamente pelos autores, sem aprovação específica do orientador, conforme o protocolo. A CAL destina-se exclusivamente à calibração comunicacional; o limiar profissional não é recalibrado nessa base.

## 2. Dependência do congelamento integrado

A geração oficial depende do plano comunicacional definitivo e da interface `make_plan('teste', assignment_seed)` do gerador V4, que utiliza os identificadores TST001 a TST040. A V2 profissional não substitui nem libera o gerador comunicacional.

Antes da geração da TST, foram consolidados os arquivos de método, os protocolos e os registros da CAL em um commit identificado pela tag `metodo-congelado-final` (`dee93687d58ab3d83807adc6b535568248cd414e`). O [congelamento integrado](../Gerador/teste/congelamento_integrado.json) registra os arquivos, hashes e regras do experimento. O comando `congelar` de `Gerador/preparar_experimento_v2.py` verifica a tag, o commit e a correspondência de bytes dos arquivos. Diferenças de finais de linha devem ser investigadas sem desativar as verificações.

O registro de versionamento não comprova envio do hash ao orientador nem aprovação externa. O acesso aos insumos privados é controlado pela organização do experimento.

## 3. Plano, manifesto e geração profissional

O plano comunicacional privado define a atribuição dos perfis às condições A–D. O procedimento V2 utiliza essa mesma atribuição na dimensão profissional, sem realizar novo sorteio dos grupos. O manifesto acrescenta as intensidades profissionais leve e acentuada para os grupos C e D.

A semente profissional prevista no protocolo é distinta da semente de atribuição A–D e deve ser definida antes da geração. A seleção de sementes ou a regeneração de perfis em função dos scores ou das sinalizações não integra o procedimento.

| Script | Procedimento |
| --- | --- |
| `Gerador/preparar_experimento_v2.py manifesto` | Produz o manifesto a partir do plano comunicacional, do congelamento e da semente profissional. |
| `Gerador/gerar_profissional_v2.py` | Gera os registros profissionais conforme o manifesto e o plano. |
| `Gerador/validar_profissional_v2.py` | Valida os registros em relação ao manifesto e ao plano, normaliza os eventos, extrai os indicadores e calcula os scores. |

Na geração original, os comandos recebem `--plano-comunicacional`, `--congelamento` e, conforme o procedimento, `--seed-profissional`, `--manifesto`, `--origem` e `--saida`. Os planos, manifestos e sementes privados não fazem parte da reprodução analítica atual. A geração completa exigiria os insumos privados originais e não deve ser substituída por um novo plano apresentado como se fosse o original.

A TST profissional contém 40 perfis, 480 cartões e 4.822 ações brutas. As dimensões comunicacional e profissional compartilham os mesmos identificadores e condições planejadas. O número de eventos normalizados pode diferir do número de ações brutas.

## 4. Entradas e resultados preservados

| Material | Localização |
| --- | --- |
| Log operacional da TST | `Gerador/teste/profissional/para_analise/trello_log.json` |
| Eventos normalizados | `Gerador/teste/profissional/validado/trello_events_normalizados.json` |
| Indicadores por período | `Gerador/teste/profissional/validado/indicadores_profissional_periodos.json` |
| Scores profissionais | `Gerador/teste/profissional/validado/professional_period_scores.json` |
| Registro de integridade | `Gerador/teste/profissional/validado/integridade.json` |
| Predições profissionais | `Gerador/teste/profissional/validado/pred_prof.json` |

O log operacional da TST, disponibilizado posteriormente no repositório, foi reconstruído com conteúdo idêntico ao original, conforme a correspondência do SHA-256 com o valor registrado em `integridade.json`.

## 5. Predição, revelação e avaliação integrada

O comando `predizer` de `Gerador/avaliar_sinalizacoes_v2.py` recebe a dimensão, os scores, o congelamento e o caminho de saída. Aplica as regras congeladas: queda comunicacional superior a 4,9915 pontos e queda profissional igual ou superior a sete pontos, com cobertura integral das evidências.

No experimento original, as predições das duas dimensões foram registradas antes da revelação das condições. Os hashes estão preservados em [hashes_predicoes.txt](../Gerador/teste/hashes_predicoes.txt). O procedimento `revelar` requer o manifesto e o plano privado, os arquivos de predições, os respectivos hashes registrados e a confirmação do registro anterior. O procedimento `avaliar` utiliza os rótulos revelados e verifica novamente as predições e o congelamento.

A avaliação integrada registra as matrizes de confusão, sensibilidade e especificidade com intervalos de Wilson, resultados por intensidade, distribuição das quedas, teste permutacional de postos, delta de Cliff, margens por perfil e resultados conjuntos por condição A–D. O teste de postos é uma análise exploratória, conforme a adaptação metodológica registrada durante a revisão do trabalho, sem confirmação específica do orientador no registro original. O CLI V2 é utilizado no teste integrado; o CLI estatístico V1 permanece associado à análise de desenvolvimento.

Os resultados originais estão em [avaliacao_integrada.json](../Gerador/teste/avaliacao_integrada.json). A reprodução do log profissional, dos indicadores, dos scores e da avaliação está documentada na [Etapa 06](../Reproducao/Etapa06/06_Teste_Independente.md). Os comandos dessa etapa utilizam diretórios de saída externos ao repositório, sem sobrescrever os resultados históricos.

## 6. Limitações

Os resultados profissionais são condicionados às intervenções simuladas, predominantemente relacionadas a prazos. As métricas descrevem a capacidade de sinalização nessas condições, sem estabelecer validade em trabalhadores reais ou equivalência entre os scores e o desempenho profissional.

A reprodução analítica utiliza os registros preservados. A validação integral contra os planos privados exige insumos que não estão disponibilizados no repositório. A reexecução com os rótulos já revelados não constitui nova avaliação cega.
