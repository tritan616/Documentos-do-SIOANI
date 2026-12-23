# Padrão de transcrição e resumo — Acervo SIOANI

Versão do padrão: **2.2** (2026-12-23; a 2.2 acrescentou `relacoes` nas matérias e a lista `depoimentos` nas gravações). Todos os arquivos seguem exatamente este esquema, porque serão carregados em um banco de dados e alimentarão um mapa interativo. A fonte de verdade do esquema é [ferramentas/padrao_sioani.py](ferramentas/padrao_sioani.py), e o validador é [ferramentas/validar_padrao.py](ferramentas/validar_padrao.py).

Para conferir pastas: `python -I ferramentas/validar_padrao.py` (na raiz do acervo). Uma pasta só está pronta quando o validador diz `OK`.

## 1. Regra das pastas

Cada pasta de documento tem **apenas três arquivos**, e **todos os dados ficam dentro do resumo ou da transcrição** (não há CSV nem outras tabelas separadas):

| Arquivo | Conteúdo |
|---|---|
| `<nome do original>.<ext>` | O original (PDF, MP3, PNG...), sem alteração. Pode haver mais de um original na mesma pasta; os dois arquivos `.md` usam o nome do original principal. |
| `<nome do original>_transcricao.md` | Transcrição fiel, página a página, lida na imagem do PDF. |
| `<nome do original>_resumo.md` | Resumo padronizado. |

- Arquivos antigos (OCR em `.txt`, resumos de IA anteriores) são apagados da pasta quando a transcrição e o resumo novos estão prontos e validados. Antes disso, nada é apagado.
- Documentos que são a mesma coisa em duas digitalizações recebem `versao_alternativa_de` e `contar_no_mapa: false` na cópia que não deve entrar em estatísticas e mapa.

## 2. Cabeçalho YAML

As chaves abaixo são **sempre as mesmas, na mesma ordem, e todas obrigatórias** (use `null` ou lista vazia quando não se aplicar). O `_transcricao.md` tem só o bloco A, igual ao do resumo. O `_resumo.md` tem os blocos A e B.

**Bloco A (nos dois arquivos)**

| Chave | Tipo | Valores |
|---|---|---|
| `padrao_versao` | texto | `"2.2"` |
| `id` | texto | número da pasta, ex.: `"005"` |
| `tipo_documento` | texto | `boletim`, `caso`, `carta`, `oficio`, `credencial`, `ficha_formulario`, `organograma`, `relacao_informantes`, `catalogo_reportagens`, `gravacao`, `identidade_visual` |
| `titulo` | texto | |
| `numero_documento` | lista de inteiros | `[1]`; `[]` se não houver |
| `data_documento` | texto | `AAAA`, `AAAA-MM` ou `AAAA-MM-DD` |
| `data_precisao` | texto | `ano`, `mes`, `dia` |
| `datas_adicionais` | lista de textos | mesmas formas de data |
| `orgao_emissor` | texto | |
| `local_emissao` | texto ou `null` | |
| `arquivo_original` | texto | nome exato do arquivo original da pasta (PDF, MP3, PNG...) |
| `formato_original` | texto | `pdf`, `mp3`, `png`, `jpg`, `tif`, `wav` |
| `paginas` | inteiro ou `null` | `null` para áudio e imagem sem páginas |
| `idioma` | texto | `pt-BR` |
| `fonte_digitalizacao` | texto ou `null` | |
| `qualidade_documento` | texto ou `null` | |
| `anotacoes_manuscritas` | texto ou `null` | |
| `duplicata_de` | lista de ids | cópia idêntica |
| `versao_alternativa_de` | lista de ids | mesma obra, outra digitalização ou edição |
| `contar_no_mapa` | `true` / `false` | |
| `arquivos_auxiliares` | lista de textos | caminhos relativos |
| `transcricao_status` | texto | `completa`, `parcial`, `pendente` |
| `transcricao_metodo` | texto | |
| `transcricao_data` | texto | `AAAA-MM-DD` |

