"""Baixa fotos reais com licença livre do Wikimedia Commons para as cenas com `imagem_busca`.

Aceita só domínio público, CC0, CC BY e CC BY-SA. Grava render/public/fotos/<slug>.jpg e fotos/creditos.json
({busca: {arquivo, credito, pagina, licenca, autor}}). O crédito vai na tela e na descrição do vídeo.
Uso: python fotos_commons.py roteiro.json <render/public>
"""
import html, json, os, re, sys, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "fabrica-video-pipeline/1.0 (documentary renders; contact via project page)"}
GENERICAS = {"store", "exterior", "the", "and", "closed", "founder", "inside"}
OK = re.compile(r"^(cc0|public domain|pd|cc by(-sa)? [0-9.]+|cc-by(-sa)?-[0-9.]+)", re.I)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def limpo(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def busca(q):
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:bitmap",
              "gsrnamespace": 6, "gsrlimit": 12, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1920}
    d = json.loads(get(API + "?" + urllib.parse.urlencode(params)))
    paginas = sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    chaves = [w for w in re.findall(r"[a-z0-9]+", q.lower()) if len(w) > 2 and w not in GENERICAS]
    # a foto tem que ser do assunto: o título do arquivo precisa ter as palavras-chave da busca (nome próprio primeiro)
    def acerto(p):
        t = p["title"].lower()
        return sum(w in t for w in chaves)
    paginas = [p for p in paginas if acerto(p) >= max(1, min(2, len(chaves)))]
    paginas.sort(key=lambda p: (-acerto(p), p.get("index", 99)))
    for p in paginas:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata") or {}
        lic = limpo((meta.get("LicenseShortName") or {}).get("value"))
        if not OK.match(lic) or ii.get("width", 0) < 1200:
            continue
        autor = limpo((meta.get("Artist") or {}).get("value")) or "unknown"
        return {"url": ii.get("thumburl") or ii["url"], "pagina": ii.get("descriptionurl"), "licenca": lic, "autor": autor,
                "titulo": p["title"]}
    return None


def main():
    roteiro, pub = sys.argv[1], sys.argv[2]
    d = json.load(open(roteiro))
    pasta = os.path.join(pub, "fotos"); os.makedirs(pasta, exist_ok=True)
    arq_cred = os.path.join(pasta, "creditos.json")
    cred = json.load(open(arq_cred)) if os.path.exists(arq_cred) else {}
    buscas = [c["imagem_busca"] for ch in d["capitulos"] for c in ch["cenas"] if c.get("imagem_busca")]
    for q in buscas:
        if q in cred:
            continue
        r = busca(q)
        if not r:
            print("sem foto livre:", q); continue
        slug = re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")
        open(os.path.join(pasta, slug + ".jpg"), "wb").write(get(r["url"]))
        cred[q] = {"arquivo": f"fotos/{slug}.jpg", "credito": f"Photo: {r['autor'][:80]} / Wikimedia Commons, {r['licenca']}",
                   "pagina": r["pagina"], "licenca": r["licenca"], "autor": r["autor"], "titulo": r["titulo"]}
        print("ok:", q, "->", r["titulo"], r["licenca"])
    json.dump(cred, open(arq_cred, "w"), ensure_ascii=False, indent=1)
    if len(sys.argv) > 3:  # créditos para a descrição do vídeo (licença pede autor + licença + link)
        linhas = [f"{c['credito']} ({c['pagina']})" for c in cred.values()]
        open(sys.argv[3], "w").write(("Photos:\n" + "\n".join(linhas) + "\n") if linhas else "")


if __name__ == "__main__":
    main()
