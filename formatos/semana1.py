"""Genera las fichas de la semana 1 de los formatos nuevos (fase 3.4, 28 nov 2026): formatos/fichas/s1_*.json.
Todo verificado (fuentes en «fuentes»; nunca en pantalla). Uso: python formatos/semana1.py"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, "fichas")
CASTELLANO = "Native Castilian Spanish accent from Spain (peninsular Spanish), never Latin American or neutral Spanish. Natural and sincere, never sounds like an advert."
TAGS = "#citascelebres #dichoyhecho"


def guardar(f):
    with open(os.path.join(DEST, f["id"] + ".json"), "w", encoding="utf-8", newline="\n") as out:
        json.dump(f, out, ensure_ascii=False, indent=1)
        out.write("\n")


# ---------------------------------------------------------------- ¿Lo dijo o no lo dijo?
EST_LODIJO = ("Warm documentary narrator telling a surprising fact. " + CASTELLANO + " Ask the opening question with intrigue: make a clear dramatic pause of about one second before the twist, then say it with emphasis. "
              "Read the quote calmly. Pause, then say 'Falso.' firmly and briefly. Tell the real origin like a curious friend, at a lively pace, with a short pause before 'Pero'. Pause, then end with a friendly, light question.")


def lodijo(id, autor, apellido, wiki, foco, gancho_a, gancho_b, cita, cita_marcada, origen_txt, vida_txt, pregunta, pregunta_marcada, o, voz="Koda", musica=11, fuentes="", titulo="", desc="", tags=""):
    texto = f"¿Sabías que {gancho_a}... ⟦giro⟧{gancho_b}\n\n⟦cita⟧{cita}⟦/cita⟧\n\n⟦veredicto⟧Falso.\n\n⟦origen⟧{origen_txt}\n\n⟦autorNodo⟧{vida_txt}\n\n⟦pregunta⟧{pregunta}"
    foto = f"gen/{id}.jpg"
    return {
        "id": id, "composicion": "LoDijo", "formato": "¿Lo dijo o no lo dijo?", "titulo": titulo,
        "descripcion": f"{desc}\n\n{TAGS} {tags}", "fuentes": fuentes,
        "voz": {"nombre": voz, "estilo": EST_LODIJO, "texto": texto}, "musica": musica,
        "imagenes": [{"destino": foto, "wiki": wiki}],
        "props": {
            "foto": foto, "foco": foco, "fotoNodo": foto, "autor": autor, "cita": cita_marcada, "veredicto": "falso",
            "voz": "@voz", "musica": "@musica", "citaIdx": "@cita.idx",
            "gancho": {"a": f"¿Sabías que {gancho_a}…", "b": gancho_b, "tB": "@giro"},
            "t": {k: f"@{k}" for k in ["cita", "veredicto", "origen", "anio", "doc", "autorNodo", "vida0", "vida1", "murio", "anios", "pregunta"]},
            "origen": o, "pregunta": pregunta_marcada,
        },
    }


LODIJO = [
    lodijo("s1_lodijo_gandhi", "Mahatma Gandhi", "Gandhi", "Mahatma Gandhi", [0.5, 0.3],
           "esta frase de Gandhi", "nunca la dijo Gandhi?",
           "Sé el cambio que quieres ver en el mundo.", "Sé el *cambio* que quieres ver en el mundo.",
           "La idea aparece en ⟦anio⟧1974, en un ⟦doc⟧texto de una maestra de Brooklyn, Arleen Lorrance.",
           "Pero Gandhi vivió de ⟦vida0⟧1869 a ⟦vida1⟧1948: ⟦murio⟧murió ⟦anios⟧veintiséis años antes.",
           "¿Tú también la habías compartido como suya?", "¿Tú también la habías compartido como *suya*?",
           {"anio": 1974, "doc": "Arleen Lorrance", "docSub": "maestra de Brooklyn", "nace": 1869, "muere": 1948},
           fuentes="Quote Investigator (23 oct 2017): Arleen Lorrance, «The Love Project», en R. D. Kellough (ed.), «Developing Priorities and a Style», 1974.",
           titulo="¿Lo dijo Gandhi? «Sé el cambio que quieres ver en el mundo»",
           desc="Es una de las frases más compartidas de Gandhi… y no aparece en ninguno de sus escritos. La primera vez que se documenta es en 1974, de la mano de una maestra de Brooklyn.\n\n¿Conocías el origen?",
           tags="#gandhi #frasesfalsas #reflexion"),
    lodijo("s1_lodijo_francisco", "San Francisco de Asís", "Francisco", "Francis of Assisi", [0.5, 0.35],
           "la famosa oración de San Francisco", "no la escribió San Francisco?",
           "Señor, hazme un instrumento de tu paz.", "Señor, hazme un instrumento de tu *paz*.",
           "Aparece por primera vez en ⟦anio⟧1912, sin firma, en ⟦doc⟧una pequeña revista católica francesa, La Clochette.",
           "Pero San Francisco vivió de ⟦vida0⟧1182 a ⟦vida1⟧1226: ⟦murio⟧murió casi ⟦anios⟧setecientos años antes.",
           "¿Sigue siendo igual de bonita para ti?", "¿Sigue siendo igual de *bonita* para ti?",
           {"anio": 1912, "doc": "La Clochette", "docSub": "revista católica francesa", "nace": 1182, "muere": 1226, "etiqueta": "casi 700 años después"},
           fuentes="Quote Investigator (22 dic 2011), «Prayer of Saint Francis»; Franciscan Archive. «La Clochette», n.º 12, diciembre de 1912.",
           titulo="¿La escribió San Francisco? «Señor, hazme un instrumento de tu paz»",
           desc="La oración por la paz se reza en todo el mundo como si fuera de San Francisco de Asís, pero su primera aparición es de 1912, en una revista francesa y sin firma. Eso no le quita nada de su belleza.\n\n¿La rezas o la conocías?",
           tags="#sanfranciscodeasis #fe #oracion"),
    lodijo("s1_lodijo_teresa", "Madre Teresa de Calcuta", "Teresa", "Mother Teresa", [0.5, 0.3],
           "este texto de la Madre Teresa", "no lo escribió ella?",
           "Haz el bien de todos modos.", "Haz el *bien* de todos modos.",
           "Lo escribió en ⟦anio⟧1968 ⟦doc⟧Kent Keith, un estudiante de Harvard de diecinueve años.",
           "La Madre Teresa, que vivió de ⟦vida0⟧1910 a ⟦vida1⟧1997, ⟦murio⟧lo tenía colgado en ⟦anios⟧un hogar de Calcuta. Por eso se pensó que era suyo.",
           "¿Sabías que era de un estudiante?", "¿Sabías que era de un *estudiante*?",
           {"anio": 1968, "doc": "Kent M. Keith", "docSub": "estudiante de Harvard, 19 años", "nace": 1910, "muere": 1997, "etiqueta": "lo colgó en Calcuta"},
           voz="Koda",
           fuentes="Quote Investigator (18 may 2012), «Do Good Anyway»; paradoxicalcommandments.com («The Silent Revolution», Harvard Student Agencies, 1968); America Magazine (3 jul 2024).",
           titulo="¿Lo escribió la Madre Teresa? «Haz el bien de todos modos»",
           desc="Los «mandamientos paradójicos» se atribuyen a la Madre Teresa, pero los escribió en 1968 un estudiante de Harvard. Ella tenía una versión colgada en un hogar de Calcuta, y de ahí viene la confusión.\n\n¿Tú también creías que era suyo?",
           tags="#madreteresa #fe #frasesfalsas"),
    lodijo("s1_lodijo_lincoln", "Abraham Lincoln", "Lincoln", "Abraham Lincoln", [0.5, 0.3],
           "esta frase de Lincoln", "nadie la oyó de su boca?",
           "Puedes engañar a algunos todo el tiempo, pero no a todos todo el tiempo.", "Puedes engañar a algunos todo el tiempo, pero no a *todos* todo el tiempo.",
           "La primera vez que se le atribuye es en ⟦anio⟧1885, en ⟦doc⟧la carta de un lector a un periódico de Nueva York.",
           "Pero Lincoln vivió de ⟦vida0⟧1809 a ⟦vida1⟧1865: ⟦murio⟧llevaba ⟦anios⟧veinte años muerto.",
           "¿Crees que alguna vez la dijo?", "¿Crees que alguna vez la *dijo*?",
           {"anio": 1885, "doc": "carta a «The Voice»", "docSub": "periódico de Nueva York", "nace": 1809, "muere": 1865},
           fuentes="Quote Investigator (11 dic 2013), «You Can Fool All the People…»: carta de H. Clay Bascom en «The Voice» (Nueva York), 3 sep 1885.",
           titulo="¿Lo dijo Lincoln? «No puedes engañar a todos todo el tiempo»",
           desc="Se repite como frase de Abraham Lincoln, pero no hay ningún testimonio de su época. La primera atribución aparece en 1885, veinte años después de su muerte.\n\n¿Y tú qué crees, la dijo o no?",
           tags="#lincoln #frasesfalsas #historia"),
    lodijo("s1_lodijo_twain", "Mark Twain", "Twain", "Mark Twain", [0.5, 0.3],
           "esta frase de Mark Twain", "nunca la escribió Twain?",
           "Si no lees el periódico, estás desinformado; si lo lees, estás mal informado.", "Si no lees el periódico, estás *desinformado*; si lo lees, estás mal informado.",
           "Se le atribuye por primera vez en el año ⟦anio⟧2000, en ⟦doc⟧un foro de internet.",
           "Pero Twain vivió de ⟦vida0⟧1835 a ⟦vida1⟧1910: ⟦murio⟧llevaba ⟦anios⟧noventa años muerto.",
           "¿Te la habían mandado alguna vez?", "¿Te la habían *mandado* alguna vez?",
           {"anio": 2000, "doc": "foro de internet", "docSub": "Usenet", "nace": 1835, "muere": 1910},
           fuentes="Quote Investigator (3 dic 2016), «If You Don't Read the Newspaper…»: primera atribución en Usenet, 2 nov 2000; no figura en la obra de Twain.",
           titulo="¿Lo dijo Mark Twain? «Si lees el periódico, estás mal informado»",
           desc="Circula por todas partes con la firma de Mark Twain, pero no está en ninguno de sus libros, cartas ni discursos. La primera vez que se le atribuye es en el año 2000, en un foro de internet.\n\n¿Te habían enviado esta frase alguna vez?",
           tags="#marktwain #frasesfalsas #periodismo"),
    lodijo("s1_lodijo_antonieta", "María Antonieta", "Antonieta", "Marie Antoinette", [0.5, 0.3],
           "María Antonieta", "nunca dijo «que coman pasteles»?",
           "Si no tienen pan, que coman pasteles.", "Si no tienen pan, que coman *pasteles*.",
           "La anécdota la cuenta ⟦doc⟧Rousseau en sus Confesiones, escritas hacia ⟦anio⟧1765, y habla solo de «una gran princesa».",
           "María Antonieta vivió de ⟦vida0⟧1755 a ⟦vida1⟧1793: ⟦murio⟧entonces era una niña de ⟦anios⟧nueve años que vivía en Viena.",
           "¿Tú también se lo habías oído a ella?", "¿Tú también se lo habías oído a *ella*?",
           {"anio": 1765, "doc": "Rousseau", "docSub": "«Confesiones»", "nace": 1755, "muere": 1793, "etiqueta": "tenía 9 años"},
           voz="Kore",
           fuentes="Rousseau, «Confesiones», libro VI (escrito hacia 1765-1767; publicado en 1782); Encyclopaedia Britannica, «Marie-Antoinette».",
           titulo="¿Lo dijo María Antonieta? «Que coman pasteles»",
           desc="La frase más famosa de María Antonieta no es suya. Rousseau cuenta la anécdota en sus Confesiones, escritas cuando ella era una niña de nueve años que vivía en Viena, y solo habla de «una gran princesa».\n\n¿Lo sabías?",
           tags="#mariaantonieta #historia #frasesfalsas"),
]

# ---------------------------------------------------------------- Autor contra autor
EST_CONTRA = ("Warm documentary narrator presenting a friendly debate. " + CASTELLANO + " Ask the opening question with intrigue and a clear one-second pause before the second part. "
              "Introduce each author briefly, pause, then read each quote slowly and with feeling, like reading it aloud for the first time. End with a warm, inviting question.")


def contra(id, tema, gancho_a, gancho_b, a, b, pregunta, musica=9, fuentes="", titulo="", desc="", tags="", voz="Koda"):
    """a, b: (nombre, wiki o commons, foco, época, presentación, cita, cita con *clave*)."""
    texto = (f"¿Sabías que {gancho_a}... ⟦giroB⟧{gancho_b}\n\n⟦nombreA⟧{a[4]}\n\n⟦citaA⟧{a[5]}⟦/citaA⟧\n\n"
             f"⟦nombreB⟧{b[4]}\n\n⟦citaB⟧{b[5]}⟦/citaB⟧\n\n⟦pregunta⟧{pregunta} Te leo en comentarios.")
    ims, lados = [], {}
    for k, x in (("a", a), ("b", b)):
        dest = f"gen/{id}_{k}.jpg"
        ims.append({"destino": dest, ("commons" if x[1].startswith("File:") else "wiki"): x[1]})
        lados[k] = {"nombre": x[0], "foto": dest, "foco": x[2], "epoca": x[3], "cita": x[6], "citaIdx": f"@cita{k.upper()}.idx"}
    return {
        "id": id, "composicion": "ContraAutor", "formato": "Autor contra autor", "titulo": titulo,
        "descripcion": f"{desc}\n\n{TAGS} {tags}", "fuentes": fuentes,
        "voz": {"nombre": voz, "estilo": EST_CONTRA, "texto": texto}, "musica": musica, "imagenes": ims,
        "props": {
            "tema": tema, "a": lados["a"], "b": lados["b"], "voz": "@voz", "musica": "@musica",
            "gancho": {"a": f"¿Sabías que {gancho_a}…", "b": gancho_b, "tB": "@giroB"},
            "t": {"vs": "@nombreA-0.85", "nombreA": "@nombreA", "citaA": "@citaA", "nombreB": "@nombreB", "citaB": "@citaB", "pregunta": "@pregunta"},
            "pregunta": pregunta, "cierre": "Te leo en comentarios",
        },
    }


CONTRA = [
    contra("s1_contra_fe", "La fe", "dos de las frases más famosas sobre la fe", "dicen justo lo contrario?",
           ("San Agustín", "Augustine of Hippo", [0.5, 0.3], "Hipona · s. V", "San Agustín escribió:", "Nos hiciste para ti, y nuestro corazón está inquieto hasta que descanse en ti.", "Nos hiciste para ti, y nuestro corazón está *inquieto* hasta que descanse en ti."),
           ("Karl Marx", "Karl Marx", [0.5, 0.28], "Alemania · s. XIX", "Karl Marx, en cambio, pensaba que la religión adormece:", "La religión es el opio del pueblo.", "La religión es el *opio* del pueblo."),
           "¿Y tú con quién estás?",
           fuentes="San Agustín, «Confesiones», I, 1, 1 («fecisti nos ad te et inquietum est cor nostrum donec requiescat in te»). Karl Marx, «Contribución a la crítica de la filosofía del derecho de Hegel. Introducción», Deutsch-Französische Jahrbücher, París, 1844 («Sie ist das Opium des Volkes»).",
           titulo="San Agustín contra Marx: ¿la fe da descanso o adormece?",
           desc="Para San Agustín, el corazón no descansa hasta encontrar a Dios. Para Marx, la religión era el opio del pueblo. Dos frases que llevan siglos enfrentadas.\n\n¿Con cuál te quedas: 1 o 2?",
           tags="#sanagustin #marx #fe"),
    contra("s1_contra_soledad", "La soledad", "dos grandes pensadores", "no se ponen de acuerdo sobre la soledad?",
           ("Aristóteles", "Aristotle", [0.5, 0.35], "Grecia · s. IV a. C.", "Aristóteles escribió:", "Quien no puede vivir en sociedad, o no la necesita, es una bestia o un dios.", "Quien no puede vivir en sociedad, o no la necesita, es una *bestia* o un dios."),
           ("Pascal", "Blaise Pascal", [0.5, 0.3], "Francia · s. XVII", "Pascal, en cambio, veía el problema en no saber estar solos:", "Toda la desgracia de los hombres viene de no saber quedarse tranquilos en una habitación.", "Toda la desgracia de los hombres viene de no saber quedarse *tranquilos* en una habitación."),
           "¿Y tú con quién estás?",
           fuentes="Aristóteles, «Política», I, 2, 1253a («ἢ θηρίον ἢ θεός»), traducción fiel. Blaise Pascal, «Pensamientos», fragmento 139 (Brunschvicg) / 136 (Lafuma): «tout le malheur des hommes vient d'une seule chose, qui est de ne savoir pas demeurer en repos dans une chambre».",
           titulo="Aristóteles contra Pascal: ¿necesitamos a los demás o saber estar solos?",
           desc="Aristóteles decía que quien no necesita a nadie es una bestia o un dios. Pascal, que nuestra desgracia es no saber estar tranquilos a solas en una habitación.\n\n¿Con cuál te quedas: 1 o 2?",
           tags="#aristoteles #pascal #soledad"),
    contra("s1_contra_camino", "El camino", "dos de las frases más bonitas sobre el camino de la vida", "dicen justo lo contrario?",
           ("Machado", "Antonio Machado", [0.5, 0.3], "España · s. XX", "Antonio Machado escribió:", "Caminante, no hay camino, se hace camino al andar.", "Caminante, no hay camino, se hace camino al *andar*."),
           ("La Biblia", "File:Gutenberg Bible, Lenox Copy, New York Public Library, 2009. Pic 01.jpg", [0.5, 0.5], "Libro de los Proverbios", "La Biblia, en cambio, dice en los Proverbios:", "El corazón del hombre piensa su camino; mas Jehová endereza sus pasos.", "El corazón del hombre piensa su camino; mas Jehová *endereza* sus pasos."),
           "¿Y tú qué crees?",
           fuentes="Antonio Machado, «Proverbios y cantares», en «Campos de Castilla» (1912). Proverbios 16, 9 (Reina-Valera 1960).",
           titulo="Machado contra la Biblia: ¿el camino lo hacemos nosotros?",
           desc="Para Machado, no hay camino: se hace al andar. Para el libro de los Proverbios, el hombre piensa su camino, pero es Dios quien endereza sus pasos.\n\n¿Con cuál te quedas: 1 o 2?",
           tags="#antoniomachado #biblia #vida"),
    contra("s1_contra_naturaleza", "El ser humano", "dos filósofos", "veían al ser humano de forma opuesta?",
           ("Hobbes", "Thomas Hobbes", [0.5, 0.3], "Inglaterra · s. XVII", "Thomas Hobbes escribió que, sin leyes, la vida del hombre es:", "Solitaria, pobre, desagradable, brutal y breve.", "Solitaria, pobre, desagradable, *brutal* y breve."),
           ("Rousseau", "Jean-Jacques Rousseau", [0.5, 0.3], "Ginebra · s. XVIII", "Rousseau, en cambio, creía que nacemos buenos:", "Todo es bueno al salir de las manos del Creador; todo degenera en manos del hombre.", "Todo es bueno al salir de las manos del Creador; todo *degenera* en manos del hombre."),
           "¿Y tú qué crees: nacemos buenos o no?",
           fuentes="Thomas Hobbes, «Leviatán» (1651), cap. XIII («solitary, poore, nasty, brutish, and short»). Jean-Jacques Rousseau, «Emilio o De la educación» (1762), libro I, primera frase («Tout est bien sortant des mains de l'Auteur des choses, tout dégénère entre les mains de l'homme»).",
           titulo="Hobbes contra Rousseau: ¿nacemos buenos o malos?",
           desc="Para Hobbes, sin leyes la vida humana sería «solitaria, pobre, desagradable, brutal y breve». Para Rousseau, todo sale bueno de las manos del Creador y se estropea en las nuestras.\n\n¿Con cuál te quedas: 1 o 2?",
           tags="#rousseau #hobbes #filosofia"),
    contra("s1_contra_tiempo", "El tiempo", "una de las frases más antiguas sobre el tiempo", "tiene respuesta?",
           ("Hipócrates", "Hippocrates", [0.5, 0.3], "Grecia · s. V a. C.", "Hipócrates, el padre de la medicina, escribió:", "La vida es breve; el arte, largo.", "La vida es *breve*; el arte, largo."),
           ("Séneca", "Seneca the Younger", [0.5, 0.3], "Roma · s. I", "Siglos después, Séneca le contestó:", "No es que tengamos poco tiempo, sino que perdemos mucho.", "No es que tengamos poco tiempo, sino que *perdemos* mucho."),
           "¿Y tú con quién estás?",
           fuentes="Hipócrates, «Aforismos», I, 1 («Ὁ βίος βραχύς, ἡ δὲ τέχνη μακρή»). Séneca, «Sobre la brevedad de la vida», 1, 1-3, que cita esa frase del «mayor de los médicos» y responde «Non exiguum temporis habemus, sed multum perdimus».",
           titulo="Hipócrates contra Séneca: ¿la vida es corta o la malgastamos?",
           desc="Hipócrates dejó escrito que la vida es breve. Séneca le respondió siglos después: no tenemos poco tiempo, es que perdemos mucho.\n\n¿Con cuál te quedas: 1 o 2?",
           tags="#seneca #hipocrates #tiempo"),
    contra("s1_contra_razon", "Corazón o razón", "dos frases muy famosas", "no se ponen de acuerdo entre el corazón y la razón?",
           ("Pascal", "Blaise Pascal", [0.5, 0.3], "Francia · s. XVII", "Pascal escribió:", "El corazón tiene razones que la razón no conoce.", "El corazón tiene razones que la *razón* no conoce."),
           ("Kant", "Immanuel Kant", [0.5, 0.3], "Prusia · s. XVIII", "Kant, en cambio, pedía fiarse de la cabeza:", "Atrévete a saber: ten el valor de servirte de tu propio entendimiento.", "Atrévete a saber: ten el valor de servirte de tu propio *entendimiento*."),
           "¿Y tú con quién estás?",
           fuentes="Blaise Pascal, «Pensamientos», fragmento 277 (Brunschvicg) / 423 (Lafuma): «Le cœur a ses raisons que la raison ne connaît point». Immanuel Kant, «Respuesta a la pregunta: ¿qué es la Ilustración?» (1784): «Sapere aude! Habe Mut, dich deines eigenen Verstandes zu bedienen!».",
           titulo="Pascal contra Kant: ¿corazón o razón?",
           desc="Pascal decía que el corazón tiene razones que la razón no conoce. Kant, que hay que atreverse a pensar por uno mismo. Dos maneras de decidir.\n\n¿Con cuál te quedas: 1 o 2?",
           tags="#pascal #kant #filosofia"),
]

# ---------------------------------------------------------------- El origen
EST_ORIGEN = ("Warm documentary narrator telling a surprising piece of history. " + CASTELLANO + " Ask the opening question with intrigue, with a clear one-second pause before the second part. "
              "Tell the story like a curious friend, at a lively but clear pace, with short pauses between ideas. Pause, then end with a warm, open question.")


def origen(id, expresion, gancho_a, gancho_b, cuerpo, escenas, pregunta, opciones, musica=7, fuentes="", titulo="", desc="", tags="", voz="Koda"):
    texto = f"¿Sabías que «{expresion}» {gancho_a}... ⟦giroB⟧{gancho_b}\n\n{cuerpo}\n\n⟦pregunta⟧{pregunta}"
    return {
        "id": id, "composicion": "Origen", "formato": "El origen", "titulo": titulo,
        "descripcion": f"{desc}\n\n{TAGS} {tags}", "fuentes": fuentes,
        "voz": {"nombre": voz, "estilo": EST_ORIGEN, "texto": texto}, "musica": musica,
        "props": {
            "expresion": expresion, "voz": "@voz", "musica": "@musica",
            "gancho": {"a": gancho_a + "…", "b": gancho_b, "tB": "@giroB"},
            "escenas": escenas, "tPregunta": "@pregunta", "pregunta": pregunta, "opciones": opciones,
        },
    }


ITALIA = {"paisId": "380", "pais": "Italia", "bandera": "it", "margen": 1.6,
          "vecinos": {"250": "Francia", "756": "Suiza", "040": "Austria", "705": "Eslovenia"}, "mares": [{"nombre": "Mar Tirreno", "lon": 11.5, "lat": 40.0}, {"nombre": "Mar Adriático", "lon": 15.2, "lat": 43.2}]}

ORIGEN = [
    origen("s1_origen_eppur", "Eppur si muove", "Galileo seguramente nunca lo dijo", "ante sus jueces?",
           "⟦mapa⟧En ⟦hace⟧mil seiscientos treinta y tres, en ⟦pin⟧Roma, ⟦obj⟧Galileo tuvo que renegar de que la Tierra gira alrededor del Sol.\n\n"
           "⟦frase⟧Cuenta la leyenda que, al levantarse, murmuró: «y sin embargo, se mueve».\n\n"
           "⟦linea⟧Pero en las actas del juicio no aparece. ⟦h2⟧La frase se imprime por primera vez en Londres, en mil setecientos cincuenta y siete: ⟦h3⟧ciento veinticuatro años después.",
           [
               {"tipo": "mapa", "t": "@mapa", "tPin": "@pin", "hace": "Año 1633", "tHace": "@hace", "mapa": {**ITALIA, "lugar": {"nombre": "Roma", "lon": 12.5, "lat": 41.9}}, "objeto": {"icono": "telescopio", "rotulo": "Galileo Galilei", "t": "@obj"}},
               {"tipo": "frase", "t": "@frase", "rotulo": "La leyenda", "frase": "Eppur si muove", "sub": "«Y sin embargo, se mueve»"},
               {"tipo": "linea", "t": "@linea", "hitos": [
                   {"titulo": "1633", "sub": "el juicio, en Roma", "icono": "balanza", "frase": "no aparece en las actas", "t": "@linea"},
                   {"titulo": "1757", "sub": "un libro en Londres", "icono": "libro", "t": "@h2"},
                   {"titulo": "124 años", "sub": "después del juicio", "icono": "reloj", "t": "@h3"},
               ]},
           ],
           "¿Tú crees que lo llegó a murmurar?", ["Sí, lo dijo bajito", "No, es una leyenda"],
           fuentes="Giuseppe Baretti, «The Italian Library», Londres, 1757, p. 52 (primera aparición impresa); Encyclopaedia Britannica, «Galileo» (no hay pruebas de que la dijera en 1633); Wikipedia, «Eppur si muove».",
           titulo="¿Dijo Galileo «Eppur si muove»? El origen de la frase",
           desc="«Y sin embargo, se mueve»: la frase que Galileo habría murmurado tras su juicio en 1633. No aparece en las actas, y la primera vez que se imprime es en un libro publicado en Londres en 1757.\n\n¿Crees que la dijo? Escribe 1 o 2.",
           tags="#galileo #historia #ciencia"),
    origen("s1_origen_bruto", "¿Tú también, Bruto?", "probablemente no la dijo César", "y menos en latín?",
           "⟦mapa⟧En ⟦hace⟧el año cuarenta y cuatro antes de Cristo, en ⟦pin⟧Roma, ⟦obj⟧Julio César muere apuñalado.\n\n"
           "⟦frase⟧Suetonio cuenta que no dijo nada, aunque, según algunos, dijo en griego: ⟦sub⟧«¿Tú también, hijo?».\n\n"
           "⟦linea⟧La versión en latín, «Et tu, Brute», ⟦h2⟧la hizo famosa Shakespeare en mil quinientos noventa y nueve.",
           [
               {"tipo": "mapa", "t": "@mapa", "tPin": "@pin", "hace": "Año 44 a. C.", "tHace": "@hace", "mapa": {**ITALIA, "lugar": {"nombre": "Roma", "lon": 12.5, "lat": 41.9}}, "objeto": {"icono": "punal", "rotulo": "Julio César", "t": "@obj"}},
               {"tipo": "frase", "t": "@frase", "rotulo": "Según algunos, en griego", "frase": "Kai su, teknon", "sub": "«¿Tú también, hijo?»", "tSub": "@sub"},
               {"tipo": "linea", "t": "@linea", "hitos": [
                   {"titulo": "Suetonio", "sub": "historiador romano", "icono": "pergamino", "frase": "¿Tú también, hijo?", "t": "@linea"},
                   {"titulo": "Shakespeare", "sub": "Londres · 1599", "icono": "teatro", "frase": "Et tu, Brute?", "t": "@h2"},
               ]},
           ],
           "¿Qué crees que pasó de verdad?", ["Dijo «¿tú también, hijo?»", "No dijo nada"],
           fuentes="Suetonio, «Vida de los doce césares», Julio César, 82 (dice que no pronunció palabra, aunque algunos escribieron que dijo «καὶ σύ, τέκνον»); Dion Casio, 44, 19; William Shakespeare, «Julio César» (1599), acto III, escena 1.",
           titulo="«¿Tú también, Bruto?»: lo que dijo César de verdad (o no)",
           desc="La frase más famosa de la muerte de Julio César seguramente no la dijo así. Suetonio cuenta que murió sin decir nada, aunque según algunos dijo en griego «¿Tú también, hijo?». El «Et tu, Brute» lo hizo famoso Shakespeare.\n\n¿Qué crees que pasó? Escribe 1 o 2.",
           tags="#juliocesar #historia #roma"),
    origen("s1_origen_descartes", "Pienso, luego existo", "Descartes no lo escribió en latín", "sino en francés?",
           "⟦mapa⟧En ⟦hace⟧mil seiscientos treinta y siete, en ⟦pin⟧Leiden, en Holanda, ⟦obj⟧Descartes publica el Discurso del método.\n\n"
           "⟦frase⟧Allí escribe en francés: «je pense, donc je suis».\n\n"
           "⟦linea⟧La famosa versión en latín, ⟦h2⟧«cogito, ergo sum», llega siete años después, en otro libro.",
           [
               {"tipo": "mapa", "t": "@mapa", "tPin": "@pin", "hace": "Año 1637", "tHace": "@hace", "mapa": {"paisId": "528", "pais": "Países Bajos", "bandera": "nl", "margen": 2.6, "lugar": {"nombre": "Leiden", "lon": 4.49, "lat": 52.16}, "vecinos": {"056": "Bélgica", "276": "Alemania"}, "mares": [{"nombre": "Mar del Norte", "lon": 3.2, "lat": 53.6}]}, "objeto": {"icono": "libro", "rotulo": "Discurso del método", "t": "@obj"}},
               {"tipo": "frase", "t": "@frase", "rotulo": "En francés", "frase": "Je pense, donc je suis", "sub": "«Pienso, luego existo»"},
               {"tipo": "linea", "t": "@linea", "hitos": [
                   {"titulo": "1637", "sub": "Discurso del método", "icono": "libro", "frase": "je pense, donc je suis", "t": "@linea"},
                   {"titulo": "1644", "sub": "Principios de la filosofía", "icono": "pergamino", "frase": "cogito, ergo sum", "t": "@h2"},
               ]},
           ],
           "¿Cuál te gusta más?", ["Je pense, donc je suis", "Cogito, ergo sum"],
           fuentes="René Descartes, «Discurso del método», Leiden, Jan Maire, 1637, cuarta parte («je pense, donc je suis»); «Principia philosophiae» (1644), parte I, § 7 («ego cogito, ergo sum»).",
           titulo="«Pienso, luego existo» se escribió primero en francés",
           desc="La frase más famosa de la filosofía no nació en latín. Descartes la escribió en francés en el «Discurso del método» (1637), y el «cogito, ergo sum» llegó siete años después.\n\n¿Cuál te gusta más? Escribe 1 o 2.",
           tags="#descartes #filosofia #frasescelebres"),
    origen("s1_origen_carpe", "Carpe diem", "tiene una segunda parte", "que casi nadie conoce?",
           "⟦frase⟧Lo escribió el poeta romano Horacio, hacia el año veintitrés antes de Cristo, en una oda dedicada a Leucónoe.\n\n"
           "⟦frase2⟧El verso completo dice: «carpe diem, quam minimum credula postero». ⟦sub2⟧Es decir: aprovecha el día y fíate lo menos posible del mañana.\n\n"
           "⟦pictos⟧No hablaba de hacer locuras, ⟦pb⟧sino de no dejar la vida para después.",
           [
               {"tipo": "frase", "t": "@frase", "rotulo": "Horacio · hacia el 23 a. C.", "frase": "Carpe diem", "sub": "«Aprovecha el día»"},
               {"tipo": "frase", "t": "@frase2", "rotulo": "El verso completo", "frase": "Carpe diem, quam minimum credula postero", "sub": "…y fíate lo menos posible del mañana", "tSub": "@sub2"},
               {"tipo": "pictos", "t": "@pictos", "a": {"icono": "reloj", "txt": "no dejarlo para mañana…", "t": "@pictos", "tachar": True}, "b": {"icono": "sol", "txt": "…vivir el hoy", "t": "@pb"}},
           ],
           "¿Y tú, cómo vives?", ["Aprovecho el hoy", "Pienso en el mañana"],
           fuentes="Horacio, «Odas», I, 11, a Leucónoe (libros I-III, hacia el 23 a. C.): «carpe diem, quam minimum credula postero».",
           titulo="«Carpe diem» tiene una segunda parte que casi nadie conoce",
           desc="Horacio no se quedó en «carpe diem». El verso completo dice «aprovecha el día y fíate lo menos posible del mañana». No era una invitación a hacer locuras, sino a no dejar la vida para después.\n\n¿Y tú? Escribe 1 o 2.",
           tags="#carpediem #horacio #vida"),
    origen("s1_origen_manos", "Lavarse las manos", "viene de un gesto", "de Poncio Pilato?",
           "⟦frase⟧Lo cuenta el Evangelio de Mateo: Pilato tomó agua y se lavó las manos delante del pueblo, ⟦sub⟧diciendo: «Inocente soy yo de la sangre de este justo».\n\n"
           "⟦pictos⟧Era un gesto antiguo: lavarse para mostrar que no eras culpable. ⟦pb⟧Hoy decimos que alguien «se lava las manos» cuando no quiere hacerse responsable.",
           [
               {"tipo": "frase", "t": "@frase", "rotulo": "Evangelio de Mateo 27, 24", "frase": "Se lavó las manos delante del pueblo", "sub": "«Inocente soy yo de la sangre de este justo»", "tSub": "@sub"},
               {"tipo": "pictos", "t": "@pictos", "rotulo": "Entonces y hoy", "a": {"icono": "manos", "txt": "lavarse = declararse inocente", "t": "@pictos"}, "b": {"icono": "balanza", "txt": "hoy: no querer responsabilidad", "t": "@pb"}},
           ],
           "¿Tú crees que Pilato fue culpable?", ["Sí, pudo evitarlo", "No, lo presionaron"],
           fuentes="Evangelio de Mateo 27, 24 (Reina-Valera 1960). El gesto aparece antes en Deuteronomio 21, 6-7 y en el Salmo 26, 6.",
           titulo="«Lavarse las manos»: el origen está en Poncio Pilato",
           desc="Cuando decimos que alguien «se lava las manos», repetimos un gesto de hace dos mil años: el de Poncio Pilato ante el pueblo, según el Evangelio de Mateo.\n\n¿Pilato fue culpable? Escribe 1 o 2.",
           tags="#biblia #fe #expresiones"),
    origen("s1_origen_ladran", "Ladran, Sancho, señal que cabalgamos", "no aparece", "en el Quijote?",
           "⟦frase⟧Es una de las frases más citadas de Cervantes, ⟦sello⟧pero no está en ninguna página del Quijote.\n\n"
           "⟦mapa⟧La pista más antigua lleva a ⟦pin⟧Alemania, ⟦obj⟧a un poema de Goethe de ⟦hace⟧mil ochocientos ocho: unos perros ladran detrás de quien va a caballo, y sus ladridos solo demuestran que avanza.",
           [
               {"tipo": "frase", "t": "@frase", "frase": "Ladran, Sancho, señal que cabalgamos", "sello": {"txt": "No está en el Quijote", "t": "@sello"}},
               {"tipo": "mapa", "t": "@mapa", "tPin": "@pin", "hace": "Año 1808", "tHace": "@hace", "mapa": {"paisId": "276", "pais": "Alemania", "bandera": "de", "margen": 1.6, "lugar": {"nombre": "Weimar", "lon": 11.33, "lat": 50.98}, "vecinos": {"250": "Francia", "616": "Polonia", "040": "Austria", "528": "Países Bajos", "208": "Dinamarca"}}, "objeto": {"icono": "perro", "rotulo": "Goethe, «Kläffer»", "t": "@obj"}},
           ],
           "¿Tú creías que era del Quijote?", ["Sí, siempre", "Ya lo sabía"],
           fuentes="Chequeado, «En Don Quijote de la Mancha no se dice ‘Ladran, Sancho, señal que cabalgamos’»; J. W. von Goethe, poema «Kläffer» (1808).",
           titulo="«Ladran, Sancho, señal que cabalgamos» no está en el Quijote",
           desc="La citamos como si fuera de Cervantes, pero no aparece en ninguna página del Quijote. La pista más antigua lleva a un poema de Goethe de 1808.\n\n¿Tú lo sabías? Escribe 1 o 2.",
           tags="#quijote #cervantes #expresiones"),
]

# ---------------------------------------------------------------- prototipos aprobados (voz ya hecha: no gasta Gemini)
PROTO_OJO = origen("s1_origen_ojo", "ojo por ojo", "no nació para pedir venganza", "sino para ponerle límite?", "", [], "¿Tú qué crees que es más justo?", ["Ojo por ojo", "Poner la otra mejilla"])
PROTO_OJO["voz"] = {"nombre": "Koda", "semilla": "proto/origen_ojo_v1.wav",
                    "estilo": "Warm documentary narrator telling a surprising piece of history. Native Castilian Spanish accent from Spain (peninsular Spanish), never Latin American or neutral Spanish. Natural and sincere, never sounds like an advert. Ask the opening question with intrigue, with a clear one-second pause before 'sino para ponerle límite'. Tell the story like a curious friend, at a lively but clear pace, with short pauses between ideas. Say the last sentence about Jesus gently. Pause, then end with a warm, open question.",
                    "texto": "¿Sabías que «ojo por ojo» no nació para pedir venganza... ⟦giroB⟧sino para ponerle límite?\n\n⟦mapa⟧Aparece hace casi ⟦hace⟧cuatro mil años, en el ⟦obj⟧Código de Hammurabi, en ⟦pin⟧Babilonia: ⟦ley⟧si alguien le saca un ojo a otro, ⟦ley2⟧se le sacará un ojo a él.\n\n⟦idea⟧La idea era que el castigo no fuera mayor que el daño.\n\n⟦linea⟧Siglos después pasó a la Biblia, ⟦h2⟧en el libro del Éxodo.\n\n⟦h3⟧Y Jesús le dio la vuelta: si te golpean en una mejilla, pon la otra.\n\n⟦pregunta⟧¿Tú qué crees que es más justo?"}
PROTO_OJO["props"]["expresion"] = "Ojo por ojo"
PROTO_OJO["props"]["escenas"] = [
    {"tipo": "mapa", "t": "@mapa", "tPin": "@pin", "hace": "Hace casi 4.000 años", "tHace": "@hace",
     "mapa": {"paisId": "368", "pais": "Irak (actual)", "lugar": {"nombre": "Babilonia", "lon": 44.42, "lat": 32.54}, "mares": [{"nombre": "Golfo Pérsico", "lon": 50.6, "lat": 27.3}], "vecinos": {"760": "Siria", "364": "Irán", "682": "Arabia Saudí", "400": "Jordania", "792": "Turquía"}, "bandera": "iq", "margen": 1.7},
     "objeto": {"icono": "estela", "rotulo": "Código de Hammurabi", "t": "@obj"}},
    {"tipo": "pictos", "t": "@ley", "rotulo": "Ley 196", "a": {"icono": "ojo", "txt": "si le sacas un ojo a otro…", "t": "@ley", "tachar": True}, "b": {"icono": "ojo", "txt": "…te sacarán un ojo a ti", "t": "@ley2", "tachar": True}},
    {"tipo": "limite", "t": "@idea", "titulo": "ni más, |ni menos", "a": "daño", "b": "castigo"},
    {"tipo": "linea", "t": "@linea", "hitos": [
        {"titulo": "Hammurabi", "sub": "Babilonia · h. 1754 a. C.", "icono": "estela", "t": "@linea"},
        {"titulo": "Éxodo", "sub": "la Biblia", "icono": "libro", "frase": "ojo por ojo, diente por diente", "t": "@h2"},
        {"titulo": "Jesús", "sub": "los Evangelios", "icono": "mejilla", "frase": "pon la otra mejilla", "t": "@h3"},
    ]},
]
PROTO_OJO.update(titulo="«Ojo por ojo» no nació para pedir venganza",
                 descripcion="«Ojo por ojo» aparece hace casi 4.000 años en el Código de Hammurabi, en Babilonia, y su idea era que el castigo no fuera mayor que el daño. Después pasó al Éxodo, y Jesús le dio la vuelta: pon la otra mejilla.\n\n¿Qué te parece más justo? Escribe 1 o 2.\n\n#citascelebres #dichoyhecho #biblia #historia #expresiones",
                 fuentes="Código de Hammurabi, ley 196 (Babilonia, h. 1754 a. C.); Éxodo 21, 24; Mateo 5, 38-39 (Reina-Valera 1960).")

PROTO_CONTRA = contra("s1_contra_muerte", "La muerte", "dos de las frases más famosas sobre la muerte", "dicen justo lo contrario?",
                      ("Epicuro", "File:Epicurus bust2.jpg", [0.5, 0.35], "Grecia · s. III a. C.", "Epicuro escribió:", "Mientras existimos, la muerte no está; y cuando llega la muerte, ya no existimos.", "Mientras existimos, la *muerte* no está; y cuando llega la *muerte*, ya no existimos."),
                      ("Quevedo", "-", [0.44, 0.38], "España · s. XVII", "Quevedo, en cambio, creía que el amor sobrevive a la muerte:", "Polvo serán, mas polvo enamorado.", "Polvo serán, mas polvo *enamorado*."),
                      "¿Y tú con quién estás?",
                      fuentes="Epicuro, «Carta a Meneceo» (en Diógenes Laercio, X, 125), traducción fiel. Francisco de Quevedo, soneto «Amor constante más allá de la muerte».",
                      titulo="Epicuro contra Quevedo: ¿la muerte es el final?",
                      desc="Para Epicuro, la muerte no es nada para nosotros: cuando ella está, nosotros ya no. Para Quevedo, el amor sobrevive incluso a la muerte: «polvo serán, mas polvo enamorado».\n\n¿Con cuál te quedas: 1 o 2?",
                      tags="#quevedo #epicuro #muerte")
PROTO_CONTRA["voz"] = {"nombre": "Koda", "semilla": "proto/contra_muerte_v1.wav",
                       "estilo": "Warm documentary narrator presenting a friendly debate. Native Castilian Spanish accent from Spain (peninsular Spanish), never Latin American or neutral Spanish. Natural and sincere, never sounds like an advert. Ask the opening question with intrigue and a clear one-second pause before 'dicen justo lo contrario'. Introduce each author briefly, pause, then read each quote slowly and with feeling, like reading it aloud for the first time. The first quote is calm and rational; the second one is tender and passionate. End with a warm, inviting question.",
                       "texto": "¿Sabías que dos de las frases más famosas sobre la muerte... ⟦giroB⟧dicen justo lo contrario?\n\n⟦nombreA⟧Epicuro escribió:\n\n⟦citaA⟧Mientras existimos, la muerte no está; y cuando llega la muerte, ya no existimos.⟦/citaA⟧\n\n⟦nombreB⟧Quevedo, en cambio, creía que el amor sobrevive a la muerte:\n\n⟦citaB⟧Polvo serán, mas polvo enamorado.⟦/citaB⟧\n\n⟦pregunta⟧¿Y tú con quién estás? Te leo en comentarios."}
# Quevedo: el retrato limpio del piloto (sin rótulo pintado), ya en public/proto
PROTO_CONTRA["imagenes"] = [PROTO_CONTRA["imagenes"][0]]
PROTO_CONTRA["props"]["b"]["foto"] = "proto/quevedo_sin_rotulo.jpg"
PROTO_CONTRA["props"]["b"]["desfase"] = 0.25

# Orden de publicación (día 1, 2, …) de cada formato: temas religiosos repartidos y el mismo autor nunca seguido.
ORDEN = {
    "lodijo_einstein": 1, "s1_lodijo_francisco": 2, "s1_lodijo_gandhi": 3, "s1_lodijo_antonieta": 4, "s1_lodijo_twain": 5, "s1_lodijo_teresa": 6, "s1_lodijo_lincoln": 7,
    "s1_contra_muerte": 1, "s1_contra_fe": 2, "s1_contra_razon": 3, "s1_contra_camino": 4, "s1_contra_soledad": 5, "s1_contra_tiempo": 6, "s1_contra_naturaleza": 7,
    "s1_origen_ojo": 1, "s1_origen_eppur": 2, "s1_origen_carpe": 3, "s1_origen_manos": 4, "s1_origen_bruto": 5, "s1_origen_ladran": 6, "s1_origen_descartes": 7,
}

EINSTEIN = {
    "formato": "¿Lo dijo o no lo dijo?",
    "titulo": "¿Lo dijo Einstein? «La locura es hacer lo mismo una y otra vez»",
    "descripcion": "Es la frase más famosa que Einstein nunca dijo. Aparece por primera vez en 1981, en un folleto de Narcóticos Anónimos, 26 años después de su muerte.\n\n¿Tú también creías que era suya?\n\n" + TAGS + " #einstein #frasesfalsas #ciencia",
}

if __name__ == "__main__":
    os.makedirs(DEST, exist_ok=True)
    todas = LODIJO + CONTRA + ORIGEN + [PROTO_OJO, PROTO_CONTRA]
    # miniatura: lo que no sale bien solo de los datos del vídeo
    MINI = {"s1_origen_carpe": {"icono": "sol"}, "s1_origen_ladran": {"dato": "La pista: Goethe, 1808"}}
    for f in todas:
        f["orden"] = ORDEN[f["id"]]
        if f["id"] in MINI:
            f["miniatura"] = MINI[f["id"]]
        guardar(f)
    ruta = os.path.join(DEST, "lodijo_einstein.json")  # prototipo aprobado: solo se le añaden los datos del post
    e = json.load(open(ruta, encoding="utf-8"))
    e.update(EINSTEIN, orden=ORDEN["lodijo_einstein"])
    guardar(e)
    print(f"{len(todas) + 1} fichas en {DEST}")
