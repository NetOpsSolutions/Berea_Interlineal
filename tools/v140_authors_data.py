# -*- coding: utf-8 -*-
"""
v140_authors_data.py
Biografías académicas, históricas y devocionales enriquecidas para los 35 Escritores Sagrados
de Berea Interlineal v1.4.0.

Estructura de cada entrada:
  (author_id, name_es, name_original, strong_code, era, occupation, calling_verse, biography)

La columna `biography` utiliza marcadores de sección `◆ Título` que AuthorDetailScreen
renderiza como bloques tipográficos estructurados de alta legibilidad.
"""

AUTHORS_DATA = [
    # 1. Moisés
    (
        1, "Moisés", "מֹשֶׁה", "H4872",
        "Época Patriarcal y Éxodo (c. 1526–1406 a.C.)",
        "Príncipe de Egipto, pastor en Madián, legislador, caudillo libertador y profeta de Yahvé",
        "Éxodo 3:4-10; Deuteronomio 34:10",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Moshéh (מֹשֶׁה, H4872, «sacado de las aguas», con afinidad al egipcio mose, «engendrado/hijo»). Hijo de Amram y Jocabed, de la tribu de Leví, nació en Gosén en medio del edicto infanticida del faraón contra los varones hebreos. Preservado en una arquilla de juncos sobre el Nilo y adoptado por la hija del faraón, fue instruido durante cuarenta años «en toda la sabiduría de los egipcios» (Hechos 7:22), adquiriendo dominio en administración, leyes, escritura y estrategia militar.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Al identificarse con sus hermanos esclavizados y huir a Madián, vivió otros cuarenta años como pastor humilde en el desierto bajo la tutela de su suegro Jetro. A los ochenta años, Dios se le reveló en la zarza que ardía sin consumirse en el monte Horeb, dándole a conocer el nombre pactual «YO SOY EL QUE SOY» (Éxodo 3:14). Pese a sus dudas iniciales, regresó a Egipto junto a su hermano Aarón para confrontar al faraón con las diez plagas y conducir a Israel a través del Mar Rojo.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Durante cuarenta años guió a la congregación por el Sinaí y el desierto: recibió las tablas del Decálogo, organizó el culto del Tabernáculo y el sacerdocio levítico, intercedió incansablemente cuando el pueblo pecó con el becerro de oro y renovó el pacto en las llanuras de Moab antes de morir a los 120 años en el monte Nebo. Inspirado por el Espíritu de Dios, redactó el Pentateuco (Génesis, Éxodo, Levítico, Números y Deuteronomio) y el Salmo 90, fundamento teológico de toda la Escritura.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Fue el único profeta del Antiguo Testamento con quien Yahvé habló «cara a cara» (Éxodo 33:11) y fue reconocido como «el varón más manso sobre la tierra» (Números 12:3). Su ministerio como libertador, legislador y mediador prefigura directamente a Jesucristo, el Profeta mayor prometido en Deuteronomio 18:15, quien trae la gracia y la verdad definitivas (Juan 1:17)."
    ),
    # 2. Josué
    (
        2, "Josué", "יְהוֹשֻׁעַ", "H3091",
        "Éxodo, Conquista y Asentamiento en Canaán (c. 1490–1380 a.C.)",
        "Comandante militar, ministro asistente de Moisés y caudillo supremo de Israel",
        "Josué 1:1-9; Josué 24:15",
        "◆ Significado del nombre y trasfondo\n"
        "Originalmente llamado Oseas («salvación»), Moisés cambió su nombre a Yehoshúa (יְהוֹשֻׁעַ, H3091, «Yahvé es salvación», equivalente hebreo exacto del nombre griego Iēsoús, Jesús). Hijo de Nun, de la tribu de Efraín, nació esclavo en Egipto y fue testigo presencial de la Pascua, el cruce del Mar Rojo y la teofanía del Sinaí.\n\n"
        "◆ Llamamiento y ministerio de liderazgo\n"
        "Forjado en el servicio humilde, fue comandante de Israel contra los amalecitas en Refidim (Éxodo 17), acompañó a Moisés en las faldas del Sinaí y permanecía en oración junto a la tienda de reunión (Éxodo 33:11). Junto con Caleb, fue uno de los dos únicos espías que rechazaron el informe incrédulo en Cades-barnea, declarando que Dios les entregaría Canaán. Por mandato divino fue investido públicamente como sucesor de Moisés (Números 27:18-23).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Comisionado con el mandato «Esfuérzate y sé valiente» y la meditación continua en el libro de la Ley, condujo a Israel en el cruce milagroso del río Jordán desbordado, la caída de Jericó y las campañas estratégicas del centro, sur y norte de Canaán. Supervisó el reparto territorial por suertes entre las doce tribus, designó las ciudades de refugio y selló la renovación solemne del pacto en Siquem antes de morir a los 110 años.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "El libro que lleva su nombre demuestra que «no faltó palabra de todas las buenas palabras que Jehová había hablado» (Josué 21:45). Su persona y su nombre anticipan a Jesucristo, el Capitán de nuestra salvación que introduce al pueblo redimido en el verdadero reposo eterno (Hebreos 4:8-9)."
    ),
    # 3. Samuel
    (
        3, "Samuel", "שְׁמוּאֵל", "H8050",
        "Transición de los Jueces a la Monarquía (c. 1105–1010 a.C.)",
        "Nazareo consagrado, último Juez de Israel, sacerdote, profeta y fundador de escuelas proféticas",
        "1 Samuel 3:1-10; 1 Samuel 7:12",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Shemuél (שְׁמוּאֵל, H8050, «oído por Dios» o «su nombre es Dios»). Hijo de Elcana (levita coatita residente en Ramá, Efraín) y de Ana, cuya estéril aflicción fue transformada en gozo mediante oración ferviente y el voto de consagrarlo desde niño como nazareo al santuario de Silo bajo el sumo sacerdote Elí.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Creció en una época sombría en que «la palabra de Jehová escaseaba» y la corrupción de los hijos de Elí profanaba el altar. Siendo aún niño, escuchó el llamado audible de Dios durante la noche y respondió: «Habla, porque tu siervo oye». Desde Dan hasta Beerseba, todo Israel reconoció que Samuel estaba acreditado como profeta fiel cuyas palabras nunca caían a tierra.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Lideró el arrepentimiento nacional en Mizpa, donde erigió la piedra conmemorativa «Eben-ezer» («Hasta aquí nos ayudó Jehová») tras derrotar a los filisteos. Ejerció justicia itinerante por Bet-el, Gilgal y Mizpa, organizó las compañías o escuelas de los profetas y guió con sabiduría la transición política más delicada de Israel: ungió al primer rey, Saúl, lo confrontó valientemente por su desobediencia («El obedecer es mejor que los sacrificios», 1 S 15:22) y ungió en secreto al joven David en Belén. La tradición bíblica le atribuye Jueces, Rut y los registros iniciales de 1 Samuel.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Samuel reúne de manera singular los tres oficios teocráticos —profeta, sacerdote y juez— prefigurando a Cristo, y es honrado en las Escrituras junto a Moisés como paradigma de intercesión justa (Jeremías 15:1; Salmo 99:6; Hebreos 11:32)."
    ),
    # 4. David
    (
        4, "David", "דָּוִד", "H1732",
        "Consolidación del Reino Unido de Israel (c. 1040–970 a.C.)",
        "Pastor de Belén, músico real, estratega militar, rey de Judá e Israel y salmista supremo",
        "1 Samuel 16:11-13; 2 Samuel 23:1-2",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Dawíd (דָּוִד, H1732, «amado»). Octavo y menor hijo de Isaí de Belén, de la tribu de Judá y bisnieto de Booz y Rut. Formado en la soledad de los pastizales de Judea, donde defendió el rebaño contra leones y osos mientras afinaba el arpa en alabanza a Yahvé.\n\n"
        "◆ Llamamiento y camino al trono\n"
        "Ungido secretamente por Samuel cuando aún era un joven pastor, fue lleno del Espíritu de Jehová desde aquel día. Tras derribar al campeón filisteo Goliat en el valle de Ela con fe inquebrantable en el nombre de Dios, sirvió en la corte de Saúl, entabló una amistad pactual ejemplar con Jonatán y soportó más de una década como fugitivo injustamente perseguido, negándose reiteradamente a levantar su mano contra «el ungido de Jehová».\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Reinó siete años y medio en Hebrón sobre Judá y treinta y tres años en Jerusalén sobre todo Israel. Conquistó la fortaleza jebusea de Sión, trasladó allí el Arca del Pacto, organizó los 24 turnos sacerdotales y coros levíticos, y dejó planos y tesoros inmensos para el Templo. Aunque cayó gravemente en el pecado con Betsabé y Urías, su arrepentimiento quebrantado (Salmo 51) permanece como modelo eterno de contrición. Redactó al menos 73 salmos canónicos donde vibran la adoración, el lamento, la confianza y la profecía.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Con él estableció Dios el Pacto Davídico incondicional (2 Samuel 7:12-16), prometiéndole un trono eterno. Sus salmos mesiánicos (Salmos 2, 16, 22, 110) describen con precisión sobrecogedora la crucifixión, resurrección y entronización de Jesucristo, el Hijo y Señor de David."
    ),
    # 5. Salomón
    (
        5, "Salomón", "שְׁלֹמֹה", "H8010",
        "Edad de Oro de la Monarquía Unida (c. 990–931 a.C.)",
        "Tercer rey de Israel, sabio internacional, arquitecto del Primer Templo y autor sapiencial",
        "1 Reyes 3:5-14; 1 Reyes 4:29-34",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Shelomóh (שְׁלֹמֹה, H8010, «pacífico», de la raíz shalóm), también llamado Jedidías («amado de Jehová») por el profeta Natán (2 Samuel 12:25). Hijo de David y Betsabé, heredó un imperio pacificado desde el Éufrates hasta la frontera de Egipto.\n\n"
        "◆ Llamamiento y don de la sabiduría\n"
        "Al comienzo de su reinado, en Gabaón, Dios le ofreció concederle cualquier petición. Salomón no pidió larga vida, riquezas ni la muerte de sus enemigos, sino «un corazón entendido para juzgar a tu pueblo». Complacido, Dios le concedió sabiduría incomparable —reconocida desde Fenicia hasta la reina de Sabá—, además de prosperidad, paz y gloria sin precedentes.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Su obra cumbre fue la construcción y dedicación del majestuoso Primer Templo en el monte Moriah durante siete años, donde descendió la nube de la gloria de Yahvé (1 Reyes 8). Compuso 3.000 proverbios y 1.005 cantares, estudiando botánica y zoología; en el canon nos legó el núcleo de Proverbios, Eclesiastés, el Cantar de los Cantares y los Salmos 72 y 127. Sin embargo, en su vejez multiplicó esposas extranjeras que inclinaron su corazón a la idolatría, provocando la disciplina divina y la posterior fractura del reino.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Su vida ofrece una doble lección imperecedera: el valor supremo del temor de Dios como principio de la sabiduría, y el peligro mortal de bajar la guardia espiritual en la prosperidad. Su reinado de paz y sabiduría anticipa a Aquel que declaró: «He aquí más que Salomón en este lugar» (Mateo 12:42)."
    ),
    # 6. Asaf
    (
        6, "Asaf", "אָסָף", "H623",
        "Reino Unido de David y Culto del Tabernáculo (c. 1010–970 a.C.)",
        "Levita guersonita, director principal de los coros del santuario, vidente y salmista",
        "1 Crónicas 16:4-7; 2 Crónicas 29:30",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Asáf (אָסָף, H623, «recogedor» o «el que reúne»). Hijo de Berequías, levita descendiente de Gersón. Fue designado personalmente por el rey David junto a Hemán y Etán para encabezar el ministerio musical continuo delante del Arca del Pacto en Jerusalén.\n\n"
        "◆ Llamamiento y ministerio litúrgico-profético\n"
        "No fue meramente un músico talentoso, sino un «vidente» (hozéh) cuya composición musical estaba inspirada proféticamente (1 Crónicas 25:1-2; 2 Crónicas 29:30). Sus hijos y descendientes formaron un gremio coral perpetuo que sirvió en la dedicación del Templo de Salomón, en las reformas de Josafat y Ezequías, e incluso retornó del exilio babilónico con Zorobabel (Esdras 2:41).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Autor de doce salmos canónicos (Salmo 50 y Salmos 73 al 83). Su pluma se distingue por una aguda lucidez teológica e histórica: narra las maravillas y rebeliones de Israel desde Egipto hasta David (Salmo 78), clama por la restauración de la viña desolada (Salmo 80), denuncia la hipocresía ritual (Salmo 50) y afronta con honestidad desgarradora la prosperidad de los impíos hasta hallar perspectiva eterna «entrando en el santuario de Dios» (Salmo 73).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Asaf enseña a la iglesia que la alabanza verdadera une excelencia artística con rigor doctrinal y honestidad del corazón. Mateo 13:35 cita el Salmo 78:2 reconociendo explícitamente a Asaf como profeta que anunció el ministerio docente en parábolas del Señor Jesús."
    ),
    # 7. Los Hijos de Coré
    (
        7, "Los Hijos de Coré", "בְּנֵי קֹרַח", "H7141",
        "Monarquía Davídica, Primer Templo y Tradición Levítica (c. 1000–500 a.C.)",
        "Gremio levítico coatita de cantores del Templo, porteros del santuario y poetas sacros",
        "Números 26:11; 1 Crónicas 9:19",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Bené Qóraj (בְּנֵי קֹרַח, H7141). Descendientes del levita coatita Coré, quien pereció bajo juicio divino por liderar una rebelión contra Moisés y Aarón en el desierto. Sin embargo, las Escrituras registran un monumento de gracia redentora: «Mas los hijos de Coré no murieron» (Números 26:11).\n\n"
        "◆ Llamamiento y servicio en el santuario\n"
        "Lejos de quedar marcados por la infamia de su ancestro, los coreítas se convirtieron en uno de los cuerpos más fieles y reverentes de Israel. De su linaje provino el profeta Samuel; otros apoyaron a David en Siclag, custodiaron con celo los umbrales y tesoros del santuario y dirigieron la alabanza coral con voz potente en tiempos del rey Josafat (2 Crónicas 20:19).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "A este gremio inspirado se atribuyen once salmos de extraordinaria belleza lírica (Salmos 42, 44–49, 84, 85, 87 y 88). En ellos palpita una nostalgia incomparable por los atrios de Dios («Como el ciervo brama por las corrientes de las aguas», «Mejor es un día en tus atrios que mil fuera de ellos»), una confianza serena ante el caos cósmico («Dios es nuestro amparo y fortaleza», Salmo 46) y el solemne canto nupcial del Rey divino (Salmo 45).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Su propia historia demuestra que la misericordia de Dios triunfa sobre el pasado familiar y transforma a herederos de rebelión en heraldos de adoración. Hebreos 1:8-9 cita su Salmo 45:6-7 para proclamar la deidad eterna y el trono inconmovible de Jesucristo."
    ),
    # 8. Agur y Lemuel
    (
        8, "Agur y Lemuel", "אָגוּר", "H94",
        "Época Monárquica y Tradición Sapiencial Hebrea (c. Siglo VIII a.C.)",
        "Sabio compilador (Agur) y monarca instruido en ética real por su madre (Lemuel)",
        "Proverbios 30:1-6; Proverbios 31:1-9",
        "◆ Significado de los nombres y trasfondo\n"
        "Agur (אָגוּר, H94, «recolector» o «reunido»), hijo de Jaqué, y Lemuel (לְמוּאֵל, H3927, «consagrado a Dios»), rey de Masa. Sus oráculos sapienciales fueron cuidadosamente preservados al cierre del libro de Proverbios como apéndices canónicos que coronan la sabiduría salomónica.\n\n"
        "◆ Sabiduría y vocación ética\n"
        "Agur se dirige a sus discípulos Itiel y Ucal desde una humildad epistemológica radical: confiesa la limitación de la mente humana para sondear los misterios de la creación y formula preguntas retóricas que apuntan al Creador y a Su Hijo («¿Cuál es su nombre, y el nombre de su hijo, si sabes?», Proverbios 30:4). Por su parte, el rey Lemuel transmite con honor filial el consejo profético recibido de su madre sobre la templanza, la pureza moral y la defensa de los desvalidos.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Agur emplea el recurso poético de los proverbios numéricos («tres cosas... y aun cuatro») para ilustrar la sabiduría visible en la naturaleza y elevar la célebre oración del equilibrio espiritual: «No me des pobreza ni riquezas; manténme del pan necesario» (30:8). Lemuel inmortaliza el poema acróstico de 22 estrofas sobre la mujer virtuosa (éshet jáyil, 31:10-31), cumbre literaria de la dignidad, diligencia, sabiduría comercial y temor de Dios.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Agur sella la suficiencia de la revelación escrita («Toda palabra de Dios es limpia... no añadas a sus palabras», 30:5-6), mientras Lemuel eleva la vocación del gobernante justo y la excelencia de la esposa sabia como reflejo de la Sabiduría divina encarnada en Cristo y de su Iglesia redimida."
    ),
    # 9. Isaías
    (
        9, "Isaías", "יְשַׁעְיָהוּ", "H3470",
        "Profeta del Reino de Judá (c. 740–681 a.C.)",
        "Profeta de la corte de Jerusalén, cronista real y teólogo mesiánico supremo",
        "Isaías 6:1-8; Isaías 61:1-2",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Yeshayáhu (יְשַׁעְיָהוּ, H3470, «Yahvé es salvación»). Hijo de Amoz, perteneciente a los círculos educados y de libre acceso a la corte real de Jerusalén. Casado con una mujer llamada «la profetisa», dio a sus hijos nombres simbólicos (Sear-jasub y Maher-salal-hasbaz) como señales vivientes de juicio y remanente.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "El año en que murió el rey Uzías (740 a.C.), contempló al Señor sentado sobre un trono alto y sublime rodeado de serafines que clamaban «Santo, Santo, Santo». Purificados sus labios con un carbón encendido del altar, respondió al llamado divino: «Heme aquí, envíame a mí». Ministró por cerca de sesenta años bajo cuatro reyes de Judá —Uzías, Jotam, Acaz y Ezequías— enfrentando la expansión imperial de Asiria y la tentación de confiar en alianzas políticas en lugar de Dios.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Consejero espiritual decisivo durante el sitio de Jerusalén por Senaquerib (701 a.C.), anunció la liberación milagrosa de la ciudad y la prolongación de la vida de Ezequías. Redactó también crónicas reales (2 Crónicas 26:22; 32:32). Su obra de 66 capítulos —concebida como una «Biblia en miniatura» (39 capítulos de juicio y 27 de consuelo)— exhibe el hebreo más majestuoso y rico del Antiguo Testamento. Según antigua tradición judía y cristiana (cf. Hebreos 11:37), sufrió el martirio aserrado bajo el impío rey Manasés.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Llamado con justicia «el quinto evangelista», es el profeta más citado en el Nuevo Testamento. Reveló el nacimiento virginal de Emanuel (7:14), al Niño Dios y Príncipe de Paz (9:6), los cuatro cánticos del Siervo Sufriente traspasado por nuestras rebeliones (52:13–53:12) y los cielos nuevos y tierra nueva (65–66)."
    ),
    # 10. Jeremías
    (
        10, "Jeremías", "יִרְמְיָהוּ", "H3414",
        "Declive y Caída de Judá ante Babilonia (c. 650–570 a.C.)",
        "Sacerdote de Anatot, profeta a las naciones, cronista e intercesor de Sión",
        "Jeremías 1:4-10; Jeremías 20:9",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Yirmeyáhu (יִרְמְיָהוּ, H3414, «Yahvé exalta» o «Yahvé establece»). Hijo del sacerdote Hilcías, oriundo de la aldea sacerdotal de Anatot en Benjamín, a unos 5 km al noreste de Jerusalén. Por mandato divino permaneció célibe como señal profética del juicio inminente que truncaría los hogares de Judá (Jeremías 16:1-4).\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Apartado desde el vientre materno y llamado siendo joven en el año trece del rey Josías (627 a.C.), ministró por más de cuarenta años bajo Josías, Joacaz, Joacim, Joaquín y Sedequías. Con un corazón tierno pero una frente «como muro fortificado de bronce», anunció el castigo babilónico de setenta años y llamó al arrepentimiento en medio de burlas, cepos, conjuras de muerte, el fuego con que Joacim quemó su rollo y una cisterna de lodo.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Con la ayuda fiel de su escriba Baruc, preservó sus profecías y las cinco elegías acrósticas de Lamentaciones tras presenciar la ruina de Jerusalén en 586 a.C. La antigua tradición hebrea (*Bava Batra* 15a) también vincula a Jeremías con la compilación de 1 y 2 Reyes. Liberado por los babilonios, eligió quedarse con el remanente en Judá, hasta que rebeldes temerosos lo arrastraron contra su voluntad a Egipto, donde prosiguió profetizando hasta su muerte.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Conocido como «el profeta que llora», nos legó las célebres «confesiones» de honestidad espiritual y la cumbre profética del Nuevo Pacto (Jeremías 31:31-34): una ley escrita en el corazón y el perdón definitivo de pecados, ratificado por la sangre de Jesucristo en la Última Cena (Lucas 22:20; Hebreos 8:8-12)."
    ),
    # 11. Ezequiel
    (
        11, "Ezequiel", "יְחֶזְקֵאל", "H3168",
        "Exilio Babilónico (c. 622–570 a.C.)",
        "Sacerdote de la estirpe de Sadoc, atalaya espiritual y profeta de las visiones de gloria",
        "Ezequiel 1:1-3; Ezequiel 3:17",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Yejezqél (יְחֶזְקֵאל, H3168, «Dios fortalece»). Hijo de Buzi, sacerdote legítimo de la línea de Sadoc formado para ministrar en el Templo de Jerusalén. Deportado a Babilonia en 597 a.C. junto al rey Joaquín y la élite de Judá, se asentó en la colonia exílica de Tel-abib junto al canal Quebar.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Precisamente a los treinta años —edad en que habría iniciado su servicio sacerdotal en el Templo— contempló los cielos abiertos y el majestuoso trono-carro de la gloria de Yahvé sostenido por los cuatro seres vivientes. Recibió el rollo escrito por ambos lados y fue investido como «atalaya a la casa de Israel» con responsabilidad directa sobre las almas. Su ministerio abarcó al menos veintidós años (593–571 a.C.).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Empleó impactantes actos simbólicos (el sitio en miniatura sobre un ladrillo, acostarse sobre sus costados, la muerte repentina de su esposa «el deleite de sus ojos» sin llanto público) para sacudir el letargo de los cautivos. Su libro se articula en tres grandes actos: el juicio sobre Jerusalén y la partida de la gloria (*kabod*) del Templo (caps. 1–24), los oráculos contra siete naciones vecinas (caps. 25–32) y la restauración gloriosa de Israel (caps. 33–48).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Enseñó con claridad inigualable la responsabilidad moral individual (cap. 18), la promesa del corazón nuevo y el Espíritu interior (36:25-27), la resurrección espiritual del valle de los huesos secos (cap. 37), el Pastor único de linaje davídico (34:23) y el río de aguas vivas que brota del santuario (cap. 47), imaginería retomada directamente en Juan 7 y Apocalipsis 22."
    ),
    # 12. Daniel
    (
        12, "Daniel", "דָּנִיֵּאל", "H1840",
        "Imperios Neobabilónico y Medo-Persa (c. 620–536 a.C.)",
        "Príncipe de Judá, estadista imperial, primer ministro y profeta apocalíptico",
        "Daniel 1:8; Daniel 2:19-23",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Daniyél (דָּנִיֵּאל, H1840, «Dios es mi juez»). Joven noble de la estirpe real de Judá deportado a Babilonia en la primera invasión de Nabucodonosor (605 a.C.). En la corte caldea le impusieron el nombre pagano de Beltsasar y fue sometido a tres años de formación en letras, ciencias y lengua caldea junto a Ananías, Misael y Azarías.\n\n"
        "◆ Consagración y ministerio en las cortes paganas\n"
        "Desde su adolescencia «propuso en su corazón no contaminarse con la porción de la comida del rey», demostrando que la fidelidad privada sostiene el testimonio público. Dotado por Dios con sabiduría sobresaliente e interpretación de sueños y visiones, sirvió con integridad intachable durante cerca de setenta años bajo dos imperios sucesivos y cuatro monarcas: Nabucodonosor, Belsasar, Darío el Medo y Ciro el Persa.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Reveló el sueño de la gran estatua imperial (cap. 2), interpretó la escritura misteriosa en la pared la noche en que cayó Babilonia (cap. 5) y, ya anciano, prefirió ser arrojado al foso de los leones antes que interrumpir sus tres tiempos diarios de oración hacia Jerusalén (cap. 6). Su libro —escrito en hebreo y arameo— fusiona narrativas ejemplares de lealtad con las visiones apocalípticas fundacionales del canon.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Reconocido por Ezequiel junto a Noé y Job como modelo de justicia (Ez 14:14) y llamado por los ángeles «varón muy amado». Reveló la visión del «Hijo del Hombre» viniendo en las nubes para recibir dominio eterno (7:13-14), la profecía cronológica de las setenta semanas hacia la muerte del Mesías Príncipe (9:24-27) y la resurrección final de justos e injustos (12:2)."
    ),
    # 13. Oseas
    (
        13, "Oseas", "הוֹשֵׁעַ", "H1954",
        "Últimas Décadas del Reino del Norte de Israel (c. 755–715 a.C.)",
        "Profeta ciudadano de Israel y mensajero del amor pactual de Yahvé",
        "Oseas 1:2; Oseas 6:6",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Hoshéa (הוֹשֵׁעַ, H1954, «salvación», misma raíz que Josué y Jesús). Hijo de Beeri, uno de los pocos profetas escritores oriundos del propio Reino del Norte (Israel/Efraín). Contemporáneo más joven de Amós y coetáneo de Isaías y Miqueas en el sur.\n\n"
        "◆ Llamamiento y parábola viviente\n"
        "Su vocación profética exigió el sacrificio personal más conmovedor del Antiguo Testamento: Dios le ordenó casarse con Gomer, cuya posterior infidelidad conyugal y caída en servidumbre reflejaron dramáticamente la prostitución espiritual de Israel tras los baales. Aun los nombres de sus tres hijos —Jezreel, Lo-ruhama y Lo-ammi— proclamaban el juicio, para luego ser invertidos en promesas de restauración. Cuando Dios le mandó redimir nuevamente a su esposa adúltera, Oseas encarnó en carne propia el amor obstinado de Dios.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Ministró desde la prosperidad decadente de Jeroboam II hasta la anarquía de seis reyes asesinados en rápida sucesión y la inminente caída de Samaria ante Asiria (722 a.C.). Su estilo poético es abrupto, apasionado y riquísimo en metáforas domésticas y rurales: Dios como esposo fiel, padre que enseña a caminar a su hijo, rocío refrescante, león en juicio y médico que sana.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Oseas acuña el corazón de la ética bíblica citado dos veces por Jesús: «Misericordia quiero, y no sacrificio» (Oseas 6:6; Mateo 9:13; 12:7). Sus profecías iluminan el llamado de Cristo desde Egipto (11:1; Mateo 2:15), la inclusión de los gentiles como pueblo amado (2:23; Romanos 9:25) y el triunfo sobre la muerte (13:14; 1 Corintios 15:55)."
    ),
    # 14. Joel
    (
        14, "Joel", "יוֹאֵל", "H3100",
        "Reino de Judá (c. Siglo IX a.C., época de Joás / tradición pre-exílica)",
        "Profeta de Judá y Sión, heraldo del Día de Jehová y del Espíritu Santo",
        "Joel 2:12-13; Joel 2:28-32",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Yoél (יוֹאֵל, H3100, «Yahvé es Dios»). Hijo de Petuel. Sus constantes referencias a Sión, Jerusalén, los sacerdotes, las ofrendas diarias y el valle de Josafat evidencian un profundo arraigo en Judá y una estrecha familiaridad con la liturgia del Primer Templo.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Su predicación surge en medio de una catástrofe ecológica y económica sin precedentes: cuatro oleadas sucesivas de langostas, acompañadas por una sequía abrasadora, arrasaron viñedos, graneros y pastizales hasta suspender la ofrenda y libación diaria en la casa de Jehová. Joel interpreta la tragedia con lente profética: convoca a ancianos, sacerdotes y pueblo a un ayuno solemne y a un arrepentimiento genuino («Rasgad vuestro corazón, y no vuestros vestidos»).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Con un estilo literario hebreo de rara pureza y vivacidad cinematográfica, Joel convierte la plaga histórica en el espejo del gran «Día de Jehová» escatológico. Anuncia la restitución sobrenatural de los años perdidos («Os restituiré los años que comió la oruga», 2:25), el derramamiento del Espíritu sobre toda carne y el juicio decisivo sobre las naciones en el valle de la Decisión.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Joel es el gran profeta de Pentecostés. El apóstol Pedro inauguró la predicación de la Iglesia en Hechos 2:16-21 citando íntegramente Joel 2:28-32, y Pablo retomó su gloriosa promesa universal en Romanos 10:13: «Todo aquel que invocare el nombre del Señor, será salvo»."
    ),
    # 15. Amós
    (
        15, "Amós", "עָמוֹס", "H5986",
        "Prosperidad de Jeroboam II en Israel y Uzías en Judá (c. 760–750 a.C.)",
        "Boyero, pastor de ovejas y cultivador de higos silvestres (sicómoros) de Tecoa",
        "Amós 7:14-15; Amós 5:24",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Amós (עָמוֹס, H5986, «carga» o «el que lleva una carga»). Oriundo de Tecoa, aldea árida en las colinas de Judá a unos 16 km al sur de Jerusalén. No pertenecía a la casta sacerdotal ni a los gremios de «hijos de los profetas»; se ganaba el pan cuidando rebaños y punzando frutos de sicómoro.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Dios lo arrancó de detrás de su rebaño y lo envió hacia el norte, al centro mismo del poder religioso del Reino de Israel: el santuario real de Bet-el. Israel vivía un auge militar y comercial deslumbrante, pero bajo sus casas de marfil latían la extorsión judicial, la esclavitud por deudas mínimas («venden al pobre por un par de zapatos») y un culto festivo divorciado de la ética.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Con destreza retórica asombrosa, Amós inicia condenando los crímenes de seis naciones vecinas y de Judá para atrapar la atención de su audiencia, antes de descargar el veredicto demoledor sobre Israel mismo. Enfrentó sin temor al sacerdote oficial Amasías, quien intentó expulsarlo por «conspiración», y transmitió cinco visiones simbólicas (la plomada, la cesta de fruta madura, el Señor junto al altar) que anunciaban el fin inminente y el «hambre de oír la palabra de Jehová» (8:11).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Amós proclama la soberanía moral universal de Dios y la inseparabilidad entre adoración y justicia social. Su libro culmina con la promesa de levantar «el tabernáculo caído de David» (9:11-12), citada por Santiago en el Concilio de Jerusalén (Hechos 15:16-17) como garantía bíblica de la salvación de los gentiles en Cristo."
    ),
    # 16. Abdías
    (
        16, "Abdías", "עֹבַדְיָה", "H5662",
        "Juicio sobre Edom tras el saqueo de Jerusalén (c. 586 a.C. / 845 a.C.)",
        "Profeta de Judá y heraldo de la justicia retributiva y del Reino de Yahvé",
        "Abdías 1:1; Abdías 1:15",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Obadyáh (עֹבַדְיָה, H5662, «siervo de Jehová» o «adorador de Yahvé»). Aunque la Escritura guarda silencio deliberado sobre su genealogía para centrar toda la atención en su oráculo, su tono muestra un amor ardiente por Sión y un conocimiento preciso de la geografía montañosa de Seir y Petra.\n\n"
        "◆ Llamamiento y mensaje profético\n"
        "En apenas 21 versículos —el libro más breve del Antiguo Testamento—, Abdías confronta la antigua rivalidad fraterna nacida entre Jacob y Esaú (Génesis 25–27). Cuando los enemigos saquearon Jerusalén, los edomitas —orgullosos de sus nidos de águila excavados en las rocas rojizas de Edom— no solo permanecieron indiferentes, sino que se burlaron, saquearon la ciudad y entregaron a los fugitivos de Judá en las encrucijadas.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Con vigor poético condensado, sentencia la humillación total de la soberbia edomita («Aunque te remontares como águila... de allí te haré descender») y enuncia la ley moral del Día de Jehová: «Como tú hiciste se hará contigo; tu recompensa volverá sobre tu cabeza» (v. 15). La historia confirmó su profecía: Edom fue desplazado por los nabateos y desapareció definitivamente tras el siglo I d.C.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Abdías enseña que la arrogancia geopolítica es efímera y que Dios vela celosamente por su pueblo oprimido. Su versículo final levanta el horizonte hasta la consumación escatológica del Reino de Cristo: «Y el reino será de Jehová» (v. 21; cf. Apocalipsis 11:15)."
    ),
    # 17. Jonás
    (
        17, "Jonás", "יוֹנָה", "H3124",
        "Reinado de Jeroboam II y Misión a Nínive (c. 785–760 a.C.)",
        "Profeta de Gat-hefer (Galilea) y misionero reticente al Imperio Asirio",
        "Jonás 1:1-2; Jonás 2:9",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Yonáh (יוֹנָה, H3124, «paloma»). Hijo de Amitai, natural de Gat-hefer en la tribu de Zabulón (Galilea, muy cerca de Nazaret). Antes de su célebre viaje a Nínive, ya había servido como profeta acreditado en Israel anunciando la restauración de sus fronteras bajo Jeroboam II (2 Reyes 14:25).\n\n"
        "◆ Llamamiento, huida y quebrantamiento\n"
        "Dios le encomendó una misión inaudita: caminar cientos de kilómetros hasta Nínive, la cruel capital del Imperio Asirio, para pregonar juicio contra su maldad. Temiendo precisamente que la compasión divina perdonara a los enemigos de su patria (4:2), abordó un barco en Jope rumbo a Tarsis en sentido opuesto. Mediante una tempestad soberana y un gran pez preparado por Dios, Jonás pasó tres días y tres noches en las profundidades marinas, donde clamó con un salmo memorable: «La salvación es de Jehová».\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Comisionado por segunda vez, predicó por las calles de Nínive provocando un arrepentimiento colectivo desde el rey hasta el último ciudadano, deteniendo el juicio divino. La ironía magistral del capítulo 4 —donde Jonás se aflige más por una calabacera seca que por ciento veinte mil niños inocentes— expone sin filtros la mezquindad humana frente a la misericordia oceánica de Dios.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "El libro es un relato autobiográfico de sorprendente franqueza que desafía todo nacionalismo estrecho. El propio Señor Jesucristo autenticó su historicidad y lo elevó como la gran señal tipológica de su muerte, sepultura y resurrección al tercer día (Mateo 12:39-41)."
    ),
    # 18. Miqueas
    (
        18, "Miqueas", "מִיכָה", "H4318",
        "Reinos de Judá e Israel bajo Jotam, Acaz y Ezequías (c. 735–700 a.C.)",
        "Profeta rural de Moreset-gat, defensor de los campesinos y heraldo mesiánico",
        "Miqueas 3:8; Miqueas 6:8",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Mikáh (מִיכָה, H4318, abreviatura de Mikayáhu, «¿Quién como Yahvé?», lema que resuena en la doxología final de su libro: «¿Qué Dios como tú?», 7:18). Natural de Moreset-gat, aldea agrícola de la Sefela al suroeste de Jerusalén. Contemporáneo rural del profeta cortesano Isaías.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Lleno «de poder del Espíritu de Jehová, de juicio y de fuerza» (3:8), defendió a los pequeños agricultores despojados de sus herencias por los latifundistas de Samaria y Jerusalén. Denunció sin concesiones a gobernantes que «desollaban» al pueblo, a jueces venales, a sacerdotes que enseñaban por precio y a falsos profetas que vendían oráculos de paz a quienes los alimentaban.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Fue el primer profeta en declarar abiertamente que Sión sería arada como un campo y Jerusalén reducida a montones de ruinas (3:12). Su predicación tuvo un impacto histórico comprobable: provocó el arrepentimiento del rey Ezequías y, un siglo después, los ancianos de Judá citaron a Miqueas para salvar la vida de Jeremías ante un tribunal (Jeremías 26:17-19).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Miqueas sintetizó la verdadera espiritualidad bíblica en una tríada eterna: «hacer justicia, amar misericordia y humillarte ante tu Dios» (6:8). Además, profetizó con precisión geográfica asombrosa que el Gobernante eterno de Israel —cuyas salidas son desde la eternidad— nacería en la diminuta aldea de Belén Efrata (5:2; Mateo 2:5-6)."
    ),
    # 19. Nahúm
    (
        19, "Nahúm", "נַחוּם", "H5151",
        "Auge y Caída Inminente del Imperio Asirio (c. 663–612 a.C.)",
        "Profeta de Elcos, poeta de la santidad soberana y consolador de Judá",
        "Nahúm 1:1-3; Nahúm 1:7",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Najúm (נַחוּם, H5151, «consolación» o «lleno de consuelo», raíz compartida con Capernaúm, «aldea de Nahúm»). Oriundo de Elcos, localidad posiblemente situada en Galilea o en el sur de Judá. Ministró tras la destrucción asiria de Tebas (No-amón, 663 a.C.) y antes de la caída definitiva de Nínive (612 a.C.).\n\n"
        "◆ Llamamiento y mensaje profético\n"
        "Más de un siglo después del arrepentimiento suscitado por Jonás, Nínive había recaído en una maquinaria imperial de terror, deportaciones, saqueos e idolatría feroz, subyugando a Judá bajo vasallaje humillante. Nahúm irrumpe como heraldo de la justicia moral de Dios: aunque Yahvé es «tardo para la ira», jamás tendrá por inocente al culpable empedernido.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Su obra de tres capítulos es una joya de la poesía hebrea clásica. Abre con un himno teofánico parcialmente acróstico sobre la majestad del Creador, continúa con una descripción vertiginosa del asedio, el estruendo de carros, las compuertas del Tigris desbordadas y el incendio de los palacios de Nínive —cumplido literalmente en 612 a.C. ante la coalición babilonio-meda— y culmina con una elegía irónica sobre la caída del imperio sanguinario.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Para el pueblo afligido, el juicio contra el opresor es evangelio de liberación: «He aquí sobre los montes los pies del que trae buenas nuevas, del que anuncia la paz» (1:15; cf. Romanos 10:15). Nahúm consuela a cada generación recordando que «Jehová es bueno, fortaleza en el día de la angustia; y conoce a los que en él confían» (1:7)."
    ),
    # 20. Habacuc
    (
        20, "Habacuc", "חֲבַקּוּק", "H2265",
        "Vísperas de la Invasión Caldea sobre Judá (c. 608–605 a.C.)",
        "Profeta contemplativo, intercesor y posible cantor levítico del Templo",
        "Habacuc 2:1-4; Habacuc 3:17-19",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Jabaqqúq (חֲבַקּוּק, H2265, «abrazar» o «el que abraza ardientemente»). Las anotaciones musicales al inicio y final del capítulo 3 («sobre Sigionot», «Al jefe de los cantores, sobre mis instrumentos de cuerdas») sugieren que pertenecía al cuerpo levítico musical del Templo de Jerusalén durante el turbulento reinado de Joacim.\n\n"
        "◆ Llamamiento y diálogo de fe\n"
        "De manera singular entre los profetas, Habacuc no dirige discursos directos al pueblo, sino que dialoga íntimamente con Dios presentando dos perplejidades universales: primero, ¿por qué parece guardar silencio Dios ante la corrupción y violencia dentro de Judá?; segundo, cuando Dios responde que levantará a los crueles caldeos (babilonios) como vara de juicio, ¿cómo puede el Dios santísimo usar a una nación aún más impía para castigar a otra más justa?\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Subiendo a su torre de vigilancia para aguardar la respuesta celestial, recibe el doble consuelo: el imperio arrogante de Babilonia también beberá la copa de cinco «ayes» de juicio porque «la tierra será llena del conocimiento de la gloria de Jehová», y la regla de oro de la vida espiritual: «Mas el justo por su fe vivirá» (2:4). Su libro evoluciona del gemido perplejo (cap. 1) a la adoración incondicional (cap. 3), aun si faltan higueras, vides y rebaños.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Habacuc 2:4 se convirtió en columna vertebral del Nuevo Testamento —citado tres veces en Romanos 1:17, Gálatas 3:11 y Hebreos 10:38— y en la chispa teológica de la justificación por la fe en Cristo Jesús."
    ),
    # 21. Sofonías
    (
        21, "Sofonías", "צְפַנְיָה", "H6846",
        "Reinado Reformador de Josías en Judá (c. 640–621 a.C.)",
        "Príncipe de la casa real de Judá y profeta de purificación espiritual",
        "Sofonías 1:1; Sofonías 3:17",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Tsefanyáh (צְפַנְיָה, H6846, «Yahvé esconde/protege»). Su genealogía —la más extensa registrada en los encabezados proféticos, abarcando cuatro generaciones— lo identifica como hijo de Cusi y tataranieto del piadoso rey Ezequías, situándolo en la familia real de Jerusalén.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Ministró en la primera mitad del reinado de su pariente joven, el rey Josías, cuando Jerusalén todavía cargaba con las secuelas idolátricas de los largos y oscuros reinados de Manasés y Amón. Su predicación intrépida denunció el culto sincrético a Baal y Milcom, las modas extranjeras de los cortesanos y el ateísmo práctico de quienes descansaban «como el vino asentado» pensando que Yahvé no hace ni bien ni mal.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Es probable que su voz profética preparara el terreno espiritual para el gran avivamiento y reforma de Josías (622 a.C.). Ningún otro profeta desarrolla con tanta intensidad el concepto del «Día de Jehová» (mencionado repetidamente como día de ira, angustia y destrucción cósmica), pero tampoco olvida llamar a los humildes de la tierra a buscar justicia y mansedumbre para ser «guardados» (juego de palabras con su propio nombre).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Tras anunciar el juicio sobre Judá y las naciones en los cuatro puntos cardinales, culmina con la conversión universal de los pueblos («volveré a los pueblos pureza de labios») y uno de los cuadros más conmovedores del amor redentor de Dios: el Rey poderoso en medio de Sión que «se gozará sobre ti con alegría, callará de amor, se regocijará sobre ti con cánticos» (3:17)."
    ),
    # 22. Hageo
    (
        22, "Hageo", "חַגַּי", "H2292",
        "Restauración Post-Exílica bajo Darío I de Persia (520 a.C.)",
        "Profeta del Segundo Templo y despertador de la conciencia comunitaria",
        "Hageo 1:1-5; Hageo 2:6-9",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Jaggáy (חַגַּי, H2292, «festivo» o «nacido en fiesta solemne»). Primer profeta levantado por Dios tras el retorno del cautiverio babilónico. Su pregunta en Hageo 2:3 («¿Quién ha quedado entre vosotros que haya visto esta casa en su gloria primera?») sugiere que pudo haber sido un anciano que aún conservaba recuerdos infantiles del Templo de Salomón antes del 586 a.C.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Dieciséis años después del decreto de Ciro, los repatriados en Jerusalén habían abandonado la reconstrucción del Templo debido a la hostilidad samaritana y al egoísmo cotidiano, dedicándose a embellecer sus propias casas artesonadas mientras la casa de Dios yacía desierta. Hageo irrumpió con cuatro discursos fechados al día exacto entre agosto y diciembre del año 520 a.C.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Con su llamado penetrante —«Meditad bien sobre vuestros caminos» (repetido cinco veces)— demostró que las cosechas escasas y el «saco roto» eran disciplina divina por invertir las prioridades. Su éxito profético fue extraordinario: en apenas veintitrés días, el gobernador Zorobabel, el sumo sacerdote Josué y todo el remanente retomaron la obra con renovado entusiasmo, animándolos junto a Zacarías hasta culminar el Templo en 516 a.C.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Al consolar a quienes lloraban por la modestia arquitectónica del Segundo Templo, profetizó que Dios haría temblar cielos y tierra (citado en Hebreos 12:26) y que la gloria postrera de aquella casa sería mayor que la primera —cumplido cuando el propio Jesucristo, el Deseado de las naciones, pisó sus atrios— y exaltó a Zorobabel como anillo de sello preservando la línea real mesiánica."
    ),
    # 23. Zacarías
    (
        23, "Zacarías", "זְכַרְיָה", "H2148",
        "Restauración Post-Exílica y Perspectiva Mesiánica (c. 520–480 a.C.)",
        "Sacerdote de la familia de Iddo, profeta visionario y apocalíptico del Antiguo Testamento",
        "Zacarías 1:1-3; Zacarías 4:6",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Zekaryáh (זְכַרְיָה, H2148, «Yahvé recuerda»). Hijo de Berequías y nieto del sacerdote Iddo (Nehemías 12:4, 16), nacido probablemente en Babilonia y retornado joven a Judea junto a Zorobabel. Al igual que Jeremías y Ezequiel, unía el ministerio sacerdotal con la vocación profética.\n\n"
        "◆ Llamamiento y ministerio profético\n"
        "Inició su predicación apenas dos meses después de Hageo (octubre de 520 a.C.), llamando al pueblo a volverse de corazón a Dios. Mientras Hageo impulsaba la labor práctica de levantar las piedras del Templo, Zacarías elevó la vista de la pequeña comunidad desalentada hacia el panorama grandioso del propósito soberano de Dios, recordándoles que la victoria no depende de fuerza humana sino del Espíritu de Jehová (4:6).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Es el libro más extenso y teológicamente complejo de los Profetas Menores. Combina una serie vertiginosa de ocho visiones nocturnas recibidas en una sola noche (caps. 1–6) —incluyendo la purificación del sumo sacerdote Josué y el candelabro de oro alimentado por dos olivos—, enseñanzas sobre el ayuno verdadero y la misericordia (caps. 7–8), y dos extensas cargas proféticas apocalípticas sobre las naciones y Sión (caps. 9–14).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Después de Isaías, es el profeta con mayor concentración de profecías cumplidas en la Pasión de Jesucristo: el Rey humilde entrando sobre un pollino (9:9), el salario infame de treinta piezas de plata arrojadas al alfarero (11:12-13), el Pastor herido cuyas ovejas se dispersan (13:7), la mirada arrepentida a Aquel a quien traspasaron (12:10) y el manantial abierto para limpiar todo pecado (13:1)."
    ),
    # 24. Malaquías
    (
        24, "Malaquías", "מַלְאָכִי", "H4401",
        "Época Post-Exílica Tardía, Cierre del Canon del AT (c. 433–400 a.C.)",
        "Último profeta del Antiguo Testamento, centinela del pacto sacerdotal y matrimonial",
        "Malaquías 1:1-2; Malaquías 3:1",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Malakí (מַלְאָכִי, H4401, «mi mensajero»). Ministró en Judea aproximadamente un siglo después del retorno de Babilonia, durante o poco después de la gobernación de Nehemías, cuando el fervor inicial de la restauración había dado paso al cinismo, la tibieza litúrgica y la relajación moral.\n\n"
        "◆ Llamamiento y estilo profético\n"
        "Frente a una comunidad que dudaba del amor de Dios («¿En qué nos amaste?»), ofrecía animales ciegos, cojos y enfermos sobre el altar, traicionaba el pacto matrimonial con divorcios egoístas y retenía los diezmos, Malaquías empleó un vigoroso método dialéctico de seis disputas: afirmación divina, objeción escéptica del pueblo y refutación contundente de Yahvé.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Confrontó severamente a los sacerdotes por convertir el culto en rutina tediosa («¡Oh, qué fastidio es esto!») y por hacer acepción de personas al enseñar la Ley. Al mismo tiempo, consoló al pequeño remanente fiel que temía a Jehová y meditaba en su nombre, asegurando que Dios registra sus nombres en un «libro de memoria» como su especial tesoro (3:16-17).\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Malaquías sella el Antiguo Testamento abriendo el puente directo hacia los Evangelios tras cuatro siglos de silencio profético: anunció al mensajero precursor con el espíritu de Elías (Juan el Bautista, 3:1; 4:5), la venida súbita del Señor a su Templo y el amanecer del «Sol de justicia» que trae salvación en sus alas (4:2)."
    ),
    # 25. Esdras
    (
        25, "Esdras", "עֶזְרָא", "H5830",
        "Retorno y Reforma Espiritual bajo el Imperio Persa (c. 480–440 a.C.)",
        "Sacerdote de la línea de Aarón, escriba erudito en la Ley de Moisés y reformador nacional",
        "Esdras 7:6-10; Nehemías 8:1-8",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Ezrá (עֶזְרָא, H5830, «ayuda» o «Yahvé ayuda»). Descendiente directo de Sadoc, Finees y Aarón el sumo sacerdote, e hijo (o descendiente) de Seraías, último sumo sacerdote antes del exilio. Formado en Babilonia como escriba magistral en la Torá y consejero de asuntos judíos en la corte del rey persa Artajerjes I.\n\n"
        "◆ Llamamiento y vocación por la Escritura\n"
        "Su lema de consagración resume el ideal de todo estudiante bíblico: «Esdras había preparado su corazón para inquirir la ley de Jehová y para cumplirla, y para enseñar en Israel sus estatutos y decretos» (Esdras 7:10). En 458 a.C., respaldado por un generoso decreto imperial, condujo la segunda expedición de repatriados hacia Jerusalén tras un ayuno en el río Ahava confiando únicamente en la protección divina sin escolta armada.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Al hallar la identidad espiritual del remanente amenazada por matrimonios mixtos idólatras, se humilló con una oración penitencial ejemplar (cap. 9) y dirigió una reforma purificadora. Años después colaboró estrechamente con Nehemías: subido a un púlpito de madera ante la Puerta de las Aguas, leyó y explicó el sentido de la Ley desde el alba hasta el mediodía (Nehemías 8), dando origen a la predicación expositiva y al ministerio de las sinagogas. La tradición judía unánime lo reconoce como autor de Esdras y de 1 y 2 Crónicas, y como el gran preservador del canon del Antiguo Testamento.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Esdras restauró la centralidad absoluta de la Palabra escrita en la vida del pueblo de Dios y trazó en las Crónicas la continuidad ininterrumpida del linaje real de David que desemboca en Jesucristo."
    ),
    # 26. Nehemías
    (
        26, "Nehemías", "נְחֶמְיָה", "H5166",
        "Reconstrucción de Jerusalén bajo Artajerjes I (c. 445–420 a.C.)",
        "Copero real de confianza en Susa, gobernador de Judá, estratega y reformador cívico",
        "Nehemías 1:1-11; Nehemías 2:17-20",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Nejemyáh (נְחֶמְיָה, H5166, «Yahvé consuela»). Hijo de Hacalías. Ocupaba el altísimo cargo de confianza de copero del emperador persa Artajerjes I en la ciudadela invernal de Susa, posición que requería lealtad intachable, discreción diplomática y acceso cotidiano a la presencia del monarca.\n\n"
        "◆ Llamamiento y liderazgo en oración\n"
        "Al recibir en 445 a.C. el informe desolador de su hermano Hanani sobre las murallas derribadas y las puertas quemadas de Jerusalén, Nehemías lloró, ayunó y oró durante cuatro meses antes de hablar ante el rey. Movido por Dios, Artajerjes le concedió cartas de salvo-conducto, madera real y el cargo de gobernador de Judá por doce años.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Tras inspeccionar secretamente las ruinas de noche, organizó a más de cuarenta grupos familiares y gremios para reconstruir el muro simultáneamente. Enfrentó burlas, amenazas bélicas de Sanbalat, Tobías y Gesem, traiciones internas y falsos profetas con una fórmula inmortal de fe y acción: «Orábamos a nuestro Dios... con una mano trabajaban en la obra, y en la otra tenían la espada». La muralla fue concluida en un tiempo asombroso de 52 días. Como gobernador renunció a cobrar impuestos para su mesa, erradicó la usura contra los pobres, cooperó con Esdras en el avivamiento de la Ley y, tras un segundo mandato, restauró el reposo sabático y la pureza del Templo.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Su diario personal en primera persona constituye el tratado clásico de liderazgo cristiano: oración espontánea en medio de la crisis («oraciones flecha»), integridad financiera y fortaleza en el gozo del Señor (8:10). Su reconstrucción de la ciudad en 445 a.C. marca además el punto de partida profético señalado en Daniel 9:25 hacia la venida del Mesías."
    ),
    # 27. Mardoqueo
    (
        27, "Mardoqueo", "מָרְדֳּכַי", "H4782",
        "Imperio Medo-Persa bajo Asuero / Jerjes I (c. 486–465 a.C.)",
        "Funcionario judío en la corte imperial de Susa, tutor de la reina Ester y gran visir",
        "Ester 2:5-7; Ester 4:13-14",
        "◆ Significado del nombre y trasfondo\n"
        "Del hebreo Mordekáy (מָרְדֳּכַי, H4782, nombre de origen babilónico adoptado en la diáspora). Hijo de Jair, de la tribu de Benjamín y del linaje de Cis (familia del rey Saúl), descendiente de los exiliados llevados de Jerusalén junto al rey Joaquín en 597 a.C. Residente en la capital persa de Susa, adoptó como hija propia a su prima huérfana Hadasa (Ester).\n\n"
        "◆ Fidelidad silenciosa y crisis imperial\n"
        "Sentado a la puerta real como oficial de la corte, veló discretamente por Ester tras su elección como reina y salvó la vida del rey Asuero (Jerjes I) al denunciar la conjura de los eunucos Bigtán y Teres, hecho registrado en las crónicas reales sin recompensa inmediata. Cuando el soberbio agagueo Amán fue promovido, Mardoqueo rehusó arrodillarse ante él por convicción de conciencia, desatando un decreto genocida para exterminar a todo el pueblo judío en las 127 provincias del imperio.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Vestido de cilicio y ceniza, desafió a Ester con una de las frases más memorables sobre la providencia divina: «¿Y quién sabe si para esta hora has llegado al reino?» (Ester 4:14). Mediante una cadena admirable de coincidencias providenciales —incluyendo el insomnio del rey—, Amán fue colgado en la misma horca que preparó para Mardoqueo. Exaltado como segundo del imperio, Mardoqueo promulgó el decreto de legítima defensa, redactó los registros de estos hechos (Ester 9:20) e instituyó la fiesta perpetua del Purim.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "La tradición histórica judía atribuye a Mardoqueo la redacción original del libro de Ester. Su preservación del pueblo judío salvaguardó providencialmente la continuidad de la descendencia abrahámica de la cual habría de nacer el Mesías Salvador."
    ),
    # 28. Mateo (Leví)
    (
        28, "Mateo", "Μαθθαῖος", "G3156",
        "Siglo I d.C. (Galilea, Judea y misión apostólica)",
        "Recaudador de impuestos (publicano) en Capernaúm, apóstol y primer evangelista",
        "Mateo 9:9; Lucas 5:27-29",
        "◆ Significado del nombre y trasfondo\n"
        "Del griego Matthaîos (Μαθθαῖος, G3156), transcripción del hebreo Mattityáhu («don de Yahvé»), llamado también Leví, hijo de Alfeo (Marcos 2:14). Ejercía como recaudador de aduanas en la estratégica ruta comercial de Capernaúm al servicio de Herodes Antipas y Roma, oficio despreciado por sus compatriotas pero que exigía dominio bilingüe (arameo y griego), taquigrafía y contabilidad precisa.\n\n"
        "◆ Llamamiento y transformación radical\n"
        "Mientras estaba sentado al banco de los tributos públicos, oyó la palabra soberana de Jesús: «Sígueme». Mateo se levantó al instante dejando atrás su lucrativo puesto —al cual, a diferencia de las redes de los pescadores, nunca podría regresar— y ofreció un gran banquete en su casa para que sus antiguos colegas recaudadores y pecadores conocieran al Médico de las almas.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Testigo presencial de los tres años de ministerio terrenal de Cristo, su pasión, resurrección y ascensión. Redactó el primer Evangelio del canon, estructurado magistralmente en torno a cinco grandes discursos de Jesús (comenzando por el Sermón del Monte) que evocan un nuevo Pentateuco. Ningún otro evangelista cita tantas profecías del Antiguo Testamento (más de 60 referencias y fórmulas de «para que se cumpliese») para probar que Jesús es el Mesías prometido. La tradición antigua relata que predicó extensamente en Judea y luego llevó el Evangelio hacia Etiopía y Persia.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Mateo tiende el puente majestuoso entre ambos Testamentos, presentando a Jesucristo como Hijo de David, Hijo de Abraham, Emanuel («Dios con nosotros») y Rey soberano que envía a su Iglesia en la Gran Comisión hasta el fin del mundo (28:18-20)."
    ),
    # 29. Marcos (Juan Marcos)
    (
        29, "Marcos", "Μᾶρκος", "G3138",
        "Siglo I d.C. (Jerusalén, Antioquía, Chipre, Roma y Alejandría)",
        "Misionero, colaborador de Bernabé y Pablo, intérprete de Pedro y evangelista",
        "Hechos 12:12; 2 Timoteo 4:11; 1 Pedro 5:13",
        "◆ Significado del nombre y trasfondo\n"
        "De doble nombre judío y romano: Juan («Yahvé es benigno») y Marcos (Μᾶρκος, G3138). Hijo de María, creyente acomodada cuya casa en Jerusalén —posiblemente sede del aposento alto— servía de centro de oración a la iglesia primitiva (Hechos 12:12), y primo de Bernabé el chipriota (Colosenses 4:10). Algunos estudiosos ven en el joven anónimo de Marcos 14:51-52 su discreta firma autobiográfica en Getsemaní.\n\n"
        "◆ Fracaso inicial y restauración ministerial\n"
        "Acompañó a Pablo y Bernabé como ayudante en el primer viaje misionero, pero desistió en Perge de Panfilia y regresó a Jerusalén, lo que provocó un agudo desacuerdo entre Pablo y Bernabé antes del segundo viaje (Hechos 15:36-40). Bernabé apostó por él llevándolo a Chipre, y la gracia de Dios restauró a Marcos tan plenamente que años después Pablo lo elogia desde su prisión final en Roma: «Toma a Marcos y tráele contigo, porque me es útil para el ministerio» (2 Timoteo 4:11).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Se convirtió en estrecho colaborador e «hijo espiritual» del apóstol Pedro en Roma (1 Pedro 5:13). Según el testimonio temprano de Papías e Ireneo, Marcos recopiló fielmente la predicación apostólica de Pedro en su Evangelio —el más breve, vívido y dinámico de los cuatro—, repleto de detalles oculares y del adverbio «inmediatamente» (euthýs). La tradición eclesiástica antigua lo venera también como fundador de la iglesia de Alejandría en Egipto.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Su propia biografía es un monumento de segundas oportunidades por gracia. En su Evangelio retrata a Jesús como el Siervo infatigable e Hijo de Dios que «no vino para ser servido, sino para servir, y para dar su vida en rescate por muchos» (Marcos 10:45)."
    ),
    # 30. Lucas
    (
        30, "Lucas", "Λουκᾶς", "G3065",
        "Siglo I d.C. (Antioquía de Siria, Macedonia, Judea y Roma)",
        "Médico amado, historiador de primer orden, misionero y compañero fiel de Pablo",
        "Lucas 1:1-4; Colosenses 4:14; 2 Timoteo 4:11",
        "◆ Significado del nombre y trasfondo\n"
        "Del griego Loukâs (Λουκᾶς, G3065, forma abreviada de Lucanus, «luminoso» o oriundo de Lucania). Único escritor gentil del Nuevo Testamento (Colosenses 4:11, 14). La tradición más antigua lo vincula con Antioquía de Siria; su prosa helenística impecable y su precisión terminológica clínica confirman su formación académica y médica («Lucas el médico amado»).\n\n"
        "◆ Llamamiento y ministerio misionero\n"
        "Se incorporó al equipo misionero de Pablo en Troas (evidenciado por las secciones en primera persona «nosotros» de Hechos 16:10), cruzó a Europa para fundar la iglesia en Filipos, acompañó al apóstol en su último viaje a Jerusalén, permaneció junto a él durante los dos años de prisión en Cesarea —oportunidad de oro para entrevistar a testigos oculares en Judea y Galilea—, compartió el dramático naufragio rumbo a Malta y fue el único compañero que permaneció al lado de Pablo en vísperas de su martirio («Sólo Lucas está conmigo»).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Redactó más del 27% del volumen total del Nuevo Testamento mediante su obra en dos tomos dedicada al ilustre Teófilo: el Evangelio de Lucas y los Hechos de los Apóstoles. Arqueólogos e historiadores modernos han confirmado reiteradamente su asombrosa exactitud en títulos políticos, rutas marítimas y geografía romana del siglo I. Solo él preserva los cánticos del nacimiento (Magníficat, Benedictus), al buen samaritano, al hijo pródigo y el camino a Emaús.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Lucas presenta a Jesucristo como el Hijo del Hombre perfecto y Salvador universal, lleno del Espíritu Santo y de oración, cuya compasión abraza a pobres, mujeres, enfermos, samaritanos y gentiles hasta lo último de la tierra."
    ),
    # 31. Juan el Apóstol
    (
        31, "Juan", "Ἰωάννης", "G2491",
        "Siglo I d.C. (Galilea, Jerusalén, Éfeso y la isla de Patmos)",
        "Pescador de Betsaida, apóstol íntimo («el discípulo amado»), pastor y teólogo profético",
        "Mateo 4:21-22; Juan 21:20-24; Apocalipsis 1:9",
        "◆ Significado del nombre y trasfondo\n"
        "Del griego Iōánnēs (Ἰωάννης, G2491), del hebreo Yojanán («Yahvé es misericordioso»). Hijo de Zebedeo y Salomé, hermano menor de Jacobo, socio pesquero de Pedro y Andrés en el mar de Galilea. Discípulo inicial de Juan el Bautista, fue uno de los primeros en seguir a Jesús (Juan 1:35-40). Por su temperamento impetuoso inicial, Jesús apodó a ambos hermanos «Boanerges» («hijos del trueno»).\n\n"
        "◆ Discipulado íntimo y transformación por el amor\n"
        "Integró junto a Pedro y Jacobo el círculo más cercano de Jesús, presenciando la resurrección de la hija de Jairo, la Transfiguración y la agonía en Getsemaní. En la Última Cena recostó su cabeza en el pecho del Maestro y fue el único de los Doce que permaneció al pie de la cruz, recibiendo el encargo sagrado de acoger a María, la madre de Jesús, en su propio hogar (Juan 19:26-27). De «hijo del trueno» fue transformado por la gracia en el «apóstol del amor».\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Columna de la iglesia en Jerusalén (Gálatas 2:9) y pastor veterano de las iglesias de Asia Menor desde Éfeso, donde formó a discípulos como Policarpo. Desterrado por el emperador Domiciano a la isla penal de Patmos «por causa de la palabra de Dios», recibió la gran visión del Apocalipsis. Único apóstol que alcanzó avanzada ancianidad de muerte natural, legó cinco libros canónicos: el cuarto Evangelio, 1, 2 y 3 Juan, y Apocalipsis.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Con un vocabulario cristalino pero de abismal profundidad (luz, vida, verdad, amor, permanecer, Verbo), Juan proclama la eterna deidad encarnada de Jesucristo («En el principio era el Verbo... y el Verbo era Dios»), la seguridad de la vida eterna y la victoria final del Cordero en la Nueva Jerusalén."
    ),
    # 32. Pablo de Tarso
    (
        32, "Pablo", "Παῦλος", "G3972",
        "Siglo I d.C. (Tarso de Cilicia, Jerusalén, Asia Menor, Grecia y Roma)",
        "Ciudadano romano, fariseo discípulo de Gamaliel, fabricante de tiendas y Apóstol a los Gentiles",
        "Hechos 9:1-16; Gálatas 1:15-16; Romanos 1:1",
        "◆ Significado del nombre y trasfondo\n"
        "Hebreo de hebreos llamado Saulo (Shaúl, «pedido») de la tribu de Benjamín, y ciudadano romano de nacimiento con el cognomen latino Paûlos (Παῦλος, G3972, «pequeño»). Nacido en la culta ciudad universitaria de Tarso de Cilicia, combinó una educación helenística de primer nivel con la más estricta formación rabínica en Jerusalén a los pies del célebre Gamaliel, dominando además el oficio manual de tejedor de tiendas.\n\n"
        "◆ Conversión en Damasco y ministerio misionero\n"
        "Inicialmente perseguidor acérrimo de la iglesia que consintió en el martirio de Esteban, fue alcanzado hacia el año 33–35 d.C. camino a Damasco por la gloria resplandeciente de Cristo resucitado. Tras años de preparación en Arabia, Damasco y Tarso, fue llamado por Bernabé a Antioquía y enviado por el Espíritu Santo en tres viajes misioneros épicos que llevaron el Evangelio por Chipre, Galacia, Macedonia, Acaya y Asia Menor.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Sufrió azotes, lapidaciones, naufragios, cárceles y peligros constantes (2 Corintios 11:23-28), defendiendo el Evangelio ante gobernadores, reyes y en la capital imperial de Roma, donde fue decapitado bajo Nerón hacia el año 67 d.C. Redactó trece epístolas firmadas (Romanos a Filemón) —y la tradición antigua lo vincula estrechamente con la escuela de Hebreos—, formando el núcleo teológico más amplio del Nuevo Testamento.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Bajo inspiración divina, Pablo articuló con rigor incomparable la doctrina de la justificación por la gracia mediante la fe sola, la unión vital «en Cristo», la unidad de judíos y gentiles en un solo Cuerpo (la Iglesia), la vida en el Espíritu y la bienaventurada esperanza de la resurrección."
    ),
    # 33. Santiago (Jacobo el Justo)
    (
        33, "Santiago", "Ἰάκωβος", "G2385",
        "Siglo I d.C. (Nazaret y Jerusalén, m. c. 62 d.C.)",
        "Hermano del Señor Jesús, líder principal de la iglesia de Jerusalén y pastor sabio",
        "1 Corintios 15:7; Gálatas 1:19; Santiago 1:1",
        "◆ Significado del nombre y trasfondo\n"
        "Del griego Iákōbos (Ἰάκωβος, G2385, equivalente al hebreo Yaaqób, Jacobo; en español evolucionó a Santiago desde *Sant Iago*). Primogénito entre los hermanos terrenales de Jesús mencionados en Mateo 13:55 (Jacobo, José, Simón y Judas). Durante el ministerio público en Galilea, compartió el escepticismo familiar hacia las afirmaciones mesiánicas de Jesús (Juan 7:5).\n\n"
        "◆ Conversión y liderazgo apostólico\n"
        "El encuentro personal con Cristo resucitado transformó su vida por completo (1 Corintios 15:7). Pronto aparece perseverando en oración en el aposento alto (Hechos 1:14) y ascendió por su integridad y sabiduría a convertirse en el principal anciano y «columna» de la iglesia madre en Jerusalén (Gálatas 2:9; Hechos 12:17).\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Presidió el histórico Concilio de Jerusalén (Hechos 15), donde formuló la resolución inspirada que protegió la libertad del Evangelio para los gentiles sin imponerles la circuncisión mosaica. Conocido por los historiadores antiguos (Hegesipo y Flavio Josefo) como «Jacobo el Justo» por su piedad y sus rodillas encallecidas de orar por el pueblo, sufrió el martirio hacia el año 62 d.C. al ser arrojado del pináculo del Templo y lapidado por confesar a Cristo. Su epístola —probablemente el primer escrito del Nuevo Testamento— es conocida como los «Proverbios del Nuevo Testamento».\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Lejos de contradecir a Pablo, Santiago complementa su enseñanza: demuestra que la fe salvadora auténtica jamás es una mera adhesión intelectual, sino una vida transformada por el Sermón del Monte que gobierna la lengua, resiste las pruebas con gozo y socorre a los necesitados."
    ),
    # 34. Pedro (Simón bar Jonás)
    (
        34, "Pedro", "Πέτρος", "G4074",
        "Siglo I d.C. (Betsaida, Capernaúm, Jerusalén, Antioquía y Roma)",
        "Pescador de Galilea, portavoz de los Doce, apóstol a la circuncisión y pastor anciano",
        "Mateo 16:16-19; Juan 21:15-17",
        "◆ Significado del nombre y trasfondo\n"
        "Llamado Simón (Shimeón, «el que escucha»), hijo de Jonás, pescador casado natural de Betsaida y residente en Capernaúm junto a su hermano Andrés. En su primer encuentro, Jesús le profetizó un nuevo nombre: Cefas en arameo y Pétros en griego (Πέτρος, G4074, «piedra/roca»), anticipando la firmeza que la gracia forjaría en su carácter apasionado.\n\n"
        "◆ Llamamiento, caída y tierna restauración\n"
        "Portavoz natural de los discípulos, caminó sobre las aguas, contempló la Transfiguración y proclamó la confesión fundamental de la fe cristiana: «Tú eres el Cristo, el Hijo del Dios viviente». Su exceso de confianza propia lo llevó a negar al Señor tres veces la noche del arresto; sin embargo, su llanto amargo dio paso a una restauración inolvidable junto al mar de Tiberias, donde Cristo le encargó tres veces: «Apacienta mis ovejas».\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Revestido de poder en Pentecostés, predicó el primer sermón cristiano convirtiendo a tres mil almas, desafió intrépidamente al Sanedrín («Es necesario obedecer a Dios antes que a los hombres») y usó las llaves del Reino abriendo la puerta de la fe a samaritanos y a gentiles en casa del centurión Cornelio (Hechos 10). Además de respaldar el Evangelio de Marcos, redactó dos epístolas universales magistrales para fortalecer a creyentes dispersos bajo persecución y falsos maestros. Según la tradición apostólica y la profecía de Jesús (Juan 21:18-19), selló su fidelidad con el martirio por crucifixión en Roma bajo Nerón.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Pedro proclama la «esperanza viva» anclada en la resurrección de Cristo, la identidad de la Iglesia como «real sacerdocio» y piedras vivas edificadas sobre la Piedra Angular, y la inspiración infalible de toda Escritura profética movida por el Espíritu Santo."
    ),
    # 35. Judas (Hermano de Jacobo)
    (
        35, "Judas", "Ἰούδας", "G2455",
        "Siglo I d.C. (Nazaret, Judea y ministerio itinerante)",
        "Hermano terrenal del Señor Jesús y de Jacobo, evangelista y defensor de la sana doctrina",
        "Judas 1:1-3; Judas 1:24-25",
        "◆ Significado del nombre y trasfondo\n"
        "Del griego Ioúdas (Ἰούδας, G2455), equivalente al hebreo Yehudáh («alabanza»). Hermano carnal de Jacobo el Justo y medio hermano del Señor Jesús (Mateo 13:55; Marcos 6:3), claramente distinto de Judas Iscariote. Con admirable humildad, en su carta no presume de su parentesco biológico con Jesús, sino que se titula simplemente «siervo de Jesucristo, y hermano de Jacobo».\n\n"
        "◆ Conversión y ministerio apostólico\n"
        "Al igual que Santiago, pasó de la incredulidad previa a la cruz a una fe inquebrantable tras la resurrección, reuniéndose con los apóstoles en el aposento alto (Hechos 1:14). Según la referencia de Pablo en 1 Corintios 9:5, los hermanos del Señor viajaban acompañados de sus esposas como misioneros itinerantes; el historiador Eusebio conserva además el relato de los nietos campesinos de Judas compareciendo con valentía ante el emperador Domiciano para testificar que el Reino de Cristo no es de este mundo.\n\n"
        "◆ Hitos clave y contribución literaria\n"
        "Tenía el propósito inicial de redactar un tratado sereno sobre «nuestra común salvación», pero la infiltración urgente de maestros antinomianos que convertían la gracia en libertinaje lo impulsó a escribir su incisiva epístola de 25 versículos. Con un estilo enérgico estructurado en tríadas memorables —y estrechos paralelos literarios con 2 Pedro 2—, recuerda los juicios divinos sobre Israel incrédulo, los ángeles caídos, Sodoma, Caín, Balaam y Coré.\n\n"
        "◆ Legado teológico y proyección mesiánica\n"
        "Judas legó a la Iglesia su consigna apologética permanente: «contended ardientemente por la fe que ha sido una vez dada a los santos», equilibrada con compasión evangelística hacia los que dudan y coronada por la doxología más gloriosa del Nuevo Testamento a Aquel que es poderoso para guardarnos sin caída."
    ),
]
