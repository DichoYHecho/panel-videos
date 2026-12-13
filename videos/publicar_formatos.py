"""Fase 3.3 (28 nov 2026): publica los vídeos APROBADOS de los formatos nuevos (base «Formatos DyH»). Sin Make.

- YouTube, por su API (Buffer gratis solo deja 2 Shorts de YouTube al día y ya los usan los Shorts de siempre):
  desde 36 h antes de «Publicar el», se sube en privado con publishAt a esa hora exacta (YouTube lo publica solo,
  aunque el cron de GitHub llegue tarde). Si la hora ya pasó, sale en público al momento. Enlace en «YouTube».
- Instagram (Reel, sin repetirlo en la cuadrícula) y Facebook (Reel; TikTok descartado el 9 dic 2026), por Buffer con «shareNow» en cuanto llega su hora
  (los enlaces de los adjuntos de Airtable caducan en unas horas: no se pueden dejar programados). IDs en «ID Buffer».
- Con las tres redes hechas, «Estado» pasa a «Publicado». Etiqueta de contenido hecho con IA en todas (voz sintética).
- Nunca publica dos veces: cada red se apunta en Airtable en el momento en que sale.
- Comentario propio (28 nov): cuando el Short ya es público, publica el texto de «Comentario» (lo revisa Adrià) y
  apunta su id en «Comentario YouTube». 50 unidades por comentario.

MODO ENSAYO por defecto: SOLO_MIRAR=1 (no sube ni escribe nada; solo dice qué haría). Para publicar de verdad hace
falta SOLO_MIRAR=0, y eso solo se activa con el permiso de Adrià.
Secrets: AIRTABLE_TOKEN_FORMATOS, BUFFER_API_KEY, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Cupos: YouTube ~1.600 unidades por subida (4 al día + las 2 de siempre ≈ 9.600 de 10.000: muy justo); Buffer 2 peticiones."""
import base64, json, os, re, sys, time, urllib.parse
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

BASE, TABLA = "appvmfWCVMC1oQyiI", "Vídeos"
URL = f"https://api.airtable.com/v0/{BASE}/{urllib.parse.quote(TABLA)}"
SOLO_MIRAR = os.environ.get("SOLO_MIRAR", "1") != "0"
MADRID = ZoneInfo("Europe/Madrid")
CANAL_IG = "6ac6ce226a5c39ccb6482641"
REPO, RAMA_VIDEOS = "DichoYHecho/panel-videos", "videos-publicos"
YT = "https://www.googleapis.com/youtube/v3"
ANTES_YT = timedelta(hours=36)
# Antirráfaga (9 dic 2026): el 7 dic se aprobaron en bloque 16 vídeos con la hora ya pasada y salieron los 16 a la vez.
# - Si un vídeo aprobado (aún sin publicar en ninguna red) lleva más de TARDE pasado de su hora, se reprograma al
#   siguiente hueco libre de la hora de su formato, en vez de salir al instante.
# - Cada pasada del script publica como máximo MAX_PASADA vídeos nuevos (el resto espera a la siguiente).
TARDE = timedelta(hours=6)
MAX_PASADA = 4
# 4 vídeos al día (9 dic 2026, a petición de Adrià), a estas horas de Madrid, sea cual sea su formato.
HUECOS = [(12, 0), (12, 30), (17, 0), (17, 30)]  # 13 dic 2026: las horas que mejor rinden en YouTube (12:00 y 17:00); 4 al día


def at():
    return {"Authorization": f"Bearer {os.environ['AIRTABLE_TOKEN_FORMATOS']}", "Content-Type": "application/json"}


