"""Genera SOLAS fichas del formato «¿Lo dijo o no lo dijo?» (23 dic 2026). No toca Airtable ni publica nada.

Nada sale de la memoria de la IA. El programa:
  1. baja de Wikiquote (inglés) la sección «Misattributed» (frases mal atribuidas) de un autor famoso;
  2. pide a Gemini (texto, nivel gratuito) que EXTRAIGA de ese texto, citándolo literalmente, la frase, quién o dónde la
     escribió de verdad y en qué año, y que traduzca la frase al español;
  3. COMPRUEBA por su cuenta que la frase y la nota copiadas existen palabra por palabra en la página, que el año está en
     la nota y que el autor real figura en ella; si algo no cuadra, se descarta;
  4. saca la vida del autor de Wikidata (no de la IA) y calcula los años («murió 128 años antes») con código;
  5. monta la ficha con las mismas plantillas de formatos/semana1.py, con la URL de la fuente en «fuentes».
Solo se aceptan casos en que la frase aparece por primera vez DESPUÉS de morir el autor, que es lo que la
plantilla del vídeo cuenta. Las fichas salen en <destino>/auto_*.json y pasan por «Por Revisar» como siempre.
Uso: python videos/generar_fichas.py <carpeta destino> [cuántas, por defecto 4] [--seco]"""
import datetime, glob, hashlib, json, os, random, re, sys, unicodedata, urllib.parse

import requests

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(RAIZ, "formatos"))
import quiz
from generar import slug
from semana1 import lodijo

UA = {"User-Agent": "DichoYHechoBot/1.1 (https://www.instagram.com/dichoyhechoo_/) GitHubActions"}
GEMINI = "https://generativelanguage.googleapis.com/v1beta"
MODELOS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
# Autores famosos (título de Wikipedia/Wikiquote en inglés). Solo son nombres: todo lo demás sale de las páginas.
AUTORES = [
    "Albert Einstein", "Mark Twain", "Abraham Lincoln", "Mahatma Gandhi", "Voltaire", "Winston Churchill", "Oscar Wilde",
    "Marilyn Monroe", "Maya Angelou", "Nelson Mandela", "Martin Luther King Jr.", "Benjamin Franklin", "Aristotle", "Plato",
    "Confucius", "Buddha", "Lao Tzu", "Friedrich Nietzsche", "Ralph Waldo Emerson", "Henry David Thoreau", "Thomas Jefferson",
    "George Washington", "Napoleon", "Leonardo da Vinci", "Steve Jobs", "Walt Disney", "Henry Ford", "Dalai Lama", "Mother Teresa",
    "Eleanor Roosevelt", "Franklin D. Roosevelt", "John F. Kennedy", "Theodore Roosevelt", "Ernest Hemingway", "William Shakespeare",
    "Charles Darwin", "Isaac Newton", "Galileo Galilei", "Sigmund Freud", "Carl Jung", "Karl Marx", "Niccolò Machiavelli",
    "Sun Tzu", "Socrates", "Marcus Aurelius", "Seneca the Younger", "Edmund Burke", "Thomas Edison", "Nikola Tesla", "Bruce Lee",
    "Muhammad Ali", "Audrey Hepburn", "Charlie Chaplin", "Pablo Picasso", "Vincent van Gogh", "Frida Kahlo", "Jane Austen",
    "Dr. Seuss", "Rumi", "Khalil Gibran", "Rabindranath Tagore", "Helen Keller", "Anne Frank", "Che Guevara", "Fidel Castro",
    "Margaret Mead", "Stephen Hawking", "Carl Sagan", "Richard Feynman", "Thomas Paine", "Alexander the Great", "Julius Caesar",
    "Cicero", "Epictetus", "Dante Alighieri", "Miguel de Cervantes", "Victor Hugo", "Leo Tolstoy", "Fyodor Dostoevsky",
    "Franz Kafka", "Jean-Paul Sartre", "Albert Camus", "Simone de Beauvoir", "Bertrand Russell", "George Orwell", "Aldous Huxley",
    "Dwight D. Eisenhower", "Ronald Reagan", "Margaret Thatcher", "Mao Zedong", "Joseph Stalin", "Adolf Hitler",
    "Frederick Douglass", "Susan B. Anthony", "Malcolm X", "Rosa Parks", "Robert Frost", "Emily Dickinson", "Walt Whitman",
    "Winston Churchill", "Vince Lombardi", "Michael Jordan", "Pelé", "Bob Marley", "John Lennon", "Elvis Presley", "Bill Gates",
    "Warren Buffett", "Peter Drucker", "Tony Robbins", "Jim Rohn", "Buddha", "Jesus", "Francis of Assisi", "Augustine of Hippo",
]
CIERRES = [
    ("¿Tú también la habías visto con su firma?", "¿Tú también la habías visto con su *firma*?"),
    ("¿Dónde la habías leído tú?", "¿Dónde la habías *leído* tú?"),
    ("¿Te la habían mandado alguna vez?", "¿Te la habían *mandado* alguna vez?"),
    ("¿Tú también la habías compartido?", "¿Tú también la habías *compartido*?"),
    ("¿Te habías creído que era suya?", "¿Te habías *creído* que era suya?"),
]


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


