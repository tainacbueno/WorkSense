# WorkSense — profissional V2 definitiva

Extraia na raiz do WorkSense. Os arquivos V1 incluídos são cópias idênticas dos anteriores e permanecem como dependências. Não substitui a V4 comunicacional. Python 3.10+, Git e fuso IANA America/Sao_Paulo (`tzdata` se necessário no Windows). Nenhuma API profissional.

## Agora: somente verificar e guardar no repositório

```powershell
python -B Gerador/testar_profissional_v1.py
python -B Gerador/testar_profissional_v2.py
```

Não há base oficial no pacote. Os testes usam pasta temporária, sem modificar o repositório real. O limiar profissional de 7 pontos foi adotado pela autora; não foi confirmado pelo orientador. Consulte `docs/protocolo_profissional_v2.md`. Não é necessário novo piloto profissional.

## Depois: quando a comunicação estiver pronta

A execução oficial depende de uma versão comunicacional liberada, que preserve a interface `make_plan('teste', assignment_seed)` da V4 e exporte IDs TST001–TST040. A V4 candidata ainda bloqueia a geração oficial. Este pacote NÃO a desbloqueia. Se a versão comunicacional definitiva mudar a interface ou a estrutura do plano, é necessário conferir o adaptador antes de congelar, sem alterar as regras profissionais.

1. Concluir revisão comunicacional, congelar o gerador e gerar/processar 40 CAL. Usar `avaliar_sinalizacoes_v2.py calibrar` para calcular o limiar comunicacional. O limiar profissional não é recalibrado.
2. Consolidar scripts, notebooks, protocolo, scores CAL e limiar comunicacional em um commit identificado por tag. Registrar o hash e encaminhá-lo ao orientador antes de gerar a base de teste, conforme a orientação já recebida. O CLI confere a tag, commit e igualdade byte a byte de arquivos. No Windows, se houver divergência por CRLF/LF, alinhar os finais de linha com os blobs versionados antes de congelar; não desativar a conferência. O comando não envia o hash nem confirma aprovação externa.
3. O responsável pela geração mantém o plano comunicacional privado com A–D e a semente de atribuição. A V2 incorpora os níveis profissionais no manifesto sem sortear A–D de novo. As duas dimensões devem usar exatamente a mesma atribuição. O plano e o manifesto ficam fora dos arquivos entregues ao analista até a revelação; use diretório privado, acesso restrito e não inclua em commits públicos anteriores à revelação.
4. Gerar e validar os 40 perfis profissionais. São 480 cartões; o número de ações e eventos varia pelas ocorrências. Não regenerar por score ou por frequência de sinalizações.
5. Analista recebe os logs, indicadores e scores validados, registro de congelamento e versão congelada do código. Executa predições em cada dimensão, registra seus SHA256 antes de conhecer rótulos, depois solicita a revelação. Avaliação produz JSON com matrizes, Wilson, intensidade, distribuição, U permutacional, delta de Cliff e margens por perfil, e resultados conjuntos por A–D. O acesso a arquivos privados e o momento do registro dependem da organização da equipe, não são garantidos por um script local.

### Comandos para a etapa posterior (exemplos; ajustar caminhos reais)

```powershell
python -B Gerador/avaliar_sinalizacoes_v2.py calibrar --scores CAMINHO_CAL_SCORES.json --saida limiar_comunicacional.json
```

Após commit/tag, definir os caminhos reais dos arquivos congelados. Inclua todos os notebooks/scripts efetivamente usados, parâmetros/dependências e protocolo. O arquivo de congelamento e o plano privado são produzidos depois da tag.

```powershell
$tag = 'metodo-congelado'
$comm = 'Gerador/GERADOR_COMUNICACIONAL_FINAL.py'
$cal = 'CAMINHO_CAL_SCORES.json'
$lim = 'limiar_comunicacional.json'
python -B Gerador/preparar_experimento_v2.py congelar --tag $tag --gerador-comunicacional $comm --scores-calibracao $cal --limiar-comunicacional $lim --arquivos-metodo docs/protocolo_profissional_v2.md CAMINHO_PREPROCESSAMENTO.ipynb CAMINHO_SCORE.ipynb --confirmar-revisao-e-congelamento --saida congelamento.json
```

O comando seguinte usa o plano privado **já produzido pelo gerador comunicacional definitivo**, não o plano piloto. A semente profissional deve ser escolhida antes da geração, ser diferente da de atribuição A–D e ficar registrada em privado. Substituir `SEMENTE_INTEIRA` pelo valor definido; não experimentar sementes buscando resultados melhores. A pasta de destino do manifesto deve existir.

```powershell
$plano = 'PRIVADO/plano_comunicacional.json'
$manifesto = 'PRIVADO/manifesto_experimental.json'
$seedProf = Read-Host 'Semente profissional previamente definida (inteiro)'
python -B Gerador/preparar_experimento_v2.py manifesto --plano-comunicacional $plano --congelamento congelamento.json --seed-profissional $seedProf --saida $manifesto
python -B Gerador/gerar_profissional_v2.py --manifesto $manifesto --plano-comunicacional $plano --congelamento congelamento.json --saida Gerador/teste/profissional_v2
python -B Gerador/validar_profissional_v2.py --manifesto $manifesto --plano-comunicacional $plano --congelamento congelamento.json --origem Gerador/teste/profissional_v2 --saida Gerador/teste/profissional_v2/validado
```

Analista (sem plano/manifesto privado):

```powershell
python -B Gerador/avaliar_sinalizacoes_v2.py predizer --dimensao profissional --scores Gerador/teste/profissional_v2/validado/professional_period_scores.json --congelamento congelamento.json --saida pred_prof.json
python -B Gerador/avaliar_sinalizacoes_v2.py predizer --dimensao comunicacional --scores CAMINHO_TST_CHAT_SCORES.json --congelamento congelamento.json --saida pred_com.json
```

Registrar ambos os hashes exibidos antes de revelar. O responsável pela geração usa os hashes do registro anterior, não hashes recalculados após conhecer os rótulos:

```powershell
$hc = 'HASH_COMUNICACIONAL_REGISTRADO'
$hp = 'HASH_PROFISSIONAL_REGISTRADO'
python -B Gerador/avaliar_sinalizacoes_v2.py revelar --manifesto $manifesto --plano-comunicacional $plano --congelamento congelamento.json --pred-com pred_com.json --pred-prof pred_prof.json --sha-com $hc --sha-prof $hp --confirmar-hashes-registrados --saida rotulos_revelados.json
python -B Gerador/avaliar_sinalizacoes_v2.py avaliar --rotulos rotulos_revelados.json --congelamento congelamento.json --pred-com pred_com.json --pred-prof pred_prof.json --sha-com $hc --sha-prof $hp --saida avaliacao_integrada.json
```

O script V2 deve ser usado para o teste integrado; o CLI estatístico V1 permanece apenas para reproduzir o desenvolvimento. Os resultados profissionais são condicionados ao cenário simulado de dificuldades de prazo; não representam validação em trabalhadores reais. O teste de postos por perfil é uma adaptação exploratória da correção 7, ainda não confirmada pelo orientador.
