# Etapa 05 — Calibração e congelamento metodológico

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa04/04_Verificacoes_Tecnicas.md">
        <strong>04 — Verificações técnicas</strong>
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
      <a href="../Etapa06/06_Teste_Independente.md">
        <strong>06 — Teste independente</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Mesmo quando a comunicação de uma pessoa permanece relativamente estável, é natural que ocorram pequenas variações ao longo do tempo. Nesta etapa, são analisados 40 perfis simulados sem alterações comunicacionais planejadas para definir quanto a pontuação precisa cair para gerar uma sinalização. A reprodução permite conferir o limite obtido, de 4,9915 pontos, e verificar que o método e as regras foram fixados antes da avaliação independente.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/05_Calibracao.mp4)**

A calibração comunicacional utiliza a base CAL, composta por 40 perfis sintéticos sem intervenção comunicacional planejada. Cada perfil contém 200 mensagens, distribuídas em 20 dias úteis de referência e 10 de comparação. A finalidade é determinar o limiar de sinalização comunicacional a partir das variações observadas nessa base, antes do teste independente.

Os 40 perfis da CAL utilizam a instrução `STABILITY` em todos os seis blocos de geração. Essa instrução preserva os hábitos individuais de escrita, admitindo reações pontuais e adaptações à demanda. O trecho literal e o template completo estão em [Prompts e regras de geração](../../docs/prompts_e_regras_de_geracao.md#31-instrução-de-estabilidade-comunicacional).

## Sequência experimental preservada

1. Após a revisão do piloto V4 e a conferência de equivalência do pipeline, foram registrados o método comunicacional, o protocolo e o ambiente de PLN na tag `gerador-calibracao-congelado`.
2. A CAL foi gerada e validada. A revisão qualitativa assistida por IA manteve a amostragem prevista e foi complementada por conferência humana direcionada. A decisão de alteração do procedimento foi registrada antes do processamento oficial; todas as mensagens foram mantidas.
3. Foram calculados os indicadores comunicacionais, os 1.200 scores diários e as quedas entre os períodos. O limiar foi determinado pela regra previamente estabelecida.
4. O método das duas dimensões, os registros e resultados da CAL e os limiares foram preservados no congelamento integrado, associado à tag `metodo-congelado-final`, antes da geração da TST.

A revisão da CAL não foi uma revisão humana integral, independente ou cega. A condição planejada era conhecida no contexto da revisão assistida; variações comunicacionais percebidas e inconsistências narrativas não motivaram exclusão ou regeneração de mensagens. Os registros descrevem essa limitação.

## Arquivos de referência

| Arquivo | Finalidade |
| --- | --- |
| [Protocolo comunicacional](../../docs/protocolo_pipeline_comunicacional.md) | Regra da calibração e sequência dos congelamentos. |
| [Decisão de revisão V4](../../docs/decisao_revisao_v4.md) | Registro anterior à calibração. |
| [Congelamento CAL](../../Gerador/calibracao/congelamento_calibracao.json) | Tag, commit, hashes e registro do ambiente. |
| [Mensagens CAL](../../Gerador/calibracao/validado/para_analise/mensagens.json) e [recibo](../../Gerador/calibracao/validado/para_analise/recibo_validacao.json) | Dados utilizados e vínculo com o congelamento. |
| [Relatório da revisão CAL](../../Gerador/calibracao/revisao_assistida_CAL/relatorio_revisao_assistida_CAL.md) e [registro de alteração do procedimento](../../Gerador/calibracao/revisao_assistida_CAL/minuta_alteracao_procedimento_CAL.md) | Evidências da revisão assistida, conferência humana e decisão dos autores. |
| [Resultados CAL](../../Gerador/calibracao/resultados/) | Indicadores, scores, limiar e registros de execução. |
| [Congelamento integrado](../../Gerador/teste/congelamento_integrado.json) | Método final, limiares e arquivos preservados antes da TST. |

Os documentos históricos podem registrar estados anteriores à conclusão da etapa. Para a alteração do procedimento de revisão, consultar a decisão dos autores registrada no próprio documento de alteração, mesmo que o cabeçalho ainda o identifique como minuta.

## Regra de calibração

Para cada perfil, a queda é a média dos 20 scores diários da referência menos a média dos 10 scores diários da comparação. As médias e as quedas são calculadas com `Decimal` a partir dos scores exportados. O limiar comunicacional é o máximo entre zero e a segunda maior queda dos 40 perfis. A sinalização ocorre quando a queda é estritamente maior que o limiar.

O limiar profissional de 7 pontos foi fixado pelos autores e utiliza a regra de queda maior ou igual a 7. Ele não é estimado pela CAL, que contém apenas dados comunicacionais.

## Reprodução

Executar os comandos a partir da raiz do repositório. Para o modo `pln`, concluir a [configuração do ambiente](../Etapa01/01_Configuracao.md), incluindo o carregamento offline dos modelos. A [conferência das bases](../Etapa02/02_Bases_Experimentais.md) pode ser realizada previamente.

O script auxiliar `reproduzir_calibracao.py` utiliza os mecanismos de autorização e verificação do método original, confere o recibo e a estrutura das mensagens e chama os scripts oficiais de processamento, cálculo e calibração. Nenhuma execução gera novas mensagens, consulta rótulos TST ou substitui os congelamentos e os resultados arquivados. A saída deve ser uma pasta inexistente fora do repositório; em caso de repetição, escolher outro caminho.

### 1. Reprodução a partir dos indicadores arquivados

```powershell
python -B Reproducao/Etapa05/reproduzir_calibracao.py --saida "../WorkSense-Resultados/Etapa05/arquivados"
```

Este modo não carrega os modelos de PLN. Os indicadores e o registro de pré-processamento originais são utilizados por `Gerador/calcular_score_comunicacional.py` para recalcular os 1.200 scores. `Gerador/avaliar_sinalizacoes_v2.py calibrar` determina o limiar com os scores recalculados.

### 2. Reprodução a partir das mensagens

```powershell
python -B Reproducao/Etapa05/reproduzir_calibracao.py --modo pln --saida "../WorkSense-Resultados/Etapa05/pln"
```

Este modo executa `Gerador/preprocessar_comunicacional.py --base calibracao` sobre as 8.000 mensagens preservadas, com os recibos e o congelamento originais. A declaração de revisão exigida pelo script corresponde ao procedimento já registrado pelos autores; não representa uma nova revisão. O ambiente e a identidade registrada dos modelos são conferidos pelo código oficial, com uso de cache offline. Em seguida, são recalculados os scores e o limiar.

A execução de PLN pode demandar recursos e tempo consideráveis. Para repetir somente os cálculos, utilizar o primeiro modo. Nenhum dos modos recria a geração sintética ou constitui nova avaliação independente.

### 3. Conferência dos resultados

| Medida arquivada | Valor |
| --- | ---: |
| Perfis | 40 |
| Scores diários | 1.200 |
| Maior queda comunicacional | 5,6565 |
| Segunda maior queda comunicacional | 4,9915 |
| Limiar comunicacional | 4,9915 |
| Perfis CAL acima do limiar | 1/40 |
| Limiar profissional fixado | 7 |

A contagem de um perfil acima do limiar é descritiva da própria base utilizada para defini-lo; não é uma estimativa independente de desempenho nem uma taxa de falsos positivos em trabalhadores reais.

Arquivos gerados nos dois modos:

- `chat_scores.json` e `chat_scores_execucao.json`: scores recalculados e registro dos hashes das entradas e saídas;
- `limiar_comunicacional.json`: limiar e SHA-256 dos scores recém-calculados;
- `quedas_calibracao.csv`: médias, quedas e sinalizações dos 40 perfis, ordenadas por queda;
- `conferencia_calibracao.json`: comparação do conteúdo e hashes dos arquivos recalculados, regra, limiar e vínculo com os scores da nova execução.

No modo `pln`, a subpasta `pln/` contém ainda `indicadores_chat.json` e `execucao_pln.json`. Os indicadores recalculados são comparados com os indicadores arquivados.

A igualdade de conteúdo JSON e a igualdade byte a byte são verificadas separadamente. Em sistemas com finais de linha distintos dos originais, um arquivo com os mesmos valores pode apresentar SHA-256 diferente. O campo `source_sha256` do limiar deve corresponder aos scores da nova execução; pode diferir do registro histórico se os bytes dos scores forem diferentes. O relatório distingue essas situações. Os hashes dos arquivos congelados originais continuam sujeitos à verificação estrita, sem normalização. Divergências de conteúdo ou regra encerram a execução com erro e devem ser investigadas, preservando os resultados produzidos.

## Limites

A reprodução confirma os cálculos a partir da CAL preservada e, no modo `pln`, permite conferir também o processamento comunicacional. Os congelamentos verificam a integridade do método e dos registros, mas não certificam a independência da revisão qualitativa, o envio de registros a terceiros ou a validade científica do indicador. A CAL é sintética e o limiar depende da distribuição dos perfis simulados. Na etapa de avaliação independente, utilizam-se os limiares oficiais congelados; não se substitui o método por resultados de uma nova calibração.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa04/04_Verificacoes_Tecnicas.md">
        <strong>04 — Verificações técnicas</strong>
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
      <a href="../Etapa06/06_Teste_Independente.md">
        <strong>06 — Teste independente</strong>
      </a>
    </td>
  </tr>
</table>
