"""Busca no OpenStreetMap (Nominatim) o ponto do lugar citado em cada caso, quando o documento nomeia um lugar
identificável (bairro, fazenda, lagoa, estação, igreja...). Grava banco/pontos.csv.
Uso, na raiz do acervo:  python -I banco/geocodificar_pontos.py   (depois rode banco/carregar.py)
Cada ponto só é aceito se o OpenStreetMap o colocar no mesmo município e a menos de 40 km do centro do município.
O lugar a procurar vem do texto do próprio caso (coluna 'local'); nada é inventado: o que não se acha fica sem ponto."""
import os, sys, csv, json, time, math, datetime, urllib.request, urllib.parse

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CSV = os.path.join(RAIZ, "banco", "pontos.csv")
MUN = os.path.join(RAIZ, "banco", "municipios.csv")
sys.stdout.reconfigure(encoding="utf-8")

# caso: (lugar a procurar, município, UF, precisão se achar, de onde saiu no documento)
LUGARES = {
 "CI-003":  ("Vila Antártica", "Bauru", "SP", "bairro", "local: Vila Antártica, fábrica de cerveja Antártica"),
 "CI-006":  ("Sanatório Clemente Ferreira|Hospital Clemente Ferreira|Clemente Ferreira|Estrada Lins Guaiçara", "Lins", "SP", "ponto", "relatório da pasta 015: Sanatório Clemente Ferreira"),
 "CI-007":  ("Igreja Santa Terezinha|Paróquia Santa Terezinha|Paróquia Santa Teresinha|Santa Teresinha", "Bauru", "SP", "ponto", "local: perto da igreja de Santa Terezinha"),
 "CI-009":  ("Vila São João", "Lins", "SP", "bairro", "local: bairro de Vila São João"),
 "CI-013":  ("Sanatório Clemente Ferreira|Hospital Clemente Ferreira|Clemente Ferreira", "Lins", "SP", "ponto", "local: Sanatório (o mesmo da CI-006)"),
 "CI-016":  ("Vila Fátima", "Guarulhos", "SP", "bairro", "local: Vila Fátima"),
 "CI-017":  ("Fazenda Paineiras", "Araras", "SP", "ponto", "local: Fazenda Paineiras"),
 "CI-018":  ("Fazenda Paineiras", "Araras", "SP", "ponto", "local: Fazenda Paineiras"),
 "CI-023":  ("Fazenda Teixeira", "Marília", "SP", "ponto", "local: Fazenda Teixeira"),
 "CI-025":  ("Fazenda Santa Terezinha", "Lins", "SP", "ponto", "local: sede da Fazenda Santa Terezinha"),
 "CI-030":  ("Gameleira", "Belo Horizonte", "MG", "bairro", "local: bairro da Gameleira"),
 "CI-044":  ("Santa Cruz", "Rio de Janeiro", "RJ", "bairro", "município: Santa Cruz (GB), hoje bairro do Rio de Janeiro"),
 "CI-046":  ("Horto do Fonseca|Horto Florestal do Fonseca", "Niterói", "RJ", "aproximado", "relatório: porta da 3ª Delegacia, junto ao Horto Florestal; morro da Boa Vista"),
 "CI-051":  ("Paróquia São Judas Tadeu", "São Paulo", "SP", "ponto", "local: sobre a Igreja de S. Judas"),
 "CI-054":  ("Dois Córregos", "Ibiúna", "SP", "bairro", "local: Dois Córregos, fazenda"),
 "CI-070":  ("Aeroporto de Jales", "Jales", "SP", "aproximado", "local: perto do campo de aviação, nos arredores de Jales"),
 "CI-072":  ("Cidade de Deus", "Osasco", "SP", "bairro", "local: Cidade de Deus, em Osasco"),
 "CI-073":  ("Catedral Sagrado Coração de Jesus", "Petrolina", "PE", "ponto", "local: perto das torres da Igreja Catedral"),
 "CI-084":  ("Rua Campos Sales", "Santo André", "SP", "rua", "local: rua Campos Salles, centro de Santo André"),
 "CI-090":  ("Votorantim", "Ibiúna", "SP", "bairro", "local: Votorantim, no município de Ibiúna"),
 "CI-091":  ("Aeroporto de Congonhas", "São Paulo", "SP", "aproximado", "local: no ar, na aproximação do Aeroporto de Congonhas"),
 "CI-097":  ("Lagoa do Chicão|Chicão", "Matozinhos", "MG", "ponto", "local: Lagoa do Chicão"),
 "CI-098":  ("Colégio Sacré-Coeur de Marie|Sacré Coeur de Marie|Colégio Sacre Coeur", "Belo Horizonte", "MG", "ponto", "local: Colégio Sacre Coeur de Marie (leitura incerta)"),
 "CI-099":  ("Lagoa do Chicão|Chicão", "Matozinhos", "MG", "ponto", "local: Lagoa do Chicão"),
 "SN-0001": ("Cemitério Municipal|Cemitério", "Serra dos Aimorés", "MG", "ponto", "local: imediações do Cemitério Municipal"),
 "SN-0003": ("Bebedouro", "Pedro Leopoldo", "MG", "bairro", "local: localidade de Bebedouro"),
 "SN-0005": ("Represa do Funil|Usina Hidrelétrica do Funil", "Itatiaia", "RJ", "aproximado", "local: perto da Represa do Funil"),
 "SN-0007": ("Massiambu|Maciambu", "Palhoça", "SC", "bairro", "local: na estrada, em Massiambu"),
 "SN-0008": ("Estação Ferroviária de Guaratinguetá", "Guaratinguetá", "SP", "ponto", "local: perto da Estação Ferroviária"),
 "SN-0009": ("Rua Vasco da Gama", "Guaratinguetá", "SP", "rua", "local: Rua Vasco da Gama"),
}
ESTADO = {"SP": "São Paulo", "MG": "Minas Gerais", "RJ": "Rio de Janeiro", "SC": "Santa Catarina", "PE": "Pernambuco"}
CAMPOS = ["caso", "consulta", "lat", "lon", "nome_osm", "tipo_osm", "municipio_osm", "distancia_km", "precisao", "status", "origem", "data_consulta"]

