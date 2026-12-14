# 06 — Avaliação independente da TST

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa05/05_Calibracao.md">
        <strong>05 — Calibração e congelamento</strong>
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
      <a href="../Etapa07/07_Indicadores_Isolados.md">
        <strong>07 — Indicadores isolados</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Depois de definir o método e as regras de sinalização, o WorkSense é avaliado em uma nova base com 40 perfis simulados, que não participaram do desenvolvimento ou da calibração. As sinalizações geradas são comparadas com as condições planejadas para cada perfil, permitindo identificar quantas alterações foram sinalizadas corretamente, quantas deixaram de ser sinalizadas e quantas sinalizações ocorreram em perfis planejados como estáveis. Os parâmetros permanecem inalterados durante essa avaliação.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/06_Teste_Independente.mp4)**

## Finalidade

A TST avalia as sinalizações do método congelado sobre uma base sintética distinta da DEV e da CAL. São 40 perfis, distribuídos em quatro grupos de dez, com 8.000 mensagens e 480 cartões. As janelas são as mesmas das bases anteriores: 01/05/2026 a 30/05/2026 (referência) e 31/05/2026 a 14/06/2026 (comparação).

| Grupo | Comunicação | Dimensão profissional |
|---|---|---|
| A | Estável | Estável |
| B | Alterada | Estável |
| C | Estável | Alterada |
| D | Alterada | Alterada |

Nos grupos C e D, cinco perfis de cada grupo possuem alteração profissional leve e cinco, acentuada. Os rótulos representam condições planejadas de simulação; não constituem diagnóstico ou observação de alteração em colaboradores reais.

Na dimensão comunicacional, todos os grupos recebem a instrução de estabilidade na referência. Na reanálise, B e D recebem a instrução de alteração, enquanto A e C mantêm a de estabilidade. Na dimensão profissional, as intervenções de prazo de C e D são definidas por regras programadas. Os textos literais, sua aplicação por grupo e as regras de intensidade estão em [Prompts e regras de geração](../../docs/prompts_e_regras_de_geracao.md).

## Entradas e registros preservados

- [Mensagens TST e recibo de validação](../../Gerador/teste/comunicacional/validado/para_analise/).
- [Indicadores, scores e registros da execução comunicacional](../../Gerador/teste/comunicacional/resultados/).
- [Log operacional TST](../../Gerador/teste/profissional/para_analise/trello_log.json).
- [Eventos, indicadores, scores e registro de integridade profissional](../../Gerador/teste/profissional/validado/).
- [Congelamento integrado](../../Gerador/teste/congelamento_integrado.json), associado à tag `metodo-congelado-final`.
- [Registro dos hashes anteriores à revelação](../../Gerador/teste/hashes_predicoes.txt), [rótulos revelados](../../Gerador/teste/rotulos_revelados.json) e [avaliação integrada](../../Gerador/teste/avaliacao_integrada.json).
- [Decisão de dispensa da revisão qualitativa TST](../../docs/decisao_dispensa_revisao_TST.md).

O log operacional da TST, disponibilizado posteriormente no repositório, foi reconstruído com conteúdo idêntico ao original, conforme a correspondência do SHA-256 com o valor registrado em `integridade.json`.

## Sequência original

O congelamento integrado precedeu o processamento e a avaliação da TST. A base comunicacional passou pela validação estrutural registrada no recibo. A revisão qualitativa foi dispensada conforme decisão documentada, antes do processamento. A base profissional foi validada contra seu plano privado no procedimento original. As predições foram geradas sem consultar os rótulos e seus hashes foram registrados antes da revelação. A avaliação foi então executada com os rótulos revelados.

As sinalizações utilizam a queda do score (referência menos comparação), calculada sobre as médias diárias comunicacionais ou os scores profissionais de cada janela. A regra comunicacional é queda estritamente superior a 4,9915 pontos, definida na CAL. A regra profissional é queda maior ou igual a 7 pontos, fixada pelos autores antes da avaliação da TST. Nenhum limiar é recalibrado com a TST.

## Pré-requisitos

Concluir a [configuração do ambiente](../Etapa01/01_Configuracao.md), a [conferência das bases](../Etapa02/02_Bases_Experimentais.md) e a [calibração](../Etapa05/05_Calibracao.md). Executar os comandos a partir da raiz do repositório, com o ambiente virtual ativo. As saídas devem ser gravadas em pastas novas, fora do repositório. Caso uma execução tenha produzido resultados parciais, utilizar outra pasta para a nova tentativa.

## 1. Reprodução a partir dos indicadores comunicacionais arquivados e do log profissional

```powershell
python -B Reproducao/Etapa06/reproduzir_tst.py --saida "../WorkSense-Resultados/Etapa06/arquivados"
```

O script [reproduzir_tst.py](reproduzir_tst.py) confere o congelamento, os recibos, os registros de execução e os hashes profissionais. Em seguida, recalcula os 1.200 scores comunicacionais a partir dos indicadores preservados. Para a dimensão profissional, reexecuta a extração dos eventos, a inferência das etapas intermediárias do fluxo, a agregação por janela e o cálculo dos 80 scores, utilizando as funções originais e as janelas do gerador. A identificação do quadro é adaptada somente em memória, conforme o validador V2 original. O log não é modificado.

