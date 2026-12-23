-- Banco do acervo SIOANI (SQLite). Gerado a partir dos _resumo.md e _transcricao.md (padrão 2.2).
-- Recriar:  python -I banco/carregar.py    (na raiz do acervo)
-- Coordenadas (uma vez, ou quando surgirem lugares novos):  python -I banco/geocodificar.py  e  python -I banco/geocodificar_pontos.py,
--   depois carregar.py de novo.
-- Regra do esquema: cada dado mora num lugar só. A coordenada mora só em LOCAL; o resto aponta para ela (local_id).
PRAGMA foreign_keys = ON;

-- DOCUMENTO: as 93 pastas. Todo o cabeçalho YAML + seções do resumo + links
CREATE TABLE documento (
  id                    TEXT PRIMARY KEY,   -- '055'
  tipo_documento        TEXT NOT NULL,
  titulo                TEXT NOT NULL,
  numero_documento      TEXT,
  data_documento        TEXT,
  data_precisao         TEXT CHECK (data_precisao IN ('ano','mes','dia')),
  datas_adicionais      TEXT,               -- 'a; b'
  orgao_emissor         TEXT,
  local_emissao         TEXT,
  arquivo_original      TEXT NOT NULL,
  formato_original      TEXT,
  paginas               INTEGER,
  idioma                TEXT,
  fonte_digitalizacao   TEXT,
  qualidade_documento   TEXT,
  anotacoes_manuscritas TEXT,
  duplicata_de          TEXT,
  versao_alternativa_de TEXT,
  contar_no_mapa        INTEGER NOT NULL,
  arquivos_auxiliares   TEXT,
  transcricao_status    TEXT,
  transcricao_metodo    TEXT,
  transcricao_data      TEXT,
  resumo_data           TEXT,
  padrao_versao         TEXT,
  palavras_chave        TEXT,               -- 'a; b; c'
  visao_geral           TEXT,               -- seção 2 do resumo
  conteudo              TEXT,               -- seção 3 do resumo (Conteúdo por seção)
  transcricao           TEXT,               -- o texto transcrito inteiro, com os títulos '## Página N' (ou '## Trecho HH:MM:SS' nos áudios)
  observacoes           TEXT,               -- seção 9
  sintese               TEXT,               -- seção 10
  fonte                 TEXT,               -- seção 11
  pasta                 TEXT NOT NULL,      -- links (caminhos relativos à raiz do acervo)
  link_original         TEXT NOT NULL,
  link_resumo           TEXT NOT NULL,
  link_transcricao      TEXT NOT NULL
);

-- LOCAL: município, bairro, rua, ponto ou estado. É a ÚNICA tabela com latitude e longitude.
CREATE TABLE local (
  id            INTEGER PRIMARY KEY,
  nome          TEXT NOT NULL,
  uf            TEXT,
  pais          TEXT NOT NULL DEFAULT 'Brasil',
  tipo          TEXT NOT NULL CHECK (tipo IN ('municipio','bairro','rua','ponto','aproximado','estado','exterior')),
  municipio_id  INTEGER REFERENCES local(id),      -- bairro, rua ou ponto: o município onde fica
  lat REAL CHECK (lat BETWEEN -90 AND 90),
  lon REAL CHECK (lon BETWEEN -180 AND 180),
  geo_precisao  TEXT,
  geo_fonte     TEXT,
  geo_data      TEXT,
  nota          TEXT,
  CHECK ((lat IS NULL) = (lon IS NULL))
);
CREATE UNIQUE INDEX ux_local ON local(nome, COALESCE(uf,''), pais, tipo, COALESCE(municipio_id,0));

-- DOCUMENTO_LOCAL: os lugares que cada documento cita, com o papel e as páginas
CREATE TABLE documento_local (
  id            INTEGER PRIMARY KEY,
  documento_id  TEXT NOT NULL REFERENCES documento(id),
  nome_citado   TEXT NOT NULL,
  uf            TEXT,
  pais          TEXT,
  papel         TEXT,
  paginas       TEXT,
  local_id      INTEGER REFERENCES local(id)
);