def aprobadas():
    out, offset = [], None
    while True:
        # también los publicados a los que aún les falta la miniatura de YouTube
        q = {"pageSize": 100, "sort[0][field]": "Publicar el", "filterByFormula":
             "OR({Estado}='Aprobado', AND({Estado}='Publicado', {Miniatura}, FIND('miniatura', {YouTube}&'')=0),"
             " AND({Estado}='Publicado', {Comentario}, {Comentario YouTube}=''))"}
        if offset:
            q["offset"] = offset
        d = requests.get(URL, headers=at(), params=q, timeout=60).json()
        if "error" in d:
            sys.exit(f"Airtable: {d['error']}")
        out += d["records"]
        offset = d.get("offset")
        if not offset:
            return out


def guardar(rec_id, campos):
    if not SOLO_MIRAR:
        requests.patch(URL, headers=at(), timeout=60, json={"records": [{"id": rec_id, "fields": campos}]}).raise_for_status()


# ---------------------------------------------------------------- YouTube
def yt_token():
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    r.raise_for_status()
    return r.json()["access_token"]


def yt_titulos(tok):
    hh = {"Authorization": f"Bearer {tok}"}
    canal = requests.get(f"{YT}/channels", headers=hh, params={"part": "contentDetails", "mine": "true"}, timeout=60).json()
    lista = canal["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    items = requests.get(f"{YT}/playlistItems", headers=hh, timeout=60,
                         params={"part": "snippet,contentDetails", "playlistId": lista, "maxResults": 50}).json().get("items", [])
    return {i["snippet"]["title"].strip(): i["contentDetails"]["videoId"] for i in items}


def yt_subir(tok, f, cuando):
    datos = requests.get(f["Vídeo"][0]["url"], timeout=300).content
    estado = {"privacyStatus": "public"} if cuando is None else \
        {"privacyStatus": "private", "publishAt": cuando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")}
    estado.update(selfDeclaredMadeForKids=False, embeddable=True, license="youtube", containsSyntheticMedia=True)
    cuerpo = {"snippet": {"title": f["Título"][:100], "description": (f.get("Descripción") or "").replace("<", "‹").replace(">", "›")[:4900],
                          "categoryId": "27", "defaultLanguage": "es", "defaultAudioLanguage": "es"}, "status": estado}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos", timeout=120,
                      params={"uploadType": "resumable", "part": "snippet,status", "notifySubscribers": "true"},
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(datos))},
                      data=json.dumps(cuerpo))
    if r.status_code >= 400:
        raise RuntimeError(f"YouTube {r.status_code}: {r.text[:300]}")
    r = requests.put(r.headers["Location"], data=datos, timeout=900, headers={"Authorization": f"Bearer {tok}"})
    if r.status_code >= 400:
        raise RuntimeError(f"YouTube {r.status_code}: {r.text[:300]}")
    vid = r.json()["id"]
    st = requests.get(f"{YT}/videos", headers={"Authorization": f"Bearer {tok}"}, params={"part": "status", "id": vid},
                      timeout=60).json()["items"][0]["status"]
    if st.get("privacyStatus") != ("public" if cuando is None else "private"):
        raise RuntimeError(f"subido como https://youtu.be/{vid} pero en estado {st.get('privacyStatus')}")
    return vid


def yt_miniatura(tok, vid, url):
    """Miniatura propia (28 nov 2026): la que hizo el render con los datos del vídeo («Miniatura» en Airtable)."""
    datos = requests.get(url, timeout=120).content
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set", timeout=120,
                      params={"videoId": vid, "uploadType": "media"},
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"}, data=datos)
    if r.status_code >= 400:
        raise RuntimeError(f"miniatura {r.status_code}: {r.text[:200]}")


def yt_comentar(tok, vid, texto):
    """Comentario propio debajo del Short (50 unidades). La API no deja fijarlo: eso, a mano en Studio."""
    r = requests.post(f"{YT}/commentThreads", params={"part": "snippet"}, timeout=60,
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
                      json={"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": texto}}}})
    if r.status_code >= 400:
        raise RuntimeError(f"comentario {r.status_code}: {r.text[:200]}")
    return r.json()["id"]


