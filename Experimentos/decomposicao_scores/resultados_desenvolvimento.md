# Decomposição dos scores

Médias aritméticas dos scores diários armazenados (comunicação) e scores únicos por janela (profissional). Os pesos são os da composição principal. A decomposição utiliza os valores arredondados já registrados, não os valores intermediários de precisão integral; os resíduos são explicitados. A análise exige todos os componentes calculáveis; não substitui ausências por zero. N indica quantidade de scores, não unidades amostrais independentes.

## Rastreabilidade

- `chat_scores(2).json`: SHA256 `af16e91ea1db04bce9cbdf6d77b02c057628f16ccf2c8fb08693b252ecec609e`
- `professional_period_scores.json`: SHA256 `4c5ee3f4d3595f081290b2c8318a0b697533afab46e547aeaff56f6c4dfd3157`
- `indicadores_profissional_periodos.json`: SHA256 `01a17351e959b2e9c87edbae5a4425e150be22fa4b58c65aa5f4af2e77e24bb1`

## Dimensão comunicacional

| Perfil (ID) | Período | N | Sentimento | Interação linguística | Extensão | Diversidade lexical | Sentenças | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| user-001 | Referência | 20 | 48,8415 | 89,9025 | 85,3125 | 97,1900 | 81,5405 | 68,0030 |
| user-001 | Comparação | 10 | 48,6950 | 90,2810 | 86,6960 | 96,6350 | 82,2490 | 68,1010 |
| user-002 | Referência | 20 | 47,6670 | 93,2195 | 88,9675 | 98,2850 | 89,2485 | 68,9245 |
| user-002 | Comparação | 10 | 43,9500 | 88,1440 | 77,8060 | 99,3200 | 81,0820 | 64,5740 |
| user-003 | Referência | 20 | 48,6600 | 88,6480 | 84,1460 | 96,0850 | 79,7905 | 67,3205 |
| user-003 | Comparação | 10 | 47,9900 | 88,0760 | 86,5900 | 90,4450 | 85,3330 | 66,6970 |
| user-004 | Referência | 20 | 47,4120 | 89,4840 | 83,2730 | 97,5800 | 82,1365 | 67,0445 |
| user-004 | Comparação | 10 | 43,7680 | 82,8430 | 79,6600 | 96,1050 | 58,5760 | 62,0040 |

### Contribuições ponderadas à variação (comparação − referência)

| Perfil (ID) | Sentimento | Interação linguística | Delta score | Resíduo |
| --- | --- | --- | --- | --- |
| user-001 | -0,078133 | 0,176633 | 0,098000 | -0,000500 |
| user-002 | -1,982400 | -2,368567 | -4,350500 | 0,000467 |
| user-003 | -0,357333 | -0,266933 | -0,623500 | 0,000767 |
| user-004 | -1,943467 | -3,099133 | -5,040500 | 0,002100 |

### Contribuições das parcelas linguísticas ao score comunicacional

| Perfil (ID) | Extensão | Diversidade lexical | Sentenças | Resíduo linguístico |
| --- | --- | --- | --- | --- |
| user-001 | 0,225972 | -0,116550 | 0,066127 | 0,001085 |
| user-002 | -1,823045 | 0,217350 | -0,762207 | -0,000665 |
| user-003 | 0,399187 | -1,184400 | 0,517300 | 0,000980 |
| user-004 | -0,590123 | -0,309750 | -2,198980 | -0,000280 |


## Dimensão profissional

| Perfil (ID) | Período | N | Progresso | Prazo | Qualidade | Score |
| --- | --- | --- | --- | --- | --- | --- |
| member-perfil-a | Referência | 1 | 100,0000 | 100,0000 | 100,0000 | 100,0000 |
| member-perfil-a | Comparação | 1 | 100,0000 | 100,0000 | 100,0000 | 100,0000 |
| member-perfil-b | Referência | 1 | 100,0000 | 100,0000 | 100,0000 | 100,0000 |
| member-perfil-b | Comparação | 1 | 100,0000 | 100,0000 | 100,0000 | 100,0000 |
| member-perfil-c | Referência | 1 | 100,0000 | 87,7400 | 100,0000 | 95,1000 |
| member-perfil-c | Comparação | 1 | 100,0000 | 36,6700 | 88,0000 | 70,4700 |
| member-perfil-d | Referência | 1 | 100,0000 | 100,0000 | 100,0000 | 100,0000 |
| member-perfil-d | Comparação | 1 | 100,0000 | 69,4200 | 83,3300 | 81,9300 |

### Contribuições ponderadas à variação (comparação − referência)

| Perfil (ID) | Progresso | Prazo | Qualidade | Delta score | Resíduo |
| --- | --- | --- | --- | --- | --- |
| member-perfil-a | 0,000000 | 0,000000 | 0,000000 | 0,000000 | 0,000000 |
| member-perfil-b | 0,000000 | 0,000000 | 0,000000 | 0,000000 | 0,000000 |
| member-perfil-c | 0,000000 | -20,428000 | -4,200000 | -24,630000 | -0,002000 |
| member-perfil-d | 0,000000 | -12,232000 | -5,834500 | -18,070000 | -0,003500 |

### Ocorrências operacionais por período

| Perfil (ID) | Período | Elegíveis | Entregues | No prazo | Entregues em atraso | Vencidos abertos | Atraso médio (h) | Avaliáveis qualidade | Retrabalho | Reabertos | Retorno de etapa | Concluídos c/checklist | Checklist incompleto |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| member-perfil-a | Referência | 7 | 7 | 7 | 0 | 0 | — | 7 | 0 | 0 | 0 | 7 | 0 |
| member-perfil-a | Comparação | 6 | 6 | 6 | 0 | 0 | — | 7 | 0 | 0 | 0 | 7 | 0 |
| member-perfil-b | Referência | 7 | 7 | 7 | 0 | 0 | — | 7 | 0 | 0 | 0 | 7 | 0 |
| member-perfil-b | Comparação | 6 | 6 | 6 | 0 | 0 | — | 7 | 0 | 0 | 0 | 7 | 0 |
| member-perfil-c | Referência | 7 | 7 | 5 | 2 | 0 | 2,00 | 7 | 0 | 0 | 0 | 7 | 0 |
| member-perfil-c | Comparação | 6 | 4 | 1 | 3 | 2 | 72,60 | 5 | 1 | 1 | 1 | 5 | 0 |
| member-perfil-d | Referência | 7 | 7 | 7 | 0 | 0 | — | 7 | 0 | 0 | 0 | 7 | 0 |
| member-perfil-d | Comparação | 6 | 5 | 3 | 2 | 1 | 19,00 | 6 | 1 | 0 | 1 | 6 | 1 |

Os denominadores de prazo e qualidade podem diferir. Reabertura e retorno de etapa podem ocorrer no mesmo cartão, portanto não devem ser somados como cartões distintos. A ausência de atraso médio é representada por —.

