# Consolidação da análise de sensibilidade — correções 25, 26 e 27

## Escopo

Análise exploratória da base de desenvolvimento de quatro perfis. Na dimensão comunicacional, foram reutilizadas as funções de `teste_sensibilidade_linguistica.py` da versão corrigida (Correção 10), com os indicadores e scores corrigidos. Foram recalculados 120 scores diários na configuração principal, com diferença máxima igual a zero em relação ao arquivo de referência. Na dimensão profissional, foram consolidadas as saídas já armazenadas em `sensibilidade_profissional_resultados.csv`; não houve nova execução do extrator ou do cálculo profissional nesta etapa. A base profissional não foi alterada pela Correção 10.

As tabelas usam Δ = comparação − referência (valores negativos representam reduções). Os parâmetros são variados isoladamente; quando um peso muda, os demais são ajustados para manter a soma igual a 1, conforme as regras de cada teste. Não foram examinadas interações entre parâmetros. Os resultados não são evidência independente de capacidade de detecção nem justificam selecionar novos parâmetros.

## Configurações examinadas

| Dimensão | Parâmetro | Valor principal | Valores examinados (incluindo o principal) | Alternativas |
|---|---|---|---|---:|
| Comunicacional | Mínimo de palavras | 2 | 1; 2; 3; 4; 5; 6 | 5 |
| Comunicacional | Mínimo de sentenças | 0,25 | 0,15; 0,25; 0,35; 0,45; 0,55 | 4 |
| Comunicacional | Mínimo de MATTR | 0,08 | 0,04; 0,08; 0,12; 0,16; 0,20 | 4 |
| Comunicacional | Escala proporcional | 20% | 10%; 15%; 20%; 25%; 30% | 4 |
| Comunicacional | Divisor da distância | 3 | 2; 2,5; 3; 3,5; 4 | 4 |
| Comunicacional | Multiplicador do MAD | 1,4826 | 1; 1,25; 1,4826; 1,75; 2 | 4 |
| Comunicacional | Peso interno da MATTR | 45% | 30%; 45%; 60% | 2 |
| Profissional | Peso de Prazo | 40% | 20%; 30%; 40%; 50%; 60% | 4 |
| Profissional | Peso de Progresso | 25% | 0%; 15%; 25%; 35% | 3 |
| Profissional | Peso de Qualidade | 35% | 20%; 35%; 50% | 2 |
| Profissional | Limite de atraso | 48 h | 12; 24; 36; 48; 72; 96; 144 h | 6 |
| Profissional | Peso interno da gravidade do atraso | 20% | 10%; 20%; 30%; 40% | 3 |
| Profissional | Peso interno do retrabalho | 60% | 40%; 60%; 80% | 2 |

Total: 28 configurações comunicacionais (1 principal + 27 alternativas) e 21 profissionais distintas (1 principal + 20 alternativas). O CSV profissional contém 27 grupos de quatro linhas (108 linhas de dados), pois repete a configuração principal nas seis famílias de testes. Não contar essas repetições como configurações distintas. A análise complementar de pesos externos iguais e indicadores isolados (correções 14 e 31) está documentada separadamente nesta pasta e não integra esses totais.

## Correção 25 — Comparação com a configuração principal

| Perfil | Parâmetro | Valor principal | Valor testado | Redução principal | Redução no teste |
|---|---|---:|---:|---:|---:|
| B | Escala proporcional | 20% | 20% | 4,3505 | 4,3505 |
| B | Escala proporcional | 20% | 10% | 4,3505 | 6,4080 |
| B | Escala proporcional | 20% | 15% | 4,3505 | 5,1395 |
| B | Escala proporcional | 20% | 25% | 4,3505 | 3,8765 |
| B | Escala proporcional | 20% | 30% | 4,3505 | 3,5620 |

A redução de B passa de 4,3505 pontos na configuração principal para 6,4080 com escala de 10%, e para 3,5620 com escala de 30%. Isso demonstra dependência quantitativa em relação à escala proporcional.

## Correção 26 — Redistribuição dos pesos

Com Prazo reduzido de 40% para 20%, os 80% restantes são distribuídos na proporção original 25:35. Progresso = 0,80 × 25/60 = 1/3; Qualidade = 0,80 × 35/60 = 7/15. No período de comparação de D:

SP ≈ (1/3) × 100 + 0,20 × 69,42 + (7/15) × 83,33 = 86,1047 pontos, aproximadamente 86,10. Os componentes utilizados no exemplo estão arredondados. O CSV registra 86,10. A referência permanece em 100 e a redução passa de 18,07 para 13,90 pontos. O peso do componente que mais diminuiu foi reduzido, enquanto os pesos de Progresso (constante) e Qualidade (menor redução) aumentaram.

