# Etapa 04 — Verificações técnicas

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa03/03_Desenvolvimento.md">
        <strong>03 — Desenvolvimento e avaliação exploratória</strong>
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
      <a href="../Etapa05/05_Calibracao.md">
        <strong>05 — Calibração e congelamento</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Esta etapa verifica se os programas realizam os cálculos conforme o método definido. Os cálculos são conferidos por uma segunda implementação. Também se verifica se os registros de um período posterior alteram indevidamente os resultados do período de referência e se diferentes formas de executar a análise das mensagens produzem resultados equivalentes. Essas verificações avaliam a consistência técnica do método.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/04_Verificacoes_Tecnicas.mp4)**

## Finalidade

As verificações técnicas examinam a implementação dos cálculos dos scores, o isolamento entre as janelas temporais e a equivalência do pipeline comunicacional aplicado ao piloto V4. São testes sobre as bases de desenvolvimento e piloto, anteriores à avaliação independente. Não estimam a capacidade de detectar alterações em colaboradores reais nem servem para selecionar limiares.

Os scripts originais e as evidências estão preservados em [Experimentos](../../Experimentos/) e [Gerador](../../Gerador/). O script auxiliar `reproduzir_verificacoes.py` executa esses procedimentos com o interpretador ativo, registra suas saídas no terminal e em arquivos de texto e interrompe a sequência se algum comando falhar. Não gera novas mensagens, não chama a API de geração e não modifica as entradas ou os resultados arquivados.

## 1. Verificações rápidas

A partir da raiz do repositório, com o ambiente virtual da Etapa 01 ativo:

```powershell
python -B Reproducao/Etapa04/reproduzir_verificacoes.py --saida "../WorkSense-Resultados/Etapa04/rapidas"
```

A pasta de saída deve ser nova e externa ao repositório. Para repetir uma execução, escolha outro caminho; os relatórios anteriores devem ser mantidos, inclusive quando houver divergências.

### 1.1. Segunda implementação dos cálculos

O script [verificar_calculos.py](../../Experimentos/verificacao_calculos/verificar_calculos.py) recalcula os componentes e os scores finais a partir de indicadores preservados, sem importar os módulos de cálculo do WorkSense. Utiliza aritmética decimal, arredondamento half-even, tolerância absoluta de 0,01 ponto e cinco grupos de casos manuais com resultados conhecidos. Cada comparação é registrada no JSON de saída, juntamente com os hashes das entradas.

| Base | Indicadores | Scores de referência |
|---|---|---|
| DEV comunicacional | [indicadores_chat.json](../../Logs/indicadores_chat.json) | [chat_scores.json](../../Logs/chat_scores.json) |
| Piloto V4 comunicacional | [indicadores_chat.json](../../Gerador/piloto/analise_piloto_estilo_v4/Logs/indicadores_chat.json) | [chat_scores.json](../../Gerador/referencia_pipeline_v4/chat_scores.json) |
| DEV profissional | [indicadores_profissional_periodos.json](../../Logs/indicadores_profissional_periodos.json) | [professional_period_scores.json](../../Logs/professional_period_scores.json) |
| Piloto V1 profissional | [indicadores_profissional_periodos.json](../../Gerador/piloto/profissional_v1/validado/indicadores_profissional_periodos.json) | [professional_period_scores.json](../../Gerador/piloto/profissional_v1/validado/professional_period_scores.json) |

Resultados arquivados e esperados:

| Base | Scores | Comparações | Exatas | Diferença máxima (pontos) |
|---|---:|---:|---:|---:|
| DEV comunicacional | 120 | 720 | 689 | 0,01 |
| Piloto V4 comunicacional | 120 | 720 | 692 | 0,01 |
| DEV profissional | 8 | 72 | 72 | 0 |
| Piloto V1 profissional | 24 | 216 | 216 | 0 |
| Total | 272 | 1.728 | 1.669 | 0,01 |

Os 272 scores finais coincidem exatamente. As 59 diferenças registradas referem-se ao componente de sentimento, em casos de arredondamento; nenhuma excede a tolerância. A comparação verifica os cálculos a partir dos indicadores fornecidos. A extração desses indicadores é examinada em outros procedimentos.

Os arquivos `desenvolvimento_chat.json`, `piloto_v4_chat.json`, `desenvolvimento_profissional.json` e `piloto_v1_profissional.json` contêm as novas comparações. As evidências originais estão em [verificacao_calculos](../../Experimentos/verificacao_calculos/).

### 1.2. Isolamento temporal profissional

O script [testar_isolamento_profissional.py](../../Experimentos/isolamento_temporal/testar_isolamento_profissional.py) compara o processamento integral e o processamento truncado ao fechamento do período de referência (30/05/2026, horário local), mantendo a configuração de listas do quadro constante.

São executados oito testes:

- Log DEV: 659 ações no arquivo integral e 363 no truncado.
- Log do piloto V1: 1.440 ações no arquivo integral e 725 no truncado.
- Cinco variantes controladas de ações futuras: entrega, reabertura, alteração de prazo, alteração de responsável e checklist com entrega.
- Inclusão de ação no último segundo do dia local.