import unicodedata
def norm(t):
    return unicodedata.normalize("NFD", (t or "").lower()).encode("ascii", "ignore").decode()
GENERICAS = {"vila", "rua", "fazenda", "igreja", "paroquia", "colegio", "lagoa", "represa", "usina", "hidreletrica", "estacao",
             "ferroviaria", "cemiterio", "municipal", "aeroporto", "sanatorio", "hospital", "catedral", "jardim", "horto", "florestal"}

def km(a, b, c, d):
    r = 6371; p = math.pi / 180
    x = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 2 * r * math.asin(math.sqrt(x))

def main():
    centro = {}
    for r in csv.DictReader(open(MUN, encoding="utf-8")):
        if r["lat"]: centro[(r["nome_osm"] or r["nome"], r["estado_osm"])] = (float(r["lat"]), float(r["lon"]))
    feitos = {}
    if os.path.exists(CSV):
        for r in csv.DictReader(open(CSV, encoding="utf-8")): feitos[r["caso"]] = r
    hoje = datetime.date.today().isoformat()
    for caso, (lugares, mun, uf, prec, origem) in LUGARES.items():
        if caso in feitos: continue
        c0 = centro.get((mun, ESTADO[uf]))
        linha = dict(caso=caso, consulta="; ".join(lugares.split("|")), lat="", lon="", nome_osm="", tipo_osm="", municipio_osm="", distancia_km="", precisao="", status="nao_encontrado", origem=origem, data_consulta=hoje)
        for lugar in lugares.split("|"):
          if linha["status"] == "ok": break
          q = "%s, %s, %s, Brasil" % (lugar, mun, ESTADO[uf])
          u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": q, "format": "jsonv2", "limit": 5, "addressdetails": 1, "countrycodes": "br"})
          res = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "acervo-sioani-geocode/1.0"}), timeout=30))
          time.sleep(1.1)
          chave = [w for w in norm(lugar).split() if len(w) > 3 and w not in GENERICAS]
          for x in res:
            if chave and not any(w in norm(x.get("name") or "") for w in chave): continue
            if prec == "bairro" and x.get("category") not in ("place", "boundary"): continue   # bairro: só localidade, não pico, loja ou rua
            a = x.get("address") or {}
            m_osm = a.get("city") or a.get("town") or a.get("municipality") or a.get("village") or a.get("county") or ""
            if a.get("state") != ESTADO[uf] or (m_osm != mun and not (caso == "SN-0005" and m_osm == "Resende")): continue
            d = km(c0[0], c0[1], float(x["lat"]), float(x["lon"])) if c0 else None
            if d is not None and d > 40: continue
            linha.update(consulta=q, lat=x["lat"], lon=x["lon"], nome_osm=x.get("name") or x.get("display_name", "")[:60],
                         tipo_osm="%s/%s" % (x.get("category"), x.get("type")), municipio_osm=m_osm,
                         distancia_km="%.1f" % d if d is not None else "", precisao=prec, status="ok")
            break
        feitos[caso] = linha
        print("%-8s %-14s %-38s %s" % (caso, linha["status"], linha["nome_osm"][:38], linha["distancia_km"]))
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS); w.writeheader()
        for k in sorted(feitos): w.writerow(feitos[k])
    print("gravado:", os.path.relpath(CSV, RAIZ))

if __name__ == "__main__":
    main()