**Bloco B (só no resumo)**

| Chave | Tipo |
|---|---|
| `resumo_data` | texto `AAAA-MM-DD` |
| `palavras_chave` | lista de textos |
| `materias` | lista de matérias (uma por reportagem, carta, nota etc.); **vazia `[]`** nos documentos que não são coleção de matérias. Cada item tem sempre estas chaves, nesta ordem: `id` (`M-001`...), `paginas` (lista), `tipo`, `relata_avistamento` (`sim` = relato de testemunha/avistamento; `citado` = cita casos de terceiros, antigos ou do exterior, ou sintetiza; `explicacao` = explica como balão, fraude ou boato; `nao` = crônica de ficção, nota, carta de opinião ou outro assunto), `jornal`, `data` (`AAAA-MM-DD` ou `null`), `data_obs` (como a data foi lida: carimbo, manuscrita, leitura provável...), `titulo`, `jornalista`, `local`, `uf`, `seres_tripulantes`, `pessoas` (lista de `{nome, papel, cargo}`), `episodios` (lista), `resumo`, `paginas_repetidas` (lista), `relacoes` (lista de `{tipo, documento, ref, grau, nota}`, como nas ocorrências; **vazia `[]`** quando não se achou ligação com caso, ficha ou depoimento do acervo), `transcricao` (`completa` ou `parcial`) |
| `ocorrencias` | lista de ocorrências (uma por caso ou ficha de ocorrência); **vazia `[]`** nos demais documentos. Cada item tem sempre estas chaves, nesta ordem: `id` (`O-001`...), `paginas` (lista), `numero_romano`, `codigo_ci` (`CI-nnn`), `municipio`, `uf`, `local`, `data` (`AAAA`, `AAAA-MM` ou `AAAA-MM-DD`), `data_obs`, `hora` (24 h), `observadores` (lista de `{nome, profissao, escolaridade, possui_tv}`; `possui_tv` é `sim`, `nao` ou nulo), `tipo_local`, `presenca_imediacoes` (lista), `sintese`, `desenho`, `tripulantes` (`sim`, `nao` ou `nao_informado`), `paginas_repetidas`, `relacoes` (lista de `{tipo, documento, ref, grau, nota}`) e `transcricao` (`completa` ou `parcial`) |
| `depoimentos` | lista de depoimentos (um por depoente ou trecho de uma gravação); **vazia `[]`** nos documentos que não são do tipo `gravacao`. Cada item tem sempre estas chaves, nesta ordem: `id` (`D-001`...), `trecho` (início e fim no áudio, `HH:MM:SS a HH:MM:SS`), `depoentes` (lista de nomes), `municipio`, `uf`, `local`, `data` (`AAAA`, `AAAA-MM` ou `AAAA-MM-DD`), `data_obs` (obrigatório se a data não tem dia), `hora`, `sintese`, `relacoes` (lista de `{tipo, documento, ref, grau, nota}`) e `transcricao` (`completa` ou `parcial`) |
| `organizacoes` | lista de `{sigla, nome, paginas}` |
| `pessoas` | lista de `{nome, cargo, local, paginas}` |
| `locais_mencionados` | lista de `{nome, uf, pais, papel, paginas, lat, lon}` |

`lat` e `lon` ficam `null` até a etapa de geocodificação. Nenhuma coordenada é inventada. Quando preenchidos, são o **centro do município** (OpenStreetMap/Nominatim, só locais com município e estado conhecidos, conferidos com nome, tipo e estado), graus decimais com 4 casas, e o resumo deve dizer isso nas observações (seção 9). `paginas` é sempre uma lista de números de página do PDF.

## 3. Convenções da transcrição

