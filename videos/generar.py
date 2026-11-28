"""Crea el vídeo de cada publicación que aún no lo tiene y lo sube a Airtable (campo «Vídeo»).

- Lee en Publicaciones las que no están «Publicado» y no tienen vídeo (las más antiguas primero).
- Busca su cita en la tabla Citas para sacar la Fuente (gancho) y la foto (Foto manual o Wikipedia).
- El crédito de la foto sale del campo «Crédito foto» de la publicación (el que reviso yo).
- Si el crédito tiene «[...]» (pendiente de revisar), se salta esa publicación y se reintenta otro día.
- Formato B (11 oct 2026): «Quién era» sale de Wikidata en español la primera vez y se guarda en la
  publicación para que lo revise; si lo corrijo, uso mi texto. Las autoras se leen con voz femenina
  (sharvard, CC BY 3.0, citada en el vídeo). Si Wikidata no contesta, se salta y se reintenta otro día.
- Créditos (15 oct 2026): antes de hacer el vídeo se limpia el crédito que trae Make («Unknown author»
  repetido, fechas, «restored by…», plantillas «(PD-…)») y se corrige también la línea «Foto:» del
  Caption, en la misma llamada a Airtable. Si no hay foto del autor (ni Foto manual ni foto libre en
  Wikipedia, o la de Wikipedia es un dibujo .svg) o el crédito está vacío, se marca con «[…]» para que
  salga en «Avisos» y no se hace el vídeo hasta que lo revise.

- Voz (23 oct 2026, fase V2): Gemini «Koda» para los autores y «Kore» para las autoras (ver tts.py). Si no
  hay voz de Gemini, no se hace el vídeo y la repesca lo reintenta. Los vídeos hechos con la voz de antes
  (sin «-v2» en el nombre del archivo) se rehacen y se cambia el adjunto: la publicación nunca se queda sin vídeo.

Variables: AIRTABLE_TOKEN y GEMINI_API_KEY (secrets de GitHub), REHACER (1 por defecto), LIMITE (máximo de vídeos por ejecución),
PRUEBA_LOCAL (opcional: JSON con publicaciones de prueba; no toca Airtable, Wikipedia ni Wikidata)."""
import base64, difflib, html, json, os, re, subprocess, sys, tempfile, time, unicodedata, urllib.parse
import requests
from comun import frases, gancho
from tts import sintetizar, SinVoz, ULTIMO, MODELOS, _agotados

BASE = "appeuC0uIAlqqp1h9"
T_PUB = "tbl7ynqI9bJrWtR0m"      # Publicaciones
T_CITAS = "tbluECdgOggDiZIFJ"    # Citas
CAMPO_VIDEO = "Vídeo"
CAMPO_TITULO = "Título vídeo"    # título para YouTube (lo puedo corregir en la revisión)
CAMPO_QUIEN = "Quién era"        # línea bajo el autor (de Wikidata; la puedo corregir en la revisión)
CAMPO_CREDITO = "Crédito foto"
SIN_FOTO = "[Sin foto libre del autor: añade una Foto manual]"
REVISA = "[Revisa el crédito de la foto]"
UA = "DichoYHechoBot/1.1 (https://www.instagram.com/dichoyhechoo_/; dichoyhecho66@gmail.com) GitHubActions"
AQUI = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ.get("AIRTABLE_TOKEN", "")
LIMITE = int(os.environ.get("LIMITE") or 12)
PRUEBA = os.environ.get("PRUEBA_LOCAL")
MUJER = {"Q6581072", "Q1052281"}  # Wikidata P21: mujer, mujer trans
REHACER = os.environ.get("REHACER", "1") == "1"
# Formato del vídeo (21 nov 2026). «clasico» = render.py (el de siempre); «quiz» = «¿Quién escribió esto?» con
# Remotion (quiz.py). Se elige con la variable del repositorio FORMATO (Settings › Variables); por defecto, clásico.
FORMATO = (os.environ.get("FORMATO") or "clasico").strip().lower()
# Marca del archivo: los vídeos que no la llevan se rehacen (después de los que no tienen vídeo)
# -v2: voz de Gemini (23 oct 2026). Los quiz nuevos ya salen con voz en castellano (27 nov 2026), pero los ya hechos
# NO se rehacen todavía: se rehará todo junto cuando entren el gancho «¿Sabías que…?» y los motion graphics, para no
# gastar la voz dos veces (decisión de Adrià, 27 nov).
MARCA = "-quiz" if FORMATO == "quiz" else "-v2"
# 28 nov 2026: FORMATO=mixto → frase célebre (clásico) y quiz ALTERNADOS por orden de creación, para que Make
# (que publica la aprobada más antigua a las 20:00 y a las 02:00) saque 1 de cada al día. Los vídeos ya hechos
# conservan su formato; FORMATO y MARCA se fijan para cada publicación antes de hacer su vídeo.
MIXTO = FORMATO == "mixto"
if MIXTO:
    FORMATO, MARCA = "clasico", "-v2"