# ---------------------------------------------------------------- Wikiquote
def misattributed(titulo):
    """(texto de la sección «Misattributed» en wikitexto, URL) o (None, None)."""
    api = "https://en.wikiquote.org/w/api.php"
    r = requests.get(api, headers=UA, timeout=30, params={"action": "parse", "page": titulo, "prop": "sections", "format": "json", "redirects": "1"})
    if r.status_code >= 400 or "parse" not in r.json():
        return None, None
    sec = next((s for s in r.json()["parse"]["sections"] if s["line"].strip().lower().startswith("misattributed")), None)
    if not sec:
        return None, None
    r = requests.get(api, headers=UA, timeout=30, params={"action": "parse", "page": titulo, "prop": "wikitext", "section": sec["index"], "format": "json", "redirects": "1"})
    txt = r.json()["parse"]["wikitext"]["*"]
    txt = re.sub(r"<ref[^>]*>.*?</ref>|<ref[^>]*/>", "", txt, flags=re.S)
    txt = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", txt)       # [[a|b]] → b
    txt = re.sub(r"\[(https?://\S+)\s+([^\]]+)\]", r"\2 (\1)", txt)    # [url texto] → texto (url)
    txt = re.sub(r"'{2,}", "", txt)
    url = "https://en.wikiquote.org/wiki/" + urllib.parse.quote(titulo.replace(" ", "_")) + "#Misattributed"
    return txt.strip(), url


