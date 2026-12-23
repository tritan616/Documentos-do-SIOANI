"""Busca as coordenadas dos lugares do banco no OpenStreetMap (Nominatim) e grava banco/municipios.csv.
Uso, na raiz do acervo, depois de carregar o banco:  python -I banco/geocodificar.py
Só envia o nome do lugar e o estado. Respeita o limite do Nominatim (1 consulta por segundo).
Lugares já presentes no CSV não são consultados de novo. Depois, rode banco/carregar.py para levar as coordenadas ao banco."""
import os, sys, csv, json, time, sqlite3, datetime, urllib.request, urllib.parse

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB = os.path.join(RAIZ, "banco", "sioani.db")
CSV = os.path.join(RAIZ, "banco", "municipios.csv")
sys.stdout.reconfigure(encoding="utf-8")

ESTADO = {"SP": "São Paulo", "MG": "Minas Gerais", "RJ": "Rio de Janeiro", "GB": "Rio de Janeiro", "DF": "Distrito Federal",
          "GO": "Goiás", "SC": "Santa Catarina", "RS": "Rio Grande do Sul", "PR": "Paraná", "CE": "Ceará", "PE": "Pernambuco",
          "PA": "Pará", "PI": "Piauí", "BA": "Bahia", "MT": "Mato Grosso", "ES": "Espírito Santo", "RN": "Rio Grande do Norte"}
ESTADO_ALT = {"MT": ("Mato Grosso", "Mato Grosso do Sul")}      # em 1969 o Mato Grosso incluía o atual Mato Grosso do Sul
# grafias antigas ou de época -> nome atual (só grafia; nenhuma troca de lugar)
GRAFIA = {"Baurú": "Bauru", "Baurú (Vila Antartica)": "Bauru", "Botucatú": "Botucatu", "Itú": "Itu", "Piraçununga": "Pirassununga",
          "Pres. Prudente": "Presidente Prudente", "Olinda": "Olímpia", "Jardim São Vitor": "Jardim São Vítor"}
NAO_CONSULTAR = {"vários", "Várzea...", "Quartel-General da 4ª Zona Aérea", "Minas Gerais (sem cidade)", "Rio Grande do Sul (sem cidade)",
                 "Minas Gerais", "Pernambuco"}
GRAFIA.update({"Passatempo": "Passa Tempo", "Ibiuna": "Ibiúna", "Base dos Afonsos": "Campo dos Afonsos", "Parque dos Afonsos": "Campo dos Afonsos",
               "Pontaporã": "Ponta Porã", "Xavantina": "Nova Xavantina", "Aracariguama": "Araçariguama"})
CAMPOS = ["nome", "uf", "nome_consulta", "lat", "lon", "nome_osm", "tipo_osm", "estado_osm", "status", "data_consulta"]

import unicodedata
def norm(t):
    return unicodedata.normalize("NFD", (t or "").lower()).encode("ascii", "ignore").decode().strip()
# lugares que o OpenStreetMap acha com o mesmo nome, mas que não são o lugar do documento (ou o documento não diz qual é)
NAO_USAR = {("Fazenda Jaraguá", "MG"): "o documento não diz o município; há várias fazendas com esse nome",
            ("Serra Dourada", "GO"): "é uma serra perto da cidade de Goiás, não um município; o distrito com esse nome é outro lugar"}

def classifica(r):
    """status a partir do que o OpenStreetMap devolveu (vale também para linhas já gravadas)"""
    if r["status"] in ("nao_consultado", "nao_encontrado"): return r["status"]
    if (r["nome"], r["uf"].split(",")[0].strip()) in NAO_USAR: return "nao_usar"
    if norm(r["nome_osm"]) != norm(GRAFIA.get(r["nome"], r["nome"])): return "nao_confere"
    cat, tipo = (r["tipo_osm"] + "/").split("/")[:2]
    if tipo in ("city", "town", "municipality", "village") or (cat == "boundary" and tipo == "district"): return "municipio"
    return "bairro"

def lugares():
    c = sqlite3.connect(DB)
    rows = c.execute("""SELECT DISTINCT municipio, uf FROM (
        SELECT municipio, uf FROM caso UNION ALL SELECT municipio, uf FROM caso_documento UNION ALL
        SELECT municipio, uf FROM gravacao UNION ALL SELECT municipio, uf FROM boletim UNION ALL SELECT municipio, uf FROM reportagem
        UNION ALL SELECT nome_citado, uf FROM documento_local)
        WHERE municipio IS NOT NULL AND uf IS NOT NULL""").fetchall()
    c.close()
    return sorted(set(rows))