BANCO = []  # formato quiz: [(Autor, título Wikipedia)] de toda la tabla Citas (de ahí salen las opciones falsas)
FORMATOS = {}  # formato mixto: {rec_id: 'quiz' | 'clasico'}


def formato_de_cada(regs):
    """{rec_id: 'quiz' | 'clasico'}: el de su vídeo si ya lo tiene; si no, el contrario de la anterior."""
    out, ultimo = {}, "quiz"
    for r in regs:  # ya vienen por «Fecha de Creación»
        nombres = " ".join(a.get("filename") or "" for a in r["fields"].get(CAMPO_VIDEO) or [])
        f = "quiz" if "-quiz.mp4" in nombres else "clasico" if "-v2.mp4" in nombres else ("clasico" if ultimo == "quiz" else "quiz")
        out[r["id"]] = ultimo = f
    return out


def fijar_formato(f):
    global FORMATO, MARCA
    FORMATO, MARCA = f, ("-quiz" if f == "quiz" else "-v2")


# ---------- Airtable ----------
def pedir(method, url, **kw):
    for _ in range(4):
        r = requests.request(method, url, headers={"Authorization": f"Bearer {TOKEN}"}, timeout=90, **kw)
        if r.status_code == 429:          # demasiadas peticiones: Airtable pide esperar 30 s
            time.sleep(31); continue
        if r.status_code >= 400:
            raise RuntimeError(f"Airtable {r.status_code}: {r.text[:300]}")
        return r.json()
    raise RuntimeError("Airtable sigue contestando 429")


def listar(tabla, campos, formula=None, orden=None):
    regs, params = [], [("pageSize", "100")] + [("fields[]", c) for c in campos]
    if formula: params.append(("filterByFormula", formula))
    if orden: params += [("sort[0][field]", orden), ("sort[0][direction]", "asc")]
    offset = None
    while True:
        p = params + ([("offset", offset)] if offset else [])
        d = pedir("GET", f"https://api.airtable.com/v0/{BASE}/{tabla}", params=p)
        regs += d["records"]
        offset = d.get("offset")
        if not offset: return regs


def actualizar(cambios):
    """cambios = [(rec_id, {campo: valor})]; de 10 en 10 (máximo de Airtable por petición)."""
    for i in range(0, len(cambios), 10):
        lote = [{"id": r, "fields": f} for r, f in cambios[i:i + 10]]
        pedir("PATCH", f"https://api.airtable.com/v0/{BASE}/{T_PUB}", json={"records": lote})


def titulo_video(frase, autor):
    """Título de YouTube (máx. 100), con lo que la gente busca: Frase de Autor: «cita»;
    si no cabe, Frase de Autor: «principio de la cita…» (desde el 11 de octubre de 2026)."""
    base = f"Frase de {autor}: «"
    if len(base) + len(frase) + 1 <= 100:
        return f"{base}{frase}»"
    corte = frase[:100 - len(base) - 2].rsplit(" ", 1)[0].rstrip(",;:.¿¡ ")
    return f"{base}{corte}…»"


