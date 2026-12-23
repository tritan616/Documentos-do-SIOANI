"""Carrega o acervo SIOANI (padrão 2.2) no banco SQLite banco/sioani.db.
Uso, na raiz do acervo:  python -I banco/carregar.py
Só lê os arquivos do acervo; não altera nenhum deles. Recria o banco do zero a cada execução."""
import os, re, sys, glob, sqlite3, unicodedata
import yaml

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(RAIZ, "banco", "sioani.db")
SCHEMA = os.path.join(RAIZ, "banco", "schema.sql")
sys.stdout.reconfigure(encoding="utf-8")

def rel(p):                      # caminho relativo à raiz, com barras normais
    return os.path.relpath(p, RAIZ).replace("\\", "/")

def lista(v):                    # lista -> texto 'a; b'
    if v is None: return None
    if isinstance(v, list): return "; ".join(str(x) for x in v) if v else None
    return str(v)

def slug(t):                     # âncora no estilo do GitHub
    t = t.strip().lower()
    t = "".join(c for c in t if c.isalnum() or c in " -_")
    return t.replace(" ", "-")

def precisao(d):
    if not d: return None
    n = len(str(d).split("-"))
    return {1: "ano", 2: "mes", 3: "dia"}.get(n)

def parse_md(path):
    t = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", t, flags=re.S)
    return yaml.safe_load(m.group(1)), m.group(2)

def secoes(body):
    heads = list(re.finditer(r"(?m)^## (\d+)\. (.+)$", body))
    out = {}
    for i, h in enumerate(heads):
        fim = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        out[h.group(2).strip()] = body[h.end():fim].strip()
    return out

def linhas_tabela(txt):
    rows = []
    for l in txt.split("\n"):
        if not l.startswith("| ") or set(l.replace("|", "").strip()) <= set("-: "): continue
        cel = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l)[1:-1]]
        rows.append(cel)
    return rows[1:] if rows else []          # tira o cabeçalho

def ancoras(body, prefixo):     # '#### O-001 · ...' -> {'O-001': titulo}
    return {m.group(1): m.group(0)[5:].strip() for m in re.finditer(r"(?m)^#### (%s-\d+) .*$" % prefixo, body)}

def primeira_pagina(pags):
    if isinstance(pags, list) and pags: return pags[0]
    m = re.search(r"\d+", str(pags or ""))
    return int(m.group(0)) if m else None

def seg(hms):
    try:
        h, m, s = [int(x) for x in hms.split(":")]; return h * 3600 + m * 60 + s
    except Exception: return None

def doc_id_de(texto):           # 'casos/080 (Caso ...)' -> '080'; 'Boletim ... (boletins/006)' -> '006'
    m = re.search(r"(?:casos(?:/croquis)?|boletins|catalogos_de_reportagens|gravacoes_de_depoimentos|relacoes_de_informantes|oficios|cartas|credenciais|fichas_e_formularios|organogramas|identidade_visual)/(\d{3})", texto or "")
    return m.group(1) if m else None

def limpa_ms(s):
    s = re.sub(r"\[manuscrito: ([^\]]*)\]", r"\1", s or "")
    return s.strip(" -:\t") or None

UFS = {"São Paulo": "SP", "S. Paulo": "SP", "SP": "SP", "Minas Gerais": "MG", "MG": "MG", "Rio de Janeiro": "RJ", "R. Janeiro": "RJ",
       "Guanabara": "GB", "Distrito Federal": "DF", "Paraná": "PR", "Goiás": "GO", "Santa Catarina": "SC", "Rio Grande do Sul": "RS"}
GRAU_ORD = {"firme": 0, "provavel": 1, "possivel": 2, "indicio_fraco": 3, "sem_correspondencia": 4}

import csv
UF_ESTADO = {"SP": "São Paulo", "MG": "Minas Gerais", "RJ": "Rio de Janeiro", "GO": "Goiás", "SC": "Santa Catarina", "RS": "Rio Grande do Sul",
             "PR": "Paraná", "CE": "Ceará", "PE": "Pernambuco", "PA": "Pará", "PI": "Piauí", "BA": "Bahia", "DF": "Distrito Federal",
             "MT": "Mato Grosso", "RN": "Rio Grande do Norte", "ES": "Espírito Santo"}
GRAFIA_L = {"Baurú": "Bauru", "Baurú (Vila Antartica)": "Bauru", "Botucatú": "Botucatu", "Itú": "Itu", "Piraçununga": "Pirassununga",
            "Pres. Prudente": "Presidente Prudente", "Olinda": "Olímpia", "Jardim São Vitor": "Jardim São Vítor", "Ibiuna": "Ibiúna",
            "Passatempo": "Passa Tempo", "Aracariguama": "Araçariguama", "Tatuí": "Tatuí"}
PAI_BAIRRO = {"Pavuna": "Rio de Janeiro", "Irajá": "Rio de Janeiro", "Santa Cruz": "Rio de Janeiro", "Avenida Niemeyer": "Rio de Janeiro"}

