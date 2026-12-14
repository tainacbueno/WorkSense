# 01. Configuração do ambiente analítico

<table>
  <tr>
    <td width="450" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>00 — Guia geral</strong>
      </a>
    </td>
    <td width="450" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa02/02_Bases_Experimentais.md">
        <strong>02 — Bases experimentais</strong>
      </a>
    </td>
  </tr>
</table>

> [!NOTE]
> **Resumo da etapa**
>
> Antes de reproduzir os experimentos, é necessário preparar o computador para executar os programas utilizados pelo WorkSense. Esta etapa orienta a obtenção dos arquivos do projeto, a instalação das bibliotecas e dos modelos de análise de texto e a verificação de que o ambiente e as versões instaladas correspondem aos registrados no trabalho. Não é necessário configurar o bot do Telegram ou o Trello para reproduzir as análises.

🎥 **[Vídeo demonstrativo desta etapa (MP4)](https://github.com/tainacbueno/WorkSense/releases/download/videos-reproducao/01_Configuracao.mp4)**

Este guia descreve a instalação das dependências, a preparação dos modelos de Processamento de Linguagem Natural (PLN) e a verificação do ambiente utilizado nos experimentos do WorkSense.

A configuração destina-se à execução dos módulos analíticos sobre as bases experimentais armazenadas no repositório. A integração operacional com Telegram, n8n, PostgreSQL, Trello e Ollama possui configuração própria e não é necessária para reproduzir as análises a partir dos arquivos disponíveis.

## 1. Pré-requisitos

- Git.
- Python 3.15.2 (64 bits).
- Windows 10, versão 10.0.19045, para correspondência com o ambiente experimental registrado.
- Acesso à internet para instalar as dependências e preparar os modelos de PLN.
- PowerShell para executar os comandos deste guia.

A identificação completa do Python, do sistema operacional, das bibliotecas e dos modelos utilizados nos experimentos está registrada em [`docs/ambiente_pln_congelado.json`](../../docs/ambiente_pln_congelado.json).

Os procedimentos oficiais de processamento comunicacional da CAL (calibração) e da TST (teste independente) exigem correspondência com esse registro, inclusive quanto à versão completa do Python e à identificação do sistema operacional. Outros ambientes podem apresentar divergências mesmo com as mesmas versões das bibliotecas. As verificações do método congelado devem ser preservadas.

## 2. Obtenção do repositório

No PowerShell, execute:

```powershell
git clone --config core.autocrlf=false https://github.com/tainacbueno/WorkSense.git
cd WorkSense
git fetch --tags
git tag --list
```

A configuração `core.autocrlf=false` evita a conversão automática de finais de linha durante o clone, preservando os bytes dos arquivos versionados utilizados nas verificações SHA-256. As tags `gerador-calibracao-congelado` e `metodo-congelado-final` são necessárias para verificar os respectivos congelamentos.

Após a clonagem, todos os comandos seguintes devem ser executados dentro da pasta `WorkSense` (repositório clonado do GitHub), salvo indicação contrária.

## 3. Criação do ambiente virtual

Confira a versão do Python e crie um ambiente virtual exclusivo para o projeto:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Caso a política de execução do PowerShell impeça a ativação, é possível utilizar o seguinte comando, cuja configuração se restringe à sessão atual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Confirme que o interpretador ativo pertence à pasta `.venv`:

```powershell
Get-Command python
python -m pip --version
```

## 4. Instalação das dependências

```powershell
python -m pip install -r Reproducao/Etapa01/requirements-reproducao.txt
python -m pip check
```

O arquivo [`requirements-reproducao.txt`](requirements-reproducao.txt) utiliza o [`requirements.txt`](../../requirements.txt) original e inclui as versões de `tokenizers` e `huggingface-hub` registradas no ambiente experimental. O arquivo de dependências original permanece inalterado.

O comando `pip check` deve retornar `No broken requirements found.`. Eventuais conflitos de versões devem ser resolvidos antes da execução dos módulos analíticos, sem alterar os parâmetros ou as dependências congeladas.

## 5. Preparação dos modelos de PLN

Os módulos comunicacionais utilizam os seguintes modelos:

| Modelo | Finalidade |
| --- | --- |
| `pt_core_news_sm` (3.8.0) | Extração de características linguísticas |
| `pysentimiento/bertweet-pt-sentiment` | Classificação de polaridade textual |
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Análise semântica complementar |

O modelo do spaCy é instalado junto às dependências. Os demais são carregados pelas funções originais do WorkSense e, quando ausentes, são baixados para o cache local. A preparação é necessária porque os procedimentos oficiais da CAL e da TST utilizam os modelos em modo offline.

Com acesso à internet, execute:

```powershell
python -B Reproducao/Etapa01/verificar_ambiente.py --preparar-modelos
```

O script verifica os congelamentos e o ambiente de PLN antes de carregar os modelos. Nenhuma base experimental é processada nesta etapa.

## 6. Verificação do ambiente

Após a preparação, execute:

```powershell
python -B Reproducao/Etapa01/verificar_ambiente.py
```

O script utiliza as funções originais do projeto para verificar os commits, os hashes SHA-256 dos arquivos congelados, a identificação do ambiente de PLN e a identidade dos modelos. O carregamento é realizado com o modo offline do Hugging Face e do Transformers habilitado no processo Python.

Saída esperada, desconsiderando mensagens das bibliotecas:

```text
Congelamento CAL: OK (19 arquivos)
Congelamento integrado: OK (77 arquivos)
Ambiente de PLN: OK
Carregando modelos a partir do cache (modo offline)...
Identidade dos modelos: OK
Ambiente de PLN compatível com o registro experimental; modelos carregados offline.
```

Para verificar somente os congelamentos, sem carregar as bibliotecas ou os modelos de PLN:

```powershell
python -B Reproducao/Etapa01/verificar_ambiente.py --somente-integridade
```

A verificação de identidade utiliza os metadados disponíveis no registro experimental. As revisões exatas dos modelos de sentimento e de embeddings não foram registradas (`commit_hash: null`). A correspondência desses metadados não assegura a identidade dos pesos dos modelos nem a igualdade dos resultados de uma nova inferência. Os resultados reproduzidos devem ser comparados aos registros experimentais preservados.

## 7. Solução de problemas

| Problema | Verificação |
| --- | --- |
| Tag não encontrada | Execute `git fetch --tags` e confira `git tag --list`. |
| Hash divergente | Confira a versão do repositório, o conteúdo dos arquivos e a configuração `git config --get core.autocrlf`. Não altere os hashes registrados. |
| Versão de biblioteca divergente | Confira o interpretador ativo e a instalação de `requirements-reproducao.txt`. |
| Ambiente de PLN divergente | Compare os campos informados pelo script com `docs/ambiente_pln_congelado.json`. |
| Modelo indisponível no cache | Execute a preparação dos modelos com acesso à internet e repita a verificação offline. |
| Identidade de modelo divergente | Confira os modelos carregados e as versões disponíveis no cache; não altere o registro original para aceitar a divergência. |

Ao iniciar uma nova sessão do PowerShell, basta acessar a raiz do repositório e ativar o ambiente virtual existente:

```powershell
.\.venv\Scripts\Activate.ps1
```

O ambiente virtual, as dependências instaladas e o cache dos modelos não integram os resultados experimentais versionados.

---

<table>
  <tr>
    <td width="450" align="left">
      <em>← Etapa anterior</em><br>
      <a href="../Etapa00/00_Guia_Geral.md">
        <strong>00 — Guia geral</strong>
      </a>
    </td>
    <td width="450" align="right">
      <em>Próxima etapa →</em><br>
      <a href="../Etapa02/02_Bases_Experimentais.md">
        <strong>02 — Bases experimentais</strong>
      </a>
    </td>
  </tr>
</table>