- Uma seção `## Página N` por página do PDF; `(impressa: X)` quando a página tem numeração própria. O validador confere que o número de páginas é igual ao do original. Para áudio, a transcrição usa `## Trecho HH:MM:SS` em vez de páginas.
- Texto fiel ao original, **inclusive a ortografia da época**. Erros de datilografia não são corrigidos.
- Palavras hifenizadas na quebra de linha são reunidas. Parágrafos preservados. Listas e quadros viram listas ou tabelas Markdown.
- Marcações entre colchetes: `[manuscrito: ...]`, `[riscado: "..."]`, `[carimbo: ...]`, `[desenho: ...]` (descrição curta), `[ilegível]`, `[leitura incerta: ...]` e `[nota do transcritor: ...]`.
- O rodapé repetido em todas as páginas ("Acervo de documentos oficiais da Força Aérea Brasileira (SIOANI), convertidos em arquivo digital por Edison Boaventura Jr / GUG – Grupo Ufológico de Guarujá") é omitido.

## 4. Resumo: as 11 seções (títulos, ordem e numeração fixos)

Os títulos são `## N. Título`, sem variações. Se uma seção não se aplica, ela continua no arquivo com a frase indicada.

| Nº | Título | Formato |
|---|---|---|
| 1 | Identificação | Tabela `Campo \| Valor`, **gerada a partir do YAML**, sempre com as mesmas 19 linhas |
| 2 | Visão geral | 1 a 3 parágrafos |
| 3 | Conteúdo por seção | Texto livre, página entre parênteses. **Quando o YAML tem `materias`, esta seção é dividida por jornal (`### Nome do jornal`) e, dentro de cada um, traz um bloco `#### M-nnn · pág. N · data` por reportagem, com data, local, jornalista, seres/tripulantes, resumo, pessoas (com papel e cargo) e casos relatados (o validador confere que cada matéria tem o seu bloco).** Detalhes específicos do tipo de documento (fichas, formulários, organogramas, mapa de páginas) entram como subseções `###` |
| 4 | Organizações, siglas e cargos | Tabela `Sigla \| Nome ou significado \| Páginas`, **gerada do YAML**. Vazio: "Nenhuma identificada." (em documentos com `materias`: só aponta para a seção 3) |
| 5 | Pessoas | Tabela `Nome \| Cargo ou código \| Local \| Páginas`, **gerada do YAML**. Vazio: "Nenhuma identificada." (em documentos com `materias`: só aponta para a seção 3) |
| 6 | Locais mencionados | Tabela `Local \| UF \| País \| Papel no documento \| Páginas`, **gerada do YAML**. Vazio: "Nenhum identificado." (em documentos com `materias`: só aponta para a seção 3) |
| 7 | Datas e eventos | Tabela `Data \| Evento \| Páginas`, em ordem cronológica, datas no formato do YAML. Vazio: "Nenhuma identificada." |
| 8 | Dados quantitativos | Tabela `Item \| Valor \| Páginas`. Vazio: "Não há." Observações curtas podem vir depois da tabela |
| 9 | Observações sobre o documento | Estado físico, manuscritos, trechos incertos, divergências com outras cópias, notas sobre locais relação com outros documentos, em subseção `### Relação com outros documentos` com a tabela Depoimento ou item, Documento relacionado, O que coincide, O que difere, Grau (firme, provável, possível, indício fraco, sem correspondência) (subseções `###`) |
| 10 | Síntese em uma frase | Uma citação (`>`) |
| 11 | Fonte | Uma linha em itálico |

As seções 1, 4, 5 e 6 **não são escritas à mão**: são geradas a partir do YAML, e o validador confere que são idênticas. Para mudar um dado, mude o YAML e gere a tabela de novo.

O resumo só afirma o que está no documento. O que é inferência vem marcado como tal.

## 5. Documentos com várias matérias (coleções de recortes)

Para `catalogo_reportagens` o campo `materias` é obrigatório. Continuações e cópias do mesmo recorte ficam na **mesma** matéria (`paginas` lista todas; `paginas_repetidas` diz quais são cópias). A mesma notícia em outro jornal é outra matéria; o episódio (`EP-nn`, em `episodios`) liga as duas. O `_transcricao.md` identifica cada página com o número da matéria. **Nesses documentos as listas `organizacoes`, `pessoas` e `locais_mencionados` ficam vazias e as seções 4, 5 e 6 só apontam para a seção 3**: pessoas (`nome`, `papel`, `cargo`), local e casos de cada reportagem ficam dentro da própria matéria, e a seção 3 é dividida por jornal.

