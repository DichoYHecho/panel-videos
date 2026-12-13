"""Fase 3.4 (28 nov 2026): sube a la base «Formatos DyH» (tabla «Vídeos») los vídeos que acaba de renderizar
formatos.py, para que Adrià los revise en el Kanban y los pase a «Aprobado». No publica nada.

- Una fila por ficha (campo «Nombre» = id). Si ya existe y está «Por Revisar», cambia el vídeo solo si cambió el
  render (campo «Versión»). Si está «Aprobado», «Publicado» o «Descartado», no la toca.
- «Publicar el»: INICIO + (orden − 1) días, a la hora de su formato (HORAS). Se puede cambiar a mano en Airtable.
- El vídeo se sube con la API de adjuntos de Airtable (máx. 5 MB; formatos.py ya lo deja por debajo).
Llamadas: 1 para leer + 2-3 por vídeo nuevo. Secret: AIRTABLE_TOKEN_FORMATOS. SOLO_MIRAR=1: solo dice qué haría."""
import base64, glob, json, os, re, sys, urllib.parse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import requests

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
BASE, TABLA = "appvmfWCVMC1oQyiI", "Vídeos"
TOKEN = os.environ.get("AIRTABLE_TOKEN_FORMATOS", "")
SOLO_MIRAR = os.environ.get("SOLO_MIRAR") == "1"
MADRID = ZoneInfo("Europe/Madrid")
# Primer día de publicación de los formatos nuevos y hora (Madrid) de cada uno. Los Shorts de siempre salen a las
# 20:00 y 02:00; estos se reparten entre medias (público mayoritario en América).
INICIO = os.environ.get("INICIO") or "2026-11-28"  # Adrià, 28 nov: «que empiecen a salir desde hoy mismo»
# Vídeos que Adrià ya ha visto y aprobado (28 nov 2026): se suben directamente como «Aprobado».
APROBADOS = {"lodijo_einstein", "s1_origen_ojo", "s1_contra_muerte", "s1_contra_fe", "s1_contra_camino"}
HORAS = {"El origen": (17, 0), "¿Lo dijo o no lo dijo?": (23, 0), "Autor contra autor": (5, 0)}
POR_COMPOSICION = {"LoDijo": "¿Lo dijo o no lo dijo?", "ContraAutor": "Autor contra autor", "Origen": "El origen"}
URL = f"https://api.airtable.com/v0/{BASE}/{urllib.parse.quote(TABLA)}"


def h():
    return {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}


def filas():
    out, offset = {}, None
    while True:
        q = {"pageSize": 100, "fields[]": ["Nombre", "Estado", "Versión", "Miniatura", "Comentario", "Descripción", "Publicar el"]}
        if offset:
            q["offset"] = offset
        d = requests.get(URL, headers=h(), params=q, timeout=60).json()
        if "error" in d:
            sys.exit(f"Airtable: {d['error']}")
        out.update({r["fields"].get("Nombre"): r for r in d["records"]})
        offset = d.get("offset")
        if not offset:
            return out


def cuando(formato, orden):
    hh, mm = HORAS[formato]
    dia = datetime.fromisoformat(INICIO).replace(hour=hh, minute=mm, tzinfo=MADRID) + timedelta(days=orden - 1)
    if hh < 12:  # las de madrugada van con el día anterior (05:00 del día siguiente)
        dia += timedelta(days=1)
    return dia.isoformat()


HUECOS = [(12, 0), (12, 30), (17, 0), (17, 30)]  # 13 dic 2026: las horas que mejor rinden en YouTube (12:00 y 17:00); 4 al día


def siguiente_hueco(ocupados):
    """Primer hueco de HUECOS libre a partir de ahora; lo añade a «ocupados»."""
    ahora = datetime.now(MADRID)
    dia = ahora.replace(hour=0, minute=0, second=0, microsecond=0)
    while True:
        libres = [c for c in (dia.replace(hour=hh, minute=mm) for hh, mm in HUECOS) if c > ahora and c not in ocupados]
        if libres:
            ocupados.add(libres[0])
            return libres[0].isoformat()
        dia += timedelta(days=1)


