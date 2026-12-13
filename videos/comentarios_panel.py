"""Panel central de comentarios (13 dic 2026): trae los comentarios de las redes a la tabla «Comentarios» de
Airtable (base «Formatos DyH»), deja 3 respuestas sugeridas y envía las que Adrià marca como «Enviar».

Cada ejecución:
1. TRAER: comentarios nuevos de los últimos Shorts de YouTube (1 unidad de cuota por página de 100). Se saltan
   los del propio canal; los que el canal ya contestó se guardan como «Enviado» (histórico). Cada nuevo se guarda con Estado «Nuevo», y Gemini (nivel
   gratuito) escribe 3 respuestas sugeridas, en el idioma del comentario y sin inventar datos.
2. ENVIAR: las filas con Estado «Enviar» y la columna «Respuesta» rellena se publican como respuesta en la red
   de origen (YouTube: 50 unidades cada una, de 10.000 al día) y pasan a «Enviado» (o «Error» con el motivo).
Facebook e Instagram: se añadirán con la app de Meta (hacen falta FB_PAGE_TOKEN y FB_PAGE_ID, que irían a los
secrets de GitHub, nunca al chat). Mientras no existan, esas filas simplemente no se traen.

Secrets: AIRTABLE_TOKEN_FORMATOS, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, GEMINI_API_KEY.
Variables: SOLO_MIRAR=1 (no escribe ni envía nada, solo cuenta lo que haría) y MAX_ENVIOS (por ejecución, 20).
"""
import json, os, re, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

BASE, TABLA = "appvmfWCVMC1oQyiI", "tblKcr4YmoaYb2Te4"
MADRID = ZoneInfo("Europe/Madrid")
SOLO_MIRAR = os.environ.get("SOLO_MIRAR") == "1"
MAX_ENVIOS = int(os.environ.get("MAX_ENVIOS") or 20)
GEMINI = "https://generativelanguage.googleapis.com/v1beta"
MODELOS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
YT = "https://www.googleapis.com/youtube/v3"


def http(url, datos=None, cabeceras=None, metodo=None, form=False):
    cuerpo = None
    h = dict(cabeceras or {})
    if datos is not None:
        if form:
            cuerpo = urllib.parse.urlencode(datos).encode()
            h["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            cuerpo = json.dumps(datos).encode()
            h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=cuerpo, headers=h, method=metodo)
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code}: {e.read()[:300]!r}")


# ---------- Airtable ----------
def at(metodo, ruta, datos=None):
    for _ in range(4):
        try:
            return http(f"https://api.airtable.com/v0/{BASE}/{ruta}", datos, metodo=metodo,
                        cabeceras={"Authorization": f"Bearer {os.environ['AIRTABLE_TOKEN_FORMATOS']}"})
        except RuntimeError as e:
            if str(e).startswith("429"):
                time.sleep(31)
                continue
            raise
    raise RuntimeError("Airtable sigue contestando 429")


def filas():
    out, off = [], None
    while True:
        q = [("pageSize", "100")] + [("fields[]", c) for c in
                                     ("ID comentario", "Estado", "Respuesta", "Red", "Autor", "Comentario")]
        if off:
            q.append(("offset", off))
        d = at("GET", f"{TABLA}?" + urllib.parse.urlencode(q))
        out += d["records"]
        off = d.get("offset")
        if not off:
            return out


def guardar_nuevas(registros):
    for i in range(0, len(registros), 10):
        at("POST", TABLA, {"records": [{"fields": r} for r in registros[i:i + 10]], "typecast": True})


def actualizar(cambios):
    for i in range(0, len(cambios), 10):
        at("PATCH", TABLA, {"records": cambios[i:i + 10], "typecast": True})