# ---------------------------------------------------------------- Gemini (solo extrae y traduce)
def extraer(autor, texto):
    prompt = (
        f"Texto de Wikiquote (sección «Misattributed» de {autor}). Eres un extractor: NO uses nada que no esté en el texto.\n"
        "Elige hasta 4 entradas donde el propio texto diga (a) quién escribió o dijo de verdad la frase, o dónde apareció "
        "por primera vez, Y (b) un año concreto. Descarta las que solo digan «no hay prueba» sin año ni origen.\n"
        "Para cada una devuelve:\n"
        '- "cita_en": la frase COPIADA LETRA POR LETRA del texto (sin comillas ni notas),\n'
        '- "nota": un trozo de 40 a 300 caracteres COPIADO LETRA POR LETRA del texto que contenga el año y el origen real,\n'
        '- "anio": el año (número) en que aparece por primera vez o la escribió el autor real,\n'
        '- "tipo": «origen» si el año es cuando otra persona real escribió o publicó la frase; «atribucion» si es solo cuando empezó a atribuirse al autor famoso,\n'
        '- "origen_real": nombre de la persona u obra de ese origen, tal como aparece en la nota,\n'
        '- "cita_es": traducción fiel y natural al español de España de cita_en (máx. 140 caracteres; si no cabe, descarta la entrada),\n'
        '- "doc_es": cómo decir el origen en español, empezando por un artículo, p. ej. «un libro de Evelyn Beatrice Hall» o «un artículo de la historiadora Laurel Thatcher Ulrich» (solo con datos de la nota),\n'
        '- "doc_corto": nombre corto del origen (máx. 24 caracteres), p. ej. «Evelyn B. Hall»,\n'
        '- "doc_sub": etiqueta de 2-4 palabras, p. ej. «libro de 1906»,\n'
        '- "nombre_es": nombre del autor al que se atribuye, en español, y "apellido": cómo llamarlo en una frase (p. ej. «Voltaire», «Twain»).\n'
        'Devuelve SOLO JSON: {"items": [...]}. Si no hay ninguna entrada válida, {"items": []}.\n\n'
        f"TEXTO:\n{texto[:9000]}")
    cuerpo = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}}
    for modelo in MODELOS:
        try:
            r = requests.post(f"{GEMINI}/models/{modelo}:generateContent", json=cuerpo, timeout=120,
                              headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            if r.status_code >= 400:
                raise RuntimeError(f"{r.status_code}: {r.text[:120]}")
            return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"]).get("items", [])
        except Exception as e:
            print(f"  Gemini {modelo}: {str(e)[:120]}", flush=True)
    return None


def valido(it, texto, nace, muere):
    """Comprobaciones propias, sin fiarse de la IA. Devuelve el motivo del descarte o None si vale."""
    for k in ("cita_en", "nota", "anio", "tipo", "origen_real", "cita_es", "doc_es", "doc_corto", "doc_sub", "nombre_es", "apellido"):
        if not it.get(k):
            return f"falta {k}"
    t = norm(texto)
    if norm(it["cita_en"]) not in t:
        return "la frase no está literal en la página"
    if norm(it["nota"]) not in t:
        return "la nota no está literal en la página"
    try:
        a = int(it["anio"])
    except (TypeError, ValueError):
        return "año no numérico"
    if str(a) not in it["nota"]:
        return "el año no está en la nota"
    if not any(len(p) > 2 and norm(p) in norm(it["nota"]) for p in re.split(r"\W+", it["origen_real"])):
        return "el origen real no figura en la nota"
    if len(it["cita_es"]) > 140 or len(it["cita_en"]) > 220:
        return "frase demasiado larga"
    if it["tipo"] not in ("origen", "atribucion"):
        return "tipo desconocido"
    if not (nace and muere):
        return "sin fechas del autor en Wikidata"
    if not a > muere:
        return "el origen no es posterior a su muerte (la plantilla no lo cuenta)"
    return None


# ---------------------------------------------------------------- ficha
def en_palabras(n):
    from num2words import num2words
    s = num2words(n, lang="es")
    s = re.sub(r"\buno$", "un", s)
    s = re.sub(r"veintiuno$", "veintiún", s)
    return s


def construir(autor_wiki, it, nace, muere, url):
    a = int(it["anio"])
    cita = it["cita_es"].strip().strip("«»\"“”")
    palabras = sorted({w for w in re.findall(r"[\wáéíóúüñÁÉÍÓÚÑ]+", cita) if len(w) >= 6}, key=len, reverse=True)
    marcada = re.sub(rf"\b{re.escape(palabras[0])}\b", f"*{palabras[0]}*", cita, count=1) if palabras else cita
    ap = it["apellido"].strip()
    nombre = it["nombre_es"].strip()
    if a > muere:
        n = a - muere
        vida = f"Pero {ap} vivió de ⟦vida0⟧{nace} a ⟦vida1⟧{muere}: ⟦murio⟧murió ⟦anios⟧{en_palabras(n)} años antes."
        doc = it["doc_es"].strip().rstrip(".")
        if it["tipo"] == "origen":
            origen = f"Aparece por primera vez en ⟦anio⟧{a}, en ⟦doc⟧{doc}."
            desc_cuerpo = f"Se atribuye a {nombre}, pero el origen que se conoce es de {a}, {n} años después de su muerte."
        else:
            origen = f"Se le atribuye por primera vez en ⟦anio⟧{a}, en ⟦doc⟧{doc}."
            desc_cuerpo = f"Se atribuye a {nombre}, pero no hay rastro de ella en su época: se le atribuye por primera vez en {a}, {n} años después de su muerte."
    else:
        n = nace - a
        vida = f"Pero {ap} nació en ⟦vida0⟧{nace}: ⟦murio⟧la frase ya existía ⟦anios⟧{en_palabras(n)} años antes, y ⟦vida1⟧murió en {muere}."
        origen = f"Ya aparece en ⟦anio⟧{a}, en ⟦doc⟧{it['doc_es'].strip().rstrip('.')}."
        desc_cuerpo = f"Se atribuye a {nombre}, pero ya existía en {a}, {n} años antes de que naciera."
    cierre = CIERRES[int(hashlib.sha1(cita.encode()).hexdigest(), 16) % len(CIERRES)]
    ident = f"auto_lodijo_{slug(ap)}_{a}_{hashlib.sha1(cita.encode()).hexdigest()[:5]}"
    corta = cita if len(cita) <= 52 else cita[:50].rsplit(" ", 1)[0] + "…"
    etiqueta = {"etiqueta": "no es suya"}
    o = {"anio": a, "doc": it["doc_corto"].strip()[:24], "docSub": it["doc_sub"].strip()[:32], "nace": nace, "muere": muere, **etiqueta}
    ficha = lodijo(ident, nombre, ap, autor_wiki, [0.5, 0.3], f"esta frase que se atribuye a {nombre}", f"no es de {nombre}?",
                   cita, marcada, origen, vida, cierre[0], cierre[1], o,
                   fuentes=f"Wikiquote (en), «{autor_wiki}», sección Misattributed: «{it['nota'].strip()}» — {url} (generada automáticamente; frase y nota comprobadas literalmente en la página).",
                   titulo=f"¿Lo dijo {nombre}? «{corta}»",
                   desc=f"{desc_cuerpo}\n\n{cierre[0]}", tags=f"#{slug(ap).replace('-', '')} #frasesfalsas")
    ficha["auto"] = True
    return ficha


def claves_existentes(destino):
    claves, ids = set(), set()
    for ruta in glob.glob(os.path.join(RAIZ, "formatos", "fichas", "*.json")) + glob.glob(os.path.join(destino, "*.json")):
        try:
            f = json.load(open(ruta, encoding="utf-8"))
        except ValueError:
            continue
        ids.add(f.get("id"))
        p = f.get("props", {})
        claves.add(norm(p.get("cita", "").replace("*", "")))
    return claves, ids


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seco = "--seco" in sys.argv
    destino = args[0]
    cuantas = int(args[1]) if len(args) > 1 else 4
    os.makedirs(destino, exist_ok=True)
    claves, ids = claves_existentes(destino)
    # orden de autores: cambia cada día (determinista) para repartir
    rnd = random.Random(datetime.date.today().toordinal())
    autores = list(dict.fromkeys(AUTORES))
    rnd.shuffle(autores)
    hechas, intentos = 0, 0
    for autor in autores:
        if hechas >= cuantas or intentos >= 40:
            break
        intentos += 1
        try:
            texto, url = misattributed(autor)
        except (requests.RequestException, KeyError, ValueError) as e:
            print(f"- {autor}: no se pudo leer Wikiquote ({str(e)[:60]})", flush=True)
            continue
        if not texto or len(texto) < 200:
            print(f"- {autor}: sin sección «Misattributed»", flush=True)
            continue
        datos = quiz.entidades([autor]).get(autor) or {}
        # Wikidata da (año, precisión); solo vale si tiene al menos precisión de año (9) y el año es d. C.
        nace, muere = [(x[0] if x and x[1] >= 9 and x[0] > 0 else None) for x in (datos.get("nace"), datos.get("muere"))]
        items = extraer(autor, texto)
        if items is None:
            sys.exit("Gemini no responde: se repite otro día")
        print(f"- {autor}: {len(items)} propuestas de Gemini", flush=True)
        for it in items:
            if hechas >= cuantas:
                break
            motivo = valido(it, texto, nace, muere)
            if motivo:
                print(f"    descartada ({motivo}): {str(it.get('cita_en'))[:60]}", flush=True)
                continue
            f = construir(autor, it, nace, muere, url)
            if norm(f["props"]["cita"].replace("*", "")) in claves or f["id"] in ids:
                print(f"    ya existe: {f['id']}", flush=True)
                continue
            print(f"    OK {f['id']}: «{f['props']['cita']}» ({it['anio']}, {it['origen_real']})", flush=True)
            if not seco:
                with open(os.path.join(destino, f["id"] + ".json"), "w", encoding="utf-8", newline="\n") as out:
                    json.dump(f, out, ensure_ascii=False, indent=1)
                    out.write("\n")
            claves.add(norm(f["props"]["cita"].replace("*", "")))
            ids.add(f["id"])
            hechas += 1
    print(f"Fichas nuevas: {hechas}")


if __name__ == "__main__":
    main()
