# Acervo de Documentos Oficiais do SIOANI

Coleção digitalizada de documentos do **SIOANI** (Sistema de Investigação de Objetos Aéreos Não-Identificados), órgão ligado à IV Zona Aérea da Força Aérea Brasileira, que funcionou por volta de 1968 a 1971. Os documentos do acervo vão de 1968 a 1971 (os relatos citam fatos desde 1954, e uma pasta tem anotações de 1977 e 1981). Os PDFs vêm do acervo da FAB convertido em arquivo digital por Edison Boaventura Jr / GUG – Grupo Ufológico de Guarujá. Os dois áudios têm nomes de arquivo do tipo `br_dfanbsb_arx_...`, o que indica origem no Arquivo Nacional.

**Objetivo deste trabalho:** para cada documento, ter uma **transcrição** fiel e um **resumo** padronizado, para carregar tudo em um banco de dados e, depois, montar um mapa interativo.

## O que há na coleção

São 93 pastas de documentos, em 11 categorias. Os números abaixo foram contados nos arquivos.

| Categoria | Pastas | Originais | Páginas (PDF) | Padronizado |
|---|---:|---|---:|---|
| `boletins/` | 3 | 3 PDF | 133 | **3 de 3** |
| `casos/` | 78 | 78 PDF | 1.341 | **78 de 78** (1.341 páginas). Padronizadas: `001` e `003` (compilados de fichas), `004`, `009` a `013`, `015`, `016`, `019` a `034`, `037` a `045`, `047`, `048`, `052`, `053`, `054`, `055`, `056`, `059`, `060`, `061`, `062`, `063`, `064`, `065`, `066`, `067`, `068`, `069`, `070`, `071`, `072`, `073`, `074`, `075`, `076`, `077`, `078`, `079`, `080`, `081`, `082` e os 12 croquis da subpasta `casos/croquis/` (`014`, `017`, `018`, `035`, `036`, `046`, `049`, `050`, `051`, `057`, `058` e `083`) |
| `cartas/` | 1 | 1 PDF | 1 | **1 de 1** |
| `catalogos_de_reportagens/` | 1 | 1 PDF | 75 | **1 de 1** (transcrição parcial em 5 páginas) |
| `credenciais/` | 1 | 1 PDF | 2 | **1 de 1** |
| `fichas_e_formularios/` | 2 | 2 PDF | 20 | **2 de 2** |
| `gravacoes_de_depoimentos/` | 2 | 2 MP3 (cerca de 56 MB cada, 1 h cada) | — | **2 de 2** (a 093 só tem 5 min de fala audível; transcrição automática, não conferida; 7 depoimentos na 092 e 1 na 093, cada um com local, data e ligações) |
| `identidade_visual/` | 1 | 1 PDF e 1 PNG (logo) | 1 | **1 de 1** |
| `oficios/` | 2 | 2 PDF | 4 | **2 de 2** |
| `organogramas/` | 1 | 1 PDF | 2 | **1 de 1** |
| `relacoes_de_informantes/` | 1 | 1 PDF | 9 | **1 de 1** |
| **Total** | **93** | **91 PDF, 2 MP3, 1 PNG** | **1.588** | **93 de 93 (1.588 páginas e 2 áudios)** |

A numeração das pastas (001 a 093) vem do arquivo original. Os documentos dentro de `casos/` são fichas de ocorrência e relatórios individuais (1968–1970), além de dois compilados (001 e 003) e do caso de Bauru (004).

## Como cada pasta deve ficar

Apenas **três arquivos** por pasta: o original, a transcrição e o resumo. Todos os dados ficam dentro desses dois arquivos `.md`; não existem CSV nem tabelas à parte.

```
005 - Boletim SIOANI 001 Março de 1969 – 23 páginas – 6.04 MB/
├── Boletim SIOANI 001 Março de 1969.pdf
├── Boletim SIOANI 001 Março de 1969_transcricao.md
└── Boletim SIOANI 001 Março de 1969_resumo.md
```

- **Transcrição:** o texto de cada página do original, lido na imagem (não é OCR automático, porque o OCR embutido nos PDFs tinha muitos erros). Ortografia da época mantida. Manuscritos, carimbos e desenhos aparecem entre colchetes.
- **Resumo:** sempre com as mesmas 11 seções, tabelas com colunas fixas e um cabeçalho YAML com os dados para o banco (datas, organizações, pessoas e locais, com `lat` e `lon` vazios até a geocodificação). No catálogo de reportagens, o resumo é dividido por jornal e cada reportagem traz seus próprios dados (64 reportagens, 17 jornais), inclusive as ligações com os casos e os áudios (`relacoes`). Nas gravações, cada depoimento é um item da lista `depoimentos` (`D-001`...), também com as suas ligações.
- Os dois arquivos `.md` têm o mesmo cabeçalho YAML de identificação.