def limpiar_creditos(texto):
    """Líneas «Foto: …» con el estilo del canal: sin «at English Wikipedia» ni «vía Wikimedia Commons», «Autor
    desconocido» en español y sin párrafos copiados de Commons (pasó con Machado, 28 nov 2026)."""
    out = []
    for linea in (texto or "").split("\n"):
        m = re.match(r"Foto: (.*?)( \((?:CC|Public|PD)[^)]*\))?$", linea)
        if m:
            autor = re.sub(r"\s+(?:at|on|from)\s+[\w ]*Wikipedia|\s*,?\s*v[ií]a Wikimedia Commons", "", m.group(1), flags=re.I).strip()
            if re.match(r"unknow|anonym|desconocid", autor, re.I) or not autor:
                autor = "Autor desconocido"
            elif len(autor) > 60:
                autor = autor.split(". ")[0] if len(autor.split(". ")[0]) <= 60 else "Autor desconocido"
            linea = f"Foto: {autor}{m.group(2) or ''}"
        out.append(linea)
    return "\n".join(out)


def subir_adjunto(rec_id, ruta, campo="Vídeo", tipo="video/mp4"):
    with open(ruta, "rb") as f:
        datos = base64.b64encode(f.read()).decode()
    r = requests.post(f"https://content.airtable.com/v0/{BASE}/{rec_id}/{urllib.parse.quote(campo)}/uploadAttachment",
                      headers=h(), timeout=300, json={"contentType": tipo, "file": datos, "filename": os.path.basename(ruta)})
    if r.status_code >= 400:
        raise RuntimeError(f"adjunto: {r.status_code} {r.text[:200]}")


