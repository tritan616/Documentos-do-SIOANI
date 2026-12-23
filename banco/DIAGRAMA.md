# Diagrama do banco (sioani.db)

15 tabelas e 6 views. Gerado por `banco/carregar.py` a partir do esquema `banco/schema.sql`. Cada linha do diagrama diz "um de cima tem vários de baixo". `PK` é a chave da tabela e `FK` aponta para outra tabela.

## Desenho

```mermaid
erDiagram
    documento {
        text id PK "pasta, ex.: 003"
        text tipo_documento
        text titulo
        text data_documento
        text palavras_chave
        text datas_adicionais
        text visao_geral
        text conteudo "seção 3 do resumo"
        text transcricao "texto transcrito inteiro"
        text link_original
    }
    local {
        int id PK
        text nome
        text uf
        text tipo "municipio, bairro, rua, ponto, estado"
        int municipio_id FK "dentro de outro local"
        real lat
        real lon
        text geo_precisao
    }
    documento_local {
        int id PK
        text documento_id FK
        text nome_citado
        text papel
        int local_id FK
    }
    caso {
        text codigo PK "CI-042, SN-0005"
        text numero_romano
        text data
        text hora
        int local_id FK
        int fonte_id FK "ocorrência que vale"
    }
    caso_documento {
        int id PK
        text documento_id FK
        text ref "O-021"
        text caso FK
        text municipio
        text sintese
        text desenho
        int local_id FK
        int croqui_no_pdf "1 no PDF, 0 em pasta à parte"
        text croqui_grau
    }
    resposta {
        int id PK
        int caso_documento_id FK
        int pagina
        text rotulo "a pergunta"
        text valor "a resposta"
        text escrita
    }
    boletim {
        int id PK
        text ficha "CI-042"
        text numero_romano
        text municipio
        text data
        text sintese
        int local_id FK
    }
    reportagem {
        int id PK
        text documento_id FK
        text ref "M-018"
        text jornal
        text titulo
        text data
        text episodios
        int local_id FK
    }
    gravacao {
        int id PK
        text documento_id FK
        text ref "D-007"
        text inicio
        text fim
        text sintese
        text texto "o relato transcrito"
        text link_audio
        int local_id FK
    }
    ligacao {
        int id PK
        text de_tipo "caso_documento, reportagem, gravacao, boletim"
        int de_id
        text para_tipo "os mesmos, ou documento"
        int para_id
        text para_documento FK
        text grau "firme, provavel, possivel, indicio_fraco"
        text nota
        text grau_inverso
        text nota_inversa
    }
    busca_sem_resultado {
        int id PK
        text de_tipo
        int de_id
        text tipo "o que se procurou"
        text onde
        text nota
    }
    pessoa {
        int id PK
        text nome
        text papel
        text documento_id FK
        int caso_documento_id FK
        int reportagem_id FK
        int gravacao_id FK
    }
    organizacao {
        int id PK
        text documento_id FK
        text sigla
        text nome
    }
    data_evento {
        int id PK
        text documento_id FK
        text data
        text evento
    }
    dado_quantitativo {
        int id PK
        text documento_id FK
        text item
        text valor
    }

    documento ||--o{ caso_documento : "ocorrências"
    documento ||--o{ reportagem : "matérias (085)"
    documento ||--o{ gravacao : "depoimentos (092, 093)"
    documento ||--o{ documento_local : "lugares citados"
    documento ||--o{ pessoa : ""
    documento ||--o{ organizacao : ""
    documento ||--o{ data_evento : ""
    documento ||--o{ dado_quantitativo : ""
    documento ||--o{ ligacao : "destino: documento inteiro"

    caso ||--o{ caso_documento : "o que cada documento diz"
    caso_documento ||--o| caso : "fonte_id"
    caso_documento ||--o{ resposta : "formulário"
    caso_documento ||--o{ pessoa : "observadores"
    reportagem ||--o{ pessoa : ""
    gravacao ||--o{ pessoa : "depoentes"

    local ||--o{ caso : ""
    local ||--o{ caso_documento : ""
    local ||--o{ boletim : ""
    local ||--o{ reportagem : ""
    local ||--o{ gravacao : ""
    local ||--o{ documento_local : ""
    local ||--o{ local : "bairro, rua ou ponto no município"

    caso_documento }o--o{ ligacao : "origem ou destino"
    reportagem }o--o{ ligacao : "origem ou destino"
    gravacao }o--o{ ligacao : "origem ou destino"
    boletim }o--o{ ligacao : "só destino"
    caso_documento }o--o{ busca_sem_resultado : ""
    reportagem }o--o{ busca_sem_resultado : ""
    gravacao }o--o{ busca_sem_resultado : ""
```

