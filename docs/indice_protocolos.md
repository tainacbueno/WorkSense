# Índice dos protocolos experimentais — WorkSense

## Atualização de 30/11/2026 — Encerramento da avaliação experimental

As etapas de desenvolvimento, calibração e teste independente foram concluídas. Os registros históricos deste documento descrevem o estado do projeto em 28/11/2026 e foram preservados para fins de rastreabilidade.

- A revisão qualitativa do piloto V4 foi concluída, mantendo-se a configuração do gerador com as ressalvas documentadas.
- A base CAL foi gerada e processada após o congelamento metodológico identificado pela tag `gerador-calibracao-congelado`.
- A revisão qualitativa da CAL foi realizada com assistência de IA e conferência humana direcionada.
- O limiar comunicacional foi estabelecido em 4,9915 pontos, com excedência estrita.
- O método e os limiares foram congelados antes da geração da TST, conforme a tag `metodo-congelado-final`.
- A revisão qualitativa da TST foi dispensada por restrições de prazo, conforme registrado em `decisao_dispensa_revisao_TST.md`.
- As predições foram registradas antes da revelação dos rótulos, e a avaliação independente foi concluída.
- As análises complementares de comparação com indicadores isolados e de sensibilidade foram realizadas sem substituir a configuração principal.

Os procedimentos, registros de congelamento e resultados estão disponíveis em `Gerador/calibracao/`, `Gerador/teste/` e `Experimentos/`.

O README principal apresenta a organização consolidada do repositório e orientações para consultar e reproduzir as análises arquivadas. Os protocolos e as instruções elaboradas durante o desenvolvimento devem ser interpretados considerando a etapa em que foram produzidos e as decisões posteriores documentadas.

## Registro histórico de 28/11/2026

Registro organizado em 28/11/2026. Os documentos recuperados foram copiados sem edição; os históricos descrevem o estado de cada etapa, não instruções vigentes. Os caminhos antigos neles mencionados podem exigir restauração da estrutura original de Gerador/ (preservada em backup) ou consulta a Historico/Gerador/. Não alteram o código.

### Documentos em uso

- `historico_base_desenvolvimento.md` (já presente no repositório; não sobrescrever): geração, distribuição e limitações da base original de 800 mensagens.
- `protocolo_pipeline_comunicacional.md`: desenho candidato atual, revisão, calibração e teste. Manter este caminho exato, exigido por `Gerador/controle_comunicacional.py`.
- `protocolo_profissional_v2.md`: regras adotadas pelos autores, intensidade e limiar profissional de 7 pontos, sem aprovação específica do orientador.
- `LEIA-ME_pipeline_comunicacional.md` e `LEIA-ME_profissional_v2.md`: comandos operacionais. Consultar o estado atual abaixo antes de executar etapas oficiais.

### Histórico

`historico/` reúne os protocolos iniciais, a condição única, a geração contextual, a migração para Cerebras, os pilotos de estilo V2/V3/V4 e o profissional V1. A versão contextual descrevia Groq e caracterização inicial após B1; a configuração vigente candidata usa Cerebras e cinco eixos de estilo predefinidos antes de B1. A política profissional V1 foi preservada pela V2. A regra de sinalização e os procedimentos vigentes são os dos dois protocolos em uso. Não interpretar propostas antigas de intensidade, parâmetros, provedor ou liberação como regras atuais.

### Estado e evidências em 28/11/2026

Conforme logs de execução fornecidos pela autora: após a organização das pastas, passaram 7 testes da V4, 6 da profissional V1 e 3 da profissional V2. A execução local do pipeline passou em 3 testes adicionais. O pré-processamento real das 800 mensagens V4 e o cálculo dos 120 scores foram executados; a comparação com os indicadores e scores anteriores retornou três True e a mensagem “Equivalência integral confirmada: 120 scores e indicadores.” Isso demonstra equivalência para o piloto, não validade do classificador nem capacidade de detecção independente. A revisão qualitativa V4 está pendente. A geração CAL/TST ainda não foi autorizada e o limiar comunicacional ainda não foi obtido. A distribuição oficial observada deve ser documentada após a geração e validação. A trilha histórica da base inicial continua incompleta quanto aos prompts e versões não recuperados, conforme o registro já existente.

### Acesso e versionamento

Preservar planos, prompts, respostas, tentativas e resultados intermediários dos pilotos. Os documentos históricos incluem atribuições de condição e resultados de pilotos; não disponibilizar ao revisor cego antes de fixar sua revisão. Os arquivos privados oficiais, especialmente atribuição TST, devem permanecer restritos até o registro das predições. Não incluir credenciais, tokens ou arquivos de ambiente sensíveis. A organização dos protocolos não substitui a apresentação das distribuições observadas e das decisões de refinamento no artigo. Registrar as alterações posteriores neste índice ou em um único registro de decisão, sem reescrever as versões históricas.
