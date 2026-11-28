"""Copia a YouTube la «Descripción» que hay en Airtable (base «Formatos DyH») de los vídeos indicados (campo «Nombre»).
Para corregir un Short ya subido sin rehacerlo (28 nov 2026: crédito de Quevedo). 50 unidades por vídeo.
Uso: NOMBRES="s1_contra_muerte,otro" python videos/yt_descripcion.py   (SOLO_MIRAR=1: solo enseña el cambio)"""
import os, re, sys, urllib.parse

import requests

BASE, TABLA = "appvmfWCVMC1oQyiI", "Vídeos"
URL = f"https://api.airtable.com/v0/{BASE}/{urllib.parse.quote(TABLA)}"
YT = "https://www.googleapis.com/youtube/v3"
SOLO_MIRAR = os.environ.get("SOLO_MIRAR") == "1"


def main():
    nombres = [n.strip() for n in os.environ.get("NOMBRES", "").split(",") if n.strip()]
    if not nombres:
        sys.exit("Falta NOMBRES.")
    at = {"Authorization": f"Bearer {os.environ['AIRTABLE_TOKEN_FORMATOS']}"}
    formula = "OR(" + ",".join(f"{{Nombre}}='{n}'" for n in nombres) + ")"
    regs = requests.get(URL, headers=at, timeout=60, params={"filterByFormula": formula}).json()["records"]
    tok = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).json()["access_token"]
    hh = {"Authorization": f"Bearer {tok}"}
    fallos = 0
    for r in regs:
        f = r["fields"]
        m = re.search(r"youtu\.be/([\w-]+)", f.get("YouTube") or "")
        if not m:
            print(f"{f.get('Nombre')}: aún no está en YouTube (no hace falta: saldrá con la descripción buena)")
            continue
        v = requests.get(f"{YT}/videos", headers=hh, timeout=60, params={"part": "snippet", "id": m.group(1)}).json()["items"][0]
        nueva = (f.get("Descripción") or "").replace("<", "‹").replace(">", "›")[:4900]
        if v["snippet"]["description"] == nueva:
            print(f"{f['Nombre']}: ya estaba bien")
            continue
        print(f"{f['Nombre']} ({m.group(1)}):\n  antes: …{v['snippet']['description'][-160:]!r}\n  ahora: …{nueva[-160:]!r}")
        if SOLO_MIRAR:
            continue
        sn = {k: v["snippet"][k] for k in ("title", "categoryId", "defaultLanguage", "defaultAudioLanguage", "tags") if k in v["snippet"]}
        sn["description"] = nueva
        x = requests.put(f"{YT}/videos", headers=hh, timeout=60, params={"part": "snippet"}, json={"id": m.group(1), "snippet": sn})
        if x.status_code >= 400:
            fallos += 1
            print(f"  ⚠️ {x.status_code}: {x.text[:200]}")
        else:
            print("  ✅ cambiada")
    if fallos:
        sys.exit("Algún vídeo no se ha podido cambiar.")


if __name__ == "__main__":
    main()