As regras completas, com todas as chaves, tipos e formatos, estão em **[PADRAO.md](PADRAO.md)**. O padrão vale para qualquer tipo de documento (`tipo_documento`: boletim, caso, carta, oficio, credencial, ficha_formulario, organograma, relacao_informantes, catalogo_reportagens, gravacao, identidade_visual) e para qualquer formato de original (PDF, MP3, PNG...).

## Pastas e arquivos fora das categorias

| Caminho | Para que serve |
|---|---|
| [PADRAO.md](PADRAO.md) | Especificação do padrão de transcrição e resumo (versão 2.2) |
| [ferramentas/](ferramentas) | `padrao_sioani.py` (esquema), `validar_padrao.py` (validador) e `montar_documento.py` (monta transcrição e resumo no padrão) |
| [banco/](banco) | `schema.sql` (15 tabelas e 6 views), `geocodificar.py` e `geocodificar_pontos.py` (coordenadas, com os resultados em `municipios.csv` e `pontos.csv`), `DIAGRAMA.md` (desenho das tabelas), `carregar.py` (lê os `_resumo.md` e `_transcricao.md` e gera o banco) e `sioani.db` (SQLite, gerado; não vai para o repositório). Recriar: `python -I banco/carregar.py` |

## Como conferir se uma pasta está pronta

Na raiz do acervo:

```
python -I ferramentas/validar_padrao.py                 # valida todas as pastas já padronizadas
python -I ferramentas/validar_padrao.py "<pasta>"       # valida uma pasta específica
```

O validador confere os arquivos da pasta, as chaves e os tipos do YAML, as 11 seções, as colunas das tabelas, se as tabelas 1, 4, 5 e 6 são idênticas ao YAML (nos documentos com várias matérias, se cada matéria tem o seu bloco na seção 3) e se o número de páginas da transcrição bate com o original. Hoje as 93 pastas passam, sem nenhum problema.

**Regra para divergências:** quando as fontes do mesmo caso divergem, vale primeiro o Boletim nº 2 (pasta 006), depois a ficha CI e por último o relatório completo. A diferença fica anotada no resumo (detalhes em `PADRAO.md`, seção 6).

## Situação atual e o que falta

**Pronto:** os três boletins (`boletins/002`, `005` e `006`), a carta (`cartas/007`), a carteirinha (`credenciais/008`), os dois ofícios (`oficios/084`, do Exército sobre Ituverava, e `089`, de Florianópolis e Recife, ambos sem os anexos), o emblema da CIOANI (`identidade_visual/088`, PDF com o PNG como arquivo auxiliar) (Florianópolis 1970 e Recife 1969, sem os anexos), a relação de PIOANI e IOANI com fichas (`relacoes_de_informantes/091`, com fotos, endereços e telefones só na transcrição), o organograma da CIOANI (`organogramas/090`, em que o guia explicativo foi removido e o conteúdo dele passou para este README), as duas fichas (`fichas_e_formularios/086`, a Mod. F 01, e `087`, o relatório padrão de 19 páginas, ambos em branco) e as duas gravações (`gravacoes_de_depoimentos/092` e `093`, por reconhecimento automático de fala, sem conferência com o áudio; a 093 só tem fala audível nos primeiros 5 min 20 s) e o catálogo de reportagens (`catalogos_de_reportagens/085`, com transcrição parcial em 5 páginas, listadas no resumo). A pasta 002 é uma segunda digitalização dos mesmos boletins 005 e 006, marcada com `contar_no_mapa: false` e `versao_alternativa_de` para o mapa não contar duas vezes.

**Pendente:** nada. Todas as 93 pastas estão no padrão 2.2 e o validador dá 0 problemas. Depois da conferência final, falta apagar a pasta `ferramentas/` (ver abaixo).

**Decisões e limites em aberto**