Sob o limiar profissional histórico de 15 pontos, D deixaria de sinalizar; sob o limiar atual de 7 pontos (queda ≥ 7), permanece sinalizado.

## Correção 27 — Amplitudes e sinalizações

| Dimensão | Perfil | Δ mínimo | Δ máximo |
|---|---|---:|---:|
| Comunicacional | A | -0,0200 | +0,2345 |
| Comunicacional | B | -6,4080 | -3,5620 |
| Comunicacional | C | -1,2700 | +0,0170 |
| Comunicacional | D | -6,3470 | -4,0095 |
| Profissional | A | +0,00 | +0,00 |
| Profissional | B | +0,00 | +0,00 |
| Profissional | C | -33,44 | -15,82 |
| Profissional | D | -24,09 | -13,90 |

B e D apresentam reduções comunicacionais em todas as 28 configurações, mas A e C podem apresentar pequenas reduções ou aumentos. Na dimensão profissional, C e D apresentam reduções em todas as 21 configurações e A/B permanecem em zero. Não confundir estabilidade da direção da variação com estabilidade da decisão.

Com o limiar profissional atual (queda ≥ 7), nenhuma das 20 alternativas altera as sinalizações da configuração principal nesta base. Esse resultado não demonstra estabilidade em perfis com flutuações benignas, ausentes em A e B nesta base. Com o limiar histórico de 15 pontos, somente a alternativa Prazo 20% muda a decisão (D).

Na comunicação, a regra prevista era queda > limiar calibrado. No momento desta consolidação histórica, a CAL ainda não havia sido executada e o limiar oficial ainda não estava definido. Aplicando retrospectivamente 4 pontos apenas como referência histórica aos scores corrigidos, 5 das 27 alternativas mudam a decisão da configuração principal (B deixa de sinalizar); D permanece sinalizado. Essas alternativas são: mínimo de palavras 6, escala proporcional 25% e 30%, divisor 4 e peso da MATTR 60%. O resultado refere-se à exploração histórica com quatro pontos; não corresponde à avaliação com o limiar oficial definido posteriormente (4,9915 pontos).

Na configuração principal corrigida, a coincidência com as condições planejadas ocorre para limiares no intervalo [0,6235; 4,3505), considerando queda > limiar. Esse intervalo é descritivo da base e não é uma proposta de calibração.

## Resultados completos — comunicação

| Configuração | Δ A | Δ B | Δ C | Δ D |
|---|---:|---:|---:|---:|
| Atual | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. comprimento=1 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. comprimento=3 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. comprimento=4 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. comprimento=5 | +0,0740 | -4,0720 | -0,6840 | -4,9425 |
| mín. comprimento=6 | +0,0400 | -3,8150 | -0,7400 | -4,8595 |
| mín. sentenças=0.15 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. sentenças=0.35 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. sentenças=0.45 | +0,0900 | -4,2660 | -0,6825 | -4,6950 |
| mín. sentenças=0.55 | +0,0800 | -4,1420 | -0,7675 | -4,3600 |
| mín. MATTR=0.04 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. MATTR=0.12 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. MATTR=0.16 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| mín. MATTR=0.2 | +0,1045 | -4,3635 | -0,5120 | -5,0110 |
| escala proporcional=10% | +0,2345 | -6,4080 | -0,6830 | -6,3470 |
| escala proporcional=15% | +0,1550 | -5,1395 | -0,7135 | -5,9925 |
| escala proporcional=25% | +0,0625 | -3,8765 | -0,5745 | -4,4230 |
| escala proporcional=30% | +0,0400 | -3,5620 | -0,5355 | -4,0095 |
| divisor=2 | +0,1855 | -5,5340 | -0,7610 | -6,2835 |
| divisor=2.5 | +0,1310 | -4,8255 | -0,6795 | -5,6625 |
| divisor=3.5 | +0,0700 | -4,0125 | -0,5860 | -4,6005 |
| divisor=4 | +0,0525 | -3,7565 | -0,5580 | -4,2670 |
| multiplicador MAD=1 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| multiplicador MAD=1.25 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| multiplicador MAD=1.75 | +0,0980 | -4,3505 | -0,6235 | -5,0405 |
| multiplicador MAD=2 | +0,0980 | -4,3505 | -0,6235 | -5,0410 |
| peso MATTR=30% | +0,2175 | -5,1285 | +0,0170 | -5,6985 |
| peso MATTR=60% | -0,0200 | -3,5740 | -1,2700 | -4,3865 |

## Resultados completos — dimensão profissional

