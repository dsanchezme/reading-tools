"""Abbreviations and how they are said, per language.

Three kinds:
- ABBREVIATIONS: always expanded ("Pbro." → "presbítero", "pág." → "página");
- NAME_TITLES: expanded only before a capitalised name, because the same letters are also
  an initial ("S. Bernardo" → "san Bernardo", but "John P. Flanagan" keeps its "P.");
- SCRIPTURE: book names of the Bible, expanded only in a citation, that is when a chapter
  number follows ("Jn 3,16" → "Juan 3,16", which the number rules then read).

Anything a book uses that is not here is listed by readaloud's report (`unknown_abbreviations`)
so it can be added to the book's pronunciation dictionary (lexicon), which always wins.
"""

ES_ABBREVIATIONS = {
    # people and forms of address
    "Sr.": "señor", "Sra.": "señora", "Srta.": "señorita", "Sres.": "señores", "Sras.": "señoras",
    "Dr.": "doctor", "Dra.": "doctora", "Dres.": "doctores", "Dña.": "doña", "Dª": "doña", "Dª.": "doña",
    "Ud.": "usted", "Uds.": "ustedes", "Vd.": "usted", "Vds.": "ustedes", "Lic.": "licenciado",
    "Lcdo.": "licenciado", "Lcda.": "licenciada", "Ing.": "ingeniero", "Arq.": "arquitecto",
    "Prof.": "profesor", "Profa.": "profesora", "Mtro.": "maestro", "Mtra.": "maestra", "Dir.": "director",
    "Excmo.": "excelentísimo", "Excma.": "excelentísima", "Ilmo.": "ilustrísimo", "Ilma.": "ilustrísima",
    "Sto.": "santo", "Sta.": "santa", "Stma.": "santísima", "Smo.": "santísimo", "Ntra.": "nuestra",
    "Ntro.": "nuestro", "Ntra. Sra.": "Nuestra Señora", "Ntra. Señora": "Nuestra Señora",
    "N. S. J. C.": "Nuestro Señor Jesucristo", "NSJC": "Nuestro Señor Jesucristo",
    # church
    "Pbro.": "presbítero", "Presb.": "presbítero", "Fr.": "fray", "Fco.": "Francisco", "Mons.": "monseñor",
    "Rvdo.": "reverendo", "Rvda.": "reverenda", "Rdo.": "reverendo", "Rda.": "reverenda",
    "R. P.": "reverendo padre", "RR. PP.": "reverendos padres", "M. R. P.": "muy reverendo padre",
    "Card.": "cardenal", "Arz.": "arzobispo", "Arzbpo.": "arzobispo", "Obpo.": "obispo", "Ob.": "obispo",
    "Pdre.": "padre", "Hno.": "hermano", "Hna.": "hermana", "Hnos.": "hermanos", "Hnas.": "hermanas",
    "S. S.": "Su Santidad", "SS.": "Su Santidad", "S.S.": "Su Santidad", "Emmo.": "eminentísimo",
    "Rmo.": "reverendísimo", "Rma.": "reverendísima", "O. P.": "de la Orden de Predicadores",
    "O. F. M.": "de la Orden de Frailes Menores", "S. I.": "de la Compañía de Jesús",
    # military and public office
    "Gral.": "general", "Cnel.": "coronel", "Tte.": "teniente", "Cap.": "capítulo", "Sgto.": "sargento",
    "Cmdte.": "comandante", "Pdte.": "presidente", "Gob.": "gobernador", "Dip.": "diputado",
    # references inside a text
    "pág.": "página", "págs.": "páginas", "p.": "página", "pp.": "páginas", "cap.": "capítulo",
    "caps.": "capítulos", "vol.": "volumen", "vols.": "volúmenes", "núm.": "número", "nº": "número",
    "n.º": "número", "Núm.": "número", "art.": "artículo", "arts.": "artículos", "ed.": "edición",
    "trad.": "traducción", "fig.": "figura", "lám.": "lámina", "col.": "columna", "cf.": "confróntese",
    "cfr.": "confróntese", "Cf.": "confróntese", "Cfr.": "confróntese", "vid.": "véase", "op. cit.": "obra citada",
    "ibíd.": "ibídem", "ib.": "ibídem", "íd.": "ídem", "loc. cit.": "lugar citado", "s. v.": "en la entrada",
    "N. del T.": "nota del traductor", "N. del E.": "nota del editor", "N. de la T.": "nota de la traductora",
    "N. del A.": "nota del autor", "N. de la A.": "nota de la autora",
    # everyday
    "etc.": "etcétera", "p. ej.": "por ejemplo", "ej.": "ejemplo", "aprox.": "aproximadamente",
    "a. C.": "antes de Cristo", "d. C.": "después de Cristo", "a.C.": "antes de Cristo", "d.C.": "después de Cristo",
    "J. C.": "Jesucristo", "J.C.": "Jesucristo", "a. m.": "de la mañana", "p. m.": "de la tarde",
    "Avda.": "avenida", "Av.": "avenida", "c/": "calle", "Cía.": "compañía", "tel.": "teléfono",
    "Dpto.": "departamento", "Edo.": "estado", "Admón.": "administración", "atte.": "atentamente",
    "Atte.": "atentamente", "ss.": "siguientes", "sig.": "siguiente", "sigs.": "siguientes",
    "km": "kilómetros", "kg": "kilos", "cm": "centímetros", "mm": "milímetros",
}