-- CASO_DOCUMENTO: o que cada PDF diz do caso (uma linha por ocorrência do YAML). É onde mora o texto do caso.
CREATE TABLE caso_documento (
  id                  INTEGER PRIMARY KEY,
  documento_id        TEXT NOT NULL REFERENCES documento(id),
  ref                 TEXT NOT NULL,
  caso                TEXT REFERENCES caso(codigo) DEFERRABLE INITIALLY DEFERRED,
  tipo                TEXT NOT NULL CHECK (tipo IN ('relatorio','ficha_compilado','croqui','outro')),
  paginas             TEXT,
  numero_romano       TEXT,
  codigo_ci           TEXT,
  municipio           TEXT,                 -- como o documento escreve (Baurú, Piraçununga...)
  uf                  TEXT,
  local_id            INTEGER REFERENCES local(id),
  local               TEXT,
  data                TEXT,
  data_obs            TEXT,
  hora                TEXT,
  tipo_local          TEXT,
  presenca_imediacoes TEXT,
  sintese             TEXT,
  desenho             TEXT,
  tripulantes         TEXT,
  paginas_repetidas   TEXT,
  transcricao_status  TEXT,                 -- completa, parcial...
  data_preenchimento  TEXT,
  relator             TEXT,
  intervalo_declarado TEXT,
  ancora              TEXT,
  link_resumo         TEXT,
  link_pdf            TEXT,
  -- croqui (desenho) desta ocorrência; vazio quando não há. O texto do desenho está em 'desenho'
  croqui_no_pdf       INTEGER CHECK (croqui_no_pdf IN (0,1)),   -- 1 = desenho dentro do próprio PDF; 0 = croqui em pasta à parte (casos/croquis)
  croqui_paginas      TEXT,
  croqui_grau         TEXT CHECK (croqui_grau IN ('firme','provavel','possivel','indicio_fraco')),
  croqui_nota         TEXT,
  croqui_link         TEXT,
  UNIQUE (documento_id, ref)
);

-- CASO: o fato, um por código. Só o que foi decidido (Boletim > ficha > relatório); o texto fica em caso_documento (fonte_id).
CREATE TABLE caso (
  codigo         TEXT PRIMARY KEY,
  numero_romano  TEXT,
  data           TEXT NOT NULL,
  data_precisao  TEXT CHECK (data_precisao IN ('ano','mes','dia')),
  data_obs       TEXT,
  hora           TEXT,
  local_id       INTEGER NOT NULL REFERENCES local(id),      -- onde fica o caso, com lat e lon
  fonte_id       INTEGER NOT NULL REFERENCES caso_documento(id) DEFERRABLE INITIALLY DEFERRED,
  contar_no_mapa INTEGER NOT NULL DEFAULT 1 CHECK (contar_no_mapa IN (0,1))
);

-- BOLETIM: as fichas do Boletim nº 2 (itens 1 a 9)
CREATE TABLE boletim (
  id                INTEGER PRIMARY KEY,
  ficha             TEXT NOT NULL UNIQUE,
  numero_romano     TEXT,
  pagina            INTEGER,
  escolaridade      TEXT,
  profissao         TEXT,
  possui_tv         TEXT,
  municipio_estado  TEXT,
  municipio         TEXT,
  uf                TEXT,
  local_id          INTEGER REFERENCES local(id),
  horario_texto     TEXT,
  hora              TEXT,
  data              TEXT,
  tipo_local        TEXT,
  imediacoes        TEXT,
  sintese           TEXT,
  desenho           TEXT,
  ancora            TEXT,
  link_transcricao  TEXT,
  link_pdf          TEXT
);

-- REPORTAGEM: matérias do NSISA (085) e recortes dentro dos PDFs de casos
CREATE TABLE reportagem (
  id                 INTEGER PRIMARY KEY,
  documento_id       TEXT NOT NULL REFERENCES documento(id),
  ref                TEXT NOT NULL,
  paginas            TEXT,
  tipo               TEXT,
  relata_avistamento TEXT,
  jornal             TEXT,
  data               TEXT,
  data_obs           TEXT,
  titulo             TEXT,
  jornalista         TEXT,
  local              TEXT,
  municipio          TEXT,
  uf                 TEXT,
  local_id           INTEGER REFERENCES local(id),
  seres_tripulantes  TEXT,
  episodios          TEXT,              -- 'EP-01; EP-02'
  resumo             TEXT,
  paginas_repetidas  TEXT,
  transcricao_status TEXT,              -- completa, parcial...
  ancora             TEXT,
  link_resumo        TEXT,
  link_pdf           TEXT,
  UNIQUE (documento_id, ref)
);

-- GRAVACAO: um registro por gravacao (os depoentes estão em pessoa)
CREATE TABLE gravacao (
  id               INTEGER PRIMARY KEY,
  documento_id     TEXT NOT NULL REFERENCES documento(id),
  ref              TEXT NOT NULL,
  trecho           TEXT,
  inicio           TEXT,
  fim              TEXT,
  municipio        TEXT,
  uf               TEXT,
  local_id         INTEGER REFERENCES local(id),
  local            TEXT,
  data             TEXT,
  data_obs         TEXT,
  hora             TEXT,
  sintese          TEXT,
  transcricao_status TEXT,                -- completa, parcial
  texto            TEXT,                  -- o que se diz neste relato, cortado de documento.transcricao (inclui os minutos inteiros em que começa e termina)
  ancora           TEXT,
  link_resumo      TEXT,
  link_transcricao TEXT,
  link_audio       TEXT,
  UNIQUE (documento_id, ref)
);