| Configuração | Δ A | Δ B | Δ C | Δ D |
|---|---:|---:|---:|---:|
| Atual (25/40/35;48h) | +0,00 | +0,00 | -24,63 | -18,07 |
| Prazo 20% | +0,00 | +0,00 | -15,82 | -13,90 |
| Prazo 30% | +0,00 | +0,00 | -20,22 | -15,98 |
| Prazo 50% | +0,00 | +0,00 | -29,04 | -20,15 |
| Prazo 60% | +0,00 | +0,00 | -33,44 | -22,24 |
| Progressão 0% | +0,00 | +0,00 | -32,84 | -24,09 |
| Progressão 15% | +0,00 | +0,00 | -27,91 | -20,48 |
| Progressão 35% | +0,00 | +0,00 | -21,35 | -15,66 |
| Qualidade 20% | +0,00 | +0,00 | -27,54 | -18,39 |
| Qualidade 50% | +0,00 | +0,00 | -21,72 | -17,75 |
| 12 horas | +0,00 | +0,00 | -23,63 | -22,90 |
| 24 horas | +0,00 | +0,00 | -24,29 | -21,24 |
| 36 horas | +0,00 | +0,00 | -24,51 | -19,12 |
| 72 horas | +0,00 | +0,00 | -24,74 | -17,01 |
| 96 horas | +0,00 | +0,00 | -22,84 | -16,49 |
| 144 horas | +0,00 | +0,00 | -20,89 | -15,96 |
| Severidade 10% | +0,00 | +0,00 | -22,39 | -17,62 |
| Severidade 30% | +0,00 | +0,00 | -26,87 | -18,52 |
| Severidade 40% | +0,00 | +0,00 | -29,10 | -18,97 |
| Retrabalho 40% | +0,00 | +0,00 | -23,23 | -18,07 |
| Retrabalho 80% | +0,00 | +0,00 | -26,03 | -18,07 |

## Relação com a avaliação posterior

Na consolidação inicial, previa-se examinar as decisões diante de perturbações de parâmetros com o limiar comunicacional ainda a ser calibrado. As tabelas acima preservam os resultados históricos da DEV e não constituem uma avaliação independente. O limiar oficial de 4,9915 pontos foi definido posteriormente sobre a CAL, e o limiar profissional permaneceu em sete pontos.

Na TST, a grade de 28 configurações comunicacionais e 21 profissionais foi examinada com os limiares principais fixos, após a revelação dos rótulos. Os resultados e os procedimentos dessa análise estão na [Etapa 08](../../Reproducao/Etapa08/08_Analise_Sensibilidade.md). A comparação com indicadores isolados, de finalidade distinta, utiliza a regra de calibração por alternativa comunicacional e sete pontos para as alternativas profissionais. Foi realizada após a revelação da TST e está descrita na [Etapa 07](../../Reproducao/Etapa07/07_Indicadores_Isolados.md). Nenhuma das análises substituiu a configuração principal congelada.

## Rastreabilidade

Os hashes SHA-256 abaixo identificam os arquivos utilizados na consolidação histórica. Os caminhos indicam os correspondentes no repositório.

| Arquivo | SHA-256 histórico |
| --- | --- |
| `Logs/indicadores_chat.json` | `22ee3a9ea9d432eb643e3cd5a2b9a38bcb42c337242f4b8ab938811d7eb219c7` |
| `Logs/chat_scores.json` | `af16e91ea1db04bce9cbdf6d77b02c057628f16ccf2c8fb08693b252ecec609e` |
| `Testes/sensibilidade_profissional_resultados.csv` | `d77e77536be33721c98ceabd40a6fc352230cadd8585c8d421f19d0e0fd3c591` |
| `Testes/relatorio_sensibilidade_linguistica.md` | `9d4d208e55c97c49f2220fea9a0730db24006f8cc04025bc9dc4b1941a46b8e3` |
| `Testes/relatorio_sensibilidade_profissional.md` | `41b24a836b262fa4dd5379bcf8923b360fb6e6fa5dde190e2620bc48b507e051` |

A versão do script de sensibilidade linguística corresponde à correção 10, atualmente em `Testes/teste_sensibilidade_linguistica.py`. O registro histórico do arquivo compactado da correção 10 possui SHA-256 `41e52c178710dd83b03212e5260b2c3871551d66d36609082ba20dcefb19129e`; esse pacote não é necessário para a reprodução atual. O relatório linguístico anterior à correção 10 não deve ser utilizado para os valores corrigidos. Os resultados profissionais desta consolidação foram transcritos e agregados a partir do CSV preservado.

A [Etapa 03](../../Reproducao/Etapa03/03_Desenvolvimento.md) documenta a reprodução das análises de sensibilidade da DEV a partir dos indicadores preservados e do log profissional.
