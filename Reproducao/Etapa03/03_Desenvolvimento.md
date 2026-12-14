# Etapa 03 — Desenvolvimento e avaliação exploratória (DEV)

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa02/02_Bases_Experimentais.md">
        <strong>02 — Bases experimentais</strong>
      </a>
    </td>
    <td width="300" align="center">
      <em>Índice de reprodução</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>Guia geral</strong>
      </a>
    </td>
    <td width="300" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa04/04_Verificacoes_Tecnicas.md">
        <strong>04 — Verificações técnicas</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Nesta etapa, é reproduzida a análise dos quatro perfis simulados utilizados durante o desenvolvimento do WorkSense. Os perfis representam diferentes combinações de estabilidade e alteração na comunicação e na execução de tarefas. São examinadas as pontuações (scores), suas variações e as primeiras sinalizações, além dos gráficos e análises que ajudaram a desenvolver o método. Como essa base participou dos ajustes, os resultados têm caráter exploratório.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/03_Desenvolvimento.mp4)**

A base DEV foi utilizada durante o desenvolvimento do WorkSense para examinar o comportamento dos indicadores, dos scores e das sinalizações em quatro condições simuladas. A reprodução utiliza a versão consolidada da base, preservada em `Logs/`.

O refinamento de parte dos dados e a exploração de parâmetros ocorreram após a inspeção de resultados preliminares. Assim, as análises desta etapa são exploratórias; a correspondência entre os scores e as condições planejadas não constitui uma avaliação independente. O histórico da geração, das alterações e das limitações do registro está em [histórico da base de desenvolvimento](../../docs/historico_base_desenvolvimento.md).

## 1. Entradas e procedimentos

| Entrada | Localização | Finalidade |
| --- | --- | --- |
| 800 mensagens | [`mensagens_simuladas_4perfis_v2.json`](../../Logs/mensagens_simuladas_4perfis_v2.json) | Extração dos indicadores comunicacionais |
| Log de 56 cartões e 659 ações | [`trello_log_simulado_4perfis.json`](../../Logs/trello_log_simulado_4perfis.json) | Normalização dos eventos e extração dos indicadores profissionais |
| Indicadores comunicacionais arquivados | [`indicadores_chat.json`](../../Logs/indicadores_chat.json) e [`indicadores_chat_controle.json`](../../Logs/indicadores_chat_controle.json) | Recálculo rápido dos scores e do controle interno |
| Resultados de referência | [`Logs/`](../../Logs/) | Comparação com os resultados recalculados |

Os procedimentos originais estão nos notebooks [`Pré-Processamento.ipynb`](../../Scripts/Pré-Processamento.ipynb), [`extrairInfosLogTrello.ipynb`](../../Scripts/extrairInfosLogTrello.ipynb) e [`calculosDeScore.ipynb`](../../Scripts/calculosDeScore.ipynb). O script [`reproduzir_dev.py`](reproduzir_dev.py) reutiliza esses procedimentos e os scripts de análise existentes. Nenhuma fórmula ou parâmetro do método é alterado.

A composição comunicacional principal utiliza sentimento e interação linguística. A estabilidade semântica é mantida como informação diagnóstica, sem participação no score final. A dimensão profissional considera progressão no fluxo de trabalho, prazo e qualidade.

**OBS:** O termo “diagnóstico”, quando associado à análise semântica neste documento, refere-se à investigação complementar do comportamento dos indicadores comunicacionais, e não implica na realização de laudo sobre os colaboradores.

### Condições e períodos

| Perfil | Comunicacional | Profissional |
| --- | --- | --- |
| A | Estável | Estável |
| B | Alterada | Estável |
| C | Estável | Alterada |
| D | Alterada | Alterada |

A janela de referência vai de 01/05/2026 a 30/05/2026; a de comparação, de 31/05/2026 a 14/06/2026. Cada perfil tem 20 dias com mensagens na referência e 10 na comparação.

No controle interno comunicacional, são utilizadas três janelas de dez dias úteis:

- Referência: 04/05 a 15/05/2026.
- Controle: 18/05 a 29/05/2026.
- Comparação (reanálise): 01/06 a 12/06/2026.