def titulo_quiz(frase, nombres):
    """Formato quiz (22 nov 2026): los TRES nombres de las opciones van en el título (son lo que la gente busca y
    lo que ve en los Shorts que ya le gustan: «Frase de Voltaire…»), sin decir cuál es el correcto.
    «¿Frase de A, B o C? «cita»» (máx. 100). Los nombres siempre enteros; si no cabe, se corta la cita con «…»."""
    base = f"¿Frase de {nombres[0]}, {nombres[1]} o {nombres[2]}? «"
    if len(base) + len(frase) + 1 <= 100:
        return f"{base}{frase}»"
    if len(base) > 80:
        return base.rstrip(" «")
    corte = frase[:100 - len(base) - 2].rsplit(" ", 1)[0].rstrip(",;:.¿¡ ")
    return f"{base}{corte}…»"


def etiqueta(nombre):
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower()
    return "#" + re.sub(r"[^a-z0-9]", "", s)


def caption_quiz(frase, nombres, creditos, fuente):
    """Descripción del quiz SIN destripar la respuesta: los tres nombres por igual (también en las fotos y en los
    hashtags) y la fuente al final, avisando de que la contiene. `creditos` = {nombre: crédito de su foto}."""
    def limpio(c):  # «Elliott &amp; Fry (Public domain)» → «Elliott & Fry (dominio público)»
        c = html.unescape(c or "")
        return re.sub(r"\bUnknown( author)?\b", "autor desconocido", re.sub(r"Public domain", "dominio público", c, flags=re.I))
    fotos = "; ".join(f"{n}: {limpio(creditos.get(n, ''))}" for n in nombres)
    # máximo 5 (el aviso «Más de 5 hashtags» de Airtable): los 3 autores (lo que la gente busca) y 2 del formato
    tags = ["#quiz", "#frasescelebres"] + [etiqueta(n) for n in nombres]
    return (f"¿{nombres[0]}, {nombres[1]} o {nombres[2]}? Escribe tu respuesta en los comentarios 👇\n"
            "La solución, al final del vídeo.\n\n"
            f"«{frase}»\n\n"
            f"Fotos: {fotos}\n"
            f"Fuente de la frase (contiene la respuesta): {fuente}\n\n"
            + " ".join(tags))


def subir_video(rec_id, ruta, nombre):
    datos = open(ruta, "rb").read()
    if len(datos) > 5_000_000:
        raise RuntimeError(f"el vídeo pesa {len(datos) / 1e6:.1f} MB (máximo 5)")
    campo = urllib.parse.quote(CAMPO_VIDEO)
    d = pedir("POST", f"https://content.airtable.com/v0/{BASE}/{rec_id}/{campo}/uploadAttachment",
              json={"contentType": "video/mp4", "filename": nombre, "file": base64.b64encode(datos).decode()})
    # Id del adjunto nuevo (para quitar el vídeo viejo cuando se rehace): el último con ese nombre
    adj = [a for v in (d.get("fields") or {}).values() if isinstance(v, list) for a in v
           if isinstance(a, dict) and a.get("filename") == nombre]
    if not adj:
        reg = pedir("GET", f"https://api.airtable.com/v0/{BASE}/{T_PUB}/{rec_id}")
        adj = [a for a in reg["fields"].get(CAMPO_VIDEO, []) if a.get("filename") == nombre]
    return adj[-1]["id"] if adj else None


