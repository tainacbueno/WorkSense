# Correção 22 — Estabilidade semântica

## Método existente

Fontes: `Pré-Processamento.ipynb`, `calculosDeScore.ipynb`, `Gerador/pln_funcoes_originais.py` (funções `extract_daily_semantic_embeddings` e `calculate_semantic_shift`) e `Gerador/score_funcoes_originais.py` (`calculate_semantic_score`).

O modelo `paraphrase-multilingual-MiniLM-L12-v2` produz embeddings normalizados por mensagem. Para cada perfil e dia ativo, calcula-se a média dos embeddings das mensagens, normalizando novamente o vetor resultante. O centróide da referência é a média dos vetores diários da janela de referência, com igual participação de cada dia. Calcula-se a similaridade de cosseno do vetor diário com esse centróide e com o vetor do dia ativo anterior. As similaridades são arredondadas a quatro casas decimais, multiplicadas por 100 e limitadas ao intervalo [0,100]. O componente semântico (ES) combina 60% da similaridade com a referência e 40% da similaridade com o dia ativo anterior; no primeiro dia, sem observação anterior, considera-se somente a referência. O resultado diário é arredondado a duas casas.

O centróide inclui o próprio dia quando este pertence ao baseline. A correção 10 preservou esse procedimento de análise complementar. A estabilidade semântica examina características dos registros textuais; não representa diagnóstico de colaboradores e não integra o score comunicacional final nem as regras de sinalização. A autorreferência pode influenciar a comparação semântica entre períodos; ela não afeta os scores atuais, dos quais ES não participa. A análise abaixo não testa causalmente a influência de mudanças de assunto nem demonstra superioridade da composição sem semântica.

## Verificação retrospectiva

Base de desenvolvimento consolidada, quatro perfis, 20 dias ativos de referência e 10 de comparação por perfil. Foram conferidos os 120 componentes semânticos a partir das similaridades armazenadas, antes e depois da correção 10. Em ambas as versões, a diferença máxima entre o valor reconstruído antes do arredondamento e o valor armazenado foi de 0,004 ponto, inferior à tolerância de 0,005 ponto correspondente ao arredondamento para duas casas. Os 120 valores semânticos armazenados permanecem iguais entre versões. Não houve novo processamento de embeddings.

As médias abaixo são aritméticas dos valores diários armazenados. Delta = comparação menos referência (valor negativo indica queda).

| Perfil | Condição comunicacional planejada | ES referência | ES comparação | Delta ES | Parcela de ES no delta (peso histórico de 25%) |
|---|---|---:|---:|---:|---:|
| A | Estável | 84,3630 | 78,1310 | -6,2320 | -1,5580 |
| B | Alterada | 80,6945 | 80,4110 | -0,2835 | -0,070875 |
| C | Estável | 82,0320 | 82,0540 | +0,0220 | +0,0055 |
| D | Alterada | 84,1975 | 79,0540 | -5,1435 | -1,285875 |

A queda de A supera a de B e D. Na base de desenvolvimento, portanto, a semântica isolada não acompanha consistentemente a condição experimental planejada. Mudanças nos assuntos tratados são uma explicação plausível, não uma causa demonstrada. A autorreferência do centróide é outra possível influência, não isolada por este teste.

## Comparação das composições

A configuração anterior utilizava 40% de sentimento, 35% de interação linguística e 25% de estabilidade semântica, conforme o registro histórico de 28/11/2026. Os arquivos históricos `chat_scores.json` (pré-correção 10) e `chat_scores_sem_semantica.json` possuem o mesmo SHA-256 e ambos contêm a composição sem semântica, devido a um erro de nomeação. Há registro de que os resultados da composição original foram preservados no histórico de commits; o commit correspondente não foi identificado nesta análise.

Para comparar o efeito dos pesos nas duas versões da base, aplica-se a composição anterior aos scores e componentes disponíveis, mantendo os demais procedimentos de cada versão.

Com ES a 25%, SC_com_ES = 0,75 SC_sem_ES + 0,25 ES. A comparação utiliza as médias dos valores diários armazenados; podem ocorrer pequenas diferenças em relação ao cálculo da composição anterior antes do arredondamento diário. A parcela isolada de ES na variação é 0,25 Delta ES; ela não é a diferença total entre as duas composições, pois os outros pesos também mudam.

| Perfil | Delta SC pré-correção 10, sem ES | Delta com ES pré-correção 10 | Delta SC corrigido, sem ES | Delta com ES corrigido |
|---|---:|---:|---:|---:|
| A | -0,5115 | -1,9416 | +0,0980 | -1,4845 |
| B | -4,6805 | -3,5812 | -4,3505 | -3,3338 |
| C | -1,4280 | -1,0655 | -0,6235 | -0,4621 |
| D | -5,9950 | -5,7821 | -5,0405 | -5,0662 |

Valores aproximados a quatro casas; diferenças no último dígito podem decorrer da convenção de arredondamento. Não se aplicam limiares retrospectivos nem se seleciona configuração alternativa. A composição atual permanece inalterada.

## Cronologia e limites

Na versão do artigo utilizada durante a revisão, a retirada da semântica foi descrita como decisão exploratória, anterior à exploração dos limiares. O registro histórico de 28/11/2026 descreve a seguinte sequência: geração e refinamento da base de desenvolvimento, inspeção dos resultados preliminares, identificação do comportamento semântico incompatível com algumas condições planejadas, retirada de ES, renormalização dos pesos restantes e exploração dos limiares. A data exata da retirada e a identificação do commit com os resultados originais não foram verificadas nesta análise. Os números deste relatório são uma conferência posterior sobre a base preservada, não evidência de que essas mesmas médias foram calculadas no momento da decisão. A avaliação independente posterior utilizou a composição já congelada, sem selecionar novamente os componentes a partir dos resultados da TST.

## Reprodução

Na raiz do repositório:

```powershell
python -B Experimentos/estabilidade_semantica/analisar_semantica.py --scores Logs/chat_scores.json --indicadores Logs/indicadores_chat.json
```

O script usa apenas a biblioteca padrão do Python, não altera arquivos nem chama APIs. Os hashes SHA-256 a seguir identificam as entradas utilizadas na conferência histórica. Os arquivos corrigidos correspondem às versões de `Logs/` utilizadas na reprodução da DEV:

- `Logs/chat_scores.json` (corrigido): `af16e91ea1db04bce9cbdf6d77b02c057628f16ccf2c8fb08693b252ecec609e`
- `Logs/indicadores_chat.json` (corrigido): `22ee3a9ea9d432eb643e3cd5a2b9a38bcb42c337242f4b8ab938811d7eb219c7`
- `chat_scores.json` e `chat_scores_sem_semantica.json` (anteriores): `450fc149bc5f1244d41841a386c513cdeec329dea8203e36e279c9a154f84713`
- `indicadores_chat.json` (anterior): `db3df896f6defc2972589798c6608ae570d157c6928b81a3bee53784e6837fb5`

A execução imprime os hashes de entrada e as médias/deltas. Diferenças de quebra de linha podem alterar o hash dos bytes sem alterar o conteúdo numérico. Conferir os valores e a identidade das bases. Na reprodução local de 28/11/2026, os dois hashes de entrada da base corrigida coincidiram com os registrados acima, assim como as médias e variações da tabela. Foram conferidos 120 scores, com diferença máxima de 0,004 ponto na conferência de ES.