ES_NAME_TITLES = {"D.": "don", "S.": "san", "P.": "padre", "Mr.": "míster", "Mrs.": "mises", "St.": "saint",
                  "Bto.": "beato", "Bta.": "beata", "V.": "venerable"}

# Books of the Bible as cited in Spanish ("Mt 5,3", "1 Co 13,4", "Jn. 3, 16"). Two-letter forms that are
# also Spanish words ("Si", "Mi", "Ha", "So", "Na") are left out; their longer forms are listed instead.
ES_SCRIPTURE = {
    "Gn": "Génesis", "Gén": "Génesis", "Ex": "Éxodo", "Éx": "Éxodo", "Lv": "Levítico", "Nm": "Números",
    "Núm": "Números", "Dt": "Deuteronomio", "Jos": "Josué", "Jc": "Jueces", "Jue": "Jueces", "Rt": "Rut",
    "1 S": "primero de Samuel", "2 S": "segundo de Samuel", "1 Sam": "primero de Samuel",
    "2 Sam": "segundo de Samuel", "1 R": "primero de Reyes", "2 R": "segundo de Reyes",
    "1 Re": "primero de Reyes", "2 Re": "segundo de Reyes", "1 Cro": "primero de Crónicas",
    "2 Cro": "segundo de Crónicas", "Esd": "Esdras", "Ne": "Nehemías", "Neh": "Nehemías", "Tb": "Tobías",
    "Jdt": "Judit", "Est": "Ester", "1 M": "primero de Macabeos", "2 M": "segundo de Macabeos",
    "1 Mac": "primero de Macabeos", "2 Mac": "segundo de Macabeos", "Jb": "Job", "Sal": "Salmo",
    "Pr": "Proverbios", "Prov": "Proverbios", "Qo": "Eclesiastés", "Ecl": "Eclesiastés", "Ct": "Cantar de los Cantares",
    "Cant": "Cantar de los Cantares", "Sb": "Sabiduría", "Sab": "Sabiduría",
    "Eclo": "Eclesiástico", "Is": "Isaías", "Jr": "Jeremías", "Jer": "Jeremías", "Lm": "Lamentaciones",
    "Ba": "Baruc", "Bar": "Baruc", "Ez": "Ezequiel", "Dn": "Daniel", "Os": "Oseas", "Jl": "Joel", "Am": "Amós",
    "Abd": "Abdías", "Jon": "Jonás", "Miq": "Miqueas", "Nah": "Nahún", "Hab": "Habacuc", "Sof": "Sofonías",
    "Ag": "Ageo", "Za": "Zacarías", "Zac": "Zacarías", "Ml": "Malaquías", "Mal": "Malaquías",
    "Mt": "Mateo", "Mc": "Marcos", "Mr": "Marcos", "Lc": "Lucas", "Jn": "Juan", "Hch": "Hechos",
    "Rm": "Romanos", "Rom": "Romanos", "1 Co": "primera a los Corintios", "2 Co": "segunda a los Corintios",
    "1 Cor": "primera a los Corintios", "2 Cor": "segunda a los Corintios", "Ga": "Gálatas", "Gál": "Gálatas",
    "Ef": "Efesios", "Flp": "Filipenses", "Fil": "Filipenses", "Col": "Colosenses",
    "1 Ts": "primera a los Tesalonicenses", "2 Ts": "segunda a los Tesalonicenses",
    "1 Tes": "primera a los Tesalonicenses", "2 Tes": "segunda a los Tesalonicenses",
    "1 Tm": "primera a Timoteo", "2 Tm": "segunda a Timoteo", "1 Tim": "primera a Timoteo",
    "2 Tim": "segunda a Timoteo", "Tt": "Tito", "Tit": "Tito", "Flm": "Filemón", "Hb": "Hebreos",
    "Heb": "Hebreos", "St": "Santiago", "Sant": "Santiago", "1 P": "primera de Pedro", "2 P": "segunda de Pedro",
    "1 Pe": "primera de Pedro", "2 Pe": "segunda de Pedro", "1 Jn": "primera de Juan", "2 Jn": "segunda de Juan",
    "3 Jn": "tercera de Juan", "Jds": "Judas", "Jud": "Judas", "Ap": "Apocalipsis", "Apoc": "Apocalipsis",
}

