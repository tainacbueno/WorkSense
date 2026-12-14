# Etapa 08 — Análise de sensibilidade

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa07/07_Indicadores_Isolados.md">
        <strong>07 — Indicadores isolados</strong>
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
      <a href="../Etapa09/09_Integracao_Operacional.md">
        <strong>09 — Integração operacional</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Os cálculos do WorkSense utilizam pesos e outros parâmetros que influenciam os scores. Nesta etapa, são examinadas 49 configurações na base de teste independente, modificando um parâmetro por vez e mantendo as regras de sinalização. O objetivo é entender quanto essas escolhas influenciam os resultados e se as decisões de sinalização mudam quando os parâmetros são alterados.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/08_Analise_Sensibilidade.mp4)**

## Finalidade

A análise de sensibilidade investiga quanto os scores e as sinalizações variam quando parâmetros selecionados do método são modificados. Na DEV, as variações foram examinadas durante o desenvolvimento; na TST, a mesma grade unifatorial foi aplicada após a revelação dos rótulos, com os limiares principais fixos. Nenhuma configuração alternativa foi selecionada para substituir o método congelado.

A reprodução da sensibilidade da DEV está incluída no modo `tabelas` da [Etapa 03](../Etapa03/03_Desenvolvimento.md). Esta etapa concentra-se na análise complementar da TST. Os resultados das etapas são distintos: na DEV, a análise utiliza os quatro perfis de desenvolvimento e seus critérios exploratórios; na TST, utiliza os 40 perfis e as regras oficiais.

## Configurações avaliadas

O script original [`Gerador/sensibilidade_tst.py`](../../Gerador/sensibilidade_tst.py) modifica um parâmetro por vez. Quando um peso é alterado, os demais pesos do mesmo conjunto são redistribuídos proporcionalmente. Os cálculos utilizam os indicadores preservados, sem arredondamento adicional dos dados de entrada. A configuração principal aparece uma única vez em cada dimensão.

### Dimensão comunicacional

| Parâmetro | Valor principal | Valores avaliados |
|---|---:|---|
| Escala mínima de palavras | 2 | 1; 2; 3; 4; 5; 6 |
| Escala mínima de sentenças | 0,25 | 0,15; 0,25; 0,35; 0,45; 0,55 |
| Escala mínima de MATTR | 0,08 | 0,04; 0,08; 0,12; 0,16; 0,20 |
| Escala proporcional | 0,20 | 0,10; 0,15; 0,20; 0,25; 0,30 |
| Divisor da distância | 3 | 2; 2,5; 3; 3,5; 4 |
| Fator MAD | 1,4826 | 1; 1,25; 1,4826; 1,75; 2 |
| Peso de MATTR | 0,45 | 0,30; 0,45; 0,60 |

Total: 28 configurações (27 alternativas e a principal). A regra permanece queda estritamente superior a 4,9915 pontos.

### Dimensão profissional

| Parâmetro | Valor principal | Valores avaliados |
|---|---:|---|
| Peso de prazo | 0,40 | 0,20; 0,30; 0,40; 0,50; 0,60 |
| Peso de progresso | 0,25 | 0; 0,15; 0,25; 0,35 |
| Peso de qualidade | 0,35 | 0,20; 0,35; 0,50 |
| Limite de atraso (horas) | 48 | 12; 24; 36; 48; 72; 96; 144 |
| Peso da gravidade do atraso | 0,20 | 0,10; 0,20; 0,30; 0,40 |
| Peso de retrabalho | 0,60 | 0,40; 0,60; 0,80 |

Total: 21 configurações (20 alternativas e a principal). A regra permanece queda maior ou igual a 7 pontos.

Fonte das grades: constantes `COMM` e `PRO` de [`sensibilidade_tst.py`](../../Gerador/sensibilidade_tst.py).

Os limiares não são recalibrados por variante. Essa escolha difere da comparação com indicadores isolados da [Etapa 07](../Etapa07/07_Indicadores_Isolados.md), em que cada alternativa comunicacional tem seu próprio limiar calibrado na CAL.

## Entradas e integridade

