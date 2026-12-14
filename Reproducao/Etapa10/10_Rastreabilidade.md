# Reprodução centralizada e rastreabilidade

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa09/09_Integracao_Operacional.md">
        <strong>09 — Integração operacional</strong>
      </a>
    </td>
    <td width="300" align="center">
      <em>Índice de reprodução</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>Guia geral</strong>
      </a>
    </td>
    <td width="300" align="right">
      <em>Voltar ao projeto →</em><br>
      <a href="../../README.md">
        <strong>README principal</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Esta etapa reúne os procedimentos analíticos das etapas 01 a 08 em uma única execução, evitando a necessidade de executar cada script manualmente. É possível escolher entre aproveitar os indicadores comunicacionais já armazenados ou processar novamente as mensagens com os modelos de análise de texto. Ao final, são registrados os arquivos utilizados, os resultados produzidos e as conferências realizadas, facilitando o acompanhamento de toda a reprodução.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/10_Rastreabilidade.mp4)**

O script `reproduzir_resultados.py` reúne os procedimentos analíticos das etapas 01 a 08 em uma única execução. Cada procedimento utiliza o script auxiliar de sua etapa, com os mesmos dados, critérios de comparação e arquivos de referência. A integração operacional não faz parte desta execução.

## Pré-requisitos

- Clone Git com o histórico e as tags do WorkSense, conforme o [guia de configuração](../Etapa01/01_Configuracao.md).
- Ambiente virtual ativo e dependências instaladas. O modo rápido também utiliza bibliotecas analíticas e de visualização; ele dispensa a inferência pelos modelos, não a instalação das dependências.
- Bases experimentais preservadas, descritas no [guia de bases](../Etapa02/02_Bases_Experimentais.md).
- Para o modo completo, ambiente compatível com o registro experimental e modelos disponíveis no cache, conforme a Etapa 01.

Execute os comandos na raiz do repositório. A saída deve ser uma pasta nova, externa ao repositório. O script não instala dependências nem prepara os modelos automaticamente.

## 1. Reprodução rápida

```powershell
python -B Reproducao/Etapa10/reproduzir_resultados.py --saida "../WorkSense-Resultados/Etapa10/rapido"
```

A execução utiliza os indicadores comunicacionais arquivados, reprocessa os logs profissionais nas etapas correspondentes, recalcula os scores e reproduz as análises. Não há nova inferência dos modelos de PLN nem verificação integral da identidade do ambiente de PLN.

## 2. Reprodução completa

```powershell
python -B Reproducao/Etapa10/reproduzir_resultados.py --modo completo --saida "../WorkSense-Resultados/Etapa10/completo"
```

Inclui a verificação integral do ambiente, o reprocessamento comunicacional da DEV, do piloto V4, da CAL e da TST e o teste de isolamento temporal comunicacional. As etapas de CAL e TST utilizam o modo com PLN diretamente, sem executar primeiro os respectivos modos com indicadores arquivados. Os modelos são carregados offline. O tempo de execução depende dos recursos disponíveis e pode ser elevado em CPU.

| Etapa | Modo rápido | Modo completo |
|---|---|---|
| [01 — Configuração](../Etapa01/01_Configuracao.md) | Congelamentos | Congelamentos, ambiente e modelos |
| [02 — Bases](../Etapa02/02_Bases_Experimentais.md) | Conferência das bases | Mesmo procedimento |
| [03 — DEV](../Etapa03/03_Desenvolvimento.md) | Tabelas, análises e gráficos | Inclui novo processamento de PLN |
| [04 — Verificações técnicas](../Etapa04/04_Verificacoes_Tecnicas.md) | Cálculos independentes, isolamento profissional e equivalência arquivada | Inclui equivalência reprocessada e isolamento comunicacional |
| [05 — CAL](../Etapa05/05_Calibracao.md) | Scores e limiar a partir dos indicadores arquivados | Processamento das mensagens, scores e limiar |
| [06 — TST](../Etapa06/06_Teste_Independente.md) | Indicadores comunicacionais arquivados, reprocessamento profissional e avaliação | Inclui processamento das mensagens e novas predições comunicacionais |
| [07 — Indicadores isolados](../Etapa07/07_Indicadores_Isolados.md) | Comparação complementar | Mesmo procedimento |
| [08 — Sensibilidade](../Etapa08/08_Analise_Sensibilidade.md) | 49 configurações da TST | Mesmo procedimento |

O modo rápido executa nove procedimentos; o completo, doze. Para consultar a sequência sem executar os scripts ou criar arquivos, acrescente `--listar` ao comando correspondente.

A execução centralizada reúne reproduções individuais. As etapas continuam utilizando suas entradas históricas, conforme os guias. Os gráficos da DEV e as análises complementares das etapas 07 e 08 utilizam os dados arquivados mesmo no modo completo. As novas saídas de CAL e TST são comparadas com os registros preservados; o limiar congelado não é substituído pelo limiar recalculado. O script não constitui uma nova avaliação cega nem uma regeneração dos dados sintéticos.

## 3. Relatórios de execução

| Arquivo ou pasta | Conteúdo |
|---|---|
| `resumo_execucao.json` | Commit, estado inicial e final do Git, versão do Python, plataforma, modo, comandos, horários UTC, duração, códigos de saída e estado dos procedimentos. |
| `hashes_entradas.json` | SHA-256 dos arquivos rastreados pelo Git e dos arquivos de reprodução presentes no início da execução. |
| `hashes_saidas.json` | SHA-256 de todos os arquivos produzidos na pasta de saída, exceto o próprio inventário de saídas. |
| `logs/` | Saída padrão e mensagens de erro de cada procedimento. |
| `Etapa03/` a `Etapa08/` | Resultados e relatórios específicos de cada etapa, conforme o modo escolhido. |

O inventário inicial é comparado com o estado final do repositório. Qualquer alteração detectada nos arquivos inventariados ou no estado do Git impede a conclusão com sucesso. O relatório indica o estado inicial do Git mesmo quando há alterações locais; para uma reprodução de referência, utilize um clone limpo e registre o commit da versão utilizada. Os hashes do relatório documentam a execução atual e não substituem os hashes históricos registrados nos congelamentos.

A igualdade de conteúdo e a igualdade de SHA-256 dos resultados reproduzidos são verificações distintas. Diferenças de serialização (por exemplo, finais de linha) podem gerar hashes diferentes. Consulte os relatórios individuais para identificar a natureza de cada diferença. Os congelamentos originais continuam sujeitos às verificações estritas dos módulos existentes.

## 4. Interpretação e novas execuções

O script interrompe a sequência quando um procedimento retorna código diferente de zero. Os registros anteriores e as saídas parciais são preservados. Consulte `resumo_execucao.json` e o log do procedimento correspondente antes de repetir a execução. Use uma nova pasta de saída para não sobrescrever a anterior. Também é possível executar isoladamente o procedimento indicado no guia da etapa.

O estado `ok` no resumo indica que os procedimentos solicitados terminaram com código zero e que não foram detectadas alterações nas entradas inventariadas. A interpretação científica continua condicionada aos limites dos experimentos e ao modo executado. Um resultado no modo rápido não demonstra a igualdade de uma nova inferência de PLN.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa09/09_Integracao_Operacional.md">
        <strong>09 — Integração operacional</strong>
      </a>
    </td>
    <td width="300" align="center">
      <em>Índice de reprodução</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>Guia geral</strong>
      </a>
    </td>
    <td width="300" align="right">
      <em>Voltar ao projeto →</em><br>
      <a href="../../README.md">
        <strong>README principal</strong>
      </a>
    </td>
  </tr>
</table>
