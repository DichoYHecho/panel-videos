"""Limpieza de la base «Formatos DyH» (9 dic 2026): quita los adjuntos «Vídeo» y «Miniatura» de los vídeos ya
«Publicado» cuya hora de publicación pasó hace más de DIAS días (por defecto 7). NO borra filas: el render diario
y la subida a Airtable las usan para no volver a crear ni publicar un vídeo ya publicado.
Solo toca los que ya terminaron todo: YouTube con enlace, ID Buffer, miniatura puesta (o sin miniatura) y comentario
publicado (o sin comentario). Airtable Free: 1 GB de adjuntos por base. SOLO_MIRAR=1: solo cuenta, no borra."""
import json, os, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

BASE, TABLA = "appvmfWCVMC1oQyiI", "Vídeos"
DIAS = int(os.environ.get("DIAS") or 7)
SOLO_MIRAR = os.environ.get("SOLO_MIRAR") == "1"
URL = f"https://api.airtable.com/v0/{BASE}/{urllib.parse.quote(TABLA)}"
CAB = {"Authorization": f"Bearer {os.environ['AIRTABLE_TOKEN_FORMATOS']}", "Content-Type": "application/json"}


def api(metodo, url, cuerpo=None):
    req = urllib.request.Request(url, method=metodo, headers=CAB, data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    return json.load(urllib.request.urlopen(req, timeout=60))


limite = datetime.now(timezone.utc) - timedelta(days=DIAS)
params = [("pageSize", "100"), ("filterByFormula", "{Estado}='Publicado'")]
borrar, offset = [], None
while True:
    q = urllib.parse.urlencode(params + ([("offset", offset)] if offset else []))
    d = api("GET", f"{URL}?{q}")
    for r in d["records"]:
        f = r["fields"]
        if not (f.get("Vídeo") or f.get("Miniatura")) or not f.get("Publicar el"):
            continue
        if datetime.fromisoformat(f["Publicar el"].replace("Z", "+00:00")) >= limite:
            continue
        terminado = ("youtu.be/" in (f.get("YouTube") or "") and f.get("ID Buffer") and "⚠️" not in f.get("ID Buffer", "")
                     and (not f.get("Miniatura") or "miniatura" in f.get("YouTube", ""))
                     and (not (f.get("Comentario") or "").strip() or f.get("Comentario YouTube")))
        if terminado:
            borrar.append((r["id"], f.get("Nombre", "?")))
    offset = d.get("offset")
    if not offset:
        break

if not SOLO_MIRAR:
    for i in range(0, len(borrar), 10):
        api("PATCH", URL, {"records": [{"id": rid, "fields": {"Vídeo": [], "Miniatura": []}} for rid, _ in borrar[i:i + 10]]})
print(f"{'(solo mirar) ' if SOLO_MIRAR else ''}Adjuntos quitados (publicados hace más de {DIAS} días): {len(borrar)}")
for _, n in borrar:
    print(" -", n)
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
        out.write(f"### Limpieza de Formatos DyH\n\nVídeos con adjuntos quitados: {len(borrar)}\n")