1. **Casos** (66 pastas em `casos/` e 12 em `casos/croquis/`): as pastas padronizadas têm o código da ficha do Boletim nº 2 no nome, por exemplo `031 - Caso CI-030 – Belo Horizonte – 32 páginas – 9.72 MB`; o número do começo é o do arquivo original. O `casos/001` e o `casos/003` são compilados de fichas (`Fichas CI-001 a CI-056 de 1968` e `Fichas CI-022 a CI-067 de 1969`); o `casos/004` trata de Agudos (ofícios e relatório de 21/08/1970, sem ficha CI). Os `casos/009` a `013`, `015`, `016`, `019` a `034`, `037` a `039`, `042` a `045`, `047`, `048`, `052`, `053`, `054`, `055`, `056`, `059`, `060`, `061`, `062`, `063`, `064`, `065`, `066`, `067`, `068`, `069`, `070`, `071`, `072`, `073` a `082` são relatórios ONI ou sôbre OANI (a `082` traz dois relatos do mesmo autor, e a `083`, em `casos/croquis/`, é um croqui sem texto, ligado por inferência à ficha CI-061; as pastas `074` a `082` são casos "sem número", com código `SN-` mais o número do formulário ou, se não houver, o do nome original da pasta) (a pasta 010 traz as versões manuscritas dos relatórios CI-001 e CI-002). A `casos/040` é o ofício com as declarações da ficha CI-039 e a `casos/041` são os desenhos da ficha CI-040. Os croquis (fotografias de cartões sem texto) ficam em `casos/croquis/`, com o nome `Croqui da ficha CI-0NN – cidade`, ligados à ficha pelo número e pelo desenho (relação "provável"); o `083` ainda não tem ficha identificada. As pastas padronizadas têm a lista `ocorrencias` (campos em `PADRAO.md`, seção 6) e relações com o Boletim nº 2, com as pastas de mesmo número, com as reportagens e com as gravações. Falta o usuário conferir o formato antes de seguir com os outros. As fichas CI-001 a CI-070 do Boletim nº 2 também estão resumidas nos compilados `casos/001` e `casos/003`.
2. **Áudios** (2 MP3): transcritos com `faster-whisper` (modelo small, português), que roda no computador. Os textos têm erros de nomes e lugares e **não foram conferidos ouvindo**. O programa não separa quem fala. A 093 está quase toda em silêncio ou em volume baixíssimo; vale ouvi-la e dizer em que minuto há fala.
3. **Pastas com mais de um original** (`identidade_visual/` com PDF e PNG): o padrão permite, e os dois `.md` usam o nome do original principal.
4. **Lugares e coordenadas (no banco, não nos arquivos do acervo):** a tabela **`local`** é a única com latitude e longitude (cidades, bairros, ruas, pontos e estados; um bairro ou ponto aponta para o seu município). Casos, fichas do Boletim, reportagens e depoimentos apontam para ela por `local_id`; os lugares que cada documento cita (carta, ofícios, credencial, Boletim, gravações), com o papel e as páginas, ficam em `documento_local`. Não existe mais a tabela `municipio`. As coordenadas vêm do OpenStreetMap (Nominatim), por `banco/geocodificar.py` (cidades e estados, gravado em `banco/municipios.csv`) e `banco/geocodificar_pontos.py` (o lugar citado no caso, em `banco/pontos.csv`); só se aceita um ponto no mesmo município, a menos de 40 km do centro e com o nome do lugar citado. Os 112 lugares da tabela `local` têm coordenada, e todos os 86 casos apontam para um deles: 5 no ponto citado (Catedral de Petrolina, Estação Ferroviária de Guaratinguetá, Cemitério de Serra dos Aimorés e as igrejas de Bauru e de São Paulo), 3 em ponto aproximado (aeroportos de Jales e de Congonhas e Represa do Funil), 2 em rua, 7 em bairro ou localidade e 68 no centro da cidade. A CI-040 (Fazenda Jaraguá, MG, sem município no Boletim) aponta para o **estado** de Minas Gerais, marcado como tal (1 caso). **Itens sem `local`, por falta de resultado confiável:** 27 das 77 reportagens (14 matérias do catálogo 085, como Serra Dourada, Areial, Braz de Pina, Ituaçu, Jardim São Vítor, São Borja e "vários", e 13 recortes dentro de PDFs de casos, que não dizem o município), a ficha CI-040 do Boletim e a ocorrência da pasta 041, ambas de Fazenda Jaraguá, e 5 lugares citados em documentos (França, Paris, Urubupunga duas vezes e Fazenda Jaraguá). Todas as 8 gravações têm local. Para recriar: carregar.py, geocodificar.py, geocodificar_pontos.py e carregar.py de novo. Nos arquivos do acervo, `lat` e `lon` só estão preenchidos nas duas gravações.
5. **Ligações entre casos, reportagens e áudios (padrão 2.2):** reportagens e áudios **não viram casos**; cada um é registro do fato que relata, e as ligações ficam nos dois lados (o caso aponta `M-nnn` ou `D-nnn`, e a matéria ou o depoimento aponta `casos/NNN`, `O-nnn`). Hoje: 13 das 64 matérias têm ligação (Ibiúna, Niterói, Lins, Osasco e Palhoça/SN-0007); as outras 51 têm `relacoes: []`, isto é, nenhum caso ou depoimento encontrado no acervo (Pavuna, Goiás, Saramenha, Três Rios etc.). Dos 8 depoimentos, só 2 grupos ligam a casos (Ibiúna à CI-038 e o comandante à CI-042); Aracariguama (1967 e um relato antigo) e Osasco (março de 1969) não têm caso. A busca foi por município, data e nomes; outras ligações podem ter passado. **Decisão pendente:** o depoimento D-003 da fita 092 (pessoa queimada em Aracariguama) diz só "15 a 18 anos atrás"; foi registrado o ano 1951, explicado em `data_obs`.
6. **Qualidade das transcrições:** foram feitas por leitura visual das imagens. Páginas com letras apagadas foram completadas pelo contexto e estão marcadas na transcrição. Uma variação de grafia isolada pode ter passado despercebida.