Só `ligacao` e `busca_sem_resultado` não têm chave estrangeira simples para o item: guardam o tipo (`de_tipo`, `para_tipo`) e o `id`, e um gatilho confere que o item existe.

## Para que serve cada tabela

| Tabela | Linhas | O que guarda |
|---|---|---|
| `documento` | 93 | Uma por pasta do acervo: cabeçalho do resumo (palavras-chave e datas adicionais em texto separado por "; "), seções 2, 3, 9, 10 e 11, o texto transcrito inteiro (`transcricao`) e os links para os três arquivos. Os dois áudios (092 e 093) também são linhas daqui |
| `local` | 112 | Lugares com latitude e longitude: cidade, bairro, rua, ponto ou estado. É a única tabela com coordenada |
| `documento_local` | 125 | Os lugares que cada documento cita, com o papel e as páginas |
| `caso` | 86 | O fato, um por código (CI-xxx ou SN-xxxx): data, hora, número romano, lugar (`local_id`) e qual ocorrência é a fonte (`fonte_id`) |
| `caso_documento` | 142 | O que cada documento diz de um caso (uma ocorrência, `O-nnn`): município, síntese, desenho, tripulantes etc., e o croqui (120 têm). Doze ainda não têm caso, por falta de código |
| `resposta` | 2.227 | As respostas do formulário "Relatório sôbre OANI", de 41 relatórios: a pergunta, a resposta e como foi escrita |
| `boletim` | 68 | As fichas do Boletim nº 2 (pasta 006) |
| `reportagem` | 77 | As matérias de jornal (catálogo 085 e recortes dentro dos PDFs), com os episódios em texto |
| `gravacao` | 8 | Os depoimentos dos áudios (um por relato), com início, fim, link do áudio e o texto transcrito de cada um (`texto`) |
| `ligacao` | 252 | Cada ligação entre dois itens (caso, reportagem, gravação, ficha do Boletim ou documento inteiro), uma vez só, com grau e nota |
| `busca_sem_resultado` | 218 | Onde se procurou e não se achou ("sem correspondência") |
| `pessoa` | 434 | Observadores, depoentes e pessoas citadas, ligados ao item em que aparecem |
| `organizacao`, `data_evento`, `dado_quantitativo` | 85, 312, 584 | As seções 4, 7 e 8 dos resumos |

## Views

| View | Para que serve |
|---|---|
| `caso_completo` | O caso com o texto do documento fonte e a coordenada |
| `caso_boletim` | Cada caso com a ficha do Boletim (63 dos 86 casos) |
| `caso_gravacao` | Cada caso com os depoimentos ligados a ele |
| `painel` | Uma linha por caso: está no Boletim, tem croqui, áudio, reportagem |
| `mapa` | Casos, reportagens, gravações e fichas com a coordenada, para o mapa |
| `outro` | Documentos que não são caso, Boletim, catálogo ou gravação |

## Como um caso se liga ao resto

```
caso (CI-042)
 ├─ local ................. onde fica, com lat/lon
 ├─ caso_documento (003 O-021, pp. 33-34) .. o texto e o croqui
 │    ├─ resposta ......... pergunta e resposta do formulário
 │    ├─ pessoa ........... observador
 │    └─ ligacao .......... → boletim (ficha CI-042)
 │                          → gravacao (092 D-005, D-006, D-007; 093 D-001)
 │                          → reportagem (matéria M-nnn)
 │                          → outro caso_documento
 └─ busca_sem_resultado ... onde se procurou e não se achou
```
