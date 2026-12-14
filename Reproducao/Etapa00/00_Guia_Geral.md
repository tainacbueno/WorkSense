# Guia geral de reprodução experimental — WorkSense

<table>
  <tr>
    <td width="450" align="left">
      <em>← Voltar ao projeto</em><br>
      <a href="../../README.md">
        <strong>README principal</strong>
      </a>
    </td>
    <td width="450" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa01/01_Configuracao.md">
        <strong>01 — Configuração do ambiente</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Este guia apresenta o caminho para reproduzir os experimentos do WorkSense, desde a preparação do ambiente até a conferência dos resultados. É possível seguir cada etapa separadamente ou executar os procedimentos analíticos em sequência. A reprodução pode aproveitar os resultados intermediários já armazenados ou processar novamente as mensagens desde o início.

📂 **[Todos os vídeos demonstrativos](https://github.com/tainacbueno/WorkSense/releases/tag/videos-reproducao)**

Este guia organiza a reprodução dos experimentos analíticos do WorkSense a partir das bases e dos registros preservados no repositório. Os procedimentos permitem conferir a integridade dos dados, recalcular os indicadores e scores, reproduzir as avaliações e comparar as novas saídas com os resultados históricos.

Para conhecer o projeto, o delineamento experimental, os indicadores e os resultados obtidos, consulte o [README principal](../../README.md). Os [protocolos experimentais](../../docs/indice_protocolos.md) documentam os procedimentos originais de geração, validação e processamento.

## 1. Percurso de reprodução

| Etapa | Guia | Finalidade | Vídeo demonstrativo |
|---|---|---|---|
| 01 | [Configuração do ambiente](../Etapa01/01_Configuracao.md) | Obter o repositório, instalar as dependências e verificar os congelamentos, o ambiente e os modelos de PLN. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/01_Configuracao.mp4) |
| 02 | [Bases experimentais](../Etapa02/02_Bases_Experimentais.md) | Identificar as bases DEV, piloto, CAL e TST e conferir as entradas preservadas. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/02_Bases_Experimentais.mp4) |
| 03 | [Desenvolvimento e avaliação exploratória](../Etapa03/03_Desenvolvimento.md) | Reproduzir os cálculos, o controle interno comunicacional, as análises exploratórias e os gráficos da DEV. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/03_Desenvolvimento.mp4) |
| 04 | [Verificações técnicas](../Etapa04/04_Verificacoes_Tecnicas.md) | Conferir a implementação matemática, a equivalência do pipeline V4 e o isolamento temporal. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/04_Verificacoes_Tecnicas.mp4) |
| 05 | [Calibração e congelamento](../Etapa05/05_Calibracao.md) | Recalcular os scores da CAL e o limiar comunicacional; verificar os congelamentos. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/05_Calibracao.mp4) |
| 06 | [Teste independente](../Etapa06/06_Teste_Independente.md) | Reproduzir o processamento, as predições e as métricas da TST. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/06_Teste_Independente.mp4) |
| 07 | [Indicadores isolados](../Etapa07/07_Indicadores_Isolados.md) | Reproduzir a comparação complementar entre os scores e as alternativas. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/07_Indicadores_Isolados.mp4) |
| 08 | [Análise de sensibilidade](../Etapa08/08_Analise_Sensibilidade.md) | Reproduzir a variação unifatorial dos parâmetros na TST. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/08_Analise_Sensibilidade.mp4) |
| 09 | [Integração operacional](../Etapa09/09_Integracao_Operacional.md) | Conferir as evidências dos testes funcionais ou configurar uma instância para novos testes. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/09_Integracao_Operacional.mp4) |
| 10 | [Reprodução centralizada e rastreabilidade](../Etapa10/10_Rastreabilidade.md) | Executar os procedimentos analíticos em sequência e registrar suas entradas e saídas. | [MP4](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/10_Rastreabilidade.mp4) |

A Etapa 10 é uma alternativa à execução manual das etapas analíticas. Não é necessário executar todos os scripts individuais antes de utilizar o centralizador. A integração operacional é tratada separadamente e não é requisito para os experimentos analíticos; os [registros operacionais originais](../../Experimentos/integracao_operacional/resultados_testes.md) permanecem disponíveis para consulta.

## 2. Preparação

Siga a [Etapa 01](../Etapa01/01_Configuracao.md) para clonar o repositório com seu histórico e tags e preparar o ambiente virtual. Os experimentos originais utilizaram Python 3.15.2, Windows 10 de 64 bits e inferência em CPU. O ambiente de reprodução inclui as dependências complementares especificadas em `Reproducao/Etapa01/requirements-reproducao.txt`.

Execute os comandos a partir da raiz do repositório, com o ambiente virtual ativo. Use uma pasta de saída nova e externa ao repositório. Os guias apresentam os comandos em PowerShell.

