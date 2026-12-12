"""Diagnóstico de Buffer (12 dic 2026, solo lectura): muestra los posts de los últimos días con su canal, estado,
hora y error, y la lista de canales. No publica ni cambia nada. Secret: BUFFER_API_KEY."""
import json, os, sys, urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ORG = "6ac6ccc45fecc6a92564dae9"
MADRID = ZoneInfo("Europe/Madrid")
DIAS = int(os.environ.get("DIAS") or 6)


def buffer(q):
    req = urllib.request.Request("https://api.buffer.com", data=json.dumps({"query": q}).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}", "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=60))


try:
    d = buffer('query { channels(input: { organizationId: "%s" }) { id service name } }' % ORG)
    canales = {c["id"]: f"{c['service']}:{c['name']}" for c in (d.get("data") or {}).get("channels") or []}
    print("CANALES:", json.dumps(canales, ensure_ascii=False) if canales else json.dumps(d, ensure_ascii=False)[:300])
except Exception as e:
    canales = {}
    print("CANALES: error", e)

desde = (datetime.now(timezone.utc) - timedelta(days=DIAS)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
q = ('query { posts(first: 100, input: { organizationId: "%s", filter: { status: [sent, sending, scheduled, error, draft, needs_approval], '
     'createdAt: { start: "%s" } }, sort: [{ field: createdAt, direction: desc }] }) '
     '{ edges { node { id status channelId text sentAt dueAt createdAt assets { type } error { message } } } } }') % (ORG, desde)
d = buffer(q)
if d.get("errors"):
    sys.exit("Error de la API: " + json.dumps(d["errors"], ensure_ascii=False)[:400])
filas = []
for e in d["data"]["posts"]["edges"]:
    p = e["node"]
    t = p.get("sentAt") or p.get("dueAt") or p.get("createdAt")
    hora = datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(MADRID).strftime("%d/%m %H:%M") if t else "?"
    tipo = "vídeo" if any(a.get("type") == "video" for a in p.get("assets") or []) else "foto"
    err = ((p.get("error") or {}).get("message") or "").replace("\n", " ")[:110]
    filas.append(f"{hora} | {canales.get(p['channelId'], p['channelId'])[:26]:26} | {p['status']:10} | {tipo} | {(p.get('text') or '')[:32].replace(chr(10), ' ')} | {err}")
print(f"POSTS desde hace {DIAS} días: {len(filas)}")
print("\n".join(sorted(filas, reverse=True)))