As novas predições são calculadas com `avaliar_sinalizacoes_v2.py` antes da leitura dos rótulos. O script compara indicadores, scores, predições e parâmetros com os arquivos originais. A avaliação utiliza a função `assess` do módulo original, respeitando os hashes registrados antes da revelação.

Esta execução não carrega os modelos de PLN nem repete a validação do gerador profissional contra seu plano privado.

## 2. Reprocessamento integral dos dados comunicacionais

```powershell
python -B Reproducao/Etapa06/reproduzir_tst.py --modo pln --saida "../WorkSense-Resultados/Etapa06/pln"
```

O modo `pln` utiliza o [adaptador original da TST](../../Gerador/processar_tst_sem_revisao.py), que aplica os controles do ambiente congelado, carrega os modelos offline, processa as 8.000 mensagens e calcula os scores. O processamento profissional e a avaliação seguem o mesmo fluxo do modo anterior. A inferência em CPU pode demandar mais tempo; não é necessário executar o modo rápido antes deste comando.

## 3. Conferência das saídas

| Saída | Conteúdo |
|---|---|
| `comunicacional/chat_scores.json` | 1.200 scores diários |
| `comunicacional/indicadores_chat.json` | Indicadores recalculados (somente modo PLN) |
| `comunicacional/execucao_pln.json`, `chat_scores_execucao.json` | Registros gerados pelo adaptador (somente modo PLN) |
| `profissional/trello_events_normalizados.json` | 5.322 eventos |
| `profissional/indicadores_profissional_periodos.json` | Indicadores por perfil e janela |
| `profissional/professional_period_scores.json` | 80 scores |
| `pred_com.json`, `pred_prof.json` | Predições recalculadas, 40 por dimensão |
| `avaliacao_integrada.json` | Reprodução da avaliação histórica |
| `conferencia_tst.json` | Comparações de conteúdo, hashes, parâmetros e identificação da fonte usada na avaliação |

O SHA-256 é uma verificação dos bytes, enquanto a igualdade de conteúdo JSON compara os valores. Finais de linha LF/CRLF podem alterar os hashes sem alterar o conteúdo. Em particular, a decisão de dispensa publicada com LF corresponde ao hash histórico quando serializada com CRLF; o script confere essa correspondência sem alterar o documento. Os hashes dos arquivos congelados, entradas JSON oficiais e resultados originais continuam sujeitos à conferência estrita.

A avaliação oficial exige que os hashes das predições coincidam com os registrados antes da revelação. Se as predições recalculadas tiverem os mesmos hashes, elas são utilizadas na avaliação. Caso contrário, o script utiliza as predições originais preservadas para reproduzir a avaliação histórica, informa essa escolha no relatório e compara separadamente as novas predições e seus parâmetros. O campo `source_sha256` das novas predições deve corresponder ao novo arquivo de scores, mesmo quando seu hash difere do original. Os rótulos revelados nunca são alterados para aceitar outros hashes.

Uma divergência de conteúdo dos indicadores ou scores comparados, das predições, dos parâmetros ou da avaliação encerra a execução com erro. Nesse caso, preservar as saídas e investigar a divergência. A reprodução da avaliação histórica, isoladamente, não demonstra a igualdade de novos resultados.

## 4. Resultados de referência

| Métrica | Comunicacional | Profissional |
|---|---:|---:|
| Verdadeiros positivos | 2 | 11 |
| Falsos negativos | 18 | 9 |
| Falsos positivos | 1 | 0 |
| Verdadeiros negativos | 19 | 20 |
| Sensibilidade | 10% | 55% |
| Especificidade | 95% | 100% |

Na dimensão profissional, foram sinalizados 3/10 perfis com alteração leve e 8/10 com alteração acentuada. As duas dimensões foram classificadas corretamente em 16/40 perfis: 9 do grupo A, 1 do B, 6 do C e nenhum do D. O arquivo `avaliacao_integrada.json` contém também os intervalos de Wilson, distribuições e a análise exploratória de postos com teste permutacional e intervalo bootstrap. O resultado original de delta de Cliff para a queda é 0,0 na dimensão comunicacional e 0,9025 na profissional.

As métricas correspondem às alterações planejadas nesta base sintética. A baixa sensibilidade comunicacional e a sensibilidade profissional parcial são resultados da avaliação; a conferência de reprodução não demonstra que as sinalizações tenham desempenho adequado em equipes reais.

## Limites da reprodução

Os dados, resultados, registros de integridade e rótulos revelados estão preservados. A regeneração integral das bases e a validação contra planos privados exigiriam os insumos privados originais, que não estão disponibilizados. A reprodução analítica utiliza as entradas preservadas, sem reconstruir esses planos ou substituir os rótulos. Como os rótulos já foram revelados, esta execução não constitui um novo teste cego ou uma avaliação independente adicional.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa05/05_Calibracao.md">
        <strong>05 — Calibração e congelamento</strong>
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
      <a href="../Etapa07/07_Indicadores_Isolados.md">
        <strong>07 — Indicadores isolados</strong>
      </a>
    </td>
  </tr>
</table>