# ---------------------------------------------------------------- Buffer (Reel + Facebook)
ORG = "6ac6ccc45fecc6a92564dae9"
_fb = "sin mirar"


def buffer_gql(q, variables=None):
    r = requests.post("https://api.buffer.com", timeout=120, json={"query": q, "variables": variables or {}},
                      headers={"Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}", "Content-Type": "application/json"})
    return r.json()


def canal_facebook():
    """9 dic 2026: Adrià descarta TikTok y pasa a Facebook. El canal se busca solo en Buffer (servicio facebook);
    si aún no está conectado devuelve None y simplemente no se publica en Facebook."""
    global _fb
    if _fb == "sin mirar":
        _fb = None
        try:
            d = buffer_gql('query { channels(input: { organizationId: "%s" }) { id service name } }' % ORG)
            for c in (d.get("data") or {}).get("channels") or []:
                if (c.get("service") or "").lower() == "facebook":
                    _fb = c["id"]
                    break
        except Exception as e:
            print(f"(no se pudo buscar el canal de Facebook: {str(e)[:120]})")
    return _fb


def gh():
    return {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}


def alojar(nombre, cuando, url_airtable):
    """10 dic 2026: los enlaces de los adjuntos de Airtable caducan en horas y Buffer descarga el vídeo a la hora de
    publicar. Para dejar el Reel PROGRAMADO a su hora exacta, el vídeo se aloja en la rama pública «videos-publicos»
    del repositorio (enlace permanente) y se borra a los 2 días. Devuelve la URL directa."""
    ruta = f"{cuando:%Y%m%d}_{nombre}.mp4"
    api = f"https://api.github.com/repos/{REPO}/contents/{ruta}"
    raw = f"https://raw.githubusercontent.com/{REPO}/{RAMA_VIDEOS}/{ruta}"
    ya = requests.get(api, headers=gh(), params={"ref": RAMA_VIDEOS}, timeout=60)
    if ya.status_code != 200:
        datos = requests.get(url_airtable, timeout=300).content
        r = requests.put(api, headers=gh(), timeout=300, json={"message": f"Vídeo {nombre}", "branch": RAMA_VIDEOS,
                                                              "content": base64.b64encode(datos).decode()})
        if r.status_code >= 400:
            raise RuntimeError(f"alojar {r.status_code}: {r.text[:200]}")
    for _ in range(12):  # espera a que el enlace funcione
        h = requests.head(raw, timeout=30, allow_redirects=True)
        if h.status_code == 200 and int(h.headers.get("content-length") or 0) > 10000:  # raw sirve el .mp4 como octet-stream
            return raw
        time.sleep(5)
    raise RuntimeError(f"el enlace {raw} no responde")


def limpiar_alojados():
    """Borra de la rama pública los vídeos de hace más de 2 días (el nombre empieza por su fecha AAAAMMDD)."""
    r = requests.get(f"https://api.github.com/repos/{REPO}/contents/", headers=gh(), params={"ref": RAMA_VIDEOS}, timeout=60)
    if r.status_code != 200:
        return
    corte = (datetime.now(MADRID) - timedelta(days=2)).strftime("%Y%m%d")
    for x in r.json():
        m = re.match(r"(\d{8})_.*\.mp4$", x["name"])
        if m and m.group(1) < corte:
            requests.delete(x["url"], headers=gh(), timeout=60,
                            json={"message": f"Borrar {x['name']}", "sha": x["sha"], "branch": RAMA_VIDEOS})


