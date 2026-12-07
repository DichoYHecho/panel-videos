"""Sondeo de fuentes para el vídeo largo semanal (solo lee, no escribe nada).
Comprueba: Wikisource (Reina-Valera 1909), Wikipedia, Commons y Gemini."""
import os, json, requests

UA = {"User-Agent": "DichoYHechoBot/1.1 (https://www.instagram.com/dichoyhechoo_/; dichoyhecho66@gmail.com) GitHubActions"}
out = []

def log(t=""):
    print(t); out.append(t)

def api(host, **p):
    p.update(format="json", formatversion=2)
    r = requests.get(f"https://{host}/w/api.php", params=p, headers=UA, timeout=40)
    r.raise_for_status()
    return r.json()

# 1. Wikisource: estructura de la Reina-Valera 1909
log("## 1. Wikisource · Reina-Valera 1909 (Lucas)")
try:
    j = api("es.wikisource.org", action="query", list="allpages",
            apprefix="Biblia Reina-Valera 1909/Lucas", aplimit=60)
    titulos = [x["title"] for x in j["query"]["allpages"]]
    log(f"Páginas con ese prefijo: {len(titulos)}")
    for t in titulos[:25]: log(f"- {t}")
    cand = [t for t in titulos if t.endswith("15")] or titulos[:1]
    if cand:
        j = api("es.wikisource.org", action="parse", page=cand[0], prop="wikitext")
        w = j["parse"]["wikitext"]
        log(f"\nWikitexto de «{cand[0]}» ({len(w)} caracteres), primeros 700:")
        log("```\n" + w[:700] + "\n```")
except Exception as e:
    log(f"ERROR Wikisource: {e}")

# 2. Wikipedia: texto y enlace al artículo en español
log("\n## 2. Wikipedia · The Return of the Prodigal Son")
titulo = "The Return of the Prodigal Son"
try:
    j = api("en.wikipedia.org", action="query", prop="extracts|langlinks|pageimages",
            explaintext=1, exlimit=1, lllang="es", redirects=1, titles=titulo,
            piprop="original|name", pilicense="free")
    p = j["query"]["pages"][0]
    log(f"Extracto: {len(p.get('extract',''))} caracteres. Empieza: {p.get('extract','')[:300]!r}")
    log(f"Artículo en español: {p.get('langlinks')}")
    log(f"Imagen libre: {p.get('original')} · nombre: {p.get('pageimage')}")
    if p.get("pageimage"):
        j2 = api("en.wikipedia.org", action="query", prop="imageinfo", iiprop="extmetadata",
                 iiextmetadatafilter="Artist|LicenseShortName|ImageDescription",
                 titles="File:" + p["pageimage"])
        log("Licencia/autor: " + json.dumps(j2["query"]["pages"][0]["imageinfo"][0]["extmetadata"], ensure_ascii=False)[:500])
except Exception as e:
    log(f"ERROR Wikipedia: {e}")

# 3. Gemini
log("\n## 3. Gemini (texto)")
k = os.environ.get("GEMINI_API_KEY")
if not k:
    log("Falta el secret GEMINI_API_KEY")
else:
    for m in ("gemini-3.5-flash-lite", "gemini-3.5-flash"):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              headers={"x-goog-api-key": k, "Content-Type": "application/json"},
                              json={"contents": [{"parts": [{"text": "Responde solo: OK"}]}]}, timeout=60)
            log(f"{m}: HTTP {r.status_code}")
        except Exception as e:
            log(f"{m}: ERROR {e}")

if os.environ.get("GITHUB_STEP_SUMMARY"):
    open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write("\n".join(out) + "\n")