**Ligações entre casos, reportagens e áudios.** Reportagens e depoimentos de áudio **não viram casos** (não se criam pastas nem ocorrências para êles): cada matéria do catálogo já é o registro do fato que noticia (com data, local, UF e episódio `EP-nn`), e cada depoimento de uma gravação é um item da lista `depoimentos`. As ligações ficam nos dois lados: a ocorrência do caso aponta a matéria (`M-nnn`) ou o depoimento (`D-nnn`) em `relacoes`, e a matéria ou o depoimento aponta o caso (`casos/NNN`, `O-nnn`). Um fato visto em vários documentos é montado no banco juntando os itens ligados, sem contar duas vêzes. A seção 3 do resumo traz, em cada bloco `#### M-nnn` ou `#### D-nnn`, a linha **Relações**.

**Banco de dados.** Nas tabelas `caso_documento`, `reportagem` e `gravacao`, a coluna `transcricao_status` diz só se a transcrição está "completa" ou "parcial"; o texto transcrito está em `documento.transcricao` (e, nos depoimentos, em `gravacao.texto`). O banco SQLite (`banco/sioani.db`) é gerado a partir dos `_resumo.md` e `_transcricao.md` por `banco/carregar.py`, com o esquema `banco/schema.sql`; não se edita o banco à mão. Quando um arquivo do acervo muda, roda-se o carregador de novo. Cada dado mora num lugar só, e as ligações entre tabelas são chaves de verdade (`id` numérico), não texto. Tabelas: `documento` (cabeçalho, com as palavras-chave e as datas adicionais em texto separado por "; ", seções 2, 3, 9, 10 e 11, o texto transcrito inteiro em `transcricao`, com os títulos `## Página N` ou `## Trecho HH:MM:SS`, e links), `local` (a única com latitude e longitude: cidade, bairro, rua, ponto ou estado), `documento_local` (lugares citados em cada documento, com papel e páginas), `caso` (só o que foi decidido por código: data, hora, número romano, `local_id` e `fonte_id`), `caso_documento` (cada ocorrência, com o texto que o documento escreve e o croqui, nas colunas `croqui_*`: `croqui_no_pdf` é 1 para desenho dentro do PDF e 0 para croqui em pasta à parte, e vazio quando não há; é daqui que a view `caso_completo` tira município, síntese e desenho), `resposta` (respostas do formulário "Relatório sôbre OANI": uma linha por item marcado ou escrito à mão, com o caminho da pergunta, o valor e a `escrita`; só nos PDFs com uma ocorrência; as perguntas sem marca e os textos longos ficam em `documento.transcricao`), `boletim` (fichas lidas da transcrição da pasta 006), `reportagem` (com os episódios em texto), `gravacao` (depoimentos; o texto de cada um em `texto`, cortado de `documento.transcricao`, com os minutos inteiros em que começa e termina; os depoentes estão em `pessoa`), `ligacao` (cada ligação uma vez só, com `grau`/`nota` e, se o outro lado também a escreveu, `grau_inverso`/`nota_inversa`; origem e destino são conferidos por gatilho; destino `documento` quando o resumo aponta o documento inteiro, com o trecho em `para_texto`), `busca_sem_resultado` (onde se procurou e não se achou: "sem correspondência"), `pessoa` (ligada ao item onde aparece; nome vazio quando o documento não dá o nome), `organizacao`, `data_evento` (seção 7) e `dado_quantitativo` (seção 8); views `caso_completo`, `caso_boletim` (caso ↔ ficha do Boletim), `caso_gravacao` (cada caso com os depoimentos ligados a ele), `outro`, `painel` e `mapa`. As coordenadas vêm do OpenStreetMap (`banco/geocodificar.py` e `banco/geocodificar_pontos.py`, com os resultados em `banco/municipios.csv` e `banco/pontos.csv`); `local.geo_precisao` diz se a coordenada é o ponto do lugar citado, o bairro, a rua, um ponto aproximado, o centro da cidade ou o centro do estado, e `geo_fonte` de onde saiu. Nenhuma coordenada é inventada: o que o OpenStreetMap não acha com o mesmo nome, no mesmo município, fica no centro da cidade ou do estado. As chaves estrangeiras só valem se a conexão ligar `PRAGMA foreign_keys = ON` (o `schema.sql` já liga).