def buffer_publicar(f, url=None, cuando=None):
    """Reel de Instagram (obligatorio) y Reel de Facebook (si hay canal). Con «cuando» (futuro) se PROGRAMA en Buffer a
    esa hora exacta (customScheduled); sin él sale ya (shareNow). Un fallo de Facebook no bloquea lo demás:
    se apunta sin «⚠️» (que sí bloquea el paso a «Publicado»)."""
    portada = int((f.get("Portada (s)") or 1) * 1000)
    var = {"t": (f.get("Descripción") or "")[:2200], "v": url or f["Vídeo"][0]["url"]}
    modo = "shareNow" if cuando is None else 'customScheduled, dueAt: "%s"' % cuando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    q = """mutation Publicar($t: String!, $v: String!) {
 reel: createPost(input: { text: $t, channelId: "%s", schedulingType: automatic, mode: %s,
   assets: [ { video: { url: $v, metadata: { thumbnailOffset: %d } } } ],
   metadata: { instagram: { type: reel, shouldShareToFeed: false, isAiGenerated: true } } })
   { ... on PostActionSuccess { post { id status } } ... on MutationError { message } }
}""" % (CANAL_IG, modo, portada)
    d = buffer_gql(q, var)
    if d.get("errors"):
        raise RuntimeError("Buffer: " + json.dumps(d["errors"], ensure_ascii=False)[:300])
    x = (d.get("data") or {}).get("reel") or {}
    out = {"reel": x["post"]["id"] if x.get("post") else "⚠️ " + (x.get("message") or "sin respuesta")}
    fb = canal_facebook()
    if fb:
        try:
            q = """mutation Publicar($t: String!, $v: String!) {
 facebook: createPost(input: { text: $t, channelId: "%s", schedulingType: automatic, mode: %s,
   assets: [ { video: { url: $v } } ],
   metadata: { facebook: { type: reel } } })
   { ... on PostActionSuccess { post { id status } } ... on MutationError { message } }
}""" % (fb, modo)
            d = buffer_gql(q, var)
            if d.get("errors"):
                out["facebook"] = "fallo (" + json.dumps(d["errors"], ensure_ascii=False)[:150] + ")"
            else:
                x = (d.get("data") or {}).get("facebook") or {}
                out["facebook"] = x["post"]["id"] if x.get("post") else "fallo (" + (x.get("message") or "sin respuesta") + ")"
        except Exception as e:
            out["facebook"] = f"fallo ({str(e)[:150]})"
    else:
        out["facebook"] = "sin canal en Buffer"
    return out