## Ordem sugerida para o resto

1. Conferir o formato das pastas já padronizadas de `casos/` e de `casos/croquis/` e conferir a ligação do croqui `casos/croquis/083` com a ficha CI-061 (provável, por inferência; ver o resumo dele).
2. Banco SQLite: feito em `banco/` (93 documentos, 86 casos, 142 registros de caso por documento, 68 fichas do Boletim, 120 croquis e desenhos, 77 reportagens, 8 depoimentos, 252 ligações entre itens, 218 buscas sem resultado, 434 pessoas, o texto de todas as transcrições (em `documento.transcricao`) e 2.227 respostas de formulário). Cada ligação aparece uma vez só; a ligação caso ↔ ficha do Boletim sai da view `caso_boletim` (67 pares, 63 casos). Ficam fora da tabela `caso` 12 ocorrências sem código de ficha (por exemplo, Agudos 1970, as versões da pasta 010 de Bauru e as notícias da pasta 015); elas estão em `caso_documento` com `caso` vazio.
3. Conferir à mão os pontos que o OpenStreetMap não achou (Lagoa do Chicão, Sanatório Clemente Ferreira, Represa do Funil e outros) e o CI-040, se quiser mais precisão no mapa.

## Referência: estrutura do SIOANI e da CIOANI

Resumo da estrutura do sistema, para ler os boletins, fichas e casos. Veio de um guia explicativo (`Guia_Estrutura_SIOANI_CIOANI.pdf`, 9 páginas, de agosto de 2026, feito a partir do Boletim nº 1 e do organograma da CIOANI; **não é documento oficial** e foi removido depois de passar para cá). As partes marcadas com **[Boletim nº 1]** foram conferidas com a transcrição da pasta `boletins/005` (seções I a VI, pp. 10–14 do guia); as marcadas com **[organograma]** foram conferidas com o PDF do organograma (`organogramas/090`, já padronizado).

**O sistema:** SIOANI é o sistema de recursos de pessoal e material para investigar e pesquisar o fenômeno OANI, organizado a partir da IV Zona Aérea da FAB em 1969. A CIOANI é a central que dirige, orienta e coordena o sistema. OANI é a denominação da época para Objeto Aéreo Não Identificado.

**Fluxo em uma frase:** receber um relato, verificar a relevância, investigar pessoas e locais, coletar material, comunicar e transportar rápido, encaminhar análises e consolidar uma apreciação central.

### Siglas

| Sigla | Significado | Papel |
|---|---|---|
| SIOANI | Sistema de Investigação de Objetos Aéreos Não Identificados | Sistema completo |
| CIOANI | Central de Investigação de Objetos Aéreos Não Identificados | Direção e coordenação central |
| ZIOANI | Zona de Investigação de OANI | Área geográfica de coordenação |
| NIOANI | Núcleo de Investigação de OANI | Execução de observações, investigação e coleta |
| LIOANI | Laboratório de Pesquisas e Análises de OANI | Análise de materiais |
| TIOANI | Transportes do SIOANI | Transporte de pessoal e material |
| RIOANI | Rede de Comunicações do SIOANI | Comunicações entre os integrantes |
| XOANI | Pessoa que diz ter tido contato direto ou indireto com OANI | Testemunha ou observador |
| VIOANI | Vigilante de OANI | Observa e comunica ocorrências |
| IPOANI | Investigador-pesquisador de OANI (cultura universitária) | Participa direto dos trabalhos da CIOANI |
| PIOANI e IOANI | Pesquisador e investigador, segundo o organograma | Nível entre o NIOANI e a investigação individual |