O modo rápido dispensa a preparação dos modelos para inferência, mas requer as dependências analíticas e de visualização. O modo completo requer também a compatibilidade com o registro experimental e os modelos disponíveis no cache local, conforme a Etapa 01. Não são necessárias credenciais do Telegram, do Trello, do n8n ou da Cerebras para reproduzir as análises sobre os dados arquivados.

## 3. Escolha do modo de reprodução

### Reprodução por etapas

Siga os guias 01 a 08 na ordem indicada. Cada guia apresenta suas entradas, comandos, resultados de referência e limites. Os procedimentos que utilizam os indicadores comunicacionais arquivados estão separados daqueles que reexecutam o PLN. As verificações e análises podem ser executadas individualmente, observados os respectivos pré-requisitos.

### Reprodução centralizada rápida

```powershell
python -B Reproducao/Etapa10/reproduzir_resultados.py --saida "../WorkSense-Resultados/Etapa10/rapido"
```

Executa nove procedimentos: verificação dos congelamentos e bases, análises e gráficos da DEV, verificações técnicas rápidas, calibração, avaliação da TST, comparação com indicadores isolados e sensibilidade. Utiliza os indicadores comunicacionais arquivados e reprocessa os logs profissionais nas etapas correspondentes. Não reexecuta a inferência dos modelos de PLN nem o isolamento temporal comunicacional.

### Reprodução centralizada completa

```powershell
python -B Reproducao/Etapa10/reproduzir_resultados.py --modo completo --saida "../WorkSense-Resultados/Etapa10/completo"
```

Executa doze procedimentos, incluindo a verificação integral do ambiente de PLN, o reprocessamento comunicacional da DEV, do piloto V4, da CAL e da TST, e o isolamento temporal comunicacional. As análises complementares e os gráficos continuam utilizando as entradas históricas indicadas nos guias; o limiar congelado não é substituído pelo limiar recalculado. A duração depende dos recursos disponíveis, especialmente para a inferência em CPU.

Para consultar a sequência de comandos antes da execução, acrescente `--listar` ao comando escolhido. Consulte a [Etapa 10](../Etapa10/10_Rastreabilidade.md) para interpretar o resumo, os logs e os inventários SHA-256.

## 4. Conferência dos resultados

| Material de referência | Localização |
|---|---|
| Dados e resultados DEV | [Logs/](../../Logs/) |
| Verificações técnicas | [Relatório original](../../Experimentos/README_verificacoes_20_28.md) |
| Calibração | [Resultados CAL](../../Gerador/calibracao/resultados/) |
| Avaliação integrada | [avaliacao_integrada.json](../../Gerador/teste/avaliacao_integrada.json) |
| Hashes registrados antes da revelação | [hashes_predicoes.txt](../../Gerador/teste/hashes_predicoes.txt) |
| Indicadores isolados | [comparacao_indicadores/](../../Gerador/teste/comparacao_indicadores/) |
| Sensibilidade TST | [sensibilidade/](../../Gerador/teste/sensibilidade/) |

Os relatórios de reprodução distinguem igualdade de conteúdo e igualdade de SHA-256. A serialização de arquivos, incluindo os finais de linha, pode afetar os hashes sem alterar o conteúdo interpretado. A integridade dos arquivos congelados originais é verificada pelos mecanismos do próprio projeto.

Em caso de erro, consulte a saída do comando e o relatório correspondente. Preserve os arquivos originais, as saídas parciais e os registros de erro. Para uma nova execução, utilize outro caminho de saída. Não altere os resultados históricos para obter correspondência.

## 5. Escopo e limites

- A reprodução utiliza dados simulados preservados. A regeneração das bases constitui uma nova simulação, e a disponibilidade dos dados e registros não implica a possibilidade de reconstruir integralmente todos os procedimentos privados de geração e revisão.
- A reexecução com rótulos já revelados não constitui um novo teste independente cego. Os registros históricos preservam a sequência original de congelamento, predição e revelação.
- A execução rápida não comprova igualdade de uma nova inferência de PLN. A execução completa permite conferir os resultados reprocessados, sem estabelecer a validade da ferramenta em populações reais.
- A reprodução centralizada abrange os módulos analíticos e suas verificações; não instala serviços externos nem executa o fluxo operacional em tempo real.

Os resultados devem ser interpretados conforme as limitações apresentadas no [README principal](../../README.md) e nos guias individuais.

---

<table>
  <tr>
    <td width="450" align="left">
      <em>← Voltar ao projeto</em><br>
      <a href="../../README.md">
        <strong>README principal</strong>
      </a>
    </td>
    <td width="450" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa01/01_Configuracao.md">
        <strong>01 — Configuração do ambiente</strong>
      </a>
    </td>
  </tr>
</table>
