"""Sube un vídeo largo a YouTube EN PRIVADO, con su miniatura (1 dic 2026, vídeo de Einstein).
Uso: python subir_largo_privado.py <video.mp4> <miniatura.jpg> <datos.json>
datos.json: {"titulo", "descripcion", "etiquetas": [...]}. No avisa a los suscriptores; Adrià lo hace público en Studio.
Si ya hay un vídeo con el mismo título en el canal, no lo vuelve a subir (solo repone la miniatura)."""
import json, os, sys
import requests

YT = "https://www.googleapis.com/youtube/v3"


def token():
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    r.raise_for_status()
    return r.json()["access_token"]


def ya_subido(hh, titulo):
    canal = requests.get(f"{YT}/channels", headers=hh, params={"part": "contentDetails", "mine": "true"}, timeout=60).json()
    lista = canal["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    items = requests.get(f"{YT}/playlistItems", headers=hh, timeout=60,
                         params={"part": "snippet,contentDetails", "playlistId": lista, "maxResults": 50}).json().get("items", [])
    return next((i["contentDetails"]["videoId"] for i in items if i["snippet"]["title"].strip() == titulo.strip()), None)


def main():
    video, mini, datos = sys.argv[1:4]
    d = json.load(open(datos, encoding="utf-8"))
    hh = {"Authorization": f"Bearer {token()}"}
    vid = ya_subido(hh, d["titulo"])
    if vid:
        print("Ya estaba subido:", vid)
    else:
        cuerpo = {"snippet": {"title": d["titulo"][:100], "description": d["descripcion"].replace("<", "‹").replace(">", "›")[:4990],
                              "tags": d.get("etiquetas", []), "categoryId": "27", "defaultLanguage": "es", "defaultAudioLanguage": "es"},
                  "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "embeddable": True,
                             "license": "youtube", "containsSyntheticMedia": True}}
        bytes_video = open(video, "rb").read()
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos", timeout=120,
                          params={"uploadType": "resumable", "part": "snippet,status", "notifySubscribers": "false"},
                          headers={**hh, "Content-Type": "application/json; charset=UTF-8",
                                   "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(bytes_video))},
                          data=json.dumps(cuerpo))
        if r.status_code >= 400:
            sys.exit(f"YouTube {r.status_code}: {r.text[:400]}")
        r = requests.put(r.headers["Location"], data=bytes_video, timeout=1800, headers=hh)
        if r.status_code >= 400:
            sys.exit(f"YouTube {r.status_code}: {r.text[:400]}")
        vid = r.json()["id"]
        print("Subido:", vid)
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set", timeout=120,
                      params={"videoId": vid, "uploadType": "media"}, headers={**hh, "Content-Type": "image/jpeg"},
                      data=open(mini, "rb").read())
    print("Miniatura:", r.status_code, r.text[:200] if r.status_code >= 400 else "ok")
    st = requests.get(f"{YT}/videos", headers=hh, params={"part": "status,snippet", "id": vid}, timeout=60).json()["items"][0]
    linea = f"https://youtu.be/{vid} · estado {st['status']['privacyStatus']} · subida {st['status'].get('uploadStatus')} · «{st['snippet']['title']}»"
    print(linea)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8").write(linea + "\n")
    if st["status"]["privacyStatus"] != "private":
        sys.exit("¡Ojo! El vídeo no ha quedado en privado.")


if __name__ == "__main__":
    main()
