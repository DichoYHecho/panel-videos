"""Vídeo largo semanal «Lo que X dijo DE VERDAD» (14 dic 2026), en el estilo del vídeo de Einstein. NO publica nada.

Lee un guion de largos/*.json (escrito aparte, con fuentes verificadas), le pone voz de Gemini, busca las fotos libres
en Wikipedia/Commons, crea la música y lo monta con Remotion (composición Documental, 1920x1080).
Deja en salida_documental/: el vídeo, metadatos.json (título, descripción con capítulos y fuentes, etiquetas) y props.json.
- Voz: un audio de Gemini por cada ~330 palabras (3-4 por vídeo), con los tiempos de cada trozo sacados con Whisper.
  Se guardan en cache/voces: repetir el montaje con el mismo guion no gasta cupo. Sin voz de Gemini no se monta.
- VOZ_PRUEBA=1: voz falsa en silencio (solo para probar las imágenes, no gasta cupo ni usa Whisper).
Uso: python3 videos/documental.py largos/01_gandhi.json"""
import json, os, re, shutil, subprocess, sys, tempfile

import numpy as np
import requests
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quiz
import tts
from comun import texto_voz
from generar import slug

SALIDA = "salida_documental"
PUB = os.path.join(quiz.REMOTION, "public", "documental")
PALABRAS_POR_AUDIO = 330
INTRO = 1.6      # segundos de música antes de la voz
HUECO = 0.6      # pausa entre un audio y el siguiente
OUTRO = 3.0      # segundos de cierre tras la última palabra
VOZ = "Koda"
ESTILO = ("A real person from Spain telling a friend a fascinating true story over coffee. Native Castilian Spanish "
          "accent from Spain (peninsular Spanish), never Latin American or neutral Spanish. Not an announcer and not an "
          "advert. Warm, curious and unhurried, very clear because many listeners are older. Natural pauses between "
          "sentences; a hint of surprise when a myth is debunked; slower and more serious when quoting a real document.")
FIRMA = "Dicho y Hecho: lo que dijeron de verdad, cada día. Instagram: @dichoyhechoo_"


def foto_wikipedia(titulo, destino):
    """Descarga la foto principal libre del artículo de Wikipedia (1920 px) y devuelve (ruta relativa a public, crédito) o (None, None)."""
    r = requests.get("https://en.wikipedia.org/w/api.php", headers={"User-Agent": quiz.UA}, timeout=30, params={
        "action": "query", "format": "json", "formatversion": "2", "prop": "pageimages", "piprop": "thumbnail|name",
        "pithumbsize": "1920", "pilicense": "free", "redirects": "1", "titles": titulo})
    r.raise_for_status()
    p = (r.json().get("query", {}).get("pages") or [{}])[0]
    nombre = p.get("pageimage", "")
    if not nombre or nombre.lower().endswith(".svg") or not p.get("thumbnail"):
        return None, None
    ruta = os.path.join(destino, f"{slug(titulo)}.jpg")
    quiz.descargar(p["thumbnail"]["source"], ruta)
    try:
        credito = quiz.credito_commons(nombre)
    except requests.RequestException:
        credito = nombre
    return f"documental/{slug(titulo)}.jpg", credito


def frases_sub(texto):
    """Trozos de subtítulo: frases (y mitades de las muy largas)."""
    fr = [f.strip() for f in re.findall(r"[^.?!]+[.?!]*", texto) if f.strip()]
    out = []
    for f in fr:
        if len(f) > 95 and "," in f:
            mitad = min((m.end() for m in re.finditer(r",\s*", f)), key=lambda e: abs(e - len(f) / 2))
            out += [f[:mitad].strip(), f[mitad:].strip()]
        else:
            out.append(f)
    return out


def repartir(bloques):
    """Reparte los bloques en grupos de ~PALABRAS_POR_AUDIO palabras (cortando entre bloques)."""
    grupos, actual, n = [], [], 0
    for b in bloques:
        pal = len(b["voz"].split())
        if actual and n + pal > PALABRAS_POR_AUDIO * 1.25:
            grupos.append(actual); actual, n = [], 0
        actual.append(b); n += pal
    if actual:
        grupos.append(actual)
    # si el último grupo es muy corto, se junta con el anterior
    if len(grupos) > 1 and sum(len(b["voz"].split()) for b in grupos[-1]) < PALABRAS_POR_AUDIO * 0.35:
        grupos[-2] += grupos.pop()
    return grupos


def voz_prueba(grupo, carpeta, nombre):
    """Audio en silencio con la duración aproximada de la lectura (solo para probar)."""
    t, lista = 0.0, []
    for b in grupo:
        d = max(len(texto_voz(b["voz"]).split()) * 0.38, 1.2)
        lista.append((round(t, 3), round(t + d, 3)))
        t += d + 0.15
    sf.write(os.path.join(carpeta, f"{nombre}.wav"), np.zeros(int(t * tts.SR), dtype="float32"), tts.SR, subtype="PCM_16")
    return {"dur": round(t, 3), "trozos": lista}