-- LIGACAO: cada ligação UMA vez só (a nota escrita do outro lado vai em nota_inversa). Origem e destino são chaves de verdade
-- (o banco confere por gatilho). Ligações com o Boletim também ficam aqui; a view caso_boletim as resume por caso.
CREATE TABLE ligacao (
  id             INTEGER PRIMARY KEY,
  de_tipo        TEXT NOT NULL CHECK (de_tipo IN ('caso_documento','reportagem','gravacao','boletim')),
  de_id          INTEGER NOT NULL,
  para_tipo      TEXT NOT NULL CHECK (para_tipo IN ('caso_documento','reportagem','gravacao','boletim','documento')),
  para_id        INTEGER,                                        -- vazio quando para_tipo = 'documento'
  para_documento TEXT REFERENCES documento(id),                  -- só quando o destino é um documento inteiro
  para_texto     TEXT,                                           -- o trecho apontado, como o resumo escreve (quando o destino é um documento inteiro)
  grau           TEXT NOT NULL CHECK (grau IN ('firme','provavel','possivel','indicio_fraco')),
  nota           TEXT,
  grau_inverso   TEXT CHECK (grau_inverso IN ('firme','provavel','possivel','indicio_fraco')),
  nota_inversa   TEXT,
  origem         TEXT,                                           -- de onde veio: 'documento/ref' que escreveu a ligação
  CHECK ((para_tipo = 'documento') = (para_documento IS NOT NULL)),
  CHECK ((para_tipo = 'documento') = (para_id IS NULL))
);

-- BUSCA_SEM_RESULTADO: onde se procurou e não se achou ("sem correspondência")
CREATE TABLE busca_sem_resultado (
  id         INTEGER PRIMARY KEY,
  de_tipo    TEXT NOT NULL CHECK (de_tipo IN ('caso_documento','reportagem','gravacao','boletim')),
  de_id      INTEGER NOT NULL,
  tipo       TEXT NOT NULL,                   -- o que se procurou: boletim, reportagem, gravacao, caso, ficha, outro
  onde       TEXT,                            -- onde se procurou, como escrito no YAML
  ref        TEXT,
  nota       TEXT
);

-- PESSOA: ligada por chave de verdade ao item onde aparece (nome vazio quando o documento não dá)
CREATE TABLE pessoa (
  id                INTEGER PRIMARY KEY,
  nome              TEXT,
  papel             TEXT,
  profissao         TEXT,
  cargo             TEXT,
  escolaridade      TEXT,
  possui_tv         TEXT,
  local             TEXT,
  paginas           TEXT,
  documento_id      TEXT NOT NULL REFERENCES documento(id),
  caso_documento_id INTEGER REFERENCES caso_documento(id),
  reportagem_id     INTEGER REFERENCES reportagem(id),
  gravacao_id       INTEGER REFERENCES gravacao(id),
  CHECK ((caso_documento_id IS NOT NULL) + (reportagem_id IS NOT NULL) + (gravacao_id IS NOT NULL) <= 1)
);

CREATE TABLE organizacao (
  id INTEGER PRIMARY KEY,
  documento_id TEXT NOT NULL REFERENCES documento(id),
  sigla TEXT, nome TEXT, paginas TEXT
);
CREATE TABLE data_evento (
  id INTEGER PRIMARY KEY,
  documento_id TEXT NOT NULL REFERENCES documento(id),
  data TEXT NOT NULL, evento TEXT NOT NULL, paginas TEXT
);
CREATE TABLE dado_quantitativo (
  id INTEGER PRIMARY KEY,
  documento_id TEXT NOT NULL REFERENCES documento(id),
  item TEXT NOT NULL, valor TEXT NOT NULL, paginas TEXT
);

-- RESPOSTA: respostas dos formulários "Relatório sôbre OANI" (extraídas de documento.transcricao, pelo rótulo do modelo do formulário)
CREATE TABLE resposta (
  id                INTEGER PRIMARY KEY,
  caso_documento_id INTEGER NOT NULL REFERENCES caso_documento(id),
  pagina            INTEGER,                  -- número da página do PDF
  rotulo            TEXT NOT NULL,            -- a pergunta, como está impressa no modelo
  valor             TEXT NOT NULL,            -- a resposta
  escrita           TEXT CHECK (escrita IN ('manuscrito','marcado','marcado_manuscrito','sublinhado'))
);

