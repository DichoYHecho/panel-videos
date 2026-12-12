"""Relleno automático (12 dic 2026, pedido por Adrià): que nunca pase un día sin vídeo.

Si en «Formatos DyH» NO queda ningún vídeo en «Aprobado» (ni programado ni pendiente de salir), primero se aprueba uno «Por Revisar»
de esos mismos formatos (con vídeo y sin avisos) y, si no hay, se aprueba UNA
publicación de las frases célebres de siempre («Panel de Contenido» → Publicaciones) para que Make la publique en su
siguiente hueco (12:00 o 17:00). Solo se aprueba una que:
  - esté «Por Revisar», tenga «Vídeo» y NO tenga ningún aviso en «Avisos» (crédito pendiente, sin texto, etc.);
  - y solo si no hay ya 2 o más «Aprobado» esperando en Panel de Contenido (no se aprueba de más).
La más antigua primero. SOLO_MIRAR=1: dice qué haría sin cambiar nada.
Secrets: AIRTABLE_TOKEN (Panel de Contenido) y AIRTABLE_TOKEN_FORMATOS (Formatos DyH)."""
import json, os, urllib.parse, urllib.request

PANEL, T_PUB = "appeuC0uIAlqqp1h9", "tbl7ynqI9bJrWtR0m"
FORMATOS, T_VID = "appvmfWCVMC1oQyiI", "Vídeos"
SOLO_MIRAR = os.environ.get("SOLO_MIRAR") == "1"
MAX_ESPERANDO = 2


def api(metodo, url, token, cuerpo=None):
    req = urllib.request.Request(url, method=metodo, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    return json.load(urllib.request.urlopen(req, timeout=60))


def listar(base, tabla, formula, campos, orden=None, tope=100, token=None):
    q = [("pageSize", str(tope)), ("filterByFormula", formula)] + [("fields[]", c) for c in campos]
    if orden:
        q += [("sort[0][field]", orden), ("sort[0][direction]", "asc")]
    return api("GET", f"https://api.airtable.com/v0/{base}/{urllib.parse.quote(tabla)}?{urllib.parse.urlencode(q)}", token)["records"]


def main():
    tf, tp = os.environ.get("AIRTABLE_TOKEN_FORMATOS"), os.environ.get("AIRTABLE_TOKEN")
    if not tf or not tp:
        print("Faltan los secrets AIRTABLE_TOKEN / AIRTABLE_TOKEN_FORMATOS: no se hace nada.")
        return
    nuevos = listar(FORMATOS, T_VID, "{Estado}='Aprobado'", ["Nombre"], token=tf)
    if nuevos:
        print(f"Quedan {len(nuevos)} vídeos aprobados de los formatos nuevos: no hace falta relleno.")
        return
    # 1.º: un vídeo «Por Revisar» de los propios formatos nuevos (con vídeo y sin avisos): sale por GitHub sin depender de Make
    propios = listar(FORMATOS, T_VID, "AND({Estado}='Por Revisar', {Vídeo}, LEN({Avisos}&'')=0)", ["Nombre"], orden="Publicar el", tope=3, token=tf)
    if propios:
        n = propios[0]["fields"].get("Nombre", "?")
        print(f"Formatos nuevos vacío: se aprueba el vídeo «{n}» de los propios formatos nuevos" + (" [solo mirar]" if SOLO_MIRAR else ""))
        if not SOLO_MIRAR:
            api("PATCH", f"https://api.airtable.com/v0/{FORMATOS}/{urllib.parse.quote(T_VID)}", tf, {"records": [{"id": propios[0]["id"], "fields": {"Estado": "Aprobado"}}]})
        return
    # 2.º: una frase célebre de siempre (Panel de Contenido), que publica Make
    esperando = listar(PANEL, T_PUB, "{Estado}='Aprobado'", ["Autor"], token=tp)
    if len(esperando) >= MAX_ESPERANDO:
        print(f"Formatos nuevos vacío, pero ya hay {len(esperando)} frases aprobadas esperando en Panel de Contenido: nada que hacer.")
        return
    candidatas = listar(PANEL, T_PUB, "AND({Estado}='Por Revisar', {Vídeo}, LEN({Avisos}&'')=0)", ["Autor", "Frase"],
                        orden="Fecha de Creación", tope=3, token=tp)
    if not candidatas:
        print("⚠️ Formatos nuevos vacío y NO hay frases «Por Revisar» con vídeo y sin avisos para rellenar. Hay que preparar vídeos.")
        raise SystemExit("Sin relleno disponible")
    c = candidatas[0]
    print(f"Formatos nuevos vacío: se aprueba «{c['fields'].get('Autor', '?')}» ({c['fields'].get('Frase', '')[:60]}…)" + (" [solo mirar]" if SOLO_MIRAR else ""))
    if not SOLO_MIRAR:
        api("PATCH", f"https://api.airtable.com/v0/{PANEL}/{T_PUB}", tp, {"records": [{"id": c["id"], "fields": {"Estado": "Aprobado"}}]})
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(f"### Relleno de frases\n\nAprobada: {c['fields'].get('Autor', '?')}\n")


main()