As referências linguísticas são calculadas para essas janelas; o sentimento diário é o mesmo da análise principal. A semântica diagnóstica preserva a referência da análise principal, conforme o procedimento empregado na correção da DEV. O controle interno não é uma estimativa de taxa de falso positivo em uma população real.

## 2. Preparação

Concluir as etapas [01 — Configuração](../Etapa01/01_Configuracao.md) e [02 — Bases experimentais](../Etapa02/02_Bases_Experimentais.md). Executar os comandos na raiz do repositório, com o ambiente virtual ativado.

O script exige uma pasta de saída nova, fora do repositório. Os exemplos abaixo criam resultados em uma pasta irmã, `WorkSense-Resultados/`. Não há necessidade de criar essas pastas manualmente. Para repetir uma execução, indicar outro nome de saída ou mover a saída anterior após conferi-la.

## 3. Reprodução das análises a partir dos indicadores preservados

```powershell
python -B Reproducao/Etapa03/reproduzir_dev.py --saida "../WorkSense-Resultados/Etapa03/tabelas"
```

Este modo:

- Recalcula 120 scores comunicacionais e 120 scores de controle a partir dos indicadores arquivados, conferindo score, componentes, cobertura de evidência e avisos com os JSONs de referência.
- Reexecuta a normalização do log profissional, a agregação dos indicadores por janela e o cálculo dos oito scores profissionais. Confere os 718 eventos normalizados e os indicadores com os registros arquivados, além dos campos de score citados acima.
- Reproduz as tabelas de distribuição, decomposição dos scores, controle comunicacional, sinalizações demonstrativas e sensibilidade (28 configurações comunicacionais e 21 configurações profissionais distintas, considerando a configuração principal).
- Reexecuta a decomposição detalhada, a conferência retrospectiva do componente semântico e a exploração das sinalizações a partir dos scores preservados e da sensibilidade recalculada.

Não há carregamento dos modelos de PLN neste modo. Os indicadores comunicacionais já estão disponíveis e são reutilizados.

### Arquivos de saída

| Arquivo ou diretório | Conteúdo |
| --- | --- |
| `tabelas/tabelas.md` | Tabelas consolidadas e rastreabilidade das entradas |
| `tabelas/*.csv` | Dados tabulares, configurações e amplitudes da sensibilidade |
| `trello_events_normalizados.json` | Eventos reextraídos do log original |
| `indicadores_profissional_periodos.json` | Indicadores profissionais recalculados |
| `professional_period_scores_recalculados.json` | Campos analíticos dos scores recalculados (sem os metadados adicionais de apresentação do notebook) |
| `conferencia_profissional.json` | Comparação com os resultados preservados |
| `decomposicao.md` | Componentes, contribuições ponderadas e resíduos de arredondamento |
| `semantica.txt` | Conferência de 120 componentes semânticos e recomposição hipotética com peso de 25% |
| `sinalizacoes/relatorio.md` e `sinalizacoes/*.csv` | Regras exploratórias, grade de limiares, controle e sensibilidade das sinalizações |
| `execucao_*.txt` | Saídas dos scripts originais |
| `hashes_entradas.json` | SHA-256 dos arquivos JSON em `Logs/` e dos notebooks da cópia executada |

Os hashes documentam as entradas efetivamente utilizadas. Alterações de final de linha podem afetar hashes de arquivos DEV sem modificar seu conteúdo JSON. As conferências desta etapa comparam conteúdo e valores analíticos, não exigem igualdade binária dos arquivos exportados.

### Resultados de referência

A tabela utiliza queda = referência menos comparação. Valores arredondados para duas casas decimais. Queda negativa indica aumento do score.

| Perfil | Queda SC | Queda SO | Sinalização demonstrativa (4/15) |
| --- | ---: | ---: | --- |
| A | -0,10 | 0,00 | Nenhuma |
| B | 4,35 | 0,00 | Comunicacional |
| C | 0,62 | 24,63 | Profissional |
| D | 5,04 | 18,07 | Ambas |

