# 02 — Bases experimentais

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa01/01_Configuracao.md">
        <strong>01 — Configuração do ambiente</strong>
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
      <a href="../Etapa03/03_Desenvolvimento.md">
        <strong>03 — Desenvolvimento e avaliação exploratória</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Os experimentos do WorkSense utilizam mensagens e registros de tarefas simulados. Esta etapa apresenta os conjuntos de dados utilizados no desenvolvimento, nos testes piloto, na calibração e na avaliação independente, explicando a finalidade de cada um. Também permite conferir se os arquivos preservados contêm os registros esperados e permanecem íntegros.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/02_Bases_Experimentais.mp4)**

## Finalidade

Identificar as entradas utilizadas nas análises do WorkSense e conferir as quantidades de registros, a cobertura temporal e a integridade das bases oficiais preservadas. Todos os dados das bases descritas neste guia são simulados. Os perfis representam condições experimentais planejadas, não avaliações de colaboradores reais.

A reprodução parte dos mesmos arquivos de entrada utilizados nos experimentos. Não é necessário gerar novas mensagens, criar cartões no Trello, obter credenciais de API ou executar o fluxo operacional para realizar as análises sobre essas bases.

## 1. Conjuntos de dados

| Base | Dimensão | Perfis | Registros de entrada | Finalidade |
| --- | --- | ---: | --- | --- |
| DEV — desenvolvimento | Comunicacional | 4 | 800 mensagens | Desenvolvimento, refinamento e avaliação exploratória |
| DEV — desenvolvimento | Profissional | 4 | 56 cartões, 659 ações | Desenvolvimento, refinamento e avaliação exploratória |
| Piloto V4 | Comunicacional | 4 | 800 mensagens | Avaliação do procedimento de geração e equivalência do pipeline analítico |
| Piloto V1 | Profissional | 12 | 144 cartões, 1.440 ações | Verificação do mecanismo de geração e processamento profissional |
| CAL — calibração | Comunicacional | 40 | 8.000 mensagens | Estimar o limiar comunicacional a partir de perfis planejados como estáveis |
| TST — teste independente | Comunicacional | 40 | 8.000 mensagens | Avaliar as sinalizações com a configuração congelada |
| TST — teste independente | Profissional | 40 | 480 cartões, 4.822 ações | Avaliar as sinalizações com a configuração congelada |

As duas dimensões da DEV correspondem aos mesmos quatro perfis conceituais. Na TST, os mesmos 40 identificadores são utilizados nas duas dimensões. Os dois pilotos são conjuntos distintos, e não integram CAL ou TST. A calibração é exclusivamente comunicacional; o limiar profissional foi definido pelos autores antes da TST.

As ações brutas do Trello são diferentes dos eventos produzidos pela normalização. Os indicadores, scores e eventos normalizados são saídas analíticas, e serão examinados nas etapas de reprodução correspondentes.

## 2. Localização dos arquivos de entrada

Caminhos relativos à raiz do repositório:

| Base | Arquivo |
| --- | --- |
| DEV comunicacional | [`Logs/mensagens_simuladas_4perfis_v2.json`](../../Logs/mensagens_simuladas_4perfis_v2.json) |
| DEV profissional | [`Logs/trello_log_simulado_4perfis.json`](../../Logs/trello_log_simulado_4perfis.json) |
| Piloto V4 | [`Gerador/piloto/estilo_cerebras_v4/validado/para_analise/mensagens.json`](../../Gerador/piloto/estilo_cerebras_v4/validado/para_analise/mensagens.json) |
| Piloto V1 | [`Gerador/piloto/profissional_v1/para_analise/trello_log.json`](../../Gerador/piloto/profissional_v1/para_analise/trello_log.json) |
| CAL comunicacional | [`Gerador/calibracao/validado/para_analise/mensagens.json`](../../Gerador/calibracao/validado/para_analise/mensagens.json) |
| TST comunicacional | [`Gerador/teste/comunicacional/validado/para_analise/mensagens.json`](../../Gerador/teste/comunicacional/validado/para_analise/mensagens.json) |
| TST profissional | [`Gerador/teste/profissional/para_analise/trello_log.json`](../../Gerador/teste/profissional/para_analise/trello_log.json) |