Nas variantes com ações futuras, o controle positivo verifica se a ação produz o efeito esperado quando incluída na janela estendida. No cenário controlado, o score de referência permanece em 72,50. O resultado esperado é a aprovação dos oito testes (`passed: true`), conforme a [execução arquivada](../../Experimentos/isolamento_temporal/reproducao_profissional.json). A nova execução gera `isolamento_profissional.json`.

A verificação é específica aos logs e casos controlados utilizados; não demonstra isolamento universal diante de logs reais incompletos ou de alterações posteriores na configuração do quadro.

### 1.3. Equivalência a partir de indicadores arquivados

O script [testar_pipeline_comunicacional.py](../../Gerador/testar_pipeline_comunicacional.py), com `--comparar`, recalcula os scores dos indicadores anteriores e dos indicadores obtidos pela execução arquivada do pipeline V4. Compara ambas as listas de scores com a referência original, além de comparar os indicadores entre si.

- [Indicadores do notebook anterior](../../Gerador/piloto/analise_piloto_estilo_v4/Logs/indicadores_chat.json).
- [Indicadores do pipeline arquivado](../../Gerador/piloto/verificacao_pipeline_v4/indicadores_chat.json).
- [Scores de referência](../../Gerador/referencia_pipeline_v4/chat_scores.json).

Resultado esperado: três comparações `True` e a confirmação da equivalência de 120 scores e indicadores. O log fica em `equivalencia_arquivada.txt`. Essa execução recalcula os scores, mas utiliza indicadores já disponíveis; a inferência de PLN é reexecutada no procedimento seguinte.

## 2. Equivalência com reprocessamento do piloto V4

Requer os modelos de PLN preparados e conferidos na Etapa 01. A entrada é o [arquivo de 800 mensagens do piloto V4](../../Gerador/piloto/estilo_cerebras_v4/validado/para_analise/mensagens.json).

```powershell
python -B Reproducao/Etapa04/reproduzir_verificacoes.py --modo pln --saida "../WorkSense-Resultados/Etapa04/pln"
```

O script executa o pré-processamento oficial em modo piloto, com acesso à rede dos modelos desabilitado, calcula os scores e utiliza o mesmo teste de equivalência da seção anterior, desta vez com indicadores recém-extraídos. Os arquivos `pipeline_v4/indicadores_chat.json`, `pipeline_v4/execucao_pln.json`, `pipeline_v4/chat_scores.json` e `pipeline_v4/chat_scores_execucao.json` são gerados na pasta de saída.

A expectativa é obter igualdade dos indicadores e dos 120 scores com os registros preservados. O log `equivalencia_reprocessada.txt` registra a comparação. As evidências da execução experimental encontram-se em [verificacao_pipeline_v4](../../Gerador/piloto/verificacao_pipeline_v4/).

## 3. Isolamento temporal comunicacional

```powershell
python -B Reproducao/Etapa04/reproduzir_verificacoes.py --modo isolamento --saida "../WorkSense-Resultados/Etapa04/isolamento"
```

O [teste original](../../Experimentos/isolamento_temporal/testar_isolamento_comunicacional.py) processa o piloto V4 integral (800 mensagens) e sua versão truncada ao fim da referência (530 mensagens). Compara as quatro famílias de indicadores da referência e os 80 scores diários correspondentes aos quatro perfis. A execução utiliza os modelos reais e pode demandar mais processamento que as verificações rápidas.

Resultado esperado, conforme o [relatório arquivado](../../Experimentos/isolamento_temporal/reproducao_comunicacional.json): quatro famílias de indicadores idênticas, zero divergências nos scores e `passed_exact: true`. A nova evidência fica em `isolamento_comunicacional.json`.

O teste considera o processamento retrospectivo das janelas definidas. Não comprova ausência de informação futura dentro da própria janela de referência em uma aplicação de acompanhamento em tempo real. As referências linguísticas utilizam os demais dias dessa janela, e o MATTR é calculado retrospectivamente por bloco.

## 4. Interpretação e conferência

Os testes verificam propriedades distintas: consistência dos cálculos, preservação dos resultados de referência diante de registros posteriores e equivalência entre implementações do processamento comunicacional. A avaliação da capacidade de sinalização é tratada nas etapas experimentais posteriores.

Em caso de falha, conservar os relatórios e os logs. Conferir os arquivos de entrada, as dependências e o registro de ambiente. Não ajustar pesos, limiares, mensagens ou tolerâncias para obter concordância. Caso a inferência não possa ser executada, as evidências arquivadas permanecem disponíveis, mas a comparação a partir delas não substitui um novo processamento.

A descrição técnica complementar e os resultados originais estão disponíveis em [registro das verificações](../../Experimentos/README_verificacoes_20_28.md). Ao terminar, utilizar `git status --short` para confirmar que nenhum resultado novo foi incluído no repositório.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa03/03_Desenvolvimento.md">
        <strong>03 — Desenvolvimento e avaliação exploratória</strong>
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
      <a href="../Etapa05/05_Calibracao.md">
        <strong>05 — Calibração e congelamento</strong>
      </a>
    </td>
  </tr>
</table>
