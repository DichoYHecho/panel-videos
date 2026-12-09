"""Fichas de la semana 2 (9 dic 2026), formato «¿Lo dijo o no lo dijo?»: formatos/fichas/s2_*.json.
Todo verificado (fuentes en «fuentes»; nunca en pantalla). Uso: python formatos/semana2.py"""
import os
from semana1 import lodijo, guardar, DEST

LODIJO2 = [
    lodijo("s2_lodijo_voltaire", "Voltaire", "Voltaire", "Voltaire", [0.5, 0.3],
           "esta frase famosa de Voltaire", "no la escribió Voltaire?",
           "No estoy de acuerdo con lo que dices, pero defenderé hasta la muerte tu derecho a decirlo.",
           "No estoy de acuerdo con lo que dices, pero defenderé hasta la muerte tu *derecho* a decirlo.",
           "Aparece por primera vez en ⟦anio⟧1906, en ⟦doc⟧un libro de Evelyn Beatrice Hall sobre Voltaire.",
           "Pero Voltaire vivió de ⟦vida0⟧1694 a ⟦vida1⟧1778: ⟦murio⟧murió ⟦anios⟧ciento veintiocho años antes.",
           "¿Tú también la habías visto con su firma?", "¿Tú también la habías visto con su *firma*?",
           {"anio": 1906, "doc": "Evelyn B. Hall", "docSub": "«Los amigos de Voltaire»", "nace": 1694, "muere": 1778},
           fuentes="Evelyn Beatrice Hall (S. G. Tallentyre), «The Friends of Voltaire», Smith, Elder & Co., Londres, 1906; Quote Investigator (1 jun 2015), «I Disapprove of What You Say, But I Will Defend to the Death Your Right to Say It».",
           titulo="¿Lo dijo Voltaire? «Defenderé hasta la muerte tu derecho a decirlo»",
           desc="Se cita en todas partes como de Voltaire, pero la escribió una biógrafa inglesa, Evelyn Beatrice Hall, en 1906, para resumir cómo pensaba el filósofo. Voltaire llevaba 128 años muerto.\n\n¿La conocías con su firma?",
           tags="#voltaire #frasesfalsas #libertad"),
    lodijo("s2_lodijo_mandela", "Nelson Mandela", "Mandela", "Nelson Mandela", [0.5, 0.3],
           "esta frase que se atribuye a Mandela", "nunca la dijo Mandela?",
           "Nuestro mayor miedo no es ser inadecuados. Nuestro mayor miedo es ser poderosos más allá de toda medida.",
           "Nuestro mayor miedo no es ser inadecuados. Nuestro mayor miedo es ser *poderosos* más allá de toda medida.",
           "Aparece en ⟦anio⟧1992, en ⟦doc⟧un libro de la escritora Marianne Williamson.",
           "Pero Mandela nació en ⟦vida0⟧1918 y murió en ⟦vida1⟧2013: ⟦murio⟧su fundación asegura que ⟦anios⟧no la dijo en su investidura.",
           "¿Te la habían atribuido a él?", "¿Te la habían *atribuido* a él?",
           {"anio": 1992, "doc": "Marianne Williamson", "docSub": "«A Return to Love»", "nace": 1918, "muere": 2013, "etiqueta": "no es suya"},
           fuentes="Marianne Williamson, «A Return to Love», HarperCollins, 1992, cap. 7; Quote Investigator (30 jun 2019), «Our Deepest Fear Is Not That We Are Inadequate…»: primera atribución a Mandela en una columna de The Tennessean, 16 feb 1996; la Fundación Nelson Mandela dice que no la usó en sus tres discursos de investidura de 1994.",
           titulo="¿Lo dijo Mandela? «Nuestro mayor miedo es ser poderosos»",
           desc="Se repite como parte del discurso de investidura de Nelson Mandela, pero es de la escritora Marianne Williamson y se publicó en 1992. La Fundación Mandela confirma que no la pronunció.\n\n¿Te la habían contado como suya?",
           tags="#mandela #frasesfalsas #superacion"),
    lodijo("s2_lodijo_monroe", "Marilyn Monroe", "Monroe", "Marilyn Monroe", [0.5, 0.3],
           "esta frase de Marilyn Monroe", "nunca la dijo Marilyn?",
           "Las mujeres que se portan bien rara vez hacen historia.",
           "Las mujeres que se portan bien rara vez hacen *historia*.",
           "Aparece en ⟦anio⟧1976, en ⟦doc⟧un artículo académico de la historiadora Laurel Thatcher Ulrich.",
           "Pero Monroe vivió de ⟦vida0⟧1926 a ⟦vida1⟧1962: ⟦murio⟧murió ⟦anios⟧catorce años antes.",
           "¿Dónde la habías leído tú?", "¿Dónde la habías *leído* tú?",
           {"anio": 1976, "doc": "Laurel T. Ulrich", "docSub": "American Quarterly", "nace": 1926, "muere": 1962},
           fuentes="Laurel Thatcher Ulrich, «Vertuous Women Found: New England Ministerial Literature, 1668-1735», American Quarterly 28 (1), primavera de 1976, p. 20 («Well-behaved women seldom make history»); Quote Investigator (3 nov 2012): primera atribución a Monroe en «Born on a Rotten Day», de Hazel Dixon-Cooper (2002).",
           titulo="¿Lo dijo Marilyn Monroe? «Las mujeres que se portan bien…»",
           desc="Se ha convertido en lema con la cara de Marilyn Monroe, pero nació en un artículo académico de 1976, catorce años después de su muerte. A ella se le atribuye por primera vez en 2002.\n\n¿Dónde la habías leído tú?",
           tags="#marilynmonroe #frasesfalsas #historia"),
]

if __name__ == "__main__":
    os.makedirs(DEST, exist_ok=True)
    for i, f in enumerate(LODIJO2, 1):
        f["orden"] = 7 + i
        guardar(f)
    print(f"{len(LODIJO2)} fichas en {DEST}")