**Nomenclatura que varia:** o Boletim nº 1 (março de 1969) define XOANI, VIOANI e IPOANI. O organograma mostra a cadeia CIOANI → ZIOANI → NIOANI → PIOANI → IOANI, e documentos posteriores usam PIOANI e IOANI. O guia recomenda tratar isso como variação ou evolução de nomes, sem supor que IPOANI, PIOANI e IOANI sejam a mesma coisa. No Boletim nº 2 os códigos dos NIOANI também mudaram em relação ao nº 1 (ver o resumo do Boletim nº 2).

### CIOANI: sete áreas [Boletim nº 1]

| Área | Função |
|---|---|
| Chefia | Dirige, orienta e coordena todo o SIOANI |
| Secretaria | Expediente, correspondência e instalações da CIOANI |
| Relações | Intercâmbio de informações sobre OANI |
| Cadastro e Biblioteca | Fichários de pessoas, instituições, locais e ocorrências; biblioteca e arquivos de fitas |
| Estudo e Planejamento | Estuda as investigações, apresenta conclusões, orienta investigações e encaminha materiais para análise |
| Investigação e Pesquisa | Executa a coleta de informes sobre OANI |
| Apoio Logístico | Atende necessidades de pessoal e material e administra os recursos |

### Estrutura territorial [Boletim nº 1]

- **ZIOANI:** área geográfica que contém os NIOANI. Confunde-se com a Zona Aérea, por isso há **seis ZIOANI (1 a 6)**. Não tem autonomia administrativa; tem um coordenador geral designado pela chefia da CIOANI.
- **NIOANI:** órgão executor de observações, investigações e coleta de materiais. Pode ser exercido por pessoas, corporações, órgãos, instituições ou organizações integradas ao sistema. Cada um tem um chefe designado pela CIOANI e mantém ligação bilateral com o coordenador da ZIOANI.
- **Organograma, esquema da p. 1:** CIOANI no topo, com *relações* e *secretaria* ao lado, e cinco caixas abaixo: *apoio logístico* (com TIOANI e RIOANI), *cadastro e biblioteca*, *ZIOANI* (com NIOANI), *estudo* e *pesquisa* (com LIOANI).
- **Organograma, esquema da p. 2:** CIOANI → ZIOANI → NIOANI → PIOANI, com cinco IOANI ligados ao PIOANI.

### Apoio [Boletim nº 1]

- **LIOANI:** laboratórios designados pela CIOANI para pesquisas e análises de materiais de ocorrências.
- **TIOANI:** transporte de pessoas e material, em princípio por órgãos oficiais civis ou militares, a pedido da CIOANI, do coordenador da ZIOANI ou do chefe do NIOANI. Sem transporte oficial, admite-se o comercial ou particular oferecido.
- **RIOANI, ordem preferencial dos meios:** 1 rede de comunicações da FAB; 2 demais Forças Armadas; 3 forças policiais; 4 rádio-amadores; 5 outros meios. A CIOANI mantém um procedimento padrão de comunicações, conhecido por todo o sistema.

### Pessoal [Boletim nº 1]

Todo o pessoal é **credenciado pela CIOANI**, após requisitos profissionais, morais e culturais e prova de habilitação feita pela CIOANI. Militares e civis exercem a função sem prejuízo das tarefas nas suas organizações e sem remuneração especial. Códigos: XOANI com número dado pela CIOANI em ordem cronológica do fenômeno; VIOANI e IPOANI com duas iniciais da pessoa.

### Como uma ocorrência percorria o sistema (interpretação do guia)

1. Chegava por testemunhas, vigilantes, núcleos, pesquisadores, investigadores ou outras fontes.
2. A estrutura avaliava se merecia investigação mais aprofundada.
3. NIOANI e pessoal credenciado faziam entrevistas, observações e coleta de materiais.
4. TIOANI e RIOANI davam apoio de transporte e comunicação, para encurtar o tempo entre o evento e a investigação.
5. Materiais podiam ir aos LIOANI; Estudo e Planejamento consolidava as conclusões.
6. A CIOANI mantinha o controle das conclusões e da divulgação.

O guia lista como fontes o Boletim SIOANI nº 1 (Arquivo Nacional, BR DFANBSB ARX.0.0.58), o organograma CIOANI, o fundo do Arquivo Nacional sobre objetos voadores não identificados, a revista *Ideias em Destaque* nº 30 (INCAER, 2009) e documentação posterior do CENDOC. Essas fontes externas não foram conferidas aqui.

