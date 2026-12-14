# Verificações complementares — cálculos e isolamento temporal (correções 20 e 28)

## Escopo e evidências

A verificação matemática (correção 28) utiliza uma segunda implementação dos cálculos, sem importar os módulos do WorkSense. A especificação foi construída a partir das equações e da descrição metodológica da versão do artigo disponível durante a revisão, complementadas pelos parâmetros registrados em `Gerador/score_funcoes_originais.py`, pois nem todas as equações intermediárias estavam apresentadas no artigo. A reprodução local dos pilotos retornou 692 de 720 comparações comunicacionais exatas, com diferença máxima de 0,01 e nenhuma fora da tolerância, e 216 de 216 comparações profissionais exatas. Verifica componentes e subcomponentes que participam dos scores e não a extração de indicadores, cobertura, advertências ou indicadores complementares sem peso. Usa Decimal, arredondamento half-even e tolerância de 0,01 ponto para componentes arredondados; todas as diferenças foram preservadas. Nenhum resultado original foi sobrescrito.

| Base | Unidades | Comparações | Exatas | Diferença máxima |
|---|---:|---:|---:|---:|
| Desenvolvimento chat corrigido |120|720|689|0,01|
| Piloto V4 chat |120|720|692|0,01|
| Desenvolvimento profissional |8|72|72|0|
| Piloto V1 profissional (mecanismo reutilizado na V2) |24|216|216|0|

Os 272 scores finais coincidem exatamente. As 59 diferenças são no sentimento, em empates de arredondamento decimal; não afetam o score final. JSONs incluem cada comparação, hashes dos arquivos originais e exemplo numérico. Cinco grupos de casos sintéticos manuais verificam pontos conhecidos, saturação e ausência de componentes.

### Exemplo numérico — Perfil B, 04/05/2026 (desenvolvimento corrigido)

- S = 50 + 50 × (0,034 − 0,035) = 49,95.
- Extensão: x=22,29, mediana=21,17, MAD=0,83. Escala=max(2; 0,20×21,17; 1,4826×0,83)=4,234. Proximidade=100×[1−|22,29−21,17|/(3×4,234)]=91,1824909463…
- Sentenças: x=2,14, mediana=2,00, MAD=0,17. Escala=max(0,25; 0,20×2; 1,4826×0,17)=0,4. Proximidade=88,3333333333…
- MATTR: x=0,9206, referência=0,9358. Escala=max(0,08; 0,20×0,9358)=0,18716. Proximidade=97,2928688466… (sem MAD).
- IL=0,35×91,1824909463…+0,45×97,2928688466…+0,20×88,3333333333…=93,3623294789…
- SC=(8×49,95+7×93,3623294789…)/15=70,2090870901… → 70,21.
- Referência diária: 19 outros dias do baseline; referência lexical: 15 dias excluindo o bloco avaliado. Não implica acompanhamento em tempo real.

## Correção 20

Teste de regressão com os módulos atuais: log integral versus ações truncadas até o fechamento local do baseline (30/05/2026), com listas do quadro mantidas constantes. Desenvolvimento: 659→363 ações; piloto profissional: 1440→725 ações. Indicadores, scores e eventos normalizados até o corte idênticos. Mais cinco variantes controladas com ações futuras e um teste de fronteira temporal (último segundo local); os oito testes de isolamento temporal profissional foram reproduzidos no ambiente local do projeto, sem divergências nos indicadores e scores do período de referência. O arquivo `reproducao_profissional.json` confirma a aprovação dos oito testes, com todos os registros individuais apresentando `passed: true`. O controle positivo confirma efeito dos eventos na janela estendida, evitando um teste que passaria mesmo ignorando todas as ações. No cenário controlado o score do baseline é 72,50 em todas as variantes. Não comprova ausência de qualquer vazamento em logs reais incompletos ou com configuração de listas alterada; nomes de membros/listas do export podem carregar metadados posteriores. A configuração fixa do quadro é pressuposto do experimento. A mesma quantidade de obrigações por janela implica densidade diferente; indicadores não são produtividade por dia.

A verificação comunicacional adicional usa os modelos reais e compara o processamento da base V4 completa e truncada à referência. A execução foi realizada no ambiente analítico do projeto em 28/11/2026, após a preparação dos modelos de PLN: 800 mensagens completas, 530 na referência, igualdade exata das quatro famílias de indicadores e nenhuma divergência nos 80 scores da referência (`reproducao_comunicacional.json`, `passed_exact: true`). Trata-se de uma verificação complementar à correção 20. Não testa acompanhamento contínuo: a referência linguística usa os outros dias da janela de referência, e MATTR usa o bloco retrospectivo.

## Reprodução das verificações

Os resultados foram obtidos com as bases DEV e piloto preservadas, não com as bases oficiais CAL e TST. A reprodução atual está documentada na [Etapa 04 — Verificações técnicas](../Reproducao/Etapa04/04_Verificacoes_Tecnicas.md), que reúne as comparações matemáticas, o isolamento temporal profissional e comunicacional e a equivalência do pipeline V4.

Os arquivos corrigidos da DEV utilizados nas comparações são `Logs/indicadores_chat.json`, `Logs/chat_scores.json`, `Logs/indicadores_profissional_periodos.json` e `Logs/professional_period_scores.json`. Os resultados e hashes registrados anteriormente permanecem nas pastas `verificacao_calculos/` e `isolamento_temporal/`.

Com o ambiente virtual ativo, na raiz do repositório, os procedimentos podem ser reexecutados em diretórios novos e externos:

```powershell
python -B Reproducao/Etapa04/reproduzir_verificacoes.py --saida "../WorkSense-Resultados/Etapa04/rapidas"
python -B Reproducao/Etapa04/reproduzir_verificacoes.py --modo isolamento --saida "../WorkSense-Resultados/Etapa04/isolamento"
```

O segundo comando requer os modelos de PLN preparados conforme a Etapa 01. Os relatórios de eventuais divergências devem ser preservados e investigados, sem regenerar mensagens ou ajustar parâmetros e tolerâncias para obter concordância. As verificações técnicas não constituem avaliação independente da capacidade de sinalização e seus resultados não foram utilizados para selecionar limiares.