CREATE INDEX ix_cd_caso      ON caso_documento(caso);
CREATE INDEX ix_cd_local     ON caso_documento(local_id);
CREATE INDEX ix_caso_local   ON caso(local_id);
CREATE INDEX ix_local_mun    ON local(municipio_id);
CREATE INDEX ix_dl_doc       ON documento_local(documento_id);
CREATE INDEX ix_dl_local     ON documento_local(local_id);
CREATE INDEX ix_lig_de       ON ligacao(de_tipo, de_id);
CREATE INDEX ix_lig_para     ON ligacao(para_tipo, para_id);
CREATE INDEX ix_busca_de     ON busca_sem_resultado(de_tipo, de_id);
CREATE INDEX ix_pessoa_nome  ON pessoa(nome);
CREATE INDEX ix_pessoa_cd    ON pessoa(caso_documento_id);
CREATE INDEX ix_pessoa_rep   ON pessoa(reportagem_id);
CREATE INDEX ix_pessoa_grav  ON pessoa(gravacao_id);
CREATE INDEX ix_resp_cd      ON resposta(caso_documento_id);

-- ========== GATILHOS: origem e destino de uma ligação têm de existir ==========
CREATE TRIGGER ligacao_confere BEFORE INSERT ON ligacao
BEGIN
  SELECT RAISE(ABORT, 'ligacao: origem inexistente') WHERE NOT (
       (NEW.de_tipo = 'caso_documento' AND EXISTS (SELECT 1 FROM caso_documento WHERE id = NEW.de_id))
    OR (NEW.de_tipo = 'reportagem'     AND EXISTS (SELECT 1 FROM reportagem     WHERE id = NEW.de_id))
    OR (NEW.de_tipo = 'gravacao'       AND EXISTS (SELECT 1 FROM gravacao       WHERE id = NEW.de_id))
    OR (NEW.de_tipo = 'boletim'        AND EXISTS (SELECT 1 FROM boletim        WHERE id = NEW.de_id)));
  SELECT RAISE(ABORT, 'ligacao: destino inexistente') WHERE NOT (
       (NEW.para_tipo = 'documento'      AND EXISTS (SELECT 1 FROM documento      WHERE id = NEW.para_documento))
    OR (NEW.para_tipo = 'caso_documento' AND EXISTS (SELECT 1 FROM caso_documento WHERE id = NEW.para_id))
    OR (NEW.para_tipo = 'reportagem'     AND EXISTS (SELECT 1 FROM reportagem     WHERE id = NEW.para_id))
    OR (NEW.para_tipo = 'gravacao'       AND EXISTS (SELECT 1 FROM gravacao       WHERE id = NEW.para_id))
    OR (NEW.para_tipo = 'boletim'        AND EXISTS (SELECT 1 FROM boletim        WHERE id = NEW.para_id)));
END;
CREATE TRIGGER busca_confere BEFORE INSERT ON busca_sem_resultado
BEGIN
  SELECT RAISE(ABORT, 'busca_sem_resultado: origem inexistente') WHERE NOT (
       (NEW.de_tipo = 'caso_documento' AND EXISTS (SELECT 1 FROM caso_documento WHERE id = NEW.de_id))
    OR (NEW.de_tipo = 'reportagem'     AND EXISTS (SELECT 1 FROM reportagem     WHERE id = NEW.de_id))
    OR (NEW.de_tipo = 'gravacao'       AND EXISTS (SELECT 1 FROM gravacao       WHERE id = NEW.de_id))
    OR (NEW.de_tipo = 'boletim'        AND EXISTS (SELECT 1 FROM boletim        WHERE id = NEW.de_id)));
END;

-- ========== VIEWS ==========
-- caso com tudo: o decidido (caso) + município/uf do lugar + o texto do documento de onde veio + a coordenada
CREATE VIEW caso_completo AS
SELECT c.codigo, c.numero_romano, d.municipio, d.uf, c.data, c.data_precisao, c.data_obs, c.hora,
       d.local, d.tipo_local, d.presenca_imediacoes, d.sintese, d.desenho, d.tripulantes,
       l.nome AS local_nome, l.tipo AS local_tipo, l.lat, l.lon, l.geo_precisao, l.geo_fonte,
       d.documento_id AS fonte_documento, d.ref AS fonte_ref, c.contar_no_mapa
FROM caso c JOIN caso_documento d ON d.id = c.fonte_id JOIN local l ON l.id = c.local_id;

