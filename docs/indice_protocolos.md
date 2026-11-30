# Índice dos protocolos experimentais — WorkSense

Registro organizado em 28/11/2026. Os documentos recuperados foram copiados sem edição; os históricos descrevem o estado de cada etapa, não instruções vigentes. Os caminhos antigos neles mencionados podem exigir restauração da estrutura original de Gerador/ (preservada em backup) ou consulta a Historico/Gerador/. Não alteram o código.

## Documentos em uso

- `historico_base_desenvolvimento.md` (já presente no repositório; não sobrescrever): geração, distribuição e limitações da base original de 800 mensagens.
- `protocolo_pipeline_comunicacional.md`: desenho candidato atual, revisão, calibração e teste. Manter este caminho exato, exigido por `Gerador/controle_comunicacional.py`.
- `protocolo_profissional_v2.md`: regras adotadas pelos autores, intensidade e limiar profissional de 7 pontos, sem aprovação específica do orientador.
- `LEIA-ME_pipeline_comunicacional.md` e `LEIA-ME_profissional_v2.md`: comandos operacionais. Consultar o estado atual abaixo antes de executar etapas oficiais.

## Histórico

`historico/` reúne os protocolos iniciais, a condição única, a geração contextual, a migração para Cerebras, os pilotos de estilo V2/V3/V4 e o profissional V1. A versão contextual descrevia Groq e caracterização inicial após B1; a configuração vigente candidata usa Cerebras e cinco eixos de estilo predefinidos antes de B1. A política profissional V1 foi preservada pela V2. A regra de sinalização e os procedimentos vigentes são os dos dois protocolos em uso. Não interpretar propostas antigas de intensidade, parâmetros, provedor ou liberação como regras atuais.

## Estado atual e evidências

Conforme logs de execução fornecidos pela autora: após a organização das pastas, passaram 7 testes da V4, 6 da profissional V1 e 3 da profissional V2. A execução local do pipeline passou em 3 testes adicionais. O pré-processamento real das 800 mensagens V4 e o cálculo dos 120 scores foram executados; a comparação com os indicadores e scores anteriores retornou três True e a mensagem “Equivalência integral confirmada: 120 scores e indicadores.” Isso demonstra equivalência para o piloto, não validade do classificador nem capacidade de detecção independente. A revisão qualitativa V4 está pendente. A geração CAL/TST ainda não foi autorizada e o limiar comunicacional ainda não foi obtido. A distribuição oficial observada deve ser documentada após a geração e validação. A trilha histórica da base inicial continua incompleta quanto aos prompts e versões não recuperados, conforme o registro já existente.

## Acesso e versionamento

Preservar planos, prompts, respostas, tentativas e resultados intermediários dos pilotos. Os documentos históricos incluem atribuições de condição e resultados de pilotos; não disponibilizar ao revisor cego antes de fixar sua revisão. Os arquivos privados oficiais, especialmente atribuição TST, devem permanecer restritos até o registro das predições. Não incluir credenciais, tokens ou arquivos de ambiente sensíveis. A organização dos protocolos não substitui a apresentação das distribuições observadas e das decisões de refinamento no artigo. Registrar as alterações posteriores neste índice ou em um único registro de decisão, sem reescrever as versões históricas.