# ---------------------------------------------------------------- principal
def main():
    if not os.environ.get("AIRTABLE_TOKEN_FORMATOS"):
        print("Falta el secret AIRTABLE_TOKEN_FORMATOS: no se publica nada.")
        return
    ahora = datetime.now(MADRID)
    regs = aprobadas()
    print(f"{'ENSAYO (no publica nada)' if SOLO_MIRAR else 'PUBLICANDO DE VERDAD'} · {ahora:%d/%m %H:%M} · aprobadas: {len(regs)}", flush=True)
    filas, fallos, tok, canal, nuevos = [], [], None, None, 0
    sin_salir = lambda f: "youtu.be/" not in (f.get("YouTube") or "") and not f.get("ID Buffer")
    ocupados = {datetime.fromisoformat(x["fields"]["Publicar el"].replace("Z", "+00:00")).astimezone(MADRID)
                for x in regs if x["fields"].get("Publicar el") and x["fields"].get("Estado") == "Aprobado"}
    for r in regs:
        f, nombre = r["fields"], r["fields"].get("Nombre", r["id"])
        if not f.get("Vídeo") or not f.get("Publicar el") or not f.get("Título"):
            filas.append(f"| {nombre} | ⚠️ le falta vídeo, «Publicar el» o título |")
            continue
        cuando = datetime.fromisoformat(f["Publicar el"].replace("Z", "+00:00")).astimezone(MADRID)
        aviso = ""
        if f.get("Estado") == "Aprobado" and sin_salir(f):
            if cuando < ahora - TARDE:  # hora muy pasada: al siguiente hueco libre, no al instante
                nuevo = ahora.replace(hour=0, minute=0, second=0, microsecond=0)
                while True:  # primer hueco libre a partir de ahora
                    cand = [nuevo.replace(hour=hh, minute=mm) for hh, mm in HUECOS]
                    libre = [c for c in cand if c > ahora and c not in ocupados]
                    if libre:
                        nuevo = libre[0]
                        break
                    nuevo += timedelta(days=1)
                ocupados.add(nuevo)
                guardar(r["id"], {"Publicar el": nuevo.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")})
                aviso = f"hora pasada ({cuando:%d/%m %H:%M}) → reprogramado al {nuevo:%d/%m %H:%M} · "
                cuando = nuevo
            if cuando <= ahora + ANTES_YT:  # va a salir en esta pasada: respeta el tope
                if nuevos >= MAX_PASADA:
                    filas.append(f"| {nombre} | {cuando:%d/%m %H:%M} | {aviso}espera su turno (tope {MAX_PASADA} por pasada) |")
                    continue
                nuevos += 1
        if cuando - ahora > ANTES_YT:
            filas.append(f"| {nombre} | {aviso}espera ({cuando:%d/%m %H:%M}) |")
            continue
        cambios, hecho = {}, []
        # YouTube: programado a su hora exacta
        if "youtu.be/" in (f.get("YouTube") or ""):
            hecho.append("YouTube ya")
            m = re.search(r"youtu\.be/([\w-]+)", f["YouTube"])
            if f.get("Miniatura") and "miniatura" not in f["YouTube"]:
                if SOLO_MIRAR:
                    hecho.append("se le pondría la miniatura")
                else:
                    try:
                        tok = tok or yt_token()
                        yt_miniatura(tok, m.group(1), f["Miniatura"][0]["url"])
                        guardar(r["id"], {"YouTube": f["YouTube"] + " · miniatura ✅"})
                        hecho.append("miniatura ✅")
                    except Exception as e:
                        fallos.append(f"{nombre}: {e}")
                        hecho.append(f"miniatura ⚠️ {str(e)[:120]}")
        elif SOLO_MIRAR:
            hecho.append(f"YouTube: se subiría {'para el ' + format(cuando, '%d/%m %H:%M') if cuando > ahora else 'ya, en público'}")
        else:
            try:
                tok = tok or yt_token()
                canal = canal if canal is not None else yt_titulos(tok)
                vid = canal.get(f["Título"].strip()) or yt_subir(tok, f, cuando if cuando > ahora + timedelta(minutes=20) else None)
                cambios["YouTube"] = f"https://youtu.be/{vid} · sale {max(cuando, ahora):%d/%m %H:%M}"
                guardar(r["id"], cambios)  # al momento: nunca se sube dos veces
                hecho.append("YouTube ✅")
                if f.get("Miniatura"):
                    try:
                        yt_miniatura(tok, vid, f["Miniatura"][0]["url"])
                        cambios["YouTube"] += " · miniatura ✅"
                        guardar(r["id"], {"YouTube": cambios["YouTube"]})
                        hecho.append("miniatura ✅")
                    except Exception as e:  # el Short ya está subido: la siguiente pasada lo reintenta
                        fallos.append(f"{nombre}: {e}")
                        hecho.append(f"miniatura ⚠️ {str(e)[:120]}")
            except Exception as e:
                fallos.append(f"{nombre}: {e}")
                hecho.append(f"YouTube ⚠️ {str(e)[:120]}")
        # Instagram y Facebook: si su hora aún no ha llegado, se PROGRAMAN en Buffer a su hora exacta (10 dic 2026)
        if cuando > ahora + timedelta(minutes=5):
            if f.get("ID Buffer"):
                hecho.append("Buffer ya (programado)")
            elif SOLO_MIRAR:
                hecho.append(f"Reel y Facebook: se programarían en Buffer para las {cuando:%H:%M}")
            else:
                try:
                    url = alojar(nombre, cuando, f["Vídeo"][0]["url"])
                    ids = buffer_publicar(f, url, cuando)
                    cambios["ID Buffer"] = " · ".join(f"{k}: {v}" for k, v in ids.items()) + f" · programado {cuando:%d/%m %H:%M}"
                    guardar(r["id"], {"ID Buffer": cambios["ID Buffer"]})
                    malos = [k for k, v in ids.items() if v.startswith("⚠️")]
                    if malos:
                        fallos.append(f"{nombre}: Buffer falló al programar {', '.join(malos)}")
                    hecho.append("Buffer programado ✅" if not malos else f"Buffer ⚠️ {cambios['ID Buffer'][:120]}")
                except Exception as e:
                    fallos.append(f"{nombre}: {e}")
                    hecho.append(f"Buffer ⚠️ {str(e)[:120]}")
        # Instagram y Facebook: en cuanto llega su hora
        if cuando <= ahora:
            if f.get("ID Buffer"):
                hecho.append("Buffer ya")
            elif SOLO_MIRAR:
                hecho.append("Reel y Facebook: se mandarían ya a Buffer")
            else:
                try:
                    ids = buffer_publicar(f)
                    cambios["ID Buffer"] = " · ".join(f"{k}: {v}" for k, v in ids.items())
                    malos = [k for k, v in ids.items() if v.startswith("⚠️")]
                    if malos:
                        fallos.append(f"{nombre}: Buffer falló en {', '.join(malos)}")
                    guardar(r["id"], {"ID Buffer": cambios["ID Buffer"]})
                    hecho.append("Buffer ✅" if not malos else f"Buffer ⚠️ {cambios['ID Buffer'][:120]}")
                except Exception as e:
                    fallos.append(f"{nombre}: {e}")
                    hecho.append(f"Buffer ⚠️ {str(e)[:120]}")
            # comentario propio en el Short (28 nov 2026), cuando ya es público; el texto lo revisa Adrià en «Comentario»
            enlace = cambios.get("YouTube") or f.get("YouTube") or ""
            m = re.search(r"youtu\.be/([\w-]+)", enlace)
            texto = (f.get("Comentario") or "").strip()
            if m and texto and not f.get("Comentario YouTube") and cuando + timedelta(minutes=10) <= ahora:
                if SOLO_MIRAR:
                    hecho.append("se publicaría el comentario")
                else:
                    try:
                        tok = tok or yt_token()
                        cid = yt_comentar(tok, m.group(1), texto[:500])
                        guardar(r["id"], {"Comentario YouTube": f"✅ {cid}"})
                        hecho.append("comentario ✅")
                    except Exception as e:
                        fallos.append(f"{nombre}: comentario: {e}")
                        hecho.append(f"comentario ⚠️ {str(e)[:120]}")
            if not SOLO_MIRAR and f.get("Estado") != "Publicado" and "youtu.be/" in (cambios.get("YouTube") or f.get("YouTube") or "") and \
                    (cambios.get("ID Buffer") or f.get("ID Buffer") or "").count("⚠️") == 0 and (cambios.get("ID Buffer") or f.get("ID Buffer")):
                guardar(r["id"], {"Estado": "Publicado", "Comprobación": f"✅ {ahora:%d/%m %H:%M} · YouTube, Reel y Facebook"})
                hecho.append("→ Publicado")
        filas.append(f"| {nombre} | {cuando:%d/%m %H:%M} | {' · '.join(hecho)} |")
    if not SOLO_MIRAR and os.environ.get("GITHUB_TOKEN"):
        limpiar_alojados()
    print("\n".join(filas))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(f"## Publicar formatos nuevos ({'ensayo' if SOLO_MIRAR else 'de verdad'})\n\n| Vídeo | Hora | Qué |\n|---|---|---|\n" + "\n".join(filas) + "\n")
            if fallos:
                out.write("\n### ⚠️ Fallos\n\n" + "\n".join(f"- {x}" for x in fallos) + "\n")
    if fallos:
        sys.exit("FALLO: " + " | ".join(fallos))


if __name__ == "__main__":
    main()