def consulta(nome, uf, estado=None):
    q = "%s, %s, Brasil" % (nome, estado or ESTADO.get(uf, uf))
    u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "jsonv2", "limit": 8, "addressdetails": 1, "countrycodes": "br"})
    req = urllib.request.Request(u, headers={"User-Agent": "acervo-sioani-geocode/1.0"})
    return q, json.load(urllib.request.urlopen(req, timeout=30))

def main():
    feitos = {}
    if os.path.exists(CSV):
        for r in csv.DictReader(open(CSV, encoding="utf-8")): feitos[(r["nome"], r["uf"])] = r
    hoje = datetime.date.today().isoformat()
    for nome, uf in lugares():
        if (nome, uf) in feitos: continue
        uf1 = uf.split(",")[0].strip()
        nome_c = GRAFIA.get(nome, nome)
        if nome in NAO_CONSULTAR or uf1 not in ESTADO:
            feitos[(nome, uf)] = dict(nome=nome, uf=uf, nome_consulta="", lat="", lon="", nome_osm="", tipo_osm="", estado_osm="",
                                     status="nao_consultado", data_consulta=hoje); continue
        esperado = ESTADO_ALT.get(uf1, (ESTADO[uf1],))
        for est in esperado:                       # em 1969 o Mato Grosso incluía o atual Mato Grosso do Sul: tenta os dois
            q, res = consulta(nome_c, uf1, est); time.sleep(1.1)
            bons = [x for x in res if (x.get("address") or {}).get("state") in esperado]
            if any(x.get("category") in ("boundary", "place") for x in bons): break
        if bons:
            bons.sort(key=lambda x: 0 if (x.get("category") in ("boundary", "place") and x.get("type") in ("administrative", "city", "town", "village", "municipality")) else 1)
            x = bons[0]
            tipo = "%s/%s" % (x.get("category"), x.get("addresstype") or x.get("type"))
            status = "municipio" if x.get("addresstype") in ("city", "town", "municipality", "village") and x.get("category") == "boundary" else "outro_lugar"
            feitos[(nome, uf)] = dict(nome=nome, uf=uf, nome_consulta=q, lat=x["lat"], lon=x["lon"], nome_osm=x.get("name") or "",
                                     tipo_osm=tipo, estado_osm=x["address"].get("state", ""), status=status, data_consulta=hoje)
        else:
            feitos[(nome, uf)] = dict(nome=nome, uf=uf, nome_consulta=q, lat="", lon="", nome_osm="", tipo_osm="", estado_osm="",
                                     status="nao_encontrado", data_consulta=hoje)
        r = feitos[(nome, uf)]; print("%-28s %-12s %-14s %s" % (nome, uf, r["status"], r["nome_osm"]))
    for uf, nome_estado in sorted({(u.split(",")[0].strip(), ESTADO[u.split(",")[0].strip()]) for _, u in lugares()
                                   if u.split(",")[0].strip() in ESTADO and u.split(",")[0].strip() != "GB"}):
        if (nome_estado + " (estado)", uf) in feitos: continue
        q = "%s, Brasil" % nome_estado
        u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": q, "format": "jsonv2", "limit": 1, "featuretype": "state", "countrycodes": "br"})
        res = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "acervo-sioani-geocode/1.0"}), timeout=30)); time.sleep(1.1)
        feitos[(nome_estado + " (estado)", uf)] = dict(nome=nome_estado + " (estado)", uf=uf, nome_consulta=q, lat=res[0]["lat"] if res else "", lon=res[0]["lon"] if res else "",
                                         nome_osm=res[0].get("name", "") if res else "", tipo_osm="boundary/state", estado_osm=nome_estado,
                                         status="estado" if res else "nao_encontrado", data_consulta=hoje)
        print("%-28s %-12s %-14s" % (nome_estado, uf, feitos[(nome_estado + " (estado)", uf)]["status"]))
    for k, r in feitos.items():
        if r["status"] != "estado": r["status"] = classifica(r)
    with open(CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS); w.writeheader()
        for k in sorted(feitos): w.writerow(feitos[k])
    print("gravado:", os.path.relpath(CSV, RAIZ))

if __name__ == "__main__":
    main()