-- caso ↔ ficha do Boletim, uma linha por par, com a ligação mais forte
CREATE VIEW caso_boletim AS
SELECT d.caso AS caso, b.ficha AS ficha, l.grau, l.nota, l.origem,
       MIN(CASE l.grau WHEN 'firme' THEN 0 WHEN 'provavel' THEN 1 WHEN 'possivel' THEN 2 ELSE 3 END) AS ordem_grau
FROM ligacao l JOIN caso_documento d ON d.id = l.de_id JOIN boletim b ON b.id = l.para_id
WHERE l.de_tipo = 'caso_documento' AND l.para_tipo = 'boletim' AND d.caso IS NOT NULL
GROUP BY d.caso, b.ficha;

CREATE VIEW outro AS
  SELECT * FROM documento WHERE tipo_documento NOT IN ('caso','boletim','catalogo_reportagens','gravacao');

-- tudo que tem local, para o mapa (a coordenada vem sempre da tabela local)
CREATE VIEW mapa AS
  SELECT 'caso' AS tipo, c.codigo AS ref, NULL AS documento_id, d.municipio, d.uf, c.data, l.lat, l.lon, l.geo_precisao, d.sintese AS texto, c.contar_no_mapa
    FROM caso c JOIN caso_documento d ON d.id = c.fonte_id JOIN local l ON l.id = c.local_id
  UNION ALL SELECT 'reportagem', r.ref, r.documento_id, r.municipio, r.uf, r.data, l.lat, l.lon, l.geo_precisao, r.titulo, o.contar_no_mapa
    FROM reportagem r JOIN documento o ON o.id = r.documento_id LEFT JOIN local l ON l.id = r.local_id
  UNION ALL SELECT 'gravacao', g.ref, g.documento_id, g.municipio, g.uf, g.data, l.lat, l.lon, l.geo_precisao, g.sintese, o.contar_no_mapa
    FROM gravacao g JOIN documento o ON o.id = g.documento_id LEFT JOIN local l ON l.id = g.local_id
  UNION ALL SELECT 'boletim', b.ficha, '006', b.municipio, b.uf, b.data, l.lat, l.lon, l.geo_precisao, b.sintese, 1
    FROM boletim b LEFT JOIN local l ON l.id = b.local_id;

CREATE VIEW painel AS
SELECT c.codigo, d.municipio, d.uf, c.data,
  (SELECT b.data FROM caso_boletim x JOIN boletim b ON b.ficha = x.ficha WHERE x.caso = c.codigo ORDER BY x.ordem_grau, x.ficha LIMIT 1)  AS data_boletim,
  EXISTS (SELECT 1 FROM caso_boletim x WHERE x.caso = c.codigo)                                      AS no_boletim,
  EXISTS (SELECT 1 FROM caso_documento x WHERE x.caso = c.codigo AND x.croqui_no_pdf = 1) AS croqui_no_pdf,
  EXISTS (SELECT 1 FROM caso_documento x WHERE x.caso = c.codigo AND x.croqui_no_pdf = 0) AS croqui_fora,
  EXISTS (SELECT 1 FROM ligacao l JOIN caso_documento x ON x.id = l.de_id
          WHERE l.de_tipo = 'caso_documento' AND l.para_tipo = 'gravacao' AND x.caso = c.codigo)     AS tem_audio,
  EXISTS (SELECT 1 FROM ligacao l JOIN caso_documento x ON x.id = l.de_id
          WHERE l.de_tipo = 'caso_documento' AND l.para_tipo = 'reportagem' AND x.caso = c.codigo)   AS tem_reportagem,
  (SELECT COUNT(*) FROM caso_documento x WHERE x.caso = c.codigo)                                    AS n_documentos
FROM caso c JOIN caso_documento d ON d.id = c.fonte_id;

-- cada caso com as gravações (depoimentos) ligadas a ele
CREATE VIEW caso_gravacao AS
SELECT c.caso, c.documento_id AS caso_pasta, c.ref AS caso_ref, g.documento_id AS gravacao_pasta, g.ref AS depoimento,
       l.grau, l.nota, g.link_audio, g.link_transcricao
FROM ligacao l
JOIN caso_documento c ON c.id = CASE WHEN l.de_tipo = 'caso_documento' THEN l.de_id ELSE l.para_id END
JOIN gravacao g ON g.id = CASE WHEN l.de_tipo = 'gravacao' THEN l.de_id ELSE l.para_id END
WHERE (l.de_tipo = 'caso_documento' AND l.para_tipo = 'gravacao') OR (l.de_tipo = 'gravacao' AND l.para_tipo = 'caso_documento');