def main():
    if not TOKEN:
        print("Falta el secret AIRTABLE_TOKEN_FORMATOS: los vídeos se quedan solo como artefacto de GitHub.")
        return
    hechos = sorted(glob.glob(os.path.join(RAIZ, "salida", "*.mp4")))
    existentes = filas()
    ocupados = {datetime.fromisoformat(x["fields"]["Publicar el"].replace("Z", "+00:00")).astimezone(MADRID)
                for x in existentes.values() if x["fields"].get("Publicar el")}
    resumen = []
    # 28 nov 2026: comentario propio de YouTube (formatos/comentarios.json, aparte de las fichas para no rehacer vídeos).
    # Solo se rellena si está vacío: lo que Adrià escriba o corrija en Airtable no se pisa.
    comentarios = json.load(open(os.path.join(RAIZ, "formatos", "comentarios.json"), encoding="utf-8"))
    for vid, r in existentes.items():
        texto = comentarios.get(vid or "")
        if texto and not r["fields"].get("Comentario") and not SOLO_MIRAR:
            try:
                requests.patch(URL, headers=h(), timeout=60, json={"records": [{"id": r["id"], "fields": {"Comentario": texto[:500]}}]}).raise_for_status()
                r["fields"]["Comentario"] = texto
                resumen.append(f"| {vid} | ✅ comentario de YouTube añadido |")
            except Exception as e:
                resumen.append(f"| {vid} | ⚠️ comentario: {str(e)[:200]} |")
        desc = r["fields"].get("Descripción") or ""
        if desc and limpiar_creditos(desc) != desc and r["fields"].get("Estado") in ("Por Revisar", "Aprobado") and not SOLO_MIRAR:
            try:
                requests.patch(URL, headers=h(), timeout=60, json={"records": [{"id": r["id"], "fields": {"Descripción": limpiar_creditos(desc)}}]}).raise_for_status()
                resumen.append(f"| {vid} | ✅ crédito de la foto corregido |")
            except Exception as e:
                resumen.append(f"| {vid} | ⚠️ crédito: {str(e)[:200]} |")
    if not hechos:
        print("No hay vídeos nuevos.")
    for mp4 in hechos:
        vid = os.path.basename(mp4)[:-4]
        ruta_ficha = os.path.join(RAIZ, "formatos", "fichas", vid + ".json")
        if not os.path.exists(ruta_ficha):
            continue
        ficha = json.load(open(ruta_ficha, encoding="utf-8"))
        version = open(mp4[:-4] + ".version").read().strip() if os.path.exists(mp4[:-4] + ".version") else ""
        txt = open(mp4[:-4] + ".txt", encoding="utf-8").read() if os.path.exists(mp4[:-4] + ".txt") else ""
        formato = ficha.get("formato") or POR_COMPOSICION[ficha["composicion"]]
        titulo, _, resto = txt.partition("\n\n")
        campos = {
            "Nombre": vid, "Formato": formato, "Título": (ficha.get("titulo") or titulo)[:100],
            "Descripción": limpiar_creditos(resto.strip())[:2200], "Fuentes": ficha.get("fuentes", ""), "Orden": ficha.get("orden"),
            "Ficha": json.dumps(ficha, ensure_ascii=False)[:90000],
        }
        mini = mp4[:-4] + ".jpg"
        portada = None
        if os.path.exists(mp4[:-4] + ".mini.json"):
            portada = json.load(open(mp4[:-4] + ".mini.json", encoding="utf-8")).get("portada")
        campos["Portada (s)"] = portada
        r = existentes.get(vid)
        estado = (r or {}).get("fields", {}).get("Estado")
        # 28 nov 2026: a los ya aprobados o publicados solo se les añade la miniatura si no la tienen (el vídeo no se toca)
        if r and estado != "Por Revisar" or (r and version and r["fields"].get("Versión") == version):
            if os.path.exists(mini) and not r["fields"].get("Miniatura") and estado != "Publicado" and not SOLO_MIRAR:  # a los Publicado no se les devuelve (limpieza semanal)
                try:
                    requests.patch(URL, headers=h(), timeout=60, json={"records": [{"id": r["id"], "fields": {"Portada (s)": portada}}]}).raise_for_status()
                    subir_adjunto(r["id"], mini, "Miniatura", "image/jpeg")
                    resumen.append(f"| {vid} | ✅ miniatura añadida ({estado}) |")
                except Exception as e:
                    resumen.append(f"| {vid} | ⚠️ miniatura: {str(e)[:200]} |")
            else:
                resumen.append(f"| {vid} | {'no se toca (' + estado + ')' if estado != 'Por Revisar' else 'ya estaba en Airtable'} |")
            continue
        if SOLO_MIRAR:
            resumen.append(f"| {vid} | (solo mirar) se {'cambiaría el vídeo' if r else 'crearía'} |")
            continue
        try:
            if r:
                rec_id = r["id"]
                requests.patch(URL, headers=h(), timeout=60, json={"records": [{"id": rec_id, "fields": {**campos, "Vídeo": [], "Versión": version}}]}).raise_for_status()
            else:
                campos.update({"Estado": "Aprobado" if vid in APROBADOS else "Por Revisar", "Versión": version, "Publicar el": siguiente_hueco(ocupados)})
                if comentarios.get(vid):
                    campos["Comentario"] = comentarios[vid][:500]
                d = requests.post(URL, headers=h(), timeout=60, json={"records": [{"fields": campos}], "typecast": True})
                d.raise_for_status()
                rec_id = d.json()["records"][0]["id"]
            subir_adjunto(rec_id, mp4)
            if os.path.exists(mini):
                if r:
                    requests.patch(URL, headers=h(), timeout=60, json={"records": [{"id": rec_id, "fields": {"Miniatura": []}}]}).raise_for_status()
                subir_adjunto(rec_id, mini, "Miniatura", "image/jpeg")
            resumen.append(f"| {vid} | ✅ {'vídeo cambiado' if r else 'creado'} ({os.path.getsize(mp4) / 1e6:.1f} MB) |")
        except Exception as e:
            resumen.append(f"| {vid} | ⚠️ {str(e)[:200]} |")
    print("\n".join(resumen))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write("\n## Subida a Airtable (Formatos DyH)\n\n| Vídeo | Resultado |\n|---|---|\n" + "\n".join(resumen) + "\n")
    if any("⚠️" in x for x in resumen):
        sys.exit("Algún vídeo no se ha podido subir a Airtable.")


if __name__ == "__main__":
    main()