# ---------- Crédito de la foto (15 oct 2026) ----------
def limpiar_credito(c):
    """Limpia el crédito que trae Make de Wikimedia Commons. Si tiene «[» (pendiente), no lo toca."""
    if not c or "[" in c:
        return c
    s = re.sub(r"\s+", " ", c).strip()
    s = re.sub(r"(?:Unknown author)+", "Autor desconocido", s, flags=re.I)
    s = re.sub(r"\b(?:Unknown photographer|Unknown|Anonymous)\b", "Autor desconocido", s, flags=re.I)
    s = re.sub(r"(Autor desconocido)(?:\s*\1)+", r"\1", s)
    s = re.sub(r",?\s*\brestored by\b.*?(?=\s*\((?:CC|GFDL)|$)", "", s, flags=re.I)
    s = re.sub(r"\s*\bactive\s+(?:c\.\s*)?\d{3,4}\s*[-–]\s*\d{3,4}", "", s, flags=re.I)
    s = re.sub(r"\s*\((?:c\.\s*)?\d{3,4}\s*[-–]\s*(?:c\.\s*)?\d{3,4}\)", "", s)
    s = re.sub(r"\s*\(PD[-\w ]*\)", "", s)
    s = re.sub(r"\bThe Nobel Foundation\b", "Fundación Nobel", s)
    s = re.sub(r"\s{2,}", " ", s).strip(" ,;")
    return s or c


def caption_con_credito(cap, cred):
    """Pone «Foto: cred» en el Caption: cambia la línea «Foto:» o, si no hay, la añade tras «Fuente:»."""
    if not cap or not cred:
        return cap
    lineas = cap.split("\n")
    for i, l in enumerate(lineas):
        if l.startswith("Foto:"):
            lineas[i] = f"Foto: {cred}"
            return "\n".join(lineas)
    for i, l in enumerate(lineas):
        if l.startswith("Fuente:"):
            lineas.insert(i + 1, f"Foto: {cred}")
            return re.sub(r"\n{3,}", "\n\n", "\n".join(lineas))
    return cap


def cambios_credito(pub, nuevo):
    """Campos a cambiar en Airtable si el crédito nuevo es distinto del que hay."""
    viejo = (pub.get(CAMPO_CREDITO) or "").strip()
    if not nuevo or nuevo == viejo:
        return {}
    cambios = {CAMPO_CREDITO: nuevo}
    cap = pub.get("Caption") or ""
    cap_nuevo = caption_con_credito(cap, nuevo)
    if cap_nuevo != cap:
        cambios["Caption"] = cap_nuevo
    return cambios


# ---------- Datos de la cita, foto y Wikidata ----------
def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"[\W_]+", "", s)


def buscar_cita(pub, citas):
    f = norm(pub.get("Frase"))
    for c in citas:
        if norm(c["fields"].get("Cita")) == f:
            return c["fields"]
    # Si corregí una errata en la Frase: la más parecida del mismo autor
    mismos = [c["fields"] for c in citas if norm(c["fields"].get("Autor")) == norm(pub.get("Autor"))]
    mejor = max(mismos, key=lambda c: difflib.SequenceMatcher(None, norm(c.get("Cita")), f).ratio(), default=None)
    if mejor and difflib.SequenceMatcher(None, norm(mejor.get("Cita")), f).ratio() >= 0.85:
        return mejor
    return None


def descargar(url, ruta, ua=True):
    r = requests.get(url, headers={"User-Agent": UA} if ua else {}, timeout=60)
    r.raise_for_status()
    open(ruta, "wb").write(r.content)
    return ruta


def foto_wikipedia(titulo):
    """Foto principal del artículo, solo si tiene licencia libre (igual que el escenario 1).
    Si es un dibujo .svg (caracteres, escudos, firmas) no sirve como foto del autor."""
    if not titulo: return None
    r = requests.get("https://en.wikipedia.org/w/api.php", headers={"User-Agent": UA}, timeout=30, params={
        "action": "query", "format": "json", "formatversion": "2", "prop": "pageimages",
        "piprop": "thumbnail|name", "pithumbsize": "1600", "pilicense": "free", "redirects": "1",
        "titles": titulo})
    r.raise_for_status()
    pags = r.json().get("query", {}).get("pages", [])
    if not pags or pags[0].get("pageimage", "").lower().endswith(".svg"):
        return None
    return pags[0].get("thumbnail", {}).get("source")