EN_ABBREVIATIONS = {
    "Mr.": "Mister", "Mrs.": "Missus", "Ms.": "Miz", "Dr.": "Doctor", "Prof.": "Professor",
    "Rev.": "Reverend", "Fr.": "Father", "Jr.": "Junior", "Sr.": "Senior", "Mt.": "Mount",
    "Msgr.": "Monsignor", "Abp.": "Archbishop", "Bp.": "Bishop", "Card.": "Cardinal", "Sr. M.": "Sister Mary",
    "vs.": "versus", "etc.": "et cetera", "e.g.": "for example", "i.e.": "that is", "p.": "page", "pp.": "pages",
    "approx.": "approximately", "Vol.": "Volume", "vol.": "volume", "No.": "Number", "Ch.": "Chapter",
    "ch.": "chapter", "cf.": "compare", "ibid.": "ibidem", "op. cit.": "in the work cited", "fig.": "figure",
    "Gen.": "General", "Col.": "Colonel", "Capt.": "Captain", "Lt.": "Lieutenant", "Sgt.": "Sergeant",
    "Gov.": "Governor", "Sen.": "Senator", "Rep.": "Representative", "Pres.": "President",
    "B.C.": "B C", "A.D.": "A D", "a.m.": "A M", "p.m.": "P M", "Ave.": "Avenue", "St. ": "Street ",
}

EN_NAME_TITLES = {"St.": "Saint"}

EN_SCRIPTURE = {
    "Gen": "Genesis", "Ex": "Exodus", "Lev": "Leviticus", "Num": "Numbers", "Deut": "Deuteronomy",
    "Ps": "Psalm", "Prov": "Proverbs", "Eccl": "Ecclesiastes", "Isa": "Isaiah", "Jer": "Jeremiah",
    "Ezek": "Ezekiel", "Dan": "Daniel", "Mt": "Matthew", "Matt": "Matthew", "Mk": "Mark", "Lk": "Luke",
    "Jn": "John", "Acts": "Acts", "Rom": "Romans", "1 Cor": "First Corinthians", "2 Cor": "Second Corinthians",
    "Gal": "Galatians", "Eph": "Ephesians", "Phil": "Philippians", "Col": "Colossians", "Heb": "Hebrews",
    "Jas": "James", "1 Pet": "First Peter", "2 Pet": "Second Peter", "1 Jn": "First John", "Rev": "Revelation",
}