A versão `mensagens_simuladas_4perfis.json` da DEV também permanece em `Logs/` como registro anterior. A entrada utilizada na reprodução da base consolidada é `mensagens_simuladas_4perfis_v2.json`.

O log operacional da TST, disponibilizado posteriormente no repositório, foi reconstruído com conteúdo idêntico ao original, conforme a correspondência do SHA-256 com o valor registrado em `integridade.json`.

## 3. Estrutura dos dados e períodos

Os arquivos comunicacionais são listas de mensagens em JSON. Cada registro contém `messageId`, `userId`, `userName`, `createdAt` e `text`. A DEV também inclui campos de cenário e período. Nas entradas oficiais CAL/TST destinadas à análise, a condição experimental não é fornecida como campo de mensagem.

Os arquivos profissionais seguem a estrutura de exportação do Trello, com objetos de quadro, listas, membros, cartões e ações. As bases profissionais dos pilotos e da TST também contêm checklists explícitos. As ações incluem registros necessários para reconstruir a evolução dos cartões ao longo do tempo.

| Janela | Período inclusivo | Dias corridos | Dias com mensagens por perfil |
| --- | --- | ---: | ---: |
| Baseline | 01/05/2026 a 30/05/2026 | 30 | 20 |
| Reanálise | 31/05/2026 a 14/06/2026 | 15 | 10 |

Cada perfil das bases comunicacionais possui 200 mensagens distribuídas entre as duas janelas. Na DEV profissional, cada perfil possui 14 cartões no conjunto. No piloto V1 e na TST profissional, cada perfil possui 12 cartões, com seis obrigações por janela conforme o protocolo de geração. Os eventos profissionais podem ocorrer em fins de semana.

## 4. Condições experimentais e registros de geração

A DEV e a TST utilizam quatro condições definidas pelas duas dimensões:

| Grupo | Comunicação | Profissional |
| --- | --- | --- |
| A | Estável | Estável |
| B | Alterada | Estável |
| C | Estável | Alterada |
| D | Alterada | Alterada |

Na DEV, existe um perfil por condição. Na TST, existem dez perfis por condição, com alteração profissional planejada de prazo em dois níveis (leve e acentuada) nos grupos C e D. A condição estável admite variações naturais simuladas. Os rótulos representam as condições atribuídas durante a geração; não são diagnósticos nem medidas observadas de desempenho ou estado emocional.

**Prompts e regras que diferenciam os grupos**

Na geração comunicacional da CAL e da TST, todos os perfis utilizam um template comum. Durante a referência, a instrução `STABILITY` orienta a preservação dos hábitos comunicacionais, admitindo variações pontuais. Na reanálise da TST, A e C mantêm essa instrução; B e D recebem `INTERVENTIONS['alterada']`, que orienta mudanças na forma de interagir com o assistente, incluindo menor paciência com interações que não ajudam ou se prolongam. A CAL utiliza `STABILITY` nos dois períodos.

Na geração profissional da TST, A e B mantêm a política de variações naturais. C e D recebem uma intervenção de prazo na reanálise: um atraso adicional na condição leve ou dois atrasos adicionais na acentuada, com possibilidade de um cartão permanecer aberto nesta última. Essas condições são implementadas por regras programadas, sem prompts de IA.

O documento [Prompts e regras de geração das bases experimentais](../../docs/prompts_e_regras_de_geracao.md) apresenta os trechos literais do gerador comunicacional, o template completo, sua aplicação por grupo e as regras profissionais. Para a DEV, apresenta somente as orientações qualitativas documentadas, pois os prompts originais completos não foram preservados.

A DEV foi refinada durante o desenvolvimento, e sua avaliação tem caráter exploratório. O piloto V4 e o piloto V1 apoiaram o refinamento do procedimento antes da geração oficial. CAL contém apenas perfis planejados como comunicacionalmente estáveis. A TST foi gerada separadamente após o congelamento integrado. Os hashes das predições originais foram registrados antes da revelação dos rótulos, atualmente disponíveis em `Gerador/teste/rotulos_revelados.json`.