# ---------- Gemini ----------
def sugerencias(comentario, publicacion):
    prompt = (
        "Eres quien lleva el canal «Dicho y Hecho» (frases célebres verificadas, con su fuente). Escribe 3 "
        "respuestas distintas a este comentario de un seguidor, en el MISMO idioma del comentario.\n"
        "Reglas: cercanas y amables, de 1 a 2 frases, tuteando; sin hashtags, sin enlaces, sin pedir likes ni "
        "suscripciones; NO inventes datos, fechas ni atribuciones de frases: si preguntan algo que no sabes, "
        "agradece y di que lo miráis; si el comentario es un insulto o spam, la respuesta 1 debe ser una "
        "frase neutra y breve. Si encaja, termina con una pregunta corta.\n"
        f"Vídeo: {publicacion}\nComentario: {comentario[:600]}\n"
        'Devuelve SOLO un JSON: {"respuestas": ["...", "...", "..."]}')
    cuerpo = {"contents": [{"parts": [{"text": prompt}]}],
              "generationConfig": {"temperature": 0.9, "responseMimeType": "application/json"}}
    for modelo in MODELOS:
        try:
            d = http(f"{GEMINI}/models/{modelo}:generateContent", cuerpo,
                     {"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            txt = d["candidates"][0]["content"]["parts"][0]["text"]
            r = json.loads(txt)["respuestas"]
            return [str(x).strip()[:400] for x in r][:3]
        except Exception as e:
            print(f"  Gemini {modelo}: {str(e)[:120]}")
    return []


# ---------- YouTube ----------
def yt_token():
    d = http("https://oauth2.googleapis.com/token", {
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, form=True)
    return d["access_token"]


def yt_get(ruta, token):
    return http(f"{YT}/{ruta}", cabeceras={"Authorization": f"Bearer {token}"})


def yt_nuevos(token, conocidos):
    canal = yt_get("channels?part=id&mine=true", token)["items"][0]["id"]
    d = yt_get(f"commentThreads?part=snippet,replies&allThreadsRelatedToChannelId={canal}"
               "&order=time&maxResults=100&textFormat=plainText", token)
    pend = []
    for it in d.get("items", []):
        tl = it["snippet"]["topLevelComment"]
        s = tl["snippet"]
        if tl["id"] in conocidos or (s.get("authorChannelId") or {}).get("value") == canal:
            continue
        resp = (it.get("replies") or {}).get("comments", [])
        mias = [r["snippet"].get("textDisplay") or r["snippet"].get("textOriginal") or ""
                for r in resp if (r["snippet"].get("authorChannelId") or {}).get("value") == canal]
        s = dict(s, _respuesta=mias[0] if mias else None)  # ya contestado por el canal: se guarda como histórico
        pend.append((tl["id"], s))
    titulos = {}
    ids = sorted({s["videoId"] for _, s in pend})
    for i in range(0, len(ids), 50):
        v = yt_get("videos?part=snippet&id=" + ",".join(ids[i:i + 50]), token)
        titulos.update({x["id"]: x["snippet"]["title"] for x in v.get("items", [])})
    out = []
    for cid, s in pend:
        fecha = datetime.fromisoformat(s["publishedAt"].replace("Z", "+00:00")).isoformat()
        out.append({"id": cid, "red": "YouTube", "autor": s.get("authorDisplayName", ""),
                    "texto": s.get("textDisplay") or s.get("textOriginal") or "", "fecha": fecha,
                    "respuesta": s.get("_respuesta"),
                    "publicacion": titulos.get(s["videoId"], s["videoId"]),
                    "enlace": f"https://www.youtube.com/watch?v={s['videoId']}&lc={cid}"})
    return out


def yt_responder(token, id_comentario, texto):
    d = http(f"{YT}/comments?part=snippet", {"snippet": {"parentId": id_comentario, "textOriginal": texto}},
             {"Authorization": f"Bearer {token}"})
    return d["id"]


# ---------- principal ----------
def main():
    if not os.environ.get("AIRTABLE_TOKEN_FORMATOS"):
        raise SystemExit("Falta AIRTABLE_TOKEN_FORMATOS")
    claves_yt = all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    existentes = filas()
    conocidos = {r["fields"].get("ID comentario") for r in existentes}
    print(f"Filas en el panel: {len(existentes)}")
    token = yt_token() if claves_yt else None

    # 1. Traer
    nuevos = yt_nuevos(token, conocidos) if token else []
    print(f"Comentarios nuevos de YouTube: {len(nuevos)}")
    registros = []
    for n in nuevos[:40]:
        print(f"  · {n['autor']}: {n['texto'][:70]!r} ({n['publicacion'][:40]})" + (" [ya contestado]" if n["respuesta"] else ""))
        if SOLO_MIRAR:
            continue
        sug = [] if n["respuesta"] else sugerencias(n["texto"], n["publicacion"])
        if not n["respuesta"]:
            time.sleep(4)
        reg = {"Comentario": n["texto"], "Estado": "Enviado" if n["respuesta"] else "Nuevo", "Red": n["red"], "Autor": n["autor"],
               "Publicación": n["publicacion"], "Fecha": n["fecha"], "Enlace": n["enlace"],
               "ID comentario": n["id"]}
        for i, s in enumerate(sug, 1):
            reg[f"Sugerencia {i}"] = s
        if n["respuesta"]:
            reg["Respuesta"] = n["respuesta"]
            reg["Resultado"] = "Contestado antes desde fuera del panel"
        registros.append(reg)
    if registros:
        guardar_nuevas(registros)
        print(f"Guardados {len(registros)} comentarios nuevos")

    # 2. Enviar
    cambios, enviados = [], 0
    for r in existentes:
        f = r["fields"]
        if f.get("Estado") != "Enviar":
            continue
        if enviados >= MAX_ENVIOS:
            break
        texto = (f.get("Respuesta") or "").strip()
        ahora = datetime.now(MADRID).strftime("%d/%m %H:%M")
        if not texto:
            cambios.append({"id": r["id"], "fields": {"Estado": "Error", "Resultado": f"⚠️ {ahora} · falta el texto de la Respuesta"}})
            continue
        if f.get("Red") != "YouTube" or not token:
            cambios.append({"id": r["id"], "fields": {"Estado": "Error", "Resultado": f"⚠️ {ahora} · {f.get('Red')} aún no está conectado al panel"}})
            continue
        print(f"Enviando a {f.get('Autor')}: {texto[:60]!r}")
        if SOLO_MIRAR:
            continue
        try:
            nuevo = yt_responder(token, f["ID comentario"], texto)
            cambios.append({"id": r["id"], "fields": {"Estado": "Enviado", "Resultado": f"✅ {ahora} · {nuevo}"}})
            enviados += 1
            time.sleep(2)
        except Exception as e:
            cambios.append({"id": r["id"], "fields": {"Estado": "Error", "Resultado": f"⚠️ {ahora} · {str(e)[:180]}"}})
    if cambios:
        actualizar(cambios)
    print(f"Respuestas enviadas: {enviados}; filas actualizadas: {len(cambios)}")


if __name__ == "__main__":
    main()