Os limiares demonstrativos de 4 e 15 pontos pertencem à exploração histórica da DEV. Não são os limiares do método congelado aplicado à TST. No relatório original de sinalizações, a convenção é delta = comparação menos referência, portanto o sinal das variações é invertido em relação à tabela acima.

Na conferência semântica, a diferença máxima entre o componente reconstruído a partir das similaridades armazenadas e o componente diário registrado é de 0,004 ponto, antes do arredondamento para duas casas. A recomposição com peso semântico de 25% utiliza os componentes armazenados e não constitui nova inferência de embeddings. A análise retrospectiva e suas limitações estão em [estabilidade semântica](../../Experimentos/estabilidade_semantica/README.md).

## 4. Reprodução do processamento comunicacional a partir das mensagens

Para reexecutar também os modelos de PLN, utilizar um segundo diretório de saída:

```powershell
python -B Reproducao/Etapa03/reproduzir_dev.py --modo pln --saida "../WorkSense-Resultados/Etapa03/pln"
```

O script ativa o modo offline antes de carregar as funções e os modelos do notebook original. Executa a extração linguística, o cálculo das referências e da diversidade lexical (MATTR), a inferência de sentimento e a análise semântica sobre as 800 mensagens. Em seguida, calcula os scores da análise principal e do controle interno, reutilizando a mesma inferência de sentimento e semântica nas duas análises, conforme os registros da DEV.

Saídas: `indicadores_chat.json`, `chat_scores.json`, `indicadores_chat_controle.json`, `chat_scores_controle.json` e `conferencia_pln.json`. A conferência informa a igualdade do conteúdo de cada família de indicadores, a quantidade de scores finais e componentes divergentes e a maior diferença absoluta dos scores, quando as chaves correspondem.

O resultado esperado é a correspondência com os JSONs arquivados. A execução de inferência depende dos modelos e do ambiente disponíveis. Se houver diferenças, os arquivos recalculados são preservados, a divergência é informada e o script termina com código de erro. Não são ajustados indicadores, parâmetros ou valores de referência para obter igualdade. A conferência exata é um critério de reprodução, não um teste da validade científica do indicador.

A preparação do ambiente e os modelos em cache são necessários para este modo. Caso falte algum modelo, seguir a [Etapa 01](../Etapa01/01_Configuracao.md). A execução pode levar mais tempo que a reprodução das tabelas, especialmente em CPU.

## 5. Visualizações originais

```powershell
python -B Reproducao/Etapa03/reproduzir_dev.py --modo graficos --saida "../WorkSense-Resultados/Etapa03/graficos"
```

Este modo executa apenas a célula de visualização de `calculosDeScore.ipynb`, com o diretório de trabalho redirecionado para a saída. Utiliza os scores e as mensagens arquivados, sem executar novamente os modelos ou os cálculos de score. Gera, em `outputs_graficos/`, três gráficos PNG (média diária de mensagens, score comunicacional médio e score profissional por período) e cinco tabelas CSV. Os gráficos de volume do notebook utilizam dias corridos da janela como denominador, diferentemente da contagem de dias com mensagens da caracterização da base. A reprodução das figuras não exige igualdade de pixels, que pode variar com a plataforma e as fontes instaladas.

## 6. Conferência final

```powershell
git status --short
```

A execução não deve modificar arquivos versionados. O script registra e confere os hashes dos JSONs em `Logs/` e dos notebooks antes e depois do processamento. As saídas permanecem fora do repositório. Se uma execução falhar, consultar a mensagem e os registros da saída existente antes de tentar novamente em outra pasta.

A DEV permanece uma base de desenvolvimento. A reprodução dos cálculos, do controle e das sinalizações demonstrativas verifica os procedimentos e resultados preservados, sem regenerar os dados sintéticos ou substituir a calibração e a avaliação independente posteriores.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa02/02_Bases_Experimentais.md">
        <strong>02 — Bases experimentais</strong>
      </a>
    </td>
    <td width="300" align="center">
      <em>Índice de reprodução</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>Guia geral</strong>
      </a>
    </td>
    <td width="300" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa04/04_Verificacoes_Tecnicas.md">
        <strong>04 — Verificações técnicas</strong>
      </a>
    </td>
  </tr>
</table>