def limpiar_quien(desc):
    """«pintor neerlandés (1853-1890)» → «Pintor neerlandés (1853-1890)»; como mucho 80 caracteres."""
    d = re.sub(r"\s+", " ", (desc or "").replace("–", "-").replace("—", "-")).strip().rstrip(".;,")
    if len(d) > 80:  # primero se quitan las fechas entre paréntesis; si aún no cabe, se corta en una coma
        d = re.sub(r"\s*\([^)]*\)", "", d).strip()
    if len(d) > 80:
        trozo = d[:80]
        d = (trozo.rsplit(", ", 1)[0] if trozo.rfind(", ") >= 25 else trozo.rsplit(" ", 1)[0]).rstrip(".;, ")
    return d[:1].upper() + d[1:]


def wikidata(titulo):
    """(quién era, es mujer) desde Wikidata, a partir del título del artículo en en.wikipedia.org.
    Lanza un error si Wikidata no contesta (para reintentarlo otro día)."""
    if not titulo: return "", False
    api = "https://www.wikidata.org/w/api.php"
    r = requests.get(api, headers={"User-Agent": UA}, timeout=30, params={
        "action": "wbgetentities", "format": "json", "sites": "enwiki", "titles": titulo,
        "props": "descriptions", "languages": "es", "redirects": "yes", "normalize": "1"})
    r.raise_for_status()
    ents = [e for k, e in r.json().get("entities", {}).items() if k.startswith("Q")]
    if not ents: return "", False
    qid = ents[0]["id"]
    desc = ents[0].get("descriptions", {}).get("es", {}).get("value", "")
    r = requests.get(api, headers={"User-Agent": UA}, timeout=30, params={
        "action": "wbgetclaims", "format": "json", "entity": qid, "property": "P21"})
    r.raise_for_status()
    sexo = {c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id")
            for c in r.json().get("claims", {}).get("P21", [])}
    return limpiar_quien(desc), bool(sexo & MUJER)


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40] or "video"