Os procedimentos e decisões estão registrados em:

- [`docs/indice_protocolos.md`](../../docs/indice_protocolos.md): índice dos registros experimentais e históricos.
- [`docs/protocolo_pipeline_comunicacional.md`](../../docs/protocolo_pipeline_comunicacional.md): geração, validação, processamento, calibração e teste comunicacional.
- [`docs/protocolo_profissional_v2.md`](../../docs/protocolo_profissional_v2.md): geração profissional e condições de intervenção.
- [`Gerador/calibracao/revisao_assistida_CAL/`](../../Gerador/calibracao/revisao_assistida_CAL/): registros da revisão da CAL.
- [`docs/decisao_dispensa_revisao_TST.md`](../../docs/decisao_dispensa_revisao_TST.md): decisão anterior ao processamento de dispensar a revisão qualitativa da TST, mantendo sua validação estrutural.

Os protocolos históricos devem ser lidos considerando as decisões posteriores registradas no repositório. A geração da DEV não possui registro integral dos prompts e refinamentos. O repositório também não contém todos os planos privados, sementes e registros necessários para repetir integralmente a geração e a validação original das bases oficiais. A reprodução analítica utiliza as entradas preservadas e não constitui nova avaliação cega.

## 5. Conferência das bases preservadas

Na raiz do repositório, com o ambiente da etapa 01 ativo, executar:

```powershell
python -B Reproducao/Etapa02/verificar_bases.py
```

O script utiliza somente a biblioteca padrão do Python. Ele lê os sete arquivos de entrada, confere as contagens de perfis, mensagens, cartões e ações, os identificadores únicos de mensagens/cartões/ações, a distribuição de registros por perfil e a cobertura temporal comunicacional. Também verifica:

- SHA-256 das mensagens CAL e TST e dos respectivos congelamentos em relação aos recibos originais;
- SHA-256 do log profissional TST e do congelamento integrado em relação ao registro original de integridade;
- correspondência dos 40 identificadores entre as dimensões TST.

A execução não consulta os rótulos revelados, não carrega modelos de PLN e não modifica arquivos. Trata-se de uma conferência complementar das entradas já preservadas, criada para facilitar a reprodução. Não substitui os validadores originais dos geradores, a revisão qualitativa nem as verificações de equivalência dos resultados analíticos.

### Saída esperada

```text
DEV comunicacional: OK | 4 perfis | 800 mensagens | 20 + 10 dias com mensagens por perfil
DEV profissional: OK | 4 perfis | 56 cartões | 659 ações brutas
Piloto V4 comunicacional: OK | 4 perfis | 800 mensagens | 20 + 10 dias com mensagens por perfil
Piloto V1 profissional: OK | 12 perfis | 144 cartões | 1440 ações brutas
CAL comunicacional: OK | 40 perfis | 8000 mensagens | 20 + 10 dias com mensagens por perfil
CALIBRACAO: SHA-256 das mensagens e vínculo com congelamento OK
TST comunicacional: OK | 40 perfis | 8000 mensagens | 20 + 10 dias com mensagens por perfil
TESTE: SHA-256 das mensagens e vínculo com congelamento OK
TST profissional: OK | 40 perfis | 480 cartões | 4822 ações brutas
TST profissional: SHA-256 do log e vínculo com congelamento OK
TST: mesmos 40 IDs nas duas dimensões
Conferência das bases preservadas concluída. Nenhum arquivo alterado; rótulos não consultados.
```

Em caso de divergência, a execução é interrompida com uma mensagem de erro. Conferir a versão do repositório, os caminhos dos arquivos e a configuração do Git indicada na etapa 01. Não modificar os dados ou os registros de hash para contornar uma divergência.

---

<table>
  <tr>
    <td width="300" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa01/01_Configuracao.md">
        <strong>01 — Configuração do ambiente</strong>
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
      <a href="../Etapa03/03_Desenvolvimento.md">
        <strong>03 — Desenvolvimento e avaliação exploratória</strong>
      </a>
    </td>
  </tr>
</table>
