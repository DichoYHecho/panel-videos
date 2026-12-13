"""Solo lectura (14 dic 2026): enseña cómo está publicado un vídeo largo del canal (título, descripción con capítulos,
etiquetas, duración, estadísticas, miniatura, pistas de subtítulos y comentarios) para copiar su estilo.
Uso: VIDEO=<id> python3 largo_modelo.py   (YT_CLIENT_ID, YT_CLIENT_SECRET y YT_REFRESH_TOKEN en el entorno)"""
import os, sys, requests
sys.path.insert(0, os.path.dirname(__file__))
from subir_youtube import token, YT

vid = os.environ["VIDEO"]
h = {"Authorization": f"Bearer {token()}"}
v = requests.get(f"{YT}/videos", headers=h, params={"part": "snippet,contentDetails,statistics,status", "id": vid}).json()
it = v["items"][0]
s = it["snippet"]
print("TÍTULO:", s["title"])
print("PUBLICADO:", s["publishedAt"], "· DURACIÓN:", it["contentDetails"]["duration"], "· STATS:", it["statistics"])
print("ETIQUETAS:", s.get("tags"))
print("IDIOMA:", s.get("defaultLanguage"), s.get("defaultAudioLanguage"), "· SINTÉTICO:", it["status"].get("containsSyntheticMedia"))
print("MINIATURAS:", {k: x["url"] for k, x in s["thumbnails"].items()})
print("\n=== DESCRIPCIÓN ===\n" + s["description"] + "\n=== FIN ===")
c = requests.get(f"{YT}/captions", headers=h, params={"part": "snippet", "videoId": vid})
print("\nSUBTÍTULOS:", c.status_code, [(x["snippet"]["language"], x["snippet"]["trackKind"]) for x in c.json().get("items", [])] if c.ok else c.text[:200])
if c.ok:
    for x in c.json().get("items", []):
        d = requests.get(f"{YT}/captions/{x['id']}", headers=h, params={"tfmt": "srt"})
        print(f"DESCARGA {x['id']}: {d.status_code}")
        if d.ok:
            print(d.text[:6000])
            break
cm = requests.get(f"{YT}/commentThreads", headers=h, params={"part": "snippet", "videoId": vid, "maxResults": 20, "textFormat": "plainText"})
print("\nCOMENTARIOS:", cm.status_code)
for t in cm.json().get("items", []) if cm.ok else []:
    x = t["snippet"]["topLevelComment"]["snippet"]
    print("-", x["authorDisplayName"], ":", x["textDisplay"][:200])