São utilizados os indicadores e scores preservados da TST, o [congelamento integrado](../../Gerador/teste/congelamento_integrado.json), as predições oficiais, os [rótulos revelados](../../Gerador/teste/rotulos_revelados.json) e a [avaliação integrada](../../Gerador/teste/avaliacao_integrada.json). O script original verifica os vínculos de integridade e exige que a configuração principal reproduza todos os scores e componentes, as predições e as matrizes oficiais antes de calcular as alternativas. As modificações de parâmetros ocorrem temporariamente em memória; não alteram os arquivos do método.

## Execução

A partir da raiz do repositório, com o ambiente da [Etapa 01](../Etapa01/01_Configuracao.md) ativado:

```powershell
python -B Reproducao/Etapa08/reproduzir_sensibilidade.py --saida "../WorkSense-Resultados/Etapa08/sensibilidade"
```

O script auxiliar executa o procedimento original, compara os três arquivos produzidos com os arquivados e consolida os intervalos observados. A pasta de saída deve ser externa ao repositório e ainda não existir. Para repetir, utilize outro caminho. Não é necessário carregar os modelos de PLN nem executar novamente a inferência da TST.

A execução direta também é possível:

```powershell
python -B Gerador/sensibilidade_tst.py --saida "../WorkSense-Resultados/Etapa08/execucao_direta"
```

A execução direta não gera o relatório auxiliar de conferência. Não omita `--saida`: o caminho padrão corresponde à pasta dos resultados históricos.

## Resultados de referência

| Dimensão | Configurações | Sensibilidade principal | Intervalo de sensibilidade | Especificidade principal | Intervalo de especificidade | Máximo de sinalizações alteradas em uma configuração |
|---|---:|---:|---:|---:|---:|---:|
| Comunicacional | 28 | 10% | 5%–30% | 95% | 85%–100% | 6 |
| Profissional | 21 | 55% | 10%–75% | 100% | 95%–100% | 9 |

Fonte: [`configuracoes.csv`](../../Gerador/teste/sensibilidade/configuracoes.csv). Os intervalos representam os menores e maiores valores observados na grade, incluindo a configuração principal; não são intervalos de confiança. Os extremos de sensibilidade e especificidade não necessariamente pertencem à mesma configuração. O número de sinalizações alteradas indica quantos perfis tiveram decisão diferente da principal naquela dimensão, independentemente de a mudança ter sido correta.

## Arquivos produzidos e conferência

- `sensibilidade.json`: resultados por configuração, predições, matrizes de confusão, métricas, intervalos de Wilson, amplitudes por perfil e hashes das entradas.
- `configuracoes.csv`: resumo das 49 configurações, incluindo as duas principais.
- `amplitudes.csv`: 80 registros (40 perfis por dimensão), com quedas mínima, principal e máxima e número de configurações que alteraram a sinalização.
- `conferencia_sensibilidade.json`: resumo dos intervalos observados, comparação de conteúdo e hashes dos arquivos reproduzidos.

Os resultados históricos estão em [`Gerador/teste/sensibilidade`](../../Gerador/teste/sensibilidade). A conferência compara os dados desserializados do JSON e os campos interpretados dos CSVs, além dos hashes SHA-256 e da igualdade de bytes após normalização dos finais de linha. Diferenças de serialização podem gerar hashes distintos sem alterar o conteúdo; os hashes originais continuam preservados. Divergências de conteúdo são reportadas como erro.

## Limites da análise

A variação observada nas métricas evidencia dependência dos parâmetros nas condições avaliadas. A grade é unifatorial e finita; não examina interações entre parâmetros, todos os valores possíveis ou outras populações. A análise mantém as janelas temporais e os limiares de sinalização fixos, portanto não avalia sensibilidade a essas escolhas. Os resultados são exploratórios, obtidos após a revelação da TST, e não justificam substituir retrospectivamente os parâmetros congelados. Qualquer configuração selecionada a partir desses resultados exigiria avaliação em uma nova base independente. As métricas referem-se às alterações planejadas nos dados sintéticos, sem validação em colaboradores reais.

A [Etapa 09 — Integração operacional](../Etapa09/09_Integracao_Operacional.md) é independente da reprodução analítica. Para consultar a execução centralizada, siga diretamente para a [Etapa 10](../Etapa10/10_Rastreabilidade.md).

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa07/07_Indicadores_Isolados.md">
        <strong>07 — Indicadores isolados</strong>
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
      <a href="../Etapa09/09_Integracao_Operacional.md">
        <strong>09 — Integração operacional</strong>
      </a>
    </td>
  </tr>
</table>
