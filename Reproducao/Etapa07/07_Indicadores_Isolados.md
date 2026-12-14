# Etapa 07 — Comparação com indicadores isolados

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa06/06_Teste_Independente.md">
        <strong>06 — Teste independente</strong>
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
      <a href="../Etapa08/08_Analise_Sensibilidade.md">
        <strong>08 — Análise de sensibilidade</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Os scores do WorkSense combinam diferentes características das mensagens e dos registros de tarefas. Nesta etapa, seus resultados são comparados aos de alternativas mais simples, como considerar apenas o sentimento das mensagens ou a pontualidade das entregas. A comparação ajuda a entender se a combinação dos indicadores trouxe vantagens nas condições simuladas, sem substituir o método já avaliado.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/07_Indicadores_Isolados.mp4)**

## Finalidade

A comparação complementar examina o comportamento dos scores compostos e de alternativas mais simples na base TST. Foi executada após a revelação dos rótulos, mantendo as predições principais e os parâmetros congelados. Seus resultados têm caráter exploratório e não substituem a avaliação independente do método original.

## Entradas e implementação

O procedimento utiliza o script original [`Gerador/comparar_indicadores_isolados.py`](../../Gerador/comparar_indicadores_isolados.py). As entradas são os scores e indicadores comunicacionais preservados da CAL e da TST, os scores profissionais da TST, o [congelamento integrado](../../Gerador/teste/congelamento_integrado.json), as predições oficiais, os [rótulos revelados](../../Gerador/teste/rotulos_revelados.json) e a [avaliação integrada](../../Gerador/teste/avaliacao_integrada.json).

O script original verifica os vínculos de integridade entre esses arquivos, incluindo os hashes dos scores, dos indicadores comunicacionais, das predições e dos rótulos. Para a frequência diária, confere também a correspondência dos dias e a quantidade de mensagens por perfil. As predições principais e suas matrizes de confusão devem coincidir com os resultados oficiais.

## Configurações

Na dimensão comunicacional, cada alternativa utiliza o mesmo procedimento de calibração aplicado à sua própria série na CAL: segunda maior queda entre os 40 perfis, com sinalização quando a queda é estritamente superior ao limiar. A alternativa de pesos iguais usa a média dos dois componentes exportados, sem arredondamento adicional. A frequência utiliza a queda da média diária de mensagens, em mensagens por dia.

Na dimensão profissional, todas as alternativas utilizam queda maior ou igual a 7 pontos. Esse limiar não foi calibrado individualmente para cada indicador; portanto, não há garantia de equivalência nas taxas de falsos positivos. Pontualidade corresponde ao componente `deadlineOnTimeScore`, enquanto Prazo corresponde a `deadlineScore`.

## Execução

A partir da raiz do repositório, com o ambiente da [Etapa 01](../Etapa01/01_Configuracao.md) ativado:

```powershell
python -B Reproducao/Etapa07/reproduzir_indicadores.py --saida "../WorkSense-Resultados/Etapa07/indicadores"
```

O script auxiliar executa o procedimento original e compara os novos arquivos com os arquivados. A pasta de saída deve ser externa ao repositório e ainda não existir. Para repetir a execução, utilize outro nome de pasta. Não é necessário carregar os modelos de PLN, nem executar novamente as etapas de processamento, pois esta comparação utiliza os resultados preservados.

A execução direta do procedimento original também é possível:

```powershell
python -B Gerador/comparar_indicadores_isolados.py --saida "../WorkSense-Resultados/Etapa07/execucao_direta"
```

A execução direta não gera o relatório adicional de conferência. Não omita `--saida`, pois o caminho padrão corresponde à pasta dos resultados originais.

## Resultados de referência

| Dimensão | Configuração | Limiar | VP | FN | FP | VN | Sensibilidade | Especificidade |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Comunicacional | Score original | 4,9915 | 2 | 18 | 1 | 19 | 10% | 95% |
| Comunicacional | Pesos iguais | 5,32325 | 2 | 18 | 1 | 19 | 10% | 95% |
| Comunicacional | Sentimento | 3,1015 | 0 | 20 | 0 | 20 | 0% | 100% |
| Comunicacional | Proximidade linguística | 10,3225 | 2 | 18 | 3 | 17 | 10% | 85% |
| Comunicacional | Frequência diária | 1,45 | 0 | 20 | 0 | 20 | 0% | 100% |
| Profissional | Score original | 7 | 11 | 9 | 0 | 20 | 55% | 100% |
| Profissional | Progresso | 7 | 0 | 20 | 0 | 20 | 0% | 100% |
| Profissional | Prazo | 7 | 17 | 3 | 3 | 17 | 85% | 85% |
| Profissional | Qualidade | 7 | 6 | 14 | 2 | 18 | 30% | 90% |
| Profissional | Pontualidade | 7 | 18 | 2 | 3 | 17 | 90% | 85% |

Fonte: [`comparacao.csv`](../../Gerador/teste/comparacao_indicadores/comparacao.csv). Os limiares estão em pontos, exceto o de frequência diária, em mensagens por dia.

A igualdade das métricas entre o score comunicacional original e a alternativa de pesos iguais não demonstra superioridade da ponderação original. Na dimensão profissional, prazo e pontualidade apresentaram maior sensibilidade e menor especificidade que o score composto, nas configurações avaliadas. A comparação não estabelece superioridade geral de uma configuração, nem autoriza substituir retrospectivamente as regras congeladas.

## Arquivos produzidos e conferência

- `comparacao.json`: configurações, limiares, predições por perfil, matrizes, intervalos de Wilson e hashes das entradas.
- `comparacao.csv`: tabela resumida das dez configurações.
- `conferencia_indicadores.json`: igualdade de conteúdo dos arquivos produzidos em relação aos originais, hashes SHA-256 e comparação de bytes após normalização dos finais de linha.

Os arquivos históricos estão em [`Gerador/teste/comparacao_indicadores`](../../Gerador/teste/comparacao_indicadores). Diferenças de finais de linha podem produzir hashes distintos sem alterar o conteúdo. A verificação de igualdade do JSON considera os dados desserializados; a do CSV considera as linhas e campos interpretados. Os arquivos originais e seus hashes não são modificados. Divergências de conteúdo são reportadas como erro.

A reprodução utiliza a mesma TST já revelada e não constitui nova avaliação independente. Os indicadores de desempenho referem-se às alterações planejadas nos dados sintéticos, sem validação em colaboradores reais.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa06/06_Teste_Independente.md">
        <strong>06 — Teste independente</strong>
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
      <a href="../Etapa08/08_Analise_Sensibilidade.md">
        <strong>08 — Análise de sensibilidade</strong>
      </a>
    </td>
  </tr>
</table>