# ---------- Un vídeo ----------
def hacer_video(rec_id, pub, cita, tmp):
    frase, autor = pub["Frase"].strip(), pub["Autor"].strip()
    credito = limpiar_credito((pub.get(CAMPO_CREDITO) or "").strip())
    if "[" in credito:
        return "saltada", f"el crédito está pendiente de revisar: «{credito}»", {}

    # Foto: manual > Wikipedia. Sin foto del autor no se hace el vídeo (se marca para revisarlo).
    foto = None
    if cita.get("foto_local"):
        foto = cita["foto_local"]
    elif cita.get("Foto manual"):
        foto = descargar(cita["Foto manual"][0]["url"], os.path.join(tmp, "foto.jpg"), ua=False)
    elif not PRUEBA:
        url = foto_wikipedia(cita.get("Wikipedia"))
        if url:
            foto = descargar(url, os.path.join(tmp, "foto.jpg"))
    if not foto:
        return "saltada", "no hay foto del autor (añade una Foto manual)", cambios_credito(pub, SIN_FOTO)
    if not credito:
        return "saltada", "el crédito de la foto está vacío", cambios_credito(pub, REVISA)
    cambios = cambios_credito(pub, credito)

    # Quién era y voz (Wikidata); si ya escribí «Quién era», se respeta mi texto
    if PRUEBA:
        quien_wd, mujer = pub.get("quien_wd", ""), pub.get("mujer", False)
    else:
        try:
            quien_wd, mujer = wikidata(cita.get("Wikipedia"))
        except requests.RequestException as e:
            return "saltada", f"Wikidata no contesta ({str(e)[:120]}); se reintenta otro día", cambios
    quien = (pub.get(CAMPO_QUIEN) or "").strip() or quien_wd
    if not (pub.get(CAMPO_QUIEN) or "").strip() and quien:
        cambios[CAMPO_QUIEN] = quien

    if FORMATO == "quiz":
        return hacer_quiz(rec_id, pub, cita, frase, autor, quien, mujer, foto, credito, cambios, tmp)

    # Voz (gancho + cita + autor) y música
    g_txt, _ = gancho(autor, cita.get("Fuente", ""))
    trozos = [g_txt] + frases(frase) + [autor + "."]
    try:
        tv = sintetizar(trozos, os.path.join(tmp, "voz.wav"), os.path.join(tmp, "voz.json"),
                        voz="f" if mujer else "m", rapido=(0,))
    except SinVoz as e:  # sin la voz de Gemini no se hace el vídeo: la repesca lo reintenta otro día
        return "saltada", f"sin voz de Gemini ({str(e)[:160]}); se reintenta otro día", cambios
    dur_musica = 0.12 + tv[-1]["fin"] + 4
    semilla = sum(rec_id.encode()) % 1000
    subprocess.run([sys.executable, os.path.join(AQUI, "musica.py"), os.path.join(tmp, "musica.wav"),
                    f"{dur_musica:.2f}", str(semilla)], check=True, stdout=subprocess.DEVNULL)

    salida = os.path.join(tmp, f"{slug(autor)}-{rec_id[-6:]}{MARCA}.mp4")
    cfg = {"cita": frase, "autor": autor, "fuente": cita.get("Fuente", ""), "quien": quien,
           "credito": f"Foto: {credito}", "credito_voz": "",
           "foto": foto, "voz_wav": os.path.join(tmp, "voz.wav"), "voz_json": os.path.join(tmp, "voz.json"),
           "musica": os.path.join(tmp, "musica.wav"), "salida": salida}
    json.dump(cfg, open(os.path.join(tmp, "cfg.json"), "w"), ensure_ascii=False)
    r = subprocess.run([sys.executable, os.path.join(AQUI, "render.py"), os.path.join(tmp, "cfg.json")],
                       check=True, capture_output=True, text=True)
    info = json.loads(r.stdout.strip().splitlines()[-1])
    info["voz"] = f"{ULTIMO.get('voz')} ({ULTIMO.get('modelo')}, subtítulos por {ULTIMO.get('metodo')})"
    info["quien"] = quien
    info["credito"] = credito
    return "ok", info, cambios


def hacer_quiz(rec_id, pub, cita, frase, autor, quien, mujer, foto, credito, cambios, tmp):
    """Formato quiz (quiz.py + Remotion). Sin la voz buena de Gemini o sin opciones con foto, se salta y la repesca
    lo reintenta. Añade al Caption los créditos de las fotos de las otras opciones (en el vídeo no sale ninguno)."""
    import quiz
    from tts import SinVoz as _SinVoz
    if not BANCO:
        return "saltada", "formato quiz sin banco de citas (¿PRUEBA_LOCAL?)", cambios
    try:
        props, desc = quiz.preparar(rec_id, frase, autor, cita, quien, mujer, foto, BANCO, tmp)
    except _SinVoz as e:
        return "saltada", f"sin voz de Gemini ({str(e)[:160]}); se reintenta otro día", cambios
    except (RuntimeError, requests.RequestException) as e:
        return "saltada", f"quiz: {str(e)[:160]}; se reintenta otro día", cambios
    salida = os.path.join(tmp, f"{slug(autor)}-{rec_id[-6:]}{MARCA}.mp4")
    mb, dur = quiz.renderizar(props, salida, tmp, sum(rec_id.encode()) % 1000)
    # descripción propia del quiz (la del formato clásico dice el autor y destriparía la respuesta)
    creditos = {c.split(": ", 1)[0]: limpiar_credito(c.split(": ", 1)[1]) for c in desc["creditos_opciones"] if ": " in c}
    creditos[autor] = limpiar_credito(credito or "")
    cap_nuevo = caption_quiz(frase, desc["opciones"], creditos, cita.get("Fuente", ""))
    if cap_nuevo != (pub.get("Caption") or ""):
        cambios["Caption"] = cap_nuevo
    info = {"salida": salida, "duracion": dur, "mb": mb, "titulo": titulo_quiz(frase, desc["opciones"]),
            "gancho": f"quiz {' / '.join(desc['opciones'])} (correcta {desc['letra_correcta']}, tema {desc['tema']})",
            "voz": f"{ULTIMO.get('voz')} ({ULTIMO.get('modelo')}, {ULTIMO.get('metodo')})", "quien": quien, "credito": credito}
    return "ok", info, cambios