def main():
    ruta_guion = sys.argv[1]
    g = json.load(open(ruta_guion, encoding="utf-8"))
    os.makedirs(SALIDA, exist_ok=True)
    shutil.rmtree(PUB, ignore_errors=True)
    os.makedirs(PUB, exist_ok=True)

    # bloques planos, con el índice de capítulo
    bloques = []
    for ci, c in enumerate(g["capitulos"]):
        for k, b in enumerate(c["bloques"]):
            bloques.append({**b, "cap": ci, "primero": k == 0})
    grupos = repartir(bloques)
    print(f"{len(bloques)} bloques · {sum(len(b['voz'].split()) for b in bloques)} palabras · {len(grupos)} audios de voz", flush=True)

    # ---- voz: un audio por grupo
    res = {}
    for gi, grupo in enumerate(grupos):
        nombre = f"voz{gi}"
        if os.environ.get("VOZ_PRUEBA"):
            res[nombre] = voz_prueba(grupo, PUB, nombre)
            continue
        try:
            r = tts.sintetizar_partes([b["voz"] for b in grupo], [len(grupo)], [nombre], PUB, VOZ, ESTILO, f"largo|{g['id']}|{gi}")
        except tts.SinVoz as e:
            sys.exit(f"SIN VOZ: {e}. No se monta el vídeo; se repite otro día (lo ya hecho queda en cache/voces).")
        res.update(r)

    # ---- línea de tiempo
    t0 = INTRO
    audios, lineas = [], []
    for gi, grupo in enumerate(grupos):
        r = res[f"voz{gi}"]
        audios.append({"src": f"documental/voz{gi}.wav", "desde": round(t0, 3)})
        for k, b in enumerate(grupo):
            ini, fin = r["trozos"][k]
            b["_desde"] = (0.0 if (gi == 0 and k == 0) else t0 + (ini if k else 0.0))
            b["_voz"] = max(fin - ini, 0.8)
        t0 += r["dur"] + HUECO
    total = t0 - HUECO + OUTRO
    flat = bloques
    for i, b in enumerate(flat):
        fin = flat[i + 1]["_desde"] if i + 1 < len(flat) else total
        b["_dur"] = round(fin - b["_desde"], 3)

    # ---- fotos
    creditos, cache_fotos = {}, {}
    for b in flat:
        v = b["v"]
        if "wiki" in v:
            tit = v.pop("wiki")
            if tit not in cache_fotos:
                try:
                    cache_fotos[tit] = foto_wikipedia(tit, PUB)
                except requests.RequestException as e:
                    print(f"[aviso] no se pudo pedir la foto de «{tit}»: {str(e)[:80]}", flush=True)
                    cache_fotos[tit] = (None, None)
                if cache_fotos[tit][0]:
                    creditos[tit] = cache_fotos[tit][1]
                else:
                    print(f"[aviso] sin foto libre para «{tit}»", flush=True)
            v["foto"] = cache_fotos[tit][0]
            if v["foto"]:
                from PIL import Image
                with Image.open(os.path.join(quiz.REMOTION, "public", v["foto"])) as im:
                    v["aspecto"] = round(im.width / im.height, 3)

    # ---- música creada con código
    subprocess.run([sys.executable, os.path.join(quiz.AQUI, "musica.py"), os.path.join(PUB, "musica.wav"), f"{total:.1f}", "11"],
                   check=True, stdout=subprocess.DEVNULL)

    props = {"titulo": g["titulo"], "total": round(total, 3), "audios": audios, "musica": "documental/musica.wav",
             "bloques": [{"desde": round(b["_desde"], 3), "dur": b["_dur"], "v": b["v"], "sub": frases_sub(b["voz"]),
                          "vozDur": round(min(b["_voz"], b["_dur"]), 3),
                          **({"capitulo": g["capitulos"][b["cap"]]["titulo"]} if b["primero"] and b["cap"] > 0 else {})}
                         for b in flat]}

    # ---- metadatos para YouTube
    def mmss(s):
        s = int(s)
        return f"{s // 60}:{s % 60:02d}"
    caps = []
    for ci, c in enumerate(g["capitulos"]):
        primero = next(b for b in flat if b["cap"] == ci and b["primero"])
        caps.append(f"{mmss(primero['_desde'])} {c['titulo']}")
    desc = [g["gancho_descripcion"], "", "Capítulos:"] + caps + ["", "Fuentes:"] + [f"- {f}" for f in g["fuentes"]]
    desc += ["", "Fotos (Wikimedia Commons, licencias libres): " + "; ".join(f"{k}: {v}" for k, v in creditos.items()) if creditos else "",
             "Recreaciones de documentos con el texto real. Música creada para este vídeo. Voz sintética.", "", FIRMA, g["hashtags"]]
    meta = {"titulo": g["titulo"], "descripcion": "\n".join(x for x in desc if x is not None).strip(), "etiquetas": g["etiquetas"]}
    json.dump(meta, open(os.path.join(SALIDA, "metadatos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(props, open(os.path.join(SALIDA, "props.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(meta["descripcion"], flush=True)

    # ---- render
    salida = os.path.abspath(os.path.join(SALIDA, f"{g['id']}.mp4"))
    with tempfile.TemporaryDirectory() as tmp:
        ruta = os.path.join(tmp, "props.json")
        shutil.copy(os.path.join(SALIDA, "props.json"), ruta)
        orden = ["npx", "remotion", "render", "src/index.ts", "Documental", salida, f"--props={ruta}", "--crf=24",
                 "--log=error", f"--concurrency={os.environ.get('CONCURRENCIA', '2')}"]
        if os.environ.get("NAVEGADOR"):  # solo para probar fuera de GitHub
            orden.append(f"--browser-executable={os.environ['NAVEGADOR']}")
        if os.environ.get("RENDER_FRAMES"):  # p. ej. 0-300: solo unos fotogramas, para probar
            orden.append(f"--frames={os.environ['RENDER_FRAMES']}")
        subprocess.run(orden, cwd=quiz.REMOTION, check=True)
    print(f"Vídeo: {salida} ({total / 60:.1f} min)")
    resumen = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen:
        with open(resumen, "a", encoding="utf-8") as fh:
            fh.write(f"### Vídeo largo {g['id']} ({total / 60:.1f} min, no publicado)\n\n```\n{meta['titulo']}\n\n{meta['descripcion']}\n```\n")


if __name__ == "__main__":
    main()
