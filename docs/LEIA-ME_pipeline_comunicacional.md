# WorkSense — preparação do pipeline comunicacional definitivo

Extraia na raiz do WorkSense. Este pacote só contém arquivos novos. Nenhum dos scripts/notebooks existentes é substituído. Os scripts novos dependem dos 14 scripts ativos já organizados; especialmente a V4 comunicacional e a V2 profissional. Use o mesmo Python/ambiente de PLN usado para o piloto V4.

## Execute agora (sem geração oficial)

```powershell
python -B Gerador/testar_pipeline_comunicacional.py
```

Esperado: `Ran 3 tests ... OK`. São fixtures sem API e sem modelos PLN. Os 40 perfis/8.000 mensagens em cada etapa são fictícios de teste, não dados oficiais.

Reprocesse as 800 mensagens do piloto V4 com os modelos já instalados no ambiente:

```powershell
$origem = 'Gerador/piloto/estilo_cerebras_v4/validado/para_analise/mensagens.json'
$anterior = 'Gerador/piloto/analise_piloto_estilo_v4/Logs/indicadores_chat.json'
$novo = 'Gerador/piloto/verificacao_pipeline_v4'
python -B Gerador/preprocessar_comunicacional.py --base piloto --mensagens $origem --saida $novo
python -B Gerador/calcular_score_comunicacional.py --base piloto --indicadores "$novo/indicadores_chat.json" --saida "$novo/chat_scores.json"
python -B Gerador/testar_pipeline_comunicacional.py --comparar "$novo/indicadores_chat.json" --referencia-indicadores $anterior
```

Esperado: três comparações `True` e confirmação da equivalência integral. Caso haja diferenças, preserve os resultados e envie o log; não altere os scores para fazê-los coincidir. Se a pasta de saída já existir, use outro nome. Não use outro interpretador/modelo para contornar dependências. Os 120 scores de referência reais estão em `Gerador/referencia_pipeline_v4/` (resultado anterior, não nova análise). A pasta nova guarda indicadores, scores e registros de execução, sem alterar os pilotos anteriores.

**Pare aqui enquanto a revisão qualitativa V4 estiver pendente.** Os passos seguintes estão documentados para uso posterior, após conferência dos resultados e definição de responsáveis. Não é necessário executá-los agora.

## Depois da revisão — congelar a calibração

Registrar decisão e ressalvas da revisão V4 em `docs/decisao_revisao_v4.md`, mantendo os registros originais separadamente. Após equivalência, criar registro de ambiente:

```powershell
python -B Gerador/controle_comunicacional.py ambiente --execucao-piloto "$novo/execucao_pln.json" --saida docs/ambiente_pln_congelado.json
```

Adicionar apenas arquivos de método, documentação e registro do ambiente/revisão sem revelar rótulos do teste. Criar commit e tag (exemplo `gerador-calibracao-congelado`) antes de gerar CAL. Incluir no commit todos os arquivos em `CORE` de `Gerador/controle_comunicacional.py`, `docs/protocolo_pipeline_comunicacional.md`, revisão e ambiente. Incluir também os protocolos anteriores efetivamente usados, se presentes, em `--arquivos-metodo`. Conferir `git status` antes de cada commit; não usar `git add .`. A verificação exige igualdade de bytes com os blobs Git; caso CRLF/LF difiram, parar e conferir a configuração Git antes de normalizar qualquer arquivo. Não desativar a verificação. Não executar o comando de confirmação antes de concluir a revisão.

```powershell
New-Item -ItemType Directory -Force Gerador/calibracao
$calFreeze = 'Gerador/calibracao/congelamento_calibracao.json'
python -B Gerador/controle_comunicacional.py congelar-calibracao --tag gerador-calibracao-congelado --revisao docs/decisao_revisao_v4.md --ambiente docs/ambiente_pln_congelado.json --confirmar-revisao-v4 --saida $calFreeze
```

## Gerar, revisar e analisar CAL

O diretório privado deve ficar fora do compartilhamento com analistas/revisores. Exemplo local fora do repo (ajuste às permissões reais; OneDrive pode sincronizar). Não publicar requisições/respostas ou planos privados. Definir `CEREBRAS_API_KEY` no terminal sem registrar o valor em arquivo. Não iniciar sem disponibilidade de quota. Repetir o mesmo comando em caso de interrupção por cota/conexão; se necessário, `--perfis CAL001 CAL002 ...` permite retomar subconjunto, mas validação exige todos os 40.

```powershell
$calPriv = '../WorkSense_Privado/calibracao'
$calVal = 'Gerador/calibracao/validado'
$calRes = 'Gerador/calibracao/resultados'
python -B Gerador/gerar_comunicacional_definitivo.py --base calibracao --congelamento $calFreeze --saida $calPriv
python -B Gerador/validar_base_comunicacional_definitiva.py --base calibracao --congelamento $calFreeze --origem $calPriv --saida $calVal
```

Entregar somente `$calVal/para_revisao` para revisão. Preservar/fixar avaliações e registro de fidelidade antes de scores. A pasta `relatorio_privado` não deve ser entregue ao analista. Após a revisão:

```powershell
python -B Gerador/preprocessar_comunicacional.py --base calibracao --mensagens "$calVal/para_analise/mensagens.json" --recibo "$calVal/para_analise/recibo_validacao.json" --congelamento $calFreeze --confirmar-revisao-base --saida $calRes
python -B Gerador/calcular_score_comunicacional.py --base calibracao --indicadores "$calRes/indicadores_chat.json" --execucao-pln "$calRes/execucao_pln.json" --congelamento $calFreeze --saida "$calRes/chat_scores.json"
python -B Gerador/avaliar_sinalizacoes_v2.py calibrar --scores "$calRes/chat_scores.json" --saida "$calRes/limiar_comunicacional.json"
```

## Congelamento integrado antes do teste

Adicionar ao commit/tag final o registro de congelamento CAL, os dados CAL de `para_analise` (somente depois da revisão e verificação de acesso/credenciais), todos os resultados CAL, os arquivos profissionais V2 e protocolos correspondentes. Não adicionar `relatorio_privado`, planos individuais ou logs privados indiscriminadamente. `--arquivos-metodo` recebe todos os arquivos congelados na primeira etapa e os registros CAL (incluindo mensagens/indicadores, registro PLN e registro de scores). Após conferir commit/tag `metodo-congelado`, registrar o hash e encaminhá-lo ao orientador conforme acordado. Usar a V4 ORIGINAL no parâmetro `--gerador-comunicacional`, pois o plano é criado por ela e a V2 profissional verifica seu hash. O adaptador de liberação também fica congelado.

```powershell
$arquivosCal = (Get-Content $calFreeze -Raw | ConvertFrom-Json).files.PSObject.Properties.Name
$metodo = @($arquivosCal) + @($calFreeze, "$calVal/para_analise/mensagens.json", "$calVal/para_analise/recibo_validacao.json", "$calRes/indicadores_chat.json", "$calRes/execucao_pln.json", "$calRes/chat_scores_execucao.json")
# Acrescente os protocolos profissionais e outros registros de método efetivamente usados.
New-Item -ItemType Directory -Force Gerador/teste
$finalFreeze = 'Gerador/teste/congelamento_integrado.json'
python -B Gerador/preparar_experimento_v2.py congelar --tag metodo-congelado --gerador-comunicacional Gerador/gerar_comunicacional_estilo_v4.py --scores-calibracao "$calRes/chat_scores.json" --limiar-comunicacional "$calRes/limiar_comunicacional.json" --arquivos-metodo $metodo --confirmar-revisao-e-congelamento --saida $finalFreeze
```

## Teste independente

Somente após congelamento completo e registro/envio do hash. Semente privada de atribuição definida uma vez pelo responsável; não experimentar sementes. O plano pode ser registrado antes de iniciar API (`--planejar`), usando a mesma semente e saída na execução. Para o profissional, seguir o LEIA-ME V2 com o plano `$testPriv/plano_privado.json` e `$finalFreeze` como congelamento. O manifesto profissional exige semente própria distinta da atribuição A–D.

```powershell
$testPriv = '../WorkSense_Privado/teste'
$testVal = 'Gerador/teste/comunicacional/validado'
$testRes = 'Gerador/teste/comunicacional/resultados'
$seed = Read-Host 'Semente privada de atribuição previamente definida (inteiro)'
python -B Gerador/gerar_comunicacional_definitivo.py --base teste --congelamento $finalFreeze --saida $testPriv --seed-atribuicao $seed --planejar
python -B Gerador/gerar_comunicacional_definitivo.py --base teste --congelamento $finalFreeze --saida $testPriv --seed-atribuicao $seed
python -B Gerador/validar_base_comunicacional_definitiva.py --base teste --congelamento $finalFreeze --origem $testPriv --saida $testVal
```

Fixar revisão humana antes de processar. Analista recebe apenas arquivos permitidos; pode usar a pasta de análise, o congelamento e os arquivos públicos necessários à sua verificação. Não recebe o plano nem o manifesto. Use mesmo ambiente e cache dos modelos da calibração (modo offline de HF no processamento oficial).

```powershell
python -B Gerador/preprocessar_comunicacional.py --base teste --mensagens "$testVal/para_analise/mensagens.json" --recibo "$testVal/para_analise/recibo_validacao.json" --congelamento $finalFreeze --confirmar-revisao-base --saida $testRes
python -B Gerador/calcular_score_comunicacional.py --base teste --indicadores "$testRes/indicadores_chat.json" --execucao-pln "$testRes/execucao_pln.json" --congelamento $finalFreeze --saida "$testRes/chat_scores.json"
python -B Gerador/avaliar_sinalizacoes_v2.py predizer --dimensao comunicacional --scores "$testRes/chat_scores.json" --congelamento $finalFreeze --saida "$testRes/pred_com.json"
```

Registrar hash de ambas as predições antes da revelação; usar comandos V2 profissional para `revelar` e `avaliar`, com os caminhos e hashes reais. Não usar arquivos privados em commits acessíveis ao analista antes de registrar predições. Se qualquer checagem falhar, preserve logs e resolva sem escolher perfis/alterar limiares.

## Limites desta entrega

Testes automatizados passaram com fixtures fictícias; reprodução do score com indicadores reais do piloto confirmada. A equivalência integral dos indicadores depende da execução no seu ambiente: o ambiente de preparação não dispõe de `pt_core_news_sm`, `pysentimiento` e `sentence-transformers`. A verificação de identidade dos modelos registra revisões quando expostas e exige cache local, não hash de todos os pesos. O controle depende de declarações honestas e organização dos acessos. A revisão qualitativa V4 segue pendente. Nenhuma base oficial foi gerada. Não houve mudança nos scripts existentes.