def construir_locais(cur):
    """Cria a tabela local a partir de banco/municipios.csv, estados e banco/pontos.csv.
    Devolve: L(nome, uf) -> local_id (ou None), ponto_do_caso[codigo] -> local_id, estado_de[uf] -> local_id."""
    mcsv = os.path.join(RAIZ, "banco", "municipios.csv"); pcsv = os.path.join(RAIZ, "banco", "pontos.csv")
    chave = {}                                   # (nome, uf escrito nos documentos) -> local_id
    unico = {}                                   # (nome atual, uf atual, tipo, pai) -> local_id
    estado_de = {}
    def novo(nome, uf, tipo, pai, lat, lon, prec, fonte, data, nota=None):
        k = (nome, uf, tipo, pai)
        if k not in unico:
            cur.execute("INSERT INTO local (nome,uf,pais,tipo,municipio_id,lat,lon,geo_precisao,geo_fonte,geo_data,nota) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                        (nome, uf, "Brasil", tipo, pai, lat, lon, prec, fonte, data, nota))
            unico[k] = cur.lastrowid
        return unico[k]
    linhas = list(csv.DictReader(open(mcsv, encoding="utf-8"))) if os.path.exists(mcsv) else []
    uf1 = lambda u: "RJ" if (u or "").split(",")[0].strip() == "GB" else (u or "").split(",")[0].strip()
    for rr in linhas:                            # estados e municípios primeiro (os bairros precisam do pai)
        if rr["status"] == "estado":
            lid = novo(rr["nome"].replace(" (estado)", ""), rr["uf"], "estado", None, float(rr["lat"]), float(rr["lon"]), "centro do estado",
                       "OpenStreetMap (Nominatim): " + (rr["nome_consulta"] or ""), rr["data_consulta"])
            estado_de[rr["uf"]] = lid
    estado_de["GB"] = estado_de.get("RJ")
    for rr in linhas:
        if rr["status"] == "municipio":
            nome = GRAFIA_L.get(rr["nome"], rr["nome"]); u = uf1(rr["uf"])
            chave[(rr["nome"], rr["uf"])] = novo(nome, u, "municipio", None, float(rr["lat"]), float(rr["lon"]), "centro da cidade",
                                                 "OpenStreetMap (Nominatim): " + (rr["nome_consulta"] or ""), rr["data_consulta"])
    for rr in linhas:
        if rr["status"] == "bairro":
            nome = GRAFIA_L.get(rr["nome"], rr["nome"]); u = uf1(rr["uf"])
            pai = PAI_BAIRRO.get(nome); pai_id = chave.get((pai, "RJ")) or chave.get((pai, "GB")) if pai else None
            tipo = "rua" if (rr["tipo_osm"] or "").startswith("highway") else "bairro"
            chave[(rr["nome"], rr["uf"])] = novo(nome, u, tipo, pai_id, float(rr["lat"]), float(rr["lon"]),
                                                 "rua" if tipo == "rua" else "bairro ou localidade",
                                                 "OpenStreetMap (Nominatim): " + (rr["nome_consulta"] or ""), rr["data_consulta"])
    ponto = {}
    if os.path.exists(pcsv):
        try:
            sys.path.insert(0, os.path.join(RAIZ, "banco")); from geocodificar_pontos import LUGARES
        except Exception:
            LUGARES = {}
        for rr in csv.DictReader(open(pcsv, encoding="utf-8")):
            if rr["status"] != "ok" or rr["caso"] not in LUGARES: continue
            _, mun, u, _, _ = LUGARES[rr["caso"]]
            pai = next((v for (n, uu), v in chave.items() if n == mun and uf1(uu) == u and unico_tipo(cur, v) == "municipio"), None)
            ponto[rr["caso"]] = novo(rr["nome_osm"], u, rr["precisao"] if rr["precisao"] in ("ponto", "rua", "aproximado") else "bairro", pai,
                                     float(rr["lat"]), float(rr["lon"]), {"ponto": "ponto do lugar citado", "rua": "rua citada", "bairro": "bairro ou localidade",
                                     "aproximado": "ponto aproximado"}.get(rr["precisao"], rr["precisao"]),
                                     "OpenStreetMap (Nominatim): %s; %s" % (rr["consulta"], rr["origem"]), rr["data_consulta"])
    def L(nome, uf):
        if nome is None: return None
        return chave.get((nome, uf))
    return L, ponto, estado_de

def unico_tipo(cur, lid):
    return cur.execute("SELECT tipo FROM local WHERE id = ?", (lid,)).fetchone()[0]

def ins(cur, tabela, d):
    cols = list(d)
    cur.execute("INSERT INTO %s (%s) VALUES (%s)" % (tabela, ",".join(cols), ",".join("?" * len(cols))), [d[c] for c in cols])
    return cur.lastrowid

def expande(ref):
    """'M-018 e M-021' -> [M-018, M-021]; 'M-018 a M-020' -> [M-018, M-019, M-020]"""
    ref = ref or ""
    out = []
    for m in re.finditer(r"\b([OMD])-(\d+)(?:\s*(?:a|à|até|–|-)\s*(?:[OMD]-)?(\d+))?", ref):
        a = int(m.group(2)); b = int(m.group(3)) if m.group(3) and int(m.group(3)) > a else a
        out += ["%s-%03d" % (m.group(1), n) for n in range(a, b + 1)]
    return list(dict.fromkeys(out))

MARCA = re.compile(r"\[(manuscrito|sublinhado|assinatura|carimbo|rubrica)(?::\s*([^\]]*))?\]|\[X\]")

def respostas(tr):
    """Respostas dos formulários 'Relatório sôbre OANI': (pagina, rotulo, valor, escrita). Só linhas com marca ([X], [manuscrito: ...], [sublinhado...])."""
    out = []; pag = None; pilha = {}; sec = ""; ultimo = None
    tr = re.sub(r"\[(?:manuscrito|sublinhado|assinatura)[^\]]*\]", lambda m: " ".join(m.group(0).split()), tr)   # marcas partidas em duas linhas
    for linha in tr.split("\n"):
        m = re.match(r"## Página (\d+)", linha)
        if m: pag = int(m.group(1)); pilha = {}; ultimo = None; continue
        if linha.startswith("## "): pag = None; continue
        if pag is None: continue
        t = linha.strip()
        if not t: continue
        if re.match(r"^(?:I|II|III|IV|V|VI|VII|VIII|IX|X) - [A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2}", t): sec = t; pilha = {}; ultimo = None; continue
        if re.match(r"^[A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{6,}$", t): sec = t; pilha = {}; ultimo = None; continue
        nivel = None; resto = t
        for n, rx in ((1, r"^(\d+)\.\s+(.*)$"), (3, r"^\(?(\d+)\)\s+(.*)$"), (2, r"^([a-z])\)\s+(.*)$"), (4, r"^\(([a-z])\)\s+(.*)$")):
            mm = re.match(rx, t)
            if mm: nivel, resto = n, mm.group(2); break
        marcas = list(MARCA.finditer(resto))
        rotulo_txt = resto[:marcas[0].start()] if marcas else resto
        rotulo_txt = rotulo_txt.strip().rstrip(":-– ").strip()
        if nivel:
            for k in [k for k in pilha if k >= nivel]: del pilha[k]
            if rotulo_txt: pilha[nivel] = rotulo_txt
        if not marcas: continue
        x = False; ms = []; sub = []; sub_nu = False
        for mk in marcas:
            if mk.group(0) == "[X]": x = True
            elif mk.group(1) == "manuscrito" and mk.group(2): ms.append(mk.group(2).strip())
            elif mk.group(1) == "sublinhado":
                if mk.group(2): sub.append(mk.group(2).strip())
                else: sub_nu = True
        if not (x or ms or sub or sub_nu): continue
        if not nivel:                                   # linha só com marca: continua a resposta anterior
            if ultimo is not None and (ms or sub):
                o = out[ultimo]; out[ultimo] = (o[0], o[1], o[2] + " " + " ".join(ms + sub), o[3]); 
            continue
        valor = " ".join(ms) if ms else (" ".join(sub) if sub else ("X (sublinhado)" if sub_nu else "X"))
        esc = "marcado_manuscrito" if (x and ms) else "manuscrito" if ms else "sublinhado" if sub else "marcado"
        rot = " > ".join([sec] + [pilha[k] for k in sorted(pilha)]) if sec else " > ".join(pilha[k] for k in sorted(pilha))
        out.append((pag, rot, valor, esc)); ultimo = len(out) - 1
    return out

def main():
    if os.path.exists(DB): os.remove(DB)
    con = sqlite3.connect(DB); cur = con.cursor()
    cur.executescript(open(SCHEMA, encoding="utf-8").read())
    L, ponto_do_caso, estado_de = construir_locais(cur)

    resumos = sorted(f for f in glob.glob(RAIZ + "/**/*_resumo.md", recursive=True) if "/banco/" not in f.replace("\\", "/"))
    docs = {}
    for f in resumos:
        y, body = parse_md(f)
        pasta = os.path.dirname(f)
        base = os.path.basename(f)[:-len("_resumo.md")]
        docs[y["id"]] = dict(y=y, body=body, sec=secoes(body), pasta=pasta,
                             resumo=rel(f), transcricao=rel(os.path.join(pasta, base + "_transcricao.md")),
                             original=rel(os.path.join(pasta, y["arquivo_original"])),
                             trbody=parse_md(os.path.join(pasta, base + "_transcricao.md"))[1])

    # ---------- documento e o que mora dentro dele ----------
    for did, d in docs.items():
        y, s = d["y"], d["sec"]
        ins(cur, "documento", dict(
            id=did, tipo_documento=y["tipo_documento"], titulo=y["titulo"], numero_documento=lista(y["numero_documento"]),
            data_documento=y["data_documento"], data_precisao=y["data_precisao"], datas_adicionais=lista(y["datas_adicionais"]), orgao_emissor=y["orgao_emissor"], local_emissao=y["local_emissao"],
            arquivo_original=y["arquivo_original"], formato_original=y["formato_original"], paginas=y["paginas"], idioma=y["idioma"],
            fonte_digitalizacao=y["fonte_digitalizacao"], qualidade_documento=y["qualidade_documento"], anotacoes_manuscritas=y["anotacoes_manuscritas"],
            duplicata_de=lista(y["duplicata_de"]), versao_alternativa_de=lista(y["versao_alternativa_de"]), contar_no_mapa=int(bool(y["contar_no_mapa"])),
            arquivos_auxiliares=lista(y["arquivos_auxiliares"]), transcricao_status=y["transcricao_status"], transcricao_metodo=y["transcricao_metodo"],
            transcricao_data=y["transcricao_data"], resumo_data=y["resumo_data"], padrao_versao=y["padrao_versao"], palavras_chave=lista(y["palavras_chave"]),
            visao_geral=s.get("Visão geral"), conteudo=s.get("Conteúdo por seção"), transcricao=re.sub(r"(?m)^# Transcrição.*$|^> Convenções.*$", "", d["trbody"]).strip(), observacoes=s.get("Observações sobre o documento"),
            sintese=s.get("Síntese em uma frase"), fonte=s.get("Fonte"), pasta=rel(d["pasta"]), link_original=d["original"],
            link_resumo=d["resumo"], link_transcricao=d["transcricao"]))
        for o in y["organizacoes"]:
            cur.execute("INSERT INTO organizacao (documento_id,sigla,nome,paginas) VALUES (?,?,?,?)", (did, o["sigla"], o["nome"], lista(o.get("paginas"))))
        for l in y["locais_mencionados"]:
            nome, uf_ = l["nome"], l.get("uf")
            if nome.endswith("(sem cidade)") or nome in UF_ESTADO.values() or nome in ("Minas Gerais", "Pernambuco"):
                lid = estado_de.get(uf_)
            elif nome.startswith("Quartel-General"):
                lid = L("São Paulo", "SP")
            else:
                lid = L(nome, uf_)
            if lid is None and l.get("lat") is not None:
                cur.execute("INSERT INTO local (nome,uf,pais,tipo,lat,lon,geo_precisao,geo_fonte) VALUES (?,?,?,?,?,?,?,?)",
                            (nome, uf_, l.get("pais") or "Brasil", "municipio", l["lat"], l["lon"], "centro da cidade", "resumo da gravação (OpenStreetMap)"))
                lid = cur.lastrowid
            cur.execute("INSERT INTO documento_local (documento_id,nome_citado,uf,pais,papel,paginas,local_id) VALUES (?,?,?,?,?,?,?)",
                        (did, nome, uf_, l.get("pais"), l.get("papel"), lista(l.get("paginas")), lid))
        for p in y["pessoas"]:
            cur.execute("INSERT INTO pessoa (nome,cargo,local,paginas,documento_id) VALUES (?,?,?,?,?)",
                        (p["nome"], p.get("cargo"), p.get("local"), lista(p.get("paginas")), did))
        for row in linhas_tabela(s.get("Datas e eventos", "")):
            if len(row) == 3: cur.execute("INSERT INTO data_evento (documento_id,data,evento,paginas) VALUES (?,?,?,?)", (did, *row))
        for row in linhas_tabela(s.get("Dados quantitativos", "")):
            if len(row) == 3: cur.execute("INSERT INTO dado_quantitativo (documento_id,item,valor,paginas) VALUES (?,?,?,?)", (did, *row))

    # ---------- ocorrências -> caso_documento (+ observadores) ----------
    cdocs = []; cd_id = {}
    for did, d in docs.items():
        y = d["y"]
        if not y["ocorrencias"]: continue
        anc = ancoras(d["body"], "O")
        tr = d["trbody"]
        relator = re.search(r"(?m)^4\. Relator:\s*(.*)$", tr)
        intervalo = re.search(r"(?m)^\s*16[.-]\s*Intervalo de tempo decorrido entre a observação e esta\s*(?:de-?\s*)?claração:?\s*(.*)$", tr)
        unico = len(y["ocorrencias"]) == 1
        pasta = rel(d["pasta"])
        tipo = "croqui" if "/croquis/" in pasta + "/" else ("ficha_compilado" if did in ("001", "003") else "relatorio")
        for o in y["ocorrencias"]:
            caso = o["codigo_ci"]
            if not caso:
                cods = [re.sub(r"^fichas? ", "", r["ref"]).split(",")[0].strip() for r in o["relacoes"]
                        if r["tipo"] == "boletim" and r["grau"] == "firme" and re.search(r"CI-\d+", r["ref"])]
                caso = cods[0] if len(cods) == 1 else None
            a = anc.get(o["id"])
            pg = primeira_pagina(o["paginas"])
            cid = ins(cur, "caso_documento", dict(
                documento_id=did, ref=o["id"], caso=None, tipo=tipo, paginas=lista(o["paginas"]), numero_romano=o["numero_romano"], codigo_ci=o["codigo_ci"],
                municipio=o["municipio"], uf=o["uf"], local_id=L(o["municipio"], o["uf"]), local=o["local"], data=o["data"], data_obs=o["data_obs"],
                hora=o["hora"], tipo_local=o["tipo_local"], presenca_imediacoes=lista(o["presenca_imediacoes"]), sintese=o["sintese"], desenho=o["desenho"],
                tripulantes=o["tripulantes"], paginas_repetidas=lista(o["paginas_repetidas"]), transcricao_status=o["transcricao"],
                data_preenchimento=y["data_documento"],
                relator=limpa_ms(relator.group(1)) if (relator and unico and tipo == "relatorio") else None,
                intervalo_declarado=limpa_ms(intervalo.group(1)) if (intervalo and unico and tipo == "relatorio") else None,
                ancora=a, link_resumo=(d["resumo"] + "#" + slug(a)) if a else None,
                link_pdf=(d["original"] + "#page=%d" % pg) if pg else d["original"]))
            cd_id[(did, o["id"])] = cid
            cdocs.append((did, o, caso, tipo))
            for ob in o["observadores"]:
                nome = ob["nome"]
                if not nome or str(nome).startswith("(sem nome"): nome = None
                cur.execute("INSERT INTO pessoa (nome,papel,profissao,escolaridade,possui_tv,documento_id,caso_documento_id) VALUES (?,?,?,?,?,?,?)",
                            (nome, "observador", ob["profissao"], ob["escolaridade"], ob["possui_tv"], did, cid))
        # respostas do formulário (só quando o PDF tem uma ocorrência: sem dúvida de qual caso é a resposta)
        if unico and "DADOS RELATIVOS AO OBSERVADOR" in tr:
            for pag, rot, val, esc in respostas(tr):
                cur.execute("INSERT INTO resposta (caso_documento_id,pagina,rotulo,valor,escrita) VALUES (?,?,?,?,?)",
                            (cd_id[(did, y["ocorrencias"][0]["id"])], pag, rot, val, esc))

    # ---------- caso: o decidido (compilado de fichas > relatório próprio > croqui) ----------
    prio = {"ficha_compilado": 0, "relatorio": 1, "croqui": 2}
    melhor = {}
    for did, o, caso, tipo in cdocs:
        if not caso: continue
        k = (prio[tipo], -len(o["data"] or ""))
        if caso not in melhor or k < melhor[caso][0]: melhor[caso] = (k, did, o)
    for caso, (_, did, o) in sorted(melhor.items()):
        y = docs[did]["y"]
        lid = ponto_do_caso.get(caso) or L(o["municipio"], o["uf"]) or estado_de.get((o["uf"] or "").split(",")[0].strip())
        if lid is None:
            cur.execute("INSERT OR IGNORE INTO local (nome,uf,tipo) VALUES ('(sem coordenada ainda)',NULL,'aproximado')")
            lid = cur.execute("SELECT id FROM local WHERE nome='(sem coordenada ainda)'").fetchone()[0]
        ins(cur, "caso", dict(codigo=caso, numero_romano=o["numero_romano"], data=o["data"], data_precisao=precisao(o["data"]), data_obs=o["data_obs"],
                              hora=o["hora"], local_id=lid, fonte_id=cd_id[(did, o["id"])], contar_no_mapa=int(bool(y["contar_no_mapa"]))))
    casos = set(melhor)
    for did, o, caso, tipo in cdocs:
        if caso in casos: cur.execute("UPDATE caso_documento SET caso=? WHERE id=?", (caso, cd_id[(did, o["id"])]))

    # ---------- boletim: fichas lidas da transcrição da pasta 006 ----------
    bol_id = {}
    bol = docs.get("006")
    if bol:
        tr = bol["trbody"]; pagina = None
        paginas_tr = [(m.start(), int(m.group(1)), int(m.group(2) or m.group(1)))
                      for m in re.finditer(r"(?m)^## Página (\d+)(?: \(impressa: (\d+)\))?", tr)]
        fichas = list(re.finditer(r"(?m)^### ([IVXLC]+) - (CI-\d+(?: e CI-\d+)?)[ \t]*$", tr))
        for k, mf in enumerate(fichas):
            fim = fichas[k + 1].start() if k + 1 < len(fichas) else len(tr)
            b = tr[mf.start():fim]
            b = re.sub(r"(?m)^(## Página .*|\[continuação[^\]]*\]|\(continua na página seguinte\))$", "", b)
            ant = [p for p in paginas_tr if p[0] < mf.start()]
            pagina_pdf, pagina = (ant[-1][1], ant[-1][2]) if ant else (None, None)
            it = {int(m.group(1)): m.group(2).strip() or None for m in re.finditer(r"(?m)^- (\d) - [^:\n]*:[ \t]*(.*)$", b)}
            des = " ".join(re.findall(r"(?m)^\[desenho[^\]]*\]", b)) or None
            mun = it.get(4); mu, uf = (mun.rsplit(" - ", 1) + [None])[:2] if mun else (None, None)
            hor = it.get(5)
            md = re.search(r"(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})", hor or "")
            data = None
            if md and re.search(r"\d\s+ou\s+\d", hor):
                a = int(md.group(3)); a = a + 1900 if a < 100 else a; data = "%04d-%02d" % (a, int(md.group(2)))
            elif md:
                a = int(md.group(3)); a = a + 1900 if a < 100 else a; data = "%04d-%02d-%02d" % (a, int(md.group(2)), int(md.group(1)))
            else:
                ma = re.search(r"(?:(\d{1,2})-)?((?:19)?\d{2})\s*$", hor or "")
                if ma and hor and re.search(r"-\s*\d", hor):
                    a = int(ma.group(2)); a = a + 1900 if a < 100 else a
                    data = ("%04d-%02d" % (a, int(ma.group(1)))) if ma.group(1) else "%04d" % a
            mh = re.match(r"\s*(\d{1,2})[,.](\d{2})", hor or "")
            hora = "%02d:%s" % (int(mh.group(1)), mh.group(2)) if mh else None
            ficha = mf.group(2)
            anc = "### %s - %s" % (mf.group(1), ficha)
            uf_b = UFS.get((uf or "").strip(" ."), (uf or "").strip(" .") or None)
            bol_id[ficha] = ins(cur, "boletim", dict(
                ficha=ficha, numero_romano=mf.group(1), pagina=pagina, escolaridade=it.get(1), profissao=it.get(2), possui_tv=it.get(3),
                municipio_estado=mun, municipio=(mu or "").strip() or None, uf=uf_b, local_id=L((mu or "").strip() or None, uf_b),
                horario_texto=hor, hora=hora, data=data, tipo_local=it.get(6), imediacoes=it.get(7), sintese=it.get(8), desenho=des,
                ancora=anc, link_transcricao=bol["transcricao"] + "#" + slug(anc[4:]),
                link_pdf=(bol["original"] + "#page=%d" % pagina_pdf) if pagina_pdf else bol["original"]))

    # ---------- croqui (colunas de caso_documento) ----------
    for did, o, caso, tipo in cdocs:
        d = docs[did]; cid = cd_id[(did, o["id"])]
        if tipo == "croqui":
            gs = [r for r in o["relacoes"] if r["grau"] != "sem_correspondencia" and r["tipo"] in ("ficha", "boletim", "caso")]
            g = min(gs, key=lambda r: GRAU_ORD[r["grau"]]) if gs else None
            cur.execute("UPDATE caso_documento SET croqui_no_pdf=0, croqui_paginas=?, croqui_grau=?, croqui_nota=?, croqui_link=? WHERE id=?",
                        (lista(o["paginas"]), g["grau"] if g else None, g["nota"] if g else None, d["original"], cid))
        elif o["desenho"] and not re.match(r"\s*(não há|nao ha|sem desenho)", o["desenho"], flags=re.I):
            pg = re.findall(r"\bpp?\. (\d+)", o["desenho"])
            cur.execute("UPDATE caso_documento SET croqui_no_pdf=1, croqui_paginas=?, croqui_grau='firme', croqui_nota='desenho no próprio documento', croqui_link=? WHERE id=?",
                        ("; ".join(pg) or None, (d["original"] + "#page=" + pg[0]) if pg else d["original"], cid))

    # ---------- reportagem: matérias (085) ----------
    rep_id = {}
    for did, d in docs.items():
        y = d["y"]
        if not y["materias"]: continue
        anc = ancoras(d["body"], "M")
        for m in y["materias"]:
            a = anc.get(m["id"]); pg = primeira_pagina(m["paginas"])
            mun = re.split(r"[(;,/]", m["local"] or "")[0].strip() or None
            rid = ins(cur, "reportagem", dict(
                documento_id=did, ref=m["id"], paginas=lista(m["paginas"]), tipo=m["tipo"], relata_avistamento=m["relata_avistamento"], jornal=m["jornal"],
                data=m["data"], data_obs=m["data_obs"], titulo=m["titulo"], jornalista=m["jornalista"], local=m["local"], municipio=mun, uf=m["uf"],
                local_id=L(mun, m["uf"]), seres_tripulantes=m["seres_tripulantes"], episodios=lista(m["episodios"]), resumo=m["resumo"], paginas_repetidas=lista(m["paginas_repetidas"]),
                transcricao_status=m["transcricao"], ancora=a, link_resumo=(d["resumo"] + "#" + slug(a)) if a else None,
                link_pdf=(d["original"] + "#page=%d" % pg) if pg else d["original"]))
            rep_id[(did, m["id"])] = rid
            for p in m["pessoas"]:
                cur.execute("INSERT INTO pessoa (nome,papel,cargo,documento_id,reportagem_id) VALUES (?,?,?,?,?)", (p["nome"], p.get("papel"), p.get("cargo"), did, rid))

    # ---------- gravacao: depoimentos ----------
    gr_id = {}
    for did, d in docs.items():
        y = d["y"]
        if not y["depoimentos"]: continue
        anc = ancoras(d["body"], "D")
        trechos = re.findall(r"(?m)^## Trecho (\d\d:\d\d:\d\d)", d["trbody"])
        for dp in y["depoimentos"]:
            a = anc.get(dp["id"])
            ini, fim = (dp["trecho"] or " a ").split(" a ")[:2] if dp["trecho"] else (None, None)
            s = seg(ini) if ini else None
            tr = max((t for t in trechos if seg(t) is not None and s is not None and seg(t) <= s), key=seg, default=None)
            blocos = [(seg(m.group(1)), "## Trecho " + m.group(1) + "\n\n" + m.group(2).strip()) for m in re.finditer(r"(?ms)^## Trecho (\d\d:\d\d:\d\d)\s*\n(.*?)(?=^## |\Z)", d["trbody"])]
            texto = "\n\n".join(b for t_, b in blocos if s is not None and seg(fim) is not None and (s // 60) * 60 <= t_ < seg(fim)) or None
            gid = ins(cur, "gravacao", dict(
                documento_id=did, ref=dp["id"], trecho=dp["trecho"], inicio=ini, fim=fim, municipio=dp["municipio"], uf=dp["uf"], local_id=L(dp["municipio"], dp["uf"]),
                local=dp["local"], data=dp["data"], data_obs=dp["data_obs"], hora=dp["hora"], sintese=dp["sintese"], transcricao_status=dp["transcricao"], texto=texto, ancora=a,
                link_resumo=(d["resumo"] + "#" + slug(a)) if a else None,
                link_transcricao=(d["transcricao"] + "#" + slug("Trecho " + tr)) if tr else d["transcricao"],
                link_audio=(d["original"] + "#t=%d" % s) if s is not None else d["original"]))
            gr_id[(did, dp["id"])] = gid
            for nome in dp["depoentes"]:
                cur.execute("INSERT INTO pessoa (nome,papel,documento_id,gravacao_id) VALUES (?,?,?,?)", (nome, "depoente", did, gid))

    # ---------- recortes dentro dos PDFs de casos ----------
    for did, o, caso, tipo in cdocs:
        for r in o["relacoes"]:
            if r["tipo"] == "reportagem" and r["grau"] != "sem_correspondencia" and doc_id_de(r["documento"]) in (None, did) and "085" not in r["documento"]:
                ref = r["ref"] or o["id"]
                cur.execute("INSERT OR IGNORE INTO reportagem (documento_id,ref,tipo,relata_avistamento,resumo,link_pdf) VALUES (?,?,?,?,?,?)",
                            (did, ref, "recorte no próprio documento", "sim", r["nota"], docs[did]["original"]))
                rep_id[(did, ref)] = cur.execute("SELECT id FROM reportagem WHERE documento_id=? AND ref=?", (did, ref)).fetchone()[0]

    # ---------- ligações ----------
    fichas_bol = list(bol_id)
    def ficha_de(codigo):
        for f in fichas_bol:
            if codigo in f.split(" e "): return f
        return None
    ligs = {}                  # (de_tipo,de_id,para_tipo,para_id,para_doc) -> dict
    buscas = []; nao_resolvidas = []
    neg = set()
    def junta(de, para, grau, nota, origem, texto=None):
        k = (de[0], de[1], para[0], para[1], para[2])
        if de[0] == para[0] and de[1] == para[1] and para[1] is not None: return
        e = ligs.get(k)
        if e is None:
            ligs[k] = dict(grau=grau, notas=[nota] if nota else [], origem=origem, textos=[texto] if texto else [])
        else:
            if texto and texto not in e["textos"]: e["textos"].append(texto)
            if GRAU_ORD[grau] < GRAU_ORD[e["grau"]]: e["grau"] = grau
            if nota and nota not in e["notas"]: e["notas"].append(nota)
    def alvos(r, did, o_id, caso):
        doc = r["documento"] or ""; ref = r["ref"] or ""
        alvo = doc_id_de(doc)
        if re.search(r"este mesmo PDF|esta pasta", doc): alvo = did
        if "Boletim SIOANI nº 2" in doc or alvo == "006":
            cods = re.findall(r"CI-\d+", ref) or (caso.split(" e ") if caso else [])
            fs = list(dict.fromkeys(f for f in (ficha_de(c) for c in cods) if f))
            return [("boletim", bol_id[f], None) for f in fs] or [("documento", None, "006")]
        if r["tipo"] == "reportagem" and alvo in (None, did) and "085" not in doc and rep_id.get((did, ref or o_id)):
            rid = rep_id.get((did, ref or o_id))
            return [("reportagem", rid, None)] if rid else []
        if alvo and alvo in docs:
            t = docs[alvo]["y"]["tipo_documento"]
            refs = expande(ref)
            if t == "caso":
                itens = [("caso_documento", cd_id[(alvo, x)], None) for x in refs if (alvo, x) in cd_id]
                if not itens:
                    oc = docs[alvo]["y"]["ocorrencias"]
                    if len(oc) == 1: itens = [("caso_documento", cd_id[(alvo, oc[0]["id"])], None)]
                    else:
                        mc = re.search(r"CI-\d+", ref + " " + doc)
                        ach = [x["id"] for x in oc if mc and x["codigo_ci"] and mc.group(0) in x["codigo_ci"]]
                        if len(ach) == 1: itens = [("caso_documento", cd_id[(alvo, ach[0])], None)]
                return itens or [("documento", None, alvo)]
            if t == "catalogo_reportagens":
                itens = [("reportagem", rep_id[(alvo, x)], None) for x in refs if (alvo, x) in rep_id]
                return itens or [("documento", None, alvo)]
            if t == "gravacao":
                itens = [("gravacao", gr_id[(alvo, x)], None) for x in refs if (alvo, x) in gr_id]
                return itens or [("documento", None, alvo)]
            return [("documento", None, alvo)]
        return []
    def processa(de, did, o_id, rels, caso):
        for r in rels:
            if r["grau"] == "sem_correspondencia":
                if r["tipo"] == "boletim" and caso: neg.add(caso)
                buscas.append((de, r["tipo"], r["documento"], r["ref"], r["nota"])); continue
            al = alvos(r, did, o_id, caso)
            if not al: nao_resolvidas.append((did, o_id, r["tipo"], r["documento"], r["ref"], r["grau"])); continue
            for a in al: junta(de, a, r["grau"], r["nota"], "%s %s" % (did, o_id), (r["ref"] or r["documento"]) if a[0] == "documento" else None)
    for did, o, caso, tipo in cdocs:
        processa(("caso_documento", cd_id[(did, o["id"])]), did, o["id"], o["relacoes"], caso if caso in casos else None)
    for did, d in docs.items():
        for m in d["y"]["materias"]: processa(("reportagem", rep_id[(did, m["id"])]), did, m["id"], m["relacoes"], None)
        for dp in d["y"]["depoimentos"]: processa(("gravacao", gr_id[(did, dp["id"])]), did, dp["id"], dp["relacoes"], None)
    # caso com a ficha de mesmo número no Boletim, sem relação escrita e sem "sem correspondência"
    com_bol = {cd for (dt, di, pt, pi, pd) in ligs for cd in [di] if dt == "caso_documento" and pt == "boletim"}
    cd_caso = {r[0]: r[1] for r in cur.execute("SELECT id, caso FROM caso_documento WHERE caso IS NOT NULL")}
    casos_com_bol = {cd_caso[x] for x in com_bol if x in cd_caso}
    for caso, (_, did, o) in melhor.items():
        if caso in neg or caso in casos_com_bol: continue
        for cd in caso.split(" e "):
            f = ficha_de(cd)
            if f: junta(("caso_documento", cd_id[(did, o["id"])]), ("boletim", bol_id[f], None), "firme", "mesmo número de ficha do Boletim", "mesmo número de ficha")
    # um par, uma linha: o sentido contrário vira grau_inverso/nota_inversa
    feitos = set()
    for k, e in list(ligs.items()):
        if k in feitos: continue
        dt, di, pt, pi, pd = k
        inv = (pt, pi, dt, di, None) if pt != "documento" else None
        if inv in ligs and inv not in feitos and inv != k:
            if (dt, di) > (pt, pi): continue                     # o outro sentido é o principal
            e2 = ligs[inv]; feitos.add(inv)
            e["grau_inverso"] = e2["grau"]; e["nota_inversa"] = " | ".join(e2["notas"]) or None
        feitos.add(k)
    inversos = {(k[2], k[3], k[0], k[1], None) for k, e in ligs.items() if "grau_inverso" in e}
    for k, e in ligs.items():
        if k in inversos: continue
        dt, di, pt, pi, pd = k
        cur.execute("INSERT INTO ligacao (de_tipo,de_id,para_tipo,para_id,para_documento,para_texto,grau,nota,grau_inverso,nota_inversa,origem) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (dt, di, pt, pi, pd, " | ".join(e["textos"]) or None, e["grau"], " | ".join(e["notas"]) or None, e.get("grau_inverso"), e.get("nota_inversa"), e["origem"]))
    for de, tipo_, onde, ref, nota in buscas:
        cur.execute("INSERT INTO busca_sem_resultado (de_tipo,de_id,tipo,onde,ref,nota) VALUES (?,?,?,?,?,?)", (de[0], de[1], tipo_, onde, ref, nota))
    if nao_resolvidas:
        print("ATENÇÃO: %d relações sem destino:" % len(nao_resolvidas))
        for x in nao_resolvidas[:40]: print("   ", x)

    # o número romano do caso é o da ficha do Boletim (a do mesmo número, se houver mais de uma)
    for caso, in cur.execute("SELECT DISTINCT caso FROM caso_boletim").fetchall():
        fs = [r[0] for r in cur.execute("SELECT ficha FROM caso_boletim WHERE caso = ?", (caso,))]
        propria = [f for f in fs if any(cd in f.split(" e ") for cd in caso.split(" e "))]
        f = (propria or fs)[0]
        cur.execute("UPDATE caso SET numero_romano = (SELECT numero_romano FROM boletim WHERE ficha = ?) WHERE codigo = ?", (f, caso))

    # ---------- local: tira o que ninguém usa (estados que só foram consultados e não serviram a nenhum item) ----------
    cur.execute("""DELETE FROM local WHERE id NOT IN (SELECT local_id FROM caso WHERE local_id IS NOT NULL)
        AND id NOT IN (SELECT local_id FROM caso_documento WHERE local_id IS NOT NULL) AND id NOT IN (SELECT local_id FROM boletim WHERE local_id IS NOT NULL)
        AND id NOT IN (SELECT local_id FROM reportagem WHERE local_id IS NOT NULL) AND id NOT IN (SELECT local_id FROM gravacao WHERE local_id IS NOT NULL)
        AND id NOT IN (SELECT local_id FROM documento_local WHERE local_id IS NOT NULL) AND id NOT IN (SELECT municipio_id FROM local WHERE municipio_id IS NOT NULL)""")
    # ---------- conferência ----------
    con.commit()
    sem = cur.execute("SELECT c.codigo FROM caso c JOIN local l ON l.id = c.local_id WHERE l.lat IS NULL OR l.lon IS NULL").fetchall()
    if sem: print("ATENÇÃO: casos sem coordenada:", [x[0] for x in sem], "-> rode banco/geocodificar.py e banco/geocodificar_pontos.py e carregue de novo")
    erros = cur.execute("PRAGMA foreign_key_check").fetchall()
    if erros: print("ATENÇÃO: chaves estrangeiras com erro:", erros[:10])
    print("banco:", rel(DB))
    for (t,) in cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall():
        print("  %-20s %6d" % (t, cur.execute("SELECT COUNT(*) FROM " + t).fetchone()[0]))
    con.close()

if __name__ == "__main__":
    main()