## 6. Documentos com ocorrências (casos)

Para `tipo_documento: caso` o campo `ocorrencias` é obrigatório. Cada ocorrência é um caso ou ficha de ocorrência, e as listas `organizacoes`, `pessoas` e `locais_mencionados` ficam vazias (os dados estão em cada ocorrência, e as seções 4 a 6 do resumo só trazem o ponteiro). A seção 3 é dividida por município (`### Município`), com um bloco `#### O-nnn · págs. A–B · data` por ocorrência, com ficha, local, data e hora, observadores, imediações, narração, desenho, tripulantes e relações. O rascunho e a ficha datilografada do mesmo caso ficam na mesma ocorrência (`paginas_repetidas` diz quais páginas repetem o texto).

**Relações.** Cada item de `relacoes` liga a ocorrência a outro documento do acervo: `tipo` (`boletim`, `reportagem`, `gravacao`, `caso`, `ficha`, `outro`), `documento`, `ref` (ficha, matéria ou página), `grau` e `nota`. O `grau` diz quanta certeza há de que é o mesmo fato: `firme` (data, hora, lugar e descrição iguais), `provavel`, `possivel`, `indicio_fraco` ou `sem_correspondencia` (use este quando há uma pista, por exemplo a mesma cidade, mas o fato é outro). O número de uma pasta `casos/` igual ao número da ficha CI vale como `provavel` até a pasta ser conferida.

**Divergência entre fontes.** Quando as fontes do mesmo caso divergem (data, hora, município, profissão, TV, descrição do objeto), a ordem é: **1º o Boletim nº 2** (pasta 006, que resume todas as fichas CI), **2º a ficha CI** (a ficha curta de `casos/001` e `casos/003`) e **3º o relatório completo**. O dado gravado segue a fonte de maior ordem; o que a outra fonte diz de diferente fica anotado em `data_obs`, em `sintese`, na relação com o Boletim e na seção 9 do resumo. Toda ocorrência com ficha CI traz a síntese datilografada do Boletim, com a pasta e a página. A decisão é do responsável pelo acervo, porque a letra dos relatórios é de leitura difícil.

**Data e local obrigatórios.** Toda ocorrência tem `data` com pelo menos o ano (`AAAA`; o mês e o dia entram quando a ficha os traz, e o que a ficha dá de diferente vai em `data_obs`) e `municipio` e `uf`. Quando a data não tem o dia, `data_obs` diz por quê (o que a ficha traz, ou qual fonte deu o ano). O validador confere.

**Códigos de caso.** `codigo_ci` é `CI-nnn` (número da ficha ou do relatório). Nas pastas de casos "sem número" (`casos/074` a `082`) usa-se `SN-` mais o número que está escrito no próprio formulário (item 1, "Número"), em quatro dígitos, sem o ano: o "001/69" da pasta 074 vira `SN-0001`. Vale o número do documento, e não o do nome original da pasta. Se o formulário não traz número (caso da pasta 075), usa-se o do nome original da pasta ("Sem numero 002" vira `SN-0002`). O resumo e a transcrição trazem o mesmo código; o nome da pasta e dos arquivos também (`Caso SN-0001 – Serra dos Aimorés`).

**Horas.** As fichas CI escrevem a hora com a letra "p" (por exemplo `6,20p`); `hora` é gravada em 24 h (`06:20`).