def main():
    if PRUEBA:
        pubs = json.load(open(PRUEBA))
        pendientes = [(p["id"], p) for p in pubs]
        citas = None
    else:
        if not TOKEN:
            sys.exit("Falta el secret AIRTABLE_TOKEN")
        regs = listar(T_PUB, ["Frase", "Autor", CAMPO_CREDITO, "Caption", "Estado", CAMPO_VIDEO, CAMPO_TITULO,
                              CAMPO_QUIEN], formula="{Estado}!='Publicado'", orden="Fecha de Creación")
        # Títulos que faltan en vídeos ya hechos
        sin_titulo = [(r["id"], {CAMPO_TITULO: titulo_video(r["fields"]["Frase"].strip(), r["fields"].get("Autor", "").strip())})
                      for r in regs if r["fields"].get(CAMPO_VIDEO) and not r["fields"].get(CAMPO_TITULO)
                      and r["fields"].get("Frase")]
        if sin_titulo:
            actualizar(sin_titulo)
            print(f"Títulos de YouTube añadidos a {len(sin_titulo)} vídeo(s) ya hechos.")
        pendientes = [(r["id"], r["fields"]) for r in regs if not r["fields"].get(CAMPO_VIDEO) and r["fields"].get("Frase")]
        # Fase V2: los vídeos con la voz de antes se rehacen, después de los que no tienen vídeo
        marcas = ("-quiz.mp4", "-v2.mp4") if MIXTO else (MARCA + ".mp4",)
        rehacer = [(r["id"], r["fields"]) for r in regs if REHACER and r["fields"].get("Frase") and r["fields"].get(CAMPO_VIDEO)
                   and not any(m in (a.get("filename") or "") for a in r["fields"][CAMPO_VIDEO] for m in marcas)]
        FORMATOS.update(formato_de_cada(regs) if MIXTO else {})
        if MIXTO:
            print("Formato mixto: " + ", ".join(f"{p.get('Autor', '?')}={FORMATOS[i]}" for i, p in pendientes + rehacer))
        print(f"Publicaciones sin vídeo: {len(pendientes)}; con la voz de antes: {len(rehacer)}. "
              f"Se harán como mucho {LIMITE}.")
        # primero las aprobadas que esperan su quiz (24 nov 2026): son las siguientes en publicarse
        rehacer.sort(key=lambda x: x[1].get("Estado") != "Aprobado (falta quiz)")
        pendientes += rehacer
        citas = listar(T_CITAS, ["Cita", "Autor", "Wikipedia", "Fuente", "Foto manual"]) if pendientes else []
        if FORMATO == "quiz" or MIXTO:
            BANCO[:] = list(dict.fromkeys((c["fields"].get("Autor", "").strip(), c["fields"].get("Wikipedia"))
                                          for c in citas if c["fields"].get("Wikipedia")))
            print(f"Formato quiz: {len(BANCO)} autores en el banco para las opciones.")

    if (FORMATO == "quiz" or MIXTO) and not PRUEBA and pendientes:
        # 1.ª pasada (24 nov 2026): se preparan los Shorts sin pedir la voz, apuntando sus textos; luego se piden
        # varios Shorts en cada petición a Gemini (tts.precargar_quiz) y la 2.ª pasada (la normal) los encuentra en caché.
        import tts
        tts.DIFERIR = []
        for rec_id, pub in pendientes[:LIMITE]:
            if MIXTO:
                if FORMATOS.get(rec_id) != "quiz":
                    continue
                fijar_formato("quiz")
            try:
                cita = buscar_cita(pub, citas)
                if cita is not None:
                    with tempfile.TemporaryDirectory() as tmp:
                        hacer_video(rec_id, pub, cita, tmp)  # se para al pedir la voz; no se escribe nada
            except Exception as e:
                print(f"  (1.ª pasada) {pub.get('Autor')}: {str(e)[:120]}", flush=True)
        diferidas, tts.DIFERIR = tts.DIFERIR, None
        if diferidas:
            print(f"Voz: {len(diferidas)} Shorts sin voz guardada; se piden en lotes de {tts.POR_LOTE}.", flush=True)
            print(f"Voz: {tts.precargar_quiz(diferidas)} Shorts con voz lista.", flush=True)

    filas, errores, hechos = [], 0, 0
    for rec_id, pub in pendientes:
        if hechos >= LIMITE or len(_agotados) >= len(MODELOS): break  # sin cupo de voz: otro día
        autor = pub.get("Autor", "?")
        t0 = time.time()
        if MIXTO:
            fijar_formato(FORMATOS.get(rec_id, "clasico"))
        try:
            cita = pub if PRUEBA else buscar_cita(pub, citas)
            if cita is None:
                raise RuntimeError("no encuentro su cita en la tabla Citas")
            with tempfile.TemporaryDirectory() as tmp:
                estado, info, cambios = hacer_video(rec_id, pub, cita, tmp)
                if estado == "ok":
                    if PRUEBA:
                        os.makedirs("salida_prueba", exist_ok=True)
                        os.replace(info["salida"], os.path.join("salida_prueba", os.path.basename(info["salida"])))
                    else:
                        nuevo = subir_video(rec_id, info["salida"], os.path.basename(info["salida"]))
                        if pub.get(CAMPO_VIDEO) and nuevo:  # rehecho: se queda solo el vídeo nuevo
                            cambios[CAMPO_VIDEO] = [{"id": nuevo}]
                        cambios[CAMPO_TITULO] = (info["titulo"] if FORMATO == "quiz"
                                                 else titulo_video(pub["Frase"].strip(), autor.strip()))
                        if FORMATO == "quiz" and pub.get("Estado") == "Aprobado (falta quiz)":
                            cambios["Estado"] = "Aprobado"  # ya tiene su quiz: vuelve a la cola de Make
                        actualizar([(rec_id, cambios)])  # título, crédito y «Quién era»: 1 sola llamada
                    hechos += 1
                    msg = (f"{info['duracion']} s, {info['mb']} MB, voz {info['voz']}, "
                           f"{time.time() - t0:.0f} s de montaje · {info['gancho']} · {info['quien'] or '(sin «Quién era»)'}"
                           f" · Foto: {info['credito']}")
                else:
                    msg = info
                    if cambios and not PRUEBA:  # p. ej. sin foto: se marca para que salga en «Avisos»
                        actualizar([(rec_id, cambios)])
                        msg += f" · marcado en Airtable: {cambios.get(CAMPO_CREDITO, '')}"
        except Exception as e:  # una publicación con problemas no para las demás
            estado, msg, errores = "error", str(e)[:300], errores + 1
        print(f"[{estado}] {autor} ({rec_id}): {msg}", flush=True)
        filas.append(f"| {autor} | {estado} | {msg} |")

    resumen = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen:
        with open(resumen, "a") as f:
            f.write(f"### Vídeos creados: {hechos}\n\n| Autor | Estado | Detalle |\n|---|---|---|\n" + "\n".join(filas) + "\n")
    if errores:
        sys.exit(f"{errores} publicación(es) con error")


if __name__ == "__main__":
    main()
