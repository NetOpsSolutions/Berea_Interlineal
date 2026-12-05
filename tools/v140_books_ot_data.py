# -*- coding: utf-8 -*-
"""
v140_books_ot_data.py
Resúmenes canónicos, históricos, doctrinales y devocionales enriquecidos
para los 39 libros del Antiguo Testamento (Berea Interlineal v1.4.0).

Estructura de cada tupla:
  (book_id, book_code, testament, category, author_id,
   recipients, date_written, historical_context, key_themes, key_verse_ref, practical_application)
"""

BOOKS_OT_DATA = [
    # --- PENTATEUCO (1-5) ---
    (
        1, "Gn", "OT", "Pentateuco", 1,
        "El pueblo de Israel redimido de Egipto y acampado en las llanuras de Moab antes de entrar a Canaán, así como todas las generaciones que buscan conocer su origen y propósito.",
        "c. 1446–1406 a.C. (durante la travesía por el desierto)",
        "Tras cuatro siglos en un Egipto saturado de deidades solares, animales sagrados y mitos politeístas, Israel necesitaba recordar quién era el Dios verdadero y por qué había sido apartado entre las naciones. Génesis —cuyo nombre hebreo Bereshít («En el principio») designa el comienzo absoluto— desmitifica la cosmología pagana y establece los fundamentos de toda la revelación bíblica.\n\n"
        "Estructura panorámica: Se divide en dos grandes bloques organizados mediante diez fórmulas genealógicas (toledót): la Historia Primigenia (caps. 1–11: Creación, Caída, Diluvio y Babel) y la Historia Patriarcal (caps. 12–50: Abraham, Isaac, Jacob y José en Egipto).",
        "1. La Creación soberana ex nihilo: Dios crea el universo por su Palabra poderosa y corona al ser humano a su imagen y semejanza (Gn 1–2).\n"
        "2. La Caída y el Protoevangelio: La desobediencia introduce muerte y corrupción, pero Dios promete la Simiente de la mujer que herirá la cabeza de la serpiente (Gn 3:15).\n"
        "3. Los Pactos de Gracia: Promesas incondicionales con Noé (preservación cósmica) y Abraham (tierra, descendencia y bendición a todas las familias de la tierra, Gn 12:1-3).\n"
        "4. La Providencia soberana: En la vida de José, Dios convierte la traición humana en instrumento de salvación para su pueblo (Gn 50:20).\n"
        "✝ Cristo en el libro: La Simiente prometida (3:15), el Arca de salvación, el Cordero provisto en Moriah (22:8), la Escalera al cielo (28:12) y el Cetro eterno de Judá (49:10).",
        "Génesis 1:1",
        "• Reconocer a Dios como Creador, dueño y sentido último de nuestra existencia y dignidad humana.\n"
        "• Tomar en serio la gravedad del pecado y correr hacia la redención provista por Dios desde el principio.\n"
        "• Caminar en fe obediente como Abraham, confiando en las promesas divinas incluso cuando las circunstancias parezcan imposibles.\n"
        "• Descansar en la providencia soberana de Dios durante las pruebas injustas, sabiendo que Él transforma el mal en bien."
    ),
    (
        2, "Ex", "OT", "Pentateuco", 1,
        "La nación recién redimida de Israel en el Sinaí y sus descendientes, llamados a recordar la noche de la Pascua y vivir como reino de sacerdotes.",
        "c. 1446–1406 a.C.",
        "Al morir José, se levantó en Egipto una nueva dinastía faraónica que sometió a los israelitas a dura servidumbre e infanticidio sistemático. Frente al imperio más poderoso del mundo antiguo, Yahvé escucha el gemido de su pueblo, revela su nombre pactual («YO SOY») y humilla mediante diez plagas específicas a las principales divinidades egipcias (el Nilo, las tinieblas, el ganado sagrado y el primogénito real).\n\n"
        "Estructura panorámica: Liberación de la esclavitud (caps. 1–18: llamamiento de Moisés, plagas, Pascua y cruce del Mar Rojo), Alianza y Ley en el Sinaí (caps. 19–24: Decálogo y ordenanzas) y Morada de Dios entre su pueblo (caps. 25–40: diseño y edificación del Tabernáculo).",
        "1. Redención por sangre y poder: La Pascua enseña que la liberación del juicio viene únicamente mediante la sangre del cordero sin defecto (Éx 12).\n"
        "2. Revelación del carácter de Yahvé: Dios se manifiesta como santo, compasivo, celoso, lento para la ira y fiel a su pacto (Éx 34:6-7).\n"
        "3. La Ley moral como fruto de la redención: Dios primero salva a Israel por gracia y luego entrega el Decálogo para modelar una sociedad santa (Éx 20).\n"
        "4. La presencia habitante de Dios: El Tabernáculo culmina con la nube de gloria llenando el santuario en medio del campamento (Éx 40:34).\n"
        "✝ Cristo en el libro: El Cordero Pascual inmolado (1 Co 5:7), el Pan del cielo (Maná), la Roca herida en Horeb (1 Co 10:4) y el Tabernáculo donde habita Dios con los hombres (Jn 1:14).",
        "Éxodo 3:14",
        "• Celebrar a Cristo como nuestro Libertador que nos sacó de la esclavitud del pecado hacia la libertad de los hijos de Dios.\n"
        "• Obedecer los mandamientos divinos no para ganar salvación, sino como respuesta agradecida por la redención ya recibida.\n"
        "• Rechazar cualquier ídolo moderno («becerros de oro») que pretenda sustituir la comunión viva con el Dios invisible.\n"
        "• Cultivar reverencia diaria sabiendo que Dios ha puesto su morada en su pueblo por el Espíritu Santo."
    ),
    (
        3, "Lv", "OT", "Pentateuco", 1,
        "Aarón, los sacerdotes levitas y toda la congregación de Israel reunida al pie del monte Sinaí durante el primer mes tras la erección del Tabernáculo.",
        "c. 1445 a.C. (revelado en el lapso de un mes en el Sinaí)",
        "Una vez que la gloria ardiente de Yahvé descendió al Tabernáculo al final de Éxodo, surgió la pregunta teológica decisiva: ¿cómo puede un pueblo pecador acercarse y convivir con un Dios tres veces santo sin perecer? Levítico —en hebreo Vayiqrá («Y llamó»)— provee el manual litúrgico y ético de reconciliación.\n\n"
        "Estructura panorámica: El camino hacia Dios mediante sacrificios y sacerdocio (caps. 1–16: las cinco ofrendas, ordenación de Aarón, leyes de pureza y el Día de la Expiación en el cap. 16) y el caminar con Dios en santidad integral (caps. 17–27: código de santidad ética, siete fiestas solemnes, año sabático y Jubileo).",
        "1. Expiación sustitutiva por sangre: «La vida de la carne en la sangre está... la misma sangre hará expiación de la persona» (Lv 17:11).\n"
        "2. Santidad integral del pueblo de Dios: «Santos seréis, porque santo soy yo Jehová vuestro Dios» (Lv 19:2), abarcando culto, sexualidad, justicia económica y amor al prójimo (Lv 19:18).\n"
        "3. El Día de la Expiación (Yom Kipur): Purificación anual del santuario y remoción de pecados sobre el macho cabrío enviado al desierto (Lv 16).\n"
        "4. El calendario profético de las fiestas: Pascua, Primicias, Pentecostés, Trompetas, Expiación y Tabernáculos trazan el calendario redentor de Dios.\n"
        "✝ Cristo en el libro: Nuestro Sumo Sacerdote eterno y el Sacrificio único y perfecto que entró una vez para siempre en el Lugar Santísimo celestial (Hebreos 9–10).",
        "Levítico 19:2",
        "• Acercarnos confiadamente a la presencia de Dios descansando exclusivamente en la sangre perfecta de Cristo.\n"
        "• Practicar una santidad real que integre la devoción dominical con la integridad laboral, familiar y el amor al prójimo.\n"
        "• Aborrecer la irreverencia ante lo sagrado (lección de Nadab y Abiú) y adorar a Dios conforme a su Palabra.\n"
        "• Vivir en libertad gozosa proclamando el verdadero Año del Jubileo y perdón en Jesús (Lucas 4:18-19)."
    ),
    (
        4, "Nm", "OT", "Pentateuco", 1,
        "La nueva generación de Israel formada en el desierto y preparada en los llanos de Moab para heredar Canaán.",
        "c. 1406 a.C. (cubre 38 años y 9 meses de travesía, 1445–1406 a.C.)",
        "Conocido en hebreo con mayor precisión como Bemidbár («En el desierto»), Números narra el viaje que pudo haber durado once días desde Horeb hasta Cades-barnea, pero se prolongó cuarenta años por la incredulidad de la generación del Éxodo ante los gigantes cananeos. Dos censos militares —al principio (cap. 1) y al final (cap. 26)— enmarcan el relevo de una generación incrédula por otra formada en fe.\n\n"
        "Estructura panorámica: Preparación y partida del Sinaí (caps. 1–10), rebelión en Cades-barnea y peregrinación errante (caps. 11–25: quejas, rebelión de Coré, serpiente de bronce y oráculos de Balaam) y preparación en Moab para la conquista (caps. 26–36).",
        "1. La tragedia de la incredulidad y la murmuración: Desconfiar de la promesa de Dios priva al creyente del reposo prometido (Nm 14; Hebreos 3:19).\n"
        "2. La fidelidad soberana de Dios: Aun frente a los intentos de maldición de Balac y Balaam, Dios bendice a su pueblo y preserva su pacto (Nm 23:19).\n"
        "3. Orden, liderazgo y disciplina santa: Dios corrige tanto la rebelión de Coré como el arrebato impaciente de Moisés en Meriba.\n"
        "4. Gracia y provisión en el desierto: La nube guiadora, el maná cotidiano, la bendición sacerdotal (6:24-26) y la sanidad mediante la serpiente levantada (21:8-9).\n"
        "✝ Cristo en el libro: La Estrella de Jacob (24:17), la Serpiente de bronce levantada en el asta para vida eterna (Juan 3:14-15) y la Roca que daba agua viva.",
        "Números 6:24-26",
        "• Erradicar la queja y la nostalgia por el pasado pecaminoso, cultivando gratitud diaria por el sustento de Dios.\n"
        "• Responder a los desafíos imposibles con el espíritu de fe de Josué y Caleb, no con el temor de la mayoría.\n"
        "• Velar por nuestro carácter incluso en el éxito ministerial, honrando la santidad de Dios ante los demás.\n"
        "• Mirar con fe a Cristo levantado en la cruz como único remedio contra el veneno mortal del pecado."
    ),
    (
        5, "Dt", "OT", "Pentateuco", 1,
        "La segunda generación de israelitas acampada en las llanuras de Moab, lista para cruzar el Jordán y enfrentar las culturas cananeas.",
        "c. 1406 a.C. (pronunciado en el undécimo mes del año cuarenta)",
        "A los 120 años y sabiendo que no cruzaría el Jordán, Moisés pronuncia tres apasionados discursos pastorales que renuevan el pacto del Sinaí bajo el formato clásico de los tratados antiguos de soberano y vasallo (preámbulo, prólogo histórico, estipulaciones, bendiciones/maldiciones y testigos). Su nombre griego significa «Segunda Ley», y en hebreo Debarím («Estas son las palabras»).\n\n"
        "Estructura panorámica: Recuerdo agradecido de la fidelidad histórica de Dios (caps. 1–4), exposición del corazón de la Ley y el Shemá (caps. 5–26), renovación solemne del pacto con bendiciones y maldiciones en Gerizim y Ebal (caps. 27–30) y cántico, bendición y muerte de Moisés (caps. 31–34).",
        "1. El amor supremo a Dios (el Shemá): «Oye, Israel: Jehová nuestro Dios, Jehová uno es. Y amarás a Jehová tu Dios de todo tu corazón» (Dt 6:4-5).\n"
        "2. La memoria espiritual frente al olvido próspero: Advertencia de no olvidar al Señor cuando abunden casas, viñas y riquezas (Dt 8).\n"
        "3. Elección libre y responsabilidad moral: «Os he puesto delante la vida y la muerte... escoge, pues, la vida» (Dt 30:19).\n"
        "4. La circuncisión del corazón: Dios promete transformar el interior del ser humano para que pueda amarle de verdad (Dt 30:6).\n"
        "✝ Cristo en el libro: El Profeta semejante a Moisés a quien debemos oír (18:15-19) y Aquel que se hizo maldición en el madero por nosotros (21:23; Gálatas 3:13). Jesús citó Deuteronomio las tres veces al vencer a Satanás en el desierto (Mt 4).",
        "Deuteronomio 6:4-5",
        "• Poner el amor total a Dios —mente, afectos y voluntad— como motor de toda obediencia cristiana.\n"
        "• Discipular intencionalmente a nuestros hijos en el hogar conversando de las Escrituras en la vida cotidiana (Dt 6:6-9).\n"
        "• Memorizar la Palabra de Dios como espada espiritual para vencer las tentaciones tal como lo hizo Jesús.\n"
        "• Recordar en tiempos de abundancia que toda fuerza y provisión provienen únicamente de la gracia de Dios."
    ),

    # --- LIBROS HISTÓRICOS (6-17) ---
    (
        6, "Jos", "OT", "Libros Históricos", 2,
        "Las doce tribus de Israel en la generación de la conquista y sus descendientes encargados de conservar la herencia pactual en Canaán.",
        "c. 1380–1370 a.C.",
        "Tras la muerte de Moisés, el liderazgo recae en Josué. Canaán estaba dominada por ciudades-estado amuralladas (Jericó, Hai, Hazor) sumidas en cultos de fertilidad y sacrificios infantiles que habían colmado la paciencia divina anunciada cuatro siglos antes a Abraham (Gn 15:16). El libro inaugura los «Profetas Anteriores» del canon hebreo, demostrando que Dios cumple literalmente sus juramentos.\n\n"
        "Estructura panorámica: Entrada en la tierra prometida (caps. 1–5: comisión, Rahab, cruce del Jordán y renovación en Gilgal), conquista militar estratégica del centro, sur y norte (caps. 6–12), reparto territorial y ciudades de refugio (caps. 13–21) y discursos de despedida y pacto en Siquem (caps. 22–24).",
        "1. Fidelidad absoluta de las promesas de Dios: «No faltó palabra de todas las buenas palabras que Jehová había hablado» (Jos 21:45).\n"
        "2. Valor fundamentado en la Palabra: El éxito genuino nace de meditar de día y de noche en la Escritura y obedecerla (Jos 1:8).\n"
        "3. Santidad en la batalla espiritual: El pecado oculto de Acán detuvo la victoria en Hai, enseñando que Dios demanda consagración comunitaria.\n"
        "4. Inclusión por gracia de los gentiles: La fe de Rahab de Jericó la incorporó al pueblo de Dios y al linaje genealógico de Cristo (Mt 1:5).\n"
        "✝ Cristo en el libro: El Príncipe del ejército de Jehová (5:13-15), el Cordón de grana que salva del juicio (2:18) y las Ciudades de Refugio donde el culpable halla salvación.",
        "Josué 1:8",
        "• Dedicar tiempo diario a meditar y practicar la Escritura como fuente real de sabiduría y valentía.\n"
        "• Afrontar los retos de la vida confiando en la presencia prometida de Dios («Jehová tu Dios estará contigo»).\n"
        "• Confesar y erradicar el pecado secreto («el anatema escondido») antes de que debilite nuestra vida familiar y espiritual.\n"
        "• Renovar públicamente el compromiso del hogar: «Yo y mi casa serviremos a Jehová» (Jos 24:15)."
    ),
    (
        7, "Jue", "OT", "Libros Históricos", 3,
        "Israel durante la transición hacia la monarquía davídica, mostrando la urgente necesidad de un rey piadoso que gobernara bajo la Ley de Dios.",
        "c. 1050–1000 a.C. (cubre c. 320–350 años entre Josué y Samuel)",
        "Al morir Josué y los ancianos que conocieron las obras de Yahvé, se levantó una generación que no conocía a Dios ni completó la expulsión de la idolatría cananea. Sin un gobierno central, las doce tribus operaban como una confederación frágil, asediada sucesivamente por mesopotámicos, moabitas, cananeos, madianitas, amonitas y filisteos.\n\n"
        "Estructura panorámica: Raíz de la apostasía (caps. 1:1–3:6), los ciclos de los doce jueces libertadores —destacando Otoniel, Aod, Débora y Barac, Gedeón, Jefté y Sansón— (caps. 3:7–16:31) y dos sombríos apéndices de degradación religiosa y moral que ilustran el caos sin rey (caps. 17–21).",
        "1. El ciclo trágico de la apostasía: Rebelión → Opresión extranjera → Clamor en angustia → Liberación mediante un juez → Paz temporal y nueva recaída.\n"
        "2. Peligro del relativismo moral: El estribillo final («Cada uno hacía lo que bien le parecía», 21:25) expone la ruina de rechazar la autoridad divina.\n"
        "3. El poder de Dios en la debilidad humana: Dios vence con los 300 de Gedeón, una mujer profetisa (Débora) y líderes imperfectos revestidos por su Espíritu.\n"
        "4. Misericordia inagotable de Yahvé: Aunque Israel falla repetidamente, Dios «fue movido a misericordia por sus gemidos» (Jue 2:18).\n"
        "✝ Cristo en el libro: El Ángel de Jehová que anuncia liberación y el verdadero Rey-Libertador perfecto que vence definitivamente a los enemigos del alma.",
        "Jueces 21:25",
        "• Pasar activamente la antorcha de la fe a las nuevas generaciones para que no surja una generación que desconozca a Dios.\n"
        "• Rechazar el relativismo cultural y someter cada decisión moral al señorío real de Cristo.\n"
        "• Confiar en que Dios no necesita multitudes ni autosuficiencia humana, sino obediencia humilde como los 300 de Gedeón.\n"
        "• Clamar con arrepentimiento auténtico al Señor, no solo buscando alivio de las consecuencias sino transformación de corazón."
    ),
    (
        8, "Rt", "OT", "Libros Históricos", 3,
        "El pueblo de Israel en los inicios del reinado de David, revelando las raíces providenciales de su linaje y la inclusión de los gentiles en la gracia.",
        "c. 1010–1000 a.C. (ambientado en la época de los Jueces, c. 1150 a.C.)",
        "Contrastando como un diamante luminoso sobre el fondo oscuro de Jueces, Rut relata la historia íntima de una familia de Belén («casa de pan») empujada a Moab por una hambruna. Tras la muerte de Elimelec y sus dos hijos, la viuda Noemí regresa amargada y empobrecida acompañada de su nuera moabita Rut, quien abandona a sus dioses paganos para refugiarse bajo las alas del Dios de Israel.\n\n"
        "Estructura panorámica: Cuatro actos narrativos de perfección literaria: Decisión de lealtad en Moab (cap. 1), providencia en los campos de espigas de Booz (cap. 2), petición de redención en la era (cap. 3) y rescate legal a la puerta de Belén y genealogía davídica (cap. 4).",
        "1. La lealtad del amor pactual (jésed / חֶסֶד): Bondad fiel y sacrificial encarnada en Rut hacia Noemí y en Booz hacia ambas viudas.\n"
        "2. La providencia silenciosa en lo cotidiano: Sin milagros espectaculares, Dios dirige un encuentro «casual» en el campo de cebada para edificar la dinastía mesiánica.\n"
        "3. La institución del Pariente Redentor (Goél / גֹּאֵל): El familiar cercano con derecho, capacidad económica y voluntad amorosa para rescatar la herencia y el nombre del caído.\n"
        "4. Alcance universal de la gracia: Una extranjera moabita excluida por origen se convierte en bisabuela del rey David y antepasada del Mesías (Mt 1:5).\n"
        "✝ Cristo en el libro: Nuestro Goél (Pariente Redentor) divino-humano que asumió nuestra carne, pagó el precio completo de nuestra deuda y nos tomó como su Esposa.",
        "Rut 1:16",
        "• Confiar en que aun en épocas de crisis moral o pérdidas personales, Dios teje silenciosamente propósitos redentores.\n"
        "• Practicar el jésed (amor fiel y generoso) cuidando a viudas, ancianos, extranjeros y familiares vulnerables.\n"
        "• Mostrar integridad, laboriosidad y respeto en el trabajo y en las relaciones afectivas al ejemplo de Rut y Booz.\n"
        "• Descansar en Cristo, nuestro Pariente Redentor que no descansó hasta concluir la obra de nuestra salvación."
    ),
    (
        9, "1S", "OT", "Libros Históricos", 3,
        "La nación de Israel en el paso histórico de los jueces hacia la monarquía teocrática, aprendiendo los criterios divinos de liderazgo.",
        "c. 930 a.C. (basado en crónicas de Samuel, Natán y Gad; cf. 1 Cr 29:29)",
        "Al abrir el libro, Israel sufre el desorden moral de los hijos de Elí en Silo, la pérdida temporal del Arca y el constante hostigamiento militar de los filisteos, poseedores del monopolio del hierro. Impaciente por parecerse a las naciones vecinas, Israel exige un rey humano. Dios concede a Saúl —imponente por fuera pero débil en obediencia— y prepara en secreto al joven pastor David.\n\n"
        "Estructura panorámica: Ministerio profético de Samuel (caps. 1–7), ascenso y fracaso espiritual de Saúl (caps. 8–15) y unción, victoria sobre Goliat, persecución injusta y forja del carácter de David hasta la muerte de Saúl en Gilboa (caps. 16–31).",
        "1. Dios mira el corazón y no la apariencia externa: Criterio fundamental revelado en la elección de David (1 S 16:7).\n"
        "2. Obediencia superior al ritualismo: «Ciertamente el obedecer es mejor que los sacrificios» (1 S 15:22), veredicto contra la religiosidad conveniente de Saúl.\n"
        "3. Soberanía de Dios en la oración y la batalla: Desde el cántico profético de Ana (cap. 2) hasta el triunfo de David sobre Goliat, «de Jehová es la batalla» (17:47).\n"
        "4. Lealtad y espera en los tiempos de Dios: La amistad pactual de Jonatán y la negativa de David a tomar el trono mediante venganza.\n"
        "✝ Cristo en el libro: El «Ungido» (Mashíaj / Mesías, mencionado por primera vez en 2:10), el Rey Pastor nacido en Belén que vence al gigante del pecado y la muerte.",
        "1 Samuel 16:7",
        "• Cultivar un corazón íntegro y dócil ante Dios por encima de la reputación o las apariencias externas.\n"
        "• Obedecer a Dios de manera completa e inmediata, sin disfrazar la desobediencia parcial con excusas religiosas.\n"
        "• Enfrentar los desafíos intimidantes confiando en el nombre y poder de Dios, no en armaduras prestadas.\n"
        "• Esperar con paciencia y sin rencor los tiempos soberanos de Dios cuando suframos injusticias."
    ),
    (
        10, "2S", "OT", "Libros Históricos", 3,
        "El reino unido de Israel y las generaciones posteriores que edificaban su esperanza mesiánica en el Pacto Davídico.",
        "c. 930 a.C. (compilado sobre registros proféticos de Natán y Gad)",
        "Originalmente unido a 1 Samuel como un solo rollo hebreo, 2 Samuel cubre los cuarenta años del reinado de David (c. 1010–970 a.C.). Describe la consolidación de Israel como potencia regional desde el Nilo hasta el Éufrates, la conquista de Jerusalén como capital sagrada y el traslado del Arca a Sión, pero con absoluta honestidad biográfica expone también la caída moral de David y sus devastadoras consecuencias domésticas.\n\n"
        "Estructura panorámica: Triunfos de David y consolidación del reino (caps. 1–10, coronados por el Pacto Davídico en el cap. 7), el pecado con Betsabé y Urías (caps. 11–12), disciplina familiar y rebelión de Absalón (caps. 13–20) y apéndices sobre las últimas palabras y valientes de David (caps. 21–24).",
        "1. El Pacto Davídico eterno (2 S 7): Dios promete a David una casa, un trono y un reino afirmados para siempre —eje central de la esperanza mesiánica.\n"
        "2. Gracia inmerecida hacia los desvalidos: La bondad pactual de David hacia Mefi-boset, lisiado de ambos pies, retrata la adopción por gracia (cap. 9).\n"
        "3. Seriedad inexorable del pecado: Aunque Dios perdona instantáneamente el arrepentimiento de David (12:13), la espada y el dolor golpearon su familia.\n"
        "4. Adoración sacrificial genuina: «No ofreceré a Jehová mi Dios holocaustos que no me cuesten nada» (2 S 24:24).\n"
        "✝ Cristo en el libro: El Hijo de David cuyo trono es eterno (Lucas 1:32-33), el Rey justo que gobierna en temor de Dios (23:3-4) y el Redentor que intercede por su pueblo.",
        "2 Samuel 7:16",
        "• Mantener guardia espiritual constante en momentos de éxito y comodidad, evitando el ocio que abre puerta a la tentación.\n"
        "• Responder a la confrontación bíblica (como David ante Natán) con confesión inmediata y humilde, sin encubrimiento.\n"
        "• Practicar la misericordia generosa hacia quienes no pueden devolvernos nada, recordando cómo Cristo nos sentó a su mesa.\n"
        "• Ofrecer a Dios un servicio y una adoración que impliquen entrega real y costo personal."
    ),
    (
        11, "1R", "OT", "Libros Históricos", 10,
        "El pueblo de Judá y los exiliados en Babilonia, mostrando que la historia de los reyes es evaluada por su fidelidad al Pacto y al Templo.",
        "c. 560–550 a.C. (tradición histórica vinculada a Jeremías sobre anales reales)",
        "Abarca cerca de 120 años de historia trascendental (c. 970–853 a.C.): desde el apogeo dorado de Salomón, la construcción del Templo y el comercio internacional con Fenicia y Sabá, hasta la trágica ruptura del reino en 931 a.C. bajo Roboam y Jeroboam en dos estados rivales —Israel en el norte (10 tribus) y Judá en el sur (2 tribus)— y el auge del culto pagano a Baal promovido por Acab y Jezabel.\n\n"
        "Estructura panorámica: Reino unido y esplendor de Salomón (caps. 1–11), división del reino y primeros monarcas de Israel y Judá (caps. 12–16) y el Ministerio profético de fuego de Elías frente a la casa de Acab (caps. 17–22).",
        "1. Corazón íntegro vs. corazón dividido: La gloria de Salomón se erosionó cuando permitió alianzas matrimoniales que introdujeron ídolos (1 R 11).\n"
        "2. Centralidad del Templo y la oración: La majestuosa oración dedicatoria de Salomón proclama que ningún templo contiene al Dios infinito, pero Él escucha al pecador arrepentido (1 R 8).\n"
        "3. Supremacía exclusiva de Yahvé: El desafío de Elías en el monte Carmelo («¿Hasta cuándo claudicaréis entre dos pensamientos?», 18:21) expone la impotencia de Baal.\n"
        "4. La voz apacible de Dios en el desánimo: En Horeb, Dios restaura al profeta agotado no con terremoto ni fuego, sino con un silbo apacible y la promesa de 7.000 fieles (1 R 19).\n"
        "✝ Cristo en el libro: Mayor que Salomón en sabiduría y realeza (Mt 12:42), verdadero Templo de Dios y Profeta poderoso en palabra y obra.",
        "1 Reyes 18:21",
        "• Proteger la lealtad indivisa del corazón, evitando concesiones graduales que enfríen nuestra devoción a Dios.\n"
        "• Decidirnos sin vacilación por el Señor frente a las presiones idolátricas o sincretistas de nuestra época.\n"
        "• Recordar en épocas de soledad y agotamiento que Dios cuida físicamente de sus siervos y preserva siempre un remanente fiel.\n"
        "• Medir el verdadero éxito de cualquier liderazgo por su obediencia a la Palabra y no por su prestigio político o económico."
    ),
    (
        12, "2R", "OT", "Libros Históricos", 10,
        "Los desterrados judíos en Babilonia, explicando teológicamente las causas de la caída de Samaria (722 a.C.) y de Jerusalén (586 a.C.).",
        "c. 560–550 a.C. (concluye con la liberación de Joaquín en Babilonia, 561 a.C.)",
        "Cubre casi tres siglos (c. 853–561 a.C.) de profunda crisis geopolítica marcada por el ascenso sucesivo de los imperios Arameo, Asirio y Neobabilónico. Ninguno de los diecinueve reyes del Reino del Norte siguió fielmente a Dios, culminando en la deportación asiria de Samaria (722 a.C.). En Judá brillaron reformas valientes como las de Ezequías y Josías, pero la apostasía acumulada desde Manasés desembocó en la destrucción del Templo por Nabucodonosor (586 a.C.).\n\n"
        "Estructura panorámica: Ministerio milagroso y compasivo de Eliseo (caps. 1–13), declive final de Israel y caída de Samaria (caps. 14–17) y últimos años de Judá, reformas de Ezequías y Josías, y exilio babilónico (caps. 18–25).",
        "1. Justicia ineludible tras la larga paciencia divina: Dios envió incansablemente profetas durante siglos antes de ejecutar las sanciones del pacto (2 R 17:13-15).\n"
        "2. Gracia sanadora que traspasa fronteras: Mediante Eliseo, Dios provee a viudas, resucita al hijo de la sunamita y sana al general sirio Naamán (2 R 4–5).\n"
        "3. El poder transformador de redescubrir la Escritura: El hallazgo del libro de la Ley bajo el rey Josías desencadena el mayor avivamiento de Judá (2 R 22–23).\n"
        "4. La lámpara encendida de David: El cierre del libro (la liberación de Joaquín en Babilonia, 25:27-30) preserva una chispa de esperanza en la promesa davídica.\n"
        "✝ Cristo en el libro: El Profeta misericordioso prefigurado por Eliseo (multiplicando panes y sanando leprosos) y el Heredero preservado del trono de David.",
        "2 Reyes 17:13-14",
        "• Responder prontamente a la voz de la Escritura sin endurecer el corazón ante las advertencias repetidas de Dios.\n"
        "• Orar con fe como Ezequías, extendiendo nuestras crisis y amenazas directamente delante del Señor (2 R 19:14).\n"
        "• Abrir los ojos espirituales en medio del temor para ver que «más son los que están con nosotros que los que están con ellos» (6:16).\n"
        "• Volver siempre a las Escrituras como motor de toda reforma personal, familiar y eclesial genuina."
    ),
    (
        13, "1Cr", "OT", "Libros Históricos", 25,
        "La comunidad judía retornada del exilio babilónico, necesitada de reconstruir su identidad espiritual, su adoración y su esperanza en las promesas.",
        "c. 450–400 a.C. (tradición judía unánime atribuida al escriba Esdras)",
        "Los repatriados en Judea eran una provincia diminuta bajo dominio persa, sin rey en el trono ni el esplendor del pasado. Esdras relee toda la historia sagrada desde una perspectiva sacerdotal y alentadora: comienza desde Adán para recordarles que siguen siendo herederos del mismo pacto divino, y centra su mirada en el reinado de David como arquitecto litúrgico del culto verdadero.\n\n"
        "Estructura panorámica: Genealogías sagradas desde Adán hasta el retorno exílico destacando a Judá, David y Leví (caps. 1–9), breve cierre de Saúl (cap. 10) y reinado de David enfocado en el Arca, el Pacto Davídico, la organización de los coros levíticos y la preparación del Templo (caps. 11–29).",
        "1. Continuidad soberana del plan de Dios: Las genealogías demuestran que Dios nunca pierde el hilo de sus promesas a través de los siglos.\n"
        "2. Centralidad absoluta de la adoración: El traslado del Arca, la organización de 24 turnos de sacerdotes y cantores, y la alabanza continua ocupan el corazón del libro.\n"
        "3. Generosidad gozosa para la casa de Dios: «Todo es tuyo, y de lo recibido de tu mano te damos» (1 Cr 29:14).\n"
        "4. Búsqueda íntegra de Dios: «Si tú le buscares, lo hallarás; mas si lo dejares, él te desechará para siempre» (1 Cr 28:9).\n"
        "✝ Cristo en el libro: El Hijo de David cuya línea real se traza ininterrumpidamente desde Adán y cuyo Reino es eterno (17:14).",
        "1 Crónicas 29:11-12",
        "• Reconocer que toda riqueza, habilidad y oportunidad que poseemos proviene de la mano generosa de Dios.\n"
        "• Servir al Señor con orden, excelencia y corazón alegre, valorando la adoración comunitaria.\n"
        "• Aprender a buscar a Dios «con corazón perfecto y ánimo voluntario» en cada etapa de la vida.\n"
        "• Recordar que nuestra historia personal forma parte del propósito eterno e ininterrumpido del Reino de Dios."
    ),
    (
        14, "2Cr", "OT", "Libros Históricos", 25,
        "El remanente post-exílico de Judá, instruido sobre las bendiciones de los avivamientos espirituales y la necesidad de fidelidad al Templo.",
        "c. 450–400 a.C.",
        "Originalmente un solo volumen junto con 1 Crónicas (el libro que cierra el canon hebreo), 2 Crónicas omite el reino apóstata del norte para concentrarse en la dinastía legítima de David en Jerusalén desde Salomón hasta el decreto liberador de Ciro en 538 a.C. Resalta cinco grandes momentos de avivamiento bajo Asa, Josafat, Joás, Ezequías y Josías.\n\n"
        "Estructura panorámica: Reinado de Salomón, edificación y dedicación gloriosa del Templo (caps. 1–9), historia de los reyes de Judá evaluados por su fidelidad al culto y respuesta ante las crisis (caps. 10–35) y caída de Jerusalén seguida inmediatamente del edicto de restauración de Ciro (cap. 36).",
        "1. La promesa de sanidad y avivamiento: «Si se humillare mi pueblo... y oraren, y buscaren mi rostro, y se convirtieren de sus malos caminos; entonces yo oiré desde los cielos» (2 Cr 7:14).\n"
        "2. La victoria mediante la oración y la alabanza: Josafat derrota una triple coalición enemiga poniendo cantores al frente del ejército (2 Cr 20).\n"
        "3. Los ojos atentos de Dios: «Los ojos de Jehová contemplan toda la tierra, para mostrar su poder a favor de los que tienen corazón perfecto para con él» (16:9).\n"
        "4. Esperanza soberana más allá del exilio: El libro cierra con el decreto de Ciro («Suba allá»), invitando al pueblo a reconstruir.\n"
        "✝ Cristo en el libro: El verdadero Templo donde habita la plenitud de Dios, el Rey pacífico que trae perdón y el Libertador mayor que Ciro.",
        "2 Crónicas 7:14",
        "• Humillarnos en oración ferviente y arrepentimiento real cuando nuestra vida o comunidad necesite renovación espiritual.\n"
        "• Enfrentar crisis abrumadoras con la oración de Josafat: «No sabemos qué hacer, y a ti volvemos nuestros ojos» (20:12).\n"
        "• Mantenernos vigilantes contra el orgullo que sedujo a reyes exitosos como Uzías cuando se sintieron autosuficientes.\n"
        "• Valorar la misericordia paciente de Dios y responder a su llamado con obediencia diligente."
    ),
    (
        15, "Esd", "OT", "Libros Históricos", 25,
        "Los judíos retornados de Babilonia y las generaciones posteriores, recordándoles cómo Dios cumplió los setenta años profetizados por Jeremías.",
        "c. 440 a.C. (abarca c. 538–457 a.C.)",
        "Cumpliendo las profecías de Isaías (44:28) y Jeremías (29:10), el emperador persa Ciro el Grande emite en 538 a.C. el célebre edicto que permite a los judíos regresar a Jerusalén y reconstruir el Templo. El libro narra dos grandes expediciones separadas por casi ochenta años: la primera bajo Zorobabel y el sumo sacerdote Jesúa (reconstrucción física del altar y del Templo) y la segunda bajo Esdras (reconstrucción espiritual del pueblo mediante la Ley).\n\n"
        "Estructura panorámica: Primer retorno y reconstrucción del Segundo Templo pese a la oposición samaritana (caps. 1–6, con secciones en arameo imperial) y segundo retorno liderado por Esdras con reforma moral y oración penitencial (caps. 7–10).",
        "1. Soberanía de Dios sobre los imperios: Yahvé «despertó el espíritu» de Ciro, Darío y Artajerjes para financiar y proteger la obra de su casa.\n"
        "2. Perseverancia ante la oposición: Aunque cartas calumniosas paralizaron el Templo por dieciséis años, la predicación de Hageo y Zacarías reactivó la edificación hasta su gozosa dedicación.\n"
        "3. Consagración integral a la Escritura: El modelo de Esdras —estudiar, practicar y enseñar la Ley de Dios (Esd 7:10).\n"
        "4. Pureza comunitaria y confesión sincera: Esdras se identifica con los pecados del pueblo en humilde arrepentimiento para preservar la identidad del pacto.\n"
        "✝ Cristo en el libro: El fiel Cumplidor de las promesas que edifica su Iglesia (el Templo vivo) sobre la roca firme frente a toda oposición.",
        "Esdras 7:10",
        "• Seguir el orden exacto de Esdras 7:10: estudiar con rigor, vivir con coherencia y solo entonces enseñar a otros.\n"
        "• Confiar en que la mano buena de Dios gobierna incluso a gobernantes seculares para cumplir sus propósitos.\n"
        "• Perseverar en la edificación espiritual sin desanimarnos ante críticas, trabas o comienzos humildes.\n"
        "• Cultivar una conciencia tierna que confiese el pecado con prontitud para restaurar la comunión con Dios."
    ),
    (
        16, "Neh", "OT", "Libros Históricos", 26,
        "Los habitantes de Jerusalén y las aldeas de Judá, así como todo líder y creyente llamado a edificar la obra de Dios en medio de adversidad.",
        "c. 430–425 a.C. (cubre c. 445–432 a.C.)",
        "Aproximadamente trece años después de la llegada de Esdras, el Templo estaba en pie pero las murallas de Jerusalén seguían en ruinas, dejando a la ciudad vulnerable al escarnio y ataques de gobernadores vecinos (Sanbalat de Samaria, Tobías de Amón y Gesem el árabe). Nehemías, copero real en Susa, obtiene permiso de Artajerjes I y lidera en primera persona una gesta ejemplar de reconstrucción cívica y avivamiento espiritual.\n\n"
        "Estructura panorámica: Oración, viaje y reconstrucción de los muros en 52 días venciendo oposición externa e interna (caps. 1–7), gran avivamiento de la lectura expositiva de la Ley y renovación del pacto junto a Esdras (caps. 8–10) y repoblación, dedicación alegre de las murallas y reformas finales (caps. 11–13).",
        "1. Liderazgo forjado en la oración constante: El libro comienza y termina en oración, entretejido con plegarias breves en cada decisión crítica.\n"
        "2. Trabajo unido y vigilancia espiritual: Familias, sacerdotes, orfebres y mujeres reconstruyen codo a codo con la herramienta en una mano y la espada en la otra (cap. 4).\n"
        "3. Integridad ética y justicia social: Nehemías renuncia a privilegios de gobernador y erradica la explotación de los hermanos empobrecidos (cap. 5).\n"
        "4. Avivamiento centrado en la Palabra comprendida: Al entender la Escritura explicada claramente, el llanto se torna en fortaleza: «El gozo de Jehová es vuestra fuerza» (8:10).\n"
        "✝ Cristo en el libro: El Restaurador compasivo que llora por Jerusalén, edifica los muros de su pueblo y renueva nuestro pacto por el Espíritu.",
        "Nehemías 8:10",
        "• Comenzar todo proyecto y enfrentar toda crisis arrodillados en oración antes de trazar planes humanos.\n"
        "• Mantener enfoque inquebrantable frente a distracciones y críticas: «Yo hago una gran obra, y no puedo ir» (6:3).\n"
        "• Servir con transparencia financiera y solidaridad hacia los necesitados dentro y fuera de la congregación.\n"
        "• Renovar diariamente nuestras fuerzas en el gozo que nace de comprender y obedecer la Palabra de Dios."
    ),
    (
        17, "Est", "OT", "Libros Históricos", 27,
        "Los judíos de la diáspora dispersos por las 127 provincias del Imperio Persa y los creyentes de todas las eras enfrentando hostilidad cultural.",
        "c. 465–424 a.C. (acontecimientos situados entre 483 y 473 a.C.)",
        "Ambientado en la lujosa capital invernal de Susa durante el reinado del emperador persa Asuero (Jerjes I), Ester relata una crisis existencial que amenazó con extinguir al pueblo judío entero. Aunque —junto con Cantares— no menciona explícitamente el nombre de Dios, su providencia soberana gobierna cada detalle detrás del telón: la destitución de Vasti, el ascenso de la huérfana judía Ester, el descubrimiento de un complot por Mardoqueo y una noche oportuna de insomnio real.\n\n"
        "Estructura panorámica: Coronación de Ester y lealtad de Mardoqueo (caps. 1–2), ascenso de Amán y decreto genocida (cap. 3), ayuno, valentía de Ester y los dos banquetes decisivos (caps. 4–7) y revocación providencial, victoria y fiesta del Purim (caps. 8–10).",
        "1. La mano invisible de la providencia divina: Dios gobierna reyes, suertes (pur) y coincidencias silenciosas para proteger a su pueblo del pacto.\n"
        "2. Propósito vocacional y valentía sacrificial: «¿Y quién sabe si para esta hora has llegado al reino?» y «Si perezco, que perezca» (Est 4:14, 16).\n"
        "3. Ironía justa de Dios sobre la soberbia: El perverso Amán se ve obligado a honrar a Mardoqueo y termina colgado en su propia horca de cincuenta codos.\n"
        "4. Memoria gozosa de la salvación: La fiesta de Purim consagra el recuerdo del día en que la tristeza se volvió en alegría y fiesta.\n"
        "✝ Cristo en el libro: Nuestro Intercesor real que entra sin temor ante el Trono del Rey supremo y arriesga —y entrega— su propia vida para revocar la sentencia de muerte contra su pueblo.",
        "Ester 4:14",
        "• Confiar firmemente en el gobierno providencial de Dios aun cuando no percibamos señales visibles ni oigamos respuestas inmediatas.\n"
        "• Asumir con valentía y oración el lugar de influencia en el que Dios nos ha puesto para defender la justicia y el bien.\n"
        "• Recordar que el orgullo y el rencor (como el de Amán) terminan destruyendo a quien los alimenta.\n"
        "• Celebrar con gratitud y generosidad hacia los pobres las liberaciones que Dios obra en nuestra historia."
    ),

    # --- POÉTICOS Y SAPIENCIALES (18-22) ---
    (
        18, "Job", "OT", "Poéticos y Sapienciales", 1,
        "Todo ser humano —justo o sufriente— que lucha con el misterio del dolor inocente y busca conocer el carácter soberano de Dios.",
        "Época Patriarcal (c. 2000–1800 a.C.; registro tradicional atribuido a Moisés)",
        "Ubicado en la tierra de Uz, al oriente del Jordán, en un entorno social patriarcal donde el padre oficia sacrificios familiares y la riqueza se mide en rebaños. Job, un hombre perfecto, recto y temeroso de Dios, pierde en un solo día sus diez hijos, toda su hacienda y luego su salud, ignorando el diálogo celestial en el que Satanás cuestionó si la piedad humana es meramente interesada.\n\n"
        "Estructura panorámica: Prólogo en prosa —la prueba cósmica— (caps. 1–2), tres ciclos de debates poéticos con Elifaz, Bildad y Zofar sobre la teología de la retribución (caps. 3–31), intervención del joven Eliú (caps. 32–37), los discursos majestuosos de Dios desde el torbellino (caps. 38–41) y epílogo de arrepentimiento y restauración doble (cap. 42).",
        "1. La adoración desinteresada: Job demuestra que el creyente ama a Dios por quien Él es y no solo por sus dádivas («Jehová dio, y Jehová quitó; sea el nombre de Jehová bendito», 1:21).\n"
        "2. Refutación de la retribución simplista: No todo sufrimiento es castigo por un pecado secreto; los amigos de Job aplicaron verdades parciales sin compasión ni discernimiento.\n"
        "3. Soberanía y sabiduría inescrutable de Dios: Ante las maravillas de la creación, Dios no da una explicación técnica del mal, sino que se revela a sí mismo («De oídas te había oído; mas ahora mis ojos te ven», 42:5).\n"
        "4. Esperanza firme de resurrección y vindicación: «Yo sé que mi Redentor vive, y al fin se levantará sobre el polvo» (19:25).\n"
        "✝ Cristo en el libro: El Árbitro mediador que pone su mano sobre Dios y el hombre (9:33), el Testigo celestial (16:19) y el Redentor vivo (Goél, 19:25) que sufrió inocente por nosotros.",
        "Job 19:25",
        "• Adorar a Dios con fidelidad tanto en la abundancia como en el valle de la pérdida y la enfermedad.\n"
        "• Acompañar a los que sufren con presencia compasiva y humildad, absteniéndonos de sermones acusadores simplistas.\n"
        "• Llevar nuestras preguntas, lágrimas y quejas directamente a Dios con sinceridad, sin soltar la mano de la fe.\n"
        "• Aferrarnos a la certeza de que nuestro Redentor vive y que el sufrimiento presente no tiene la última palabra."
    ),
    (
        19, "Sal", "OT", "Poéticos y Sapienciales", 4,
        "La congregación de Israel en la liturgia del Templo, los peregrinos camino a Sión y cada creyente en su vida devocional íntima.",
        "c. 1410–430 a.C. (compilación desde Moisés y David hasta la época post-exílica)",
        "Conocido en hebreo como Tehillím («Alabanzas»), el Salterio es el himnario inspirado y la «anatomía de todas las partes del alma» (Calvino). Abarca diez siglos de experiencia espiritual —73 salmos de David, 12 de Asaf, 11 de los Hijos de Coré, 2 de Salomón, 1 de Moisés (Sal 90), 1 de Hemán, 1 de Etán y salmos anónimos— organizados a semejanza del Pentateuco en cinco libros que culminan cada uno en una doxología.\n\n"
        "Estructura panorámica: Cinco libros (1–41, 42–72, 73–89, 90–106 y 107–150) que reúnen himnos de alabanza, lamentos individuales y comunitarios, salmos reales y mesiánicos, cantos de gratitud, salmos sapienciales y los Cánticos Graduales de peregrinación (120–134).",
        "1. Adoración integral al Dios vivo: Exaltación de su creación (Sal 8, 19), su santidad, su justicia, su omnipresencia (Sal 139) y su misericordia eterna (Sal 136).\n"
        "2. Honestidad total en la oración: El creyente puede derramar angustia, depresión, soledad y persecución ante Dios y hallar consuelo renovado.\n"
        "3. Deleite supremo en la Palabra de Dios: Desde el árbol plantado junto a corrientes de aguas (Sal 1) hasta el monumento acróstico del Salmo 119.\n"
        "4. Arrepentimiento y restauración: El perdón pleno ofrecido al corazón contrito y humillado (Sal 32 y 51).\n"
        "✝ Cristo en el libro: El libro del AT más citado en el NT: el Hijo entronizado (Sal 2), el Santo que no vio corrupción (Sal 16), el Crucificado de manos y pies horadados (Sal 22), el Buen Pastor (Sal 23) y el Rey-Sacerdote eterno según Melquisedec (Sal 110).",
        "Salmos 23:1",
        "• Utilizar los Salmos como escuela diaria de oración para aprender a alabar, confesar, agradecer e interceder con sinceridad.\n"
        "• Descansar en el cuidado cercano de Jesús, el Buen Pastor que nos guía aun en valle de sombra de muerte.\n"
        "• Meditar cada día en la Palabra de Dios como lámpara a nuestros pies y lumbrera en nuestro camino (Sal 119:105).\n"
        "• Transformar la ansiedad en adoración recordando las obras fieles de Dios en nuestra historia."
    ),
    (
        20, "Pr", "OT", "Poéticos y Sapienciales", 5,
        "Los jóvenes en formación, padres de familia, gobernantes y todo lector que busca destreza moral y práctica para vivir delante de Dios.",
        "c. 970–700 a.C. (compilación principal de Salomón, completada por escribas de Ezequías, Agur y Lemuel)",
        "En el Cercano Oriente antiguo existía una rica tradición de literatura sapiencial cortesana; Proverbios eleva ese género anclando toda verdadera inteligencia en una relación reverente con el Dios del pacto (Yahvé). La palabra hebrea jokmáh («sabiduría») no denota mera erudición abstracta, sino la habilidad práctica de vivir bien cada esfera de la realidad conforme al orden diseñado por el Creador.\n\n"
        "Estructura panorámica: Discursos paternos y elogio de la Sabiduría personificada (caps. 1–9), colección principal de proverbios salomónicos contrastivos (caps. 10–22:16), dichos de los sabios (22:17–24:34), proverbios de Salomón copiados por varones de Ezequías (caps. 25–29) y apéndices de Agur y Lemuel culminando en la mujer virtuosa (caps. 30–31).",
        "1. El fundamento de todo conocimiento: «El principio de la sabiduría es el temor de Jehová» (Pr 1:7; 9:10).\n"
        "2. Contraste vital entre dos caminos: El sabio (humilde, enseñable, diligente, pacificador) frente al necio (arrogante, impulsivo, perezoso, contencioso).\n"
        "3. Sabiduría aplicada a la vida diaria: Dominio de la lengua («la muerte y la vida están en poder de la lengua», 18:21), finanzas honestas, amistad leal, pureza sexual y crianza sabia.\n"
        "4. Confianza total en la dirección divina: «Fíate de Jehová de todo tu corazón, y no te apoyes en tu propia prudencia» (Pr 3:5-6).\n"
        "✝ Cristo en el libro: La Sabiduría eterna de Dios presente desde antes de la fundación del mundo (Pr 8:22-31), hecha para nosotros sabiduría, justificación y redención (1 Co 1:24, 30).",
        "Proverbios 3:5-6",
        "• Comenzar cada decisión buscando la dirección de Dios en humildad, renunciando a la autosuficiencia.\n"
        "• Vigilar nuestras palabras en casa, trabajo y redes sociales para que sean fuente de vida y mansedumbre.\n"
        "• Practicar diligencia, honestidad y generosidad en la administración del trabajo y los recursos económicos.\n"
        "• Elegir amistades sabias y recibir con gratitud la corrección constructiva como medicina para el alma."
    ),
    (
        21, "Ec", "OT", "Poéticos y Sapienciales", 5,
        "El buscador honesto y reflexivo que cuestiona el sentido último del trabajo, el placer, el tiempo y la mortalidad humana.",
        "c. 935 a.C. (redactado por Salomón, «el Predicador / Qohélet», en el ocaso de su vida)",
        "Adoptando el título de Qohélet («el que convoca la asamblea / Predicador»), Salomón realiza el experimento filosófico más audaz de la literatura antigua: examina la vida «debajo del sol» —es decir, desde una perspectiva meramente terrenal y secular— tras haber probado al máximo la erudición intelectual, el hedonismo, las construcciones monumentales, la fama y las riquezas ilimitadas, concluyendo que todo ello es hébel («vapor/neblina fugaz»).\n\n"
        "Estructura panorámica: Tesis de la fugacidad de la existencia terrenal (1:1-11), diario experimental buscando significado en sabiduría, placer, trabajo y poder (1:12–6:12), consejos prácticos para navegar un mundo incierto e injusto (7:1–11:8) y exhortación magistral a recordar al Creador en la juventud (11:9–12:14).",
        "1. La insuficiencia de todo lo creado: Ningún logro terrenal puede llenar la eternidad que Dios ha puesto en el corazón humano (Ec 3:11).\n"
        "2. La soberanía de Dios sobre los tiempos: «Todo tiene su tiempo, y todo lo que se quiere debajo del cielo tiene su hora» (Ec 3:1).\n"
        "3. Disfrute agradecido de los dones sencillos: Comer, trabajar con empeño y amar a la familia son regalos de Dios cuando se reciben con fe (Ec 2:24; 9:7-9).\n"
        "4. La certeza del juicio final y el deber supremo: «Teme a Dios, y guarda sus mandamientos; porque esto es el todo del hombre» (Ec 12:13).\n"
        "✝ Cristo en el libro: El único Pastor (12:11) que vence la vanidad y la muerte, otorgando vida eterna y significado imperecedero a nuestro trabajo (1 Co 15:58).",
        "Eclesiastés 12:13",
        "• No buscar nuestra identidad ni felicidad última en logros materiales, popularidad o placeres efímeros.\n"
        "• Acordarnos de nuestro Creador desde hoy, invirtiendo juventud, tiempo y energías en lo que perdura.\n"
        "• Agradecer y disfrutar con sencillez las bendiciones diarias del pan, el trabajo honesto y los seres amados.\n"
        "• Vivir con integridad y temor reverente sabiendo que toda obra —aun la oculta— comparecerá ante Dios."
    ),
    (
        22, "Cnt", "OT", "Poéticos y Sapienciales", 5,
        "Esposos, jóvenes que guardan su pureza y la Iglesia entera que contempla la belleza del amor diseñado por el Creador.",
        "c. 965 a.C. (compuesto por Salomón en su juventud, el «Cantar de los Cantares»)",
        "Su título superlativo hebreo Shir Hashirím («El Cantar más sublime») destaca entre los 1.005 cantos de Salomón (1 R 4:32). En un mundo antiguo —y moderno— oscilante entre el libertinaje pagano y el ascetismo que desprecia el cuerpo, este poema dramático celebra con refinamiento sensorial, metáforas pastoriles y profunda reverencia la bondad original del amor romántico y la intimidad exclusiva dentro del pacto matrimonial.\n\n"
        "Estructura panorámica: Cortejo y anhelo mutuo (1:1–3:5), cortejo nupcial y celebración de la boda (3:6–5:1), prueba pasajera de indiferencia, búsqueda y reconciliación apasionada (5:2–6:13) y madurez, delicia y canto inmortal al poder invencible del amor (7:1–8:14).",
        "1. Dignidad y santidad del amor conyugal: El deleite afectivo y físico entre esposo y esposa es creación buena y bendecida por Dios (Cnt 4–5).\n"
        "2. Pureza y paciencia en el noviazgo: El estribillo repetido tres veces («No despertéis ni hagáis velar al amor, hasta que quiera», 2:7; 3:5; 8:4) enseña a aguardar el tiempo legítimo.\n"
        "3. Exclusividad, cuidado y compromiso: «Yo soy de mi amado, y mi amado es mío» (6:3); vigilancia contra las «zorras pequeñas que echan a perder las viñas» (2:15).\n"
        "4. Fuerza indomable del amor verdadero: «Fuerte es como la muerte el amor... las muchas aguas no podrán apagar el amor» (8:6-7).\n"
        "✝ Cristo en el libro: El Esposo celestial cuyo amor apasionado, fiel y purificador por su Iglesia (Efesios 5:25-32) encuentra su reflejo más noble en el matrimonio santo.",
        "Cantares 8:7",
        "• Honrar el matrimonio como pacto sagrado y cultivar admiración verbal, ternura y lealtad hacia el cónyuge.\n"
        "• Guardar la pureza del corazón y del cuerpo antes del matrimonio, confiando en el tiempo perfecto de Dios.\n"
        "• Atender con humildad y pronto perdón las «pequeñas zorras» (descuidos, egoísmo o palabras ásperas) antes de que dañen el hogar.\n"
        "• Responder con amor ardiente y exclusividad espiritual al Esposo divino, Jesucristo."
    ),

    # --- PROFETAS MAYORES (23-27) ---
    (
        23, "Is", "OT", "Profetas Mayores", 9,
        "El reino de Judá en tiempos de crisis asiria, los futuros cautivos en Babilonia y el pueblo redimido de todas las naciones.",
        "c. 740–681 a.C. (ministerio bajo Uzías, Jotam, Acaz y Ezequías)",
        "Isaías ejerció su ministerio en una encrucijada geopolítica dramática: el Imperio Asirio destruyó al Reino del Norte (722 a.C.) y arrasó 46 ciudades fortificadas de Judá hasta sitiar Jerusalén (701 a.C.). Tentados por el pánico, los reyes buscaban alianzas con Egipto o Asiria en vez de confiar en el «Santo de Israel» (título usado 25 veces en Isaías). Más allá de Asiria, el profeta anuncia también el futuro exilio en Babilonia, la liberación por Ciro (nombrado 150 años antes) y la redención universal del Mesías.\n\n"
        "Estructura panorámica: Paralelo sorprendente a los 66 libros de la Biblia: Libro del Juicio (caps. 1–35: confrontación de Judá, oráculos a las naciones y apocalipsis de Isaías), interludio histórico de Ezequías y Senaquerib (caps. 36–39) y Libro de la Consolación (caps. 40–66: soberanía del Creador, los cuatro cánticos del Siervo Sufriente y la gloria eterna de los cielos nuevos).",
        "1. La santidad trascendente de Dios: La visión del trono («Santo, Santo, Santo», Is 6) transforma la conciencia de pecado en envío misionero.\n"
        "2. Juicio sobre la religiosidad vacía y la idolatría: Dios exige justicia y fe genuina, y ridiculiza la necedad de adorar ídolos tallados a mano (Is 44).\n"
        "3. Consuelo y soberanía creadora: El Dios eterno renueva las fuerzas del cansado que espera en Él como las águilas (Is 40:28-31).\n"
        "4. Redención sustitutiva del Siervo de Jehová: «Mas él herido fue por nuestras rebeliones, molido por nuestros pecados» (Is 53:5).\n"
        "✝ Cristo en el libro: Emanuel nacido de virgen (7:14), Príncipe de Paz (9:6), Vástago de Isaí ungido por el Espíritu (11:1-2; 61:1) y el Siervo Sufriente que justifica a muchos cargando su iniquidad (53:11).",
        "Isaías 53:5",
        "• Acudir a la cruz de Cristo con gratitud profunda sabiendo que por su llaga fuimos nosotros curados.\n"
        "• Poner nuestra confianza en el Dios Todopoderoso y no en seguridades políticas, financieras o humanas.\n"
        "• Responder al llamado de Dios con disponibilidad total: «Heme aquí, envíame a mí» (Is 6:8).\n"
        "• Renovar nuestro aliento en momentos de cansancio esperando confiadamente en las promesas infalibles del Señor."
    ),
    (
        24, "Jer", "OT", "Profetas Mayores", 10,
        "Los últimos cinco reyes de Judá, los sacerdotes, los habitantes de Jerusalén y los exiliados en Babilonia y Egipto.",
        "c. 627–580 a.C.",
        "Judá transitaba sus últimas cuatro décadas antes del colapso definitivo. Tras la muerte del piadoso Josías (609 a.C.), sus sucesores reinstauraron la idolatría, la injusticia y falsas alianzas con Egipto frente al imparable Imperio Babilónico de Nabucodonosor. Los falsos profetas adormecían a Jerusalén gritando «¡Paz, paz!» y confiando supersticiosamente en el Templo, mientras Jeremías —despreciado como traidor— lloraba anunciando la caída inevitable y setenta años de destierro.\n\n"
        "Estructura panorámica: Llamamiento de Jeremías (cap. 1), profecías de juicio sobre Judá y confesiones íntimas del profeta (caps. 2–29), el «Libro de la Consolación» y el Nuevo Pacto (caps. 30–33), relatos históricos del sitio y caída de Jerusalén (caps. 34–45) y oráculos contra nueve naciones culminando en Babilonia (caps. 46–52).",
        "1. El engaño radical del corazón humano: «Engañoso es el corazón más que todas las cosas, y perverso» (Jer 17:9); la reforma externa no basta sin conversión interior.\n"
        "2. Soberanía del Alfarero divino: Dios moldea las naciones y los corazones con justicia y misericordia cuando hay arrepentimiento (Jer 18).\n"
        "3. Fidelidad solitaria ante el rechazo: La Palabra de Dios arde «como un fuego encendido» en los huesos del siervo fiel pese a la persecución (20:9).\n"
        "4. La cumbre del Nuevo Pacto (Jer 31:31-34): Ley escrita en el corazón, conocimiento personal de Dios y perdón definitivo de pecados.\n"
        "✝ Cristo en el libro: «Jehová, justicia nuestra» (Yahvé Tsidqénu, 23:6), el Renuevo justo de David y el Mediador del Nuevo Pacto en su sangre.",
        "Jeremías 31:33",
        "• Dejar de buscar cisternas rotas (ídolos temporales) y beber diariamente de la Fuente de agua viva (Jer 2:13).\n"
        "• Permitir que Dios examine nuestro corazón y nos moldee humildemente como barro en manos del Alfarero.\n"
        "• Sostener convicciones bíblicas con mansedumbre y valentía aunque resulten impopulares.\n"
        "• Gloriarnos únicamente en conocer y entender al Señor, quien hace misericordia, juicio y justicia (Jer 9:23-24)."
    ),
    (
        25, "Lm", "OT", "Profetas Mayores", 10,
        "Los sobrevivientes del asedio de Jerusalén y los cautivos que lloraban la destrucción del Templo de Salomón.",
        "c. 586–585 a.C. (redactado inmediatamente tras la caída de Jerusalén)",
        "Compuesto ante las ruinas todavía humeantes de Sión, Lamentaciones —en hebreo Eikáh («¡Cómo!»)— recoge cinco poemas fúnebres de arquitectura acróstica asombrosa (los capítulos 1, 2 y 4 tienen 22 versos siguiendo las 22 letras del alfabeto hebreo; el capítulo 3 triplica la estructura en 66 versos; el capítulo 5 conserva 22 versos en forma de súplica comunitaria). El orden poético encauza el dolor extremo de la hambruna, la vergüenza y el exilio hacia la adoración y la esperanza.\n\n"
        "Estructura panorámica: Desolación de la ciudad viuda (cap. 1), ira justa de Dios sobre el pacto quebrantado (cap. 2), el corazón luminoso de esperanza en medio del quebranto personal (cap. 3), horror del asedio pasado (cap. 4) y oración comunitaria de restauración (cap. 5).",
        "1. El lenguaje sagrado del duelo: La fe bíblica no niega el dolor ni reprime las lágrimas, sino que las derrama honestamente delante de Dios.\n"
        "2. Justicia impecable de Dios: Jerusalén reconoce sin excusas que la calamidad fue consecuencia justa de su prolongada rebelión (1:18).\n"
        "3. Fidelidad renovada cada mañana: En el centro exacto del libro brilla la roca inamovible: «Por la misericordia de Jehová no hemos sido consumidos... nuevas son cada mañana; grande es tu fidelidad» (3:22-23).\n"
        "4. Esperanza en la soberanía eterna: «Mas tú, Jehová, permanecerás para siempre; tu trono de generación en generación» (5:19).\n"
        "✝ Cristo en el libro: El Varón de dolores que lloró sobre Jerusalén (Lc 19:41), cargó la aflicción de su pueblo y nos garantiza compasión inagotable.",
        "Lamentaciones 3:22-23",
        "• Aprender a llevar nuestras pérdidas y crisis más agudas directamente a Dios en lugar de caer en la amargura.\n"
        "• Predicarle verdades bíblicas a nuestra propia alma desanimada: «Esto recapacitaré en mi corazón, por lo tanto esperaré» (3:21).\n"
        "• Recibir cada nuevo día como una muestra fresca de la fidelidad y misericordia inagotables de Dios.\n"
        "• Orar con humildad por restauración espiritual: «Vuélvenos, oh Jehová, a ti, y nos volveremos» (5:21)."
    ),
    (
        26, "Ez", "OT", "Profetas Mayores", 11,
        "Los exiliados judíos asentados junto al canal Quebar en Babilonia y el resto de Israel necesitado de verdadera regeneración interior.",
        "c. 593–571 a.C.",
        "Deportado en 597 a.C. antes de la caída definitiva de Jerusalén, Ezequiel predicó a una comunidad cautiva que inicialmente se engañaba creyendo que el exilio sería breve y que el Templo era invulnerable. Mediante visiones majestuosas y dramatizaciones proféticas, demostró por qué la gloria de Yahvé (Shekináh) tuvo que abandonar un santuario contaminado de idolatría, y tras la caída de 586 a.C. volcó su ministerio a encender una esperanza gloriosa de resurrección y restauración.\n\n"
        "Estructura panorámica: Llamamiento del atalaya y visiones de la gloria (caps. 1–3), oráculos y señales de juicio sobre Jerusalén hasta la partida de la gloria (caps. 4–24), juicios contra siete naciones vecinas y Tiro/Egipto (caps. 25–32) y promesas de restauración —el Buen Pastor, corazón nuevo, huesos secos, Gog y el Templo glorioso— (caps. 33–48).",
        "1. La soberanía y gloria trascendente de Dios: La fórmula «Y sabrán que yo soy Jehová» resuena más de 65 veces como fin último de la historia.\n"
        "2. Responsabilidad personal y llamado al atalaya: Nadie muere por los pecados ajenos; Dios «no quiere la muerte del que muere, sino que se vuelva y viva» (Ez 18:32; 33:11).\n"
        "3. Regeneración por el Espíritu Santo: «Os daré corazón nuevo, y pondré espíritu nuevo dentro de vosotros; y quitaré de vuestra carne el corazón de piedra» (Ez 36:26).\n"
        "4. Presencia restaurada para siempre: El nombre final de la ciudad redimida es «Jehová-sama» —«Jehová está allí» (Ez 48:35).\n"
        "✝ Cristo en el libro: El Buen Pastor que busca a sus ovejas dispersas (cap. 34; Juan 10), el Dador del agua viva y del Espíritu (36:25-27; 47:1-12) y la presencia gloriosa de Dios con su pueblo.",
        "Ezequiel 36:26",
        "• Asumir responsabilidad personal delante de Dios sin escudarnos en errores familiares o culturales.\n"
        "• Cumplir fielmente nuestra vocación de «atalayas», compartiendo el mensaje de salvación con amor y claridad.\n"
        "• Clamar diariamente por la obra del Espíritu Santo que mantiene nuestro corazón blando, limpio y obediente.\n"
        "• Creer en el poder vivificador de Dios capaz de resucitar vidas y familias que parecen «huesos muy secos»."
    ),
    (
        27, "Dn", "OT", "Profetas Mayores", 12,
        "El pueblo judío exiliado bajo imperios paganos y la Iglesia de todos los siglos llamada a permanecer fiel hasta la consumación del Reino.",
        "c. 536–530 a.C. (abarca todo el exilio babilónico desde 605 hasta 536 a.C.)",
        "Daniel vivió la totalidad de los setenta años de cautiverio sirviendo como alto consejero imperial en Babilonia y Persia. Redactado en dos lenguas —hebreo (caps. 1 y 8–12, para el pueblo del pacto) y arameo (caps. 2–7, lengua diplomática internacional para testificar a las naciones)—, responde a la gran pregunta del exilio: ¿habían derrotado los dioses de Babilonia a Yahvé? Su respuesta rotunda es que «el Altísimo tiene el dominio en el reino de los hombres» (4:17).\n\n"
        "Estructura panorámica: Narrativas ejemplares de fidelidad en corte pagana (caps. 1–6: dieta real, estatua de los imperios, horno de fuego, humillación de Nabucodonosor, escritura en la pared y foso de los leones) y cuatro grandes visiones proféticas apocalípticas (caps. 7–12: cuatro bestias y el Hijo del Hombre, carnero y macho cabrío, las setenta semanas y el triunfo final).",
        "1. Soberanía absoluta del Dios Altísimo: Dios muda tiempos y edades, quita reyes y pone reyes, y su Reino jamás será destruido (Dn 2:21, 44).\n"
        "2. Integridad inquebrantable en cultura hostil: Daniel y sus tres amigos eligen el horno ardiente y el foso de leones antes que transigir en su adoración.\n"
        "3. Vida de oración disciplinada e intercesora: La oración constante tres veces al día (cap. 6) y la confesión penitencial por Israel basada en las Escrituras (cap. 9).\n"
        "4. Revelación escatológica precisa: Sucesión de imperios (Babilonia, Medo-Persia, Grecia y Roma), las 70 semanas hacia el Mesías y la resurrección eterna (12:2-3).\n"
        "✝ Cristo en el libro: La Piedra cortada no con mano que desmenuza los imperios (2:34), el Cuarto Varón en el horno de fuego (3:25), el Hijo del Hombre sobre las nubes (7:13-14) y el Mesías Príncipe cortado por los pecados (9:26).",
        "Daniel 2:44",
        "• Definir convicciones firmes de antemano («propuso en su corazón») para no dejarnos moldear por presiones contrarias a Dios.\n"
        "• Sostener una vida de oración constante y serena aun cuando enfrentemos hostilidad o incertidumbre laboral/social.\n"
        "• Confiar en que las crisis políticas mundiales jamás escapan al control soberano del Rey de reyes.\n"
        "• Vivir con sabiduría testificando de Cristo para resplandecer «como las estrellas a perpetua eternidad» (12:3)."
    ),

    # --- PROFETAS MENORES (28-39) ---
    (
        28, "Os", "OT", "Profetas Menores", 13,
        "El Reino del Norte de Israel (Efraín/Samaria) en sus últimas décadas de decadencia espiritual antes de la caída ante Asiria en 722 a.C.",
        "c. 755–715 a.C.",
        "Bajo Jeroboam II, Israel experimentó una bonanza económica ilusoria acompañada de inmoralidad ritual en los santuarios de Baal, corrupción política (cuatro de sus últimos seis reyes fueron asesinados) y desesperadas alianzas diplomáticas con Egipto y Asiria. Dios convierte el matrimonio doloroso de Oseas con Gomer en un drama profético viviente que revela el corazón herido y redentor de Yahvé hacia su pueblo adúltero.\n\n"
        "Estructura panorámica: Parábola matrimonial de infidelidad y redención costosa (caps. 1–3) y colección de mensajes de denuncia, lamento paternal y promesa de sanidad final (caps. 4–14).",
        "1. La idolatría como adulterio espiritual: El pecado no es solo romper una regla abstracta, sino traicionar el amor personal del Esposo divino.\n"
        "2. Peligro de la ignorancia espiritual: «Mi pueblo fue destruido, porque le faltó conocimiento» (Os 4:6) —conocimiento relacional y obediente de Dios.\n"
        "3. Primacía del amor sobre el formalismo: «Porque misericordia quiero, y no sacrificio, y conocimiento de Dios más que holocaustos» (Os 6:6).\n"
        "4. Ternura inagotable del amor restaurador: «Con cuerdas humanas los atraje, con cuerdas de amor... Yo sanaré su rebelión, los amaré de pura gracia» (11:4; 14:4).\n"
        "✝ Cristo en el libro: El Hijo llamado de Egipto (11:1; Mt 2:15), el Esposo que paga el precio para redimir a su esposa infiel (3:2) y el Vencedor que despoja a la muerte de su aguijón (13:14).",
        "Oseas 6:6",
        "• Cultivar un conocimiento íntimo y diario de Dios a través de su Palabra, huyendo de la fe superficial.\n"
        "• Identificar y abandonar cualquier afecto o seguridad terrenal que compita con nuestra devoción exclusiva a Cristo.\n"
        "• Regresar confiadamente al Señor tras cualquier caída, sabiendo que su gracia sana y restaura sin reproche.\n"
        "• Sembrar para justicia y misericordia en lugar de conformarnos con ritos externos sin amor al prójimo."
    ),
    (
        29, "Jl", "OT", "Profetas Menores", 14,
        "Los sacerdotes, ancianos y habitantes de Judá y Jerusalén tras una catástrofe agrícola nacional, y el pueblo de Dios de los últimos días.",
        "c. 835 a.C. (período temprano de Joás; tradición pre-exílica en Judá)",
        "Una plaga apocalíptica de cuatro oleadas de langostas, seguida de sequía e incendios, devoró campos, viñedos y pastos hasta paralizar la economía y suspender las ofrendas diarias en el Templo. Joel aprovecha esta calamidad histórica concreta como trompeta espiritual para despertar a la nación y proyectar su mirada hacia el gran «Día de Jehová» definitivo.\n\n"
        "Estructura panorámica: Lamento ante la devastación de las langostas y llamado al ayuno (cap. 1), el ejército del Día de Jehová, llamado al arrepentimiento del corazón y promesa de restitución y del Espíritu (cap. 2) y juicio final sobre las naciones con bendición eterna en Sión (cap. 3).",
        "1. El Día de Jehová: Día solemne de intervención divina soberana —de juicio sobre la rebelión y de liberación para quienes invocan al Señor.\n"
        "2. Arrepentimiento interior genuino: «Rasgad vuestro corazón, y no vuestros vestidos, y convertíos a Jehová vuestro Dios; porque misericordioso es y clemente» (Jl 2:13).\n"
        "3. Restitución sobrenatural: Dios promete restaurar «los años que comió la oruga» cuando su pueblo se vuelve a Él (Jl 2:25).\n"
        "4. El derramamiento universal del Espíritu Santo: Promesa sobre hijos, hijas, ancianos y siervos, cumplida en Pentecostés (Jl 2:28-32; Hechos 2).\n"
        "✝ Cristo en el libro: El Bautizador con el Espíritu Santo (2:28), el Salvador universal («todo aquel que invocare el nombre del Señor será salvo», Ro 10:13) y el Juez justo de las naciones.",
        "Joel 2:28",
        "• Leer las crisis personales o colectivas como oportunidades para volver con humildad y ayuno al Señor.\n"
        "• Buscar un arrepentimiento profundo que transforme actitudes internas en lugar de gestos externos pasajeros.\n"
        "• Confiar en la gracia restauradora de Dios capaz de redimir años perdidos y cicatrices pasadas.\n"
        "• Pedir y depender diariamente de la plenitud del Espíritu Santo para vivir y anunciar el Evangelio."
    ),
    (
        30, "Am", "OT", "Profetas Menores", 15,
        "La élite adinerada, jueces y líderes religiosos del próspero Reino del Norte (Samaria y Bet-el) bajo Jeroboam II.",
        "c. 760–750 a.C.",
        "Israel vivía un espejismo de prosperidad económica y expansión militar sin precedentes desde Salomón. Sin embargo, bajo los palacios de invierno y verano, los lechos de marfil y las fiestas litúrgicas fastuosas, la nación pisoteaba a los pobres con pesas falsas, sobornos judiciales y opresión despiadada. Dios llama a un sencillo pastor de Tecoa (Judá) para confrontar directamente el santuario oficial de Bet-el.\n\n"
        "Estructura panorámica: Oráculos de juicio contra ocho naciones cerrando sobre Judá e Israel (caps. 1–2), tres sermones contundentes («Oíd esta palabra») sobre el privilegio que conlleva mayor responsabilidad (caps. 3–6) y cinco visiones simbólicas del fin inminente culminando con la restauración davídica (caps. 7–9).",
        "1. Mayor privilegio implica mayor responsabilidad: «A vosotros solamente he conocido de todas las familias de la tierra; por tanto, os castigaré por todas vuestras maldades» (Am 3:2).\n"
        "2. Justicia ética inseparable de la adoración: Dios rechaza cánticos y fiestas hipócritas y demanda: «Corra el juicio como las aguas, y la justicia como impetuoso arroyo» (5:24).\n"
        "3. El hambre espiritual más temible: No hambre de pan, sino «de oír la palabra de Jehová» por haberla despreciado (Am 8:11).\n"
        "4. Restauración universal del pacto: Promesa de levantar el «tabernáculo caído de David» abrazando a las naciones (Am 9:11-12; Hch 15:16).\n"
        "✝ Cristo en el libro: El verdadero Restaurador de la casa caída de David, Juez incorruptible con la plomada de la verdad y Pan vivo que sacia el hambre espiritual.",
        "Amós 5:24",
        "• Unir inseparablemente nuestra alabanza dominical con un trato justo, honesto y compasivo hacia los más vulnerables.\n"
        "• Valorar y aprovechar con reverencia el acceso libre que hoy tenemos a la Palabra de Dios.\n"
        "• Examinar nuestra conciencia contra la falsa seguridad espiritual o la indiferencia ante el dolor ajeno.\n"
        "• Vivir listos y rendidos cada día «para venir al encuentro de tu Dios» (Am 4:12)."
    ),
    (
        31, "Abd", "OT", "Profetas Menores", 16,
        "La nación orgullosa de Edom y el pueblo golpeado de Judá necesitado de consuelo sobre la justicia final de Dios.",
        "c. 586 a.C. (o c. 845 a.C. durante el saqueo filisteo-árabe de Jerusalén)",
        "El libro más breve del Antiguo Testamento (21 versículos) aborda una enemistad milenaria que comenzó en el vientre de Rebeca entre Esaú (Edom) y Jacob (Israel). Asentados en las espectaculares fortalezas rocosas de Seir (Petra), los edomitas se sentían invencibles; cuando extranjeros saquearon Jerusalén, en vez de socorrer a su hermano, se mofaron, saquearon sus bienes y entregaron a los sobrevivientes.\n\n"
        "Estructura panorámica: Sentencia divina contra la soberbia de Edom (vv. 1–9), acta de acusación detallada por su traición fraterna contra Jacob (vv. 10–14) y el Día universal de Jehová con victoria y santidad en Sión (vv. 15–21).",
        "1. La necedad de la autosuficiencia humana: Ninguna fortaleza natural, riqueza ni astucia política protege al soberbio frente a Dios (vv. 3–4).\n"
        "2. Gravedad moral de la indiferencia y el regocijo ante el mal ajeno: «No debiste tú haber estado mirando en el día de tu hermano» (v. 12).\n"
        "3. Ley moral de la retribución justa: «Como tú hiciste se hará contigo; tu recompensa volverá sobre tu cabeza» (v. 15).\n"
        "4. Triunfo definitivo del Reino de Dios: La historia no termina en la opresión del pueblo de Dios, sino en la coronación universal de Yahvé (v. 21).\n"
        "✝ Cristo en el libro: El Salvador y Rey que sube al monte de Sión para juzgar con rectitud y establecer el Reino eterno que nunca pasará.",
        "Abdías 1:15",
        "• Derribar cualquier actitud de arrogancia o confianza desmedida en nuestras fortalezas materiales o intelectuales.\n"
        "• Responder con solidaridad activa —nunca con indiferencia ni burla— cuando un hermano o vecino atraviesa una crisis.\n"
        "• Dejar la venganza en las manos justas de Dios, confiando en que Él vindica a su pueblo en su tiempo perfecto.\n"
        "• Someter nuestra vida hoy al señorío de Aquel de quien será finalmente todo reino."
    ),
    (
        32, "Jon", "OT", "Profetas Menores", 17,
        "Israel en la era de expansión bajo Jeroboam II, confrontando su nacionalismo cerrado frente a la compasión misionera de Dios.",
        "c. 785–760 a.C.",
        "Único libro profético narrado por completo como biografía, Jonás retrata el choque entre la misericordia oceánica de Dios y el corazón estrecho de un profeta patriota. Nínive era la metrópoli temida del Imperio Asirio, célebre por su brutalidad contra pueblos conquistados. Jonás huyó hacia Tarsis (en el extremo occidental del Mediterráneo) no porque dudara de que Nínive se arrepentiría, sino precisamente porque conocía el carácter compasivo de Dios y temía que los perdonara.\n\n"
        "Estructura panorámica: Huida, tormenta y salvación de los marineros paganos (cap. 1), oración de gratitud desde el vientre del gran pez (cap. 2), predicación sucinta y arrepentimiento multitudinario de Nínive (cap. 3) y confrontación paternal de Dios mediante la calabacera (cap. 4).",
        "1. Soberanía de Dios sobre toda la creación: El Señor dispone vientos, marineros, un gran pez, una planta, un gusano y un viento solano para educar a su siervo.\n"
        "2. Salvación exclusiva por gracia: «La salvación es de Jehová» (Jon 2:9), alcanzada mediante arrepentimiento sincero tanto por marineros fenicios como por ninivitas.\n"
        "3. Corazón misionero universal de Dios: Dios se duele por los perdidos de todas las naciones y derriba nuestros prejuicios étnicos o culturales.\n"
        "4. Paciencia pedagógica con el creyente imperfecto: El libro cierra con una pregunta abierta de Dios al lector para que examine su propia compasión (4:11).\n"
        "✝ Cristo en el libro: «Uno mayor que Jonás» (Mt 12:40-41), cuya muerte, tres días en la tumba y resurrección traen salvación a todas las naciones.",
        "Jonás 2:9",
        "• Obedecer pronta y gozosamente el llamado de Dios, sabiendo que huir de su voluntad siempre conduce «hacia abajo».\n"
        "• Orar y compartir el Evangelio incluso con personas o culturas que nos resultan difíciles o adversas.\n"
        "• Examinar si nos importa más nuestra propia comodidad («nuestra calabacera») que la salvación eterna de las almas.\n"
        "• Celebrar con gozo cada vez que la misericordia de Dios alcanza y perdona a un pecador."
    ),
    (
        33, "Mi", "OT", "Profetas Menores", 18,
        "Los gobernantes, jueces, falsos profetas y habitantes de Samaria y Jerusalén durante los reinados de Jotam, Acaz y Ezequías.",
        "c. 735–700 a.C.",
        "Contemporáneo rural de Isaías, Miqueas ministró desde la aldea agrícola de Moreset-gat durante la amenaza expansionista de Asiria. Mientras la élite urbana acaparaba tierras de los campesinos pobres mediante fraudes legales y los falsos profetas vendían bendiciones a quien les pagaba, Miqueas anunció el juicio inminente sobre ambas capitales —provocando el arrepentimiento salvador de Ezequías (Jer 26:18-19)— junto con una de las visiones mesiánicas más luminosas del canon.\n\n"
        "Estructura panorámica: Tres ciclos simétricos que alternan denuncia («Oíd») y promesa de esperanza: juicio sobre Samaria y Judá con promesa de reunión (caps. 1–2), acusación a líderes corruptos y gloria futura del Reino y Belén (caps. 3–5) y pleito pactual de Dios culminando en himno al perdón incomparable (caps. 6–7).",
        "1. Defensa apasionada de la justicia ética: Dios condena el abuso económico, la corrupción judicial y la comercialización de la fe (Mi 2–3).\n"
        "2. Resumen magistral de la vida piadosa: «¿Qué pide Jehová de ti?: solamente hacer justicia, y amar misericordia, y humillarte ante tu Dios» (Mi 6:8).\n"
        "3. Promesa mesiánica precisa: El Gobernante eterno de Israel nacería en la humilde aldea de Belén Efrata (Mi 5:2).\n"
        "4. El Dios incomparable en perdón: «¿Qué Dios como tú, que perdona la maldad... y echará en lo profundo del mar todos nuestros pecados?» (Mi 7:18-19).\n"
        "✝ Cristo en el libro: El Rey eterno nacido en Belén (Mt 2:6), nuestra Paz (5:5) y el Pastor que apacienta en la majestad de Yahvé.",
        "Miqueas 6:8",
        "• Evaluar nuestra fe cotidiana por la justicia, la misericordia activa y la humildad genuina delante de Dios.\n"
        "• Rechazar toda forma de manipulación espiritual o enseñanza que busque lucro a costa de la verdad.\n"
        "• Confiar en la grandeza de Dios que elige lugares pequeños (como Belén) para obrar sus mayores milagros.\n"
        "• Descansar en el perdón definitivo de Cristo, quien sepultó nuestros pecados en lo profundo del mar."
    ),
    (
        34, "Nah", "OT", "Profetas Menores", 19,
        "El pueblo oprimido de Judá bajo el yugo tributario asirio, anunciando la caída definitiva de la sanguinaria Nínive.",
        "c. 663–612 a.C. (después de la caída de Tebas/No-amón y antes de la ruina de Nínive)",
        "Cien años después del arrepentimiento temporal de Nínive bajo Jonás, el Imperio Asirio había alcanzado la cúspide de su crueldad bajo Asurbanipal, jactándose de desollar prisioneros, arrasar ciudades y someter a Judá. En el momento en que Nínive parecía eterna e inexpugnable con sus dobles murallas y fosos del Tigris, Nahúm proclamó su colapso súbito —cumplido con asombrosa exactitud en 612 a.C. ante babilonios y medos.\n\n"
        "Estructura panorámica: Majestad, santidad y bondad del Dios juez (cap. 1), descripción poética vívida del asedio, inundación y saqueo de Nínive (cap. 2) y sentencia moral contra la «ciudad sanguinaria» cuya caída jamás será sanada (cap. 3).",
        "1. Equilibrio entre paciencia y justicia divina: «Jehová es tardo para la ira y grande en poder, y no tendrá por inocente al culpable» (Nah 1:3).\n"
        "2. Consuelo inquebrantable para los fieles: «Jehová es bueno, fortaleza en el día de la angustia; y conoce a los que en él confían» (Nah 1:7).\n"
        "3. Fin seguro de toda tiranía humana: Los imperios construidos sobre violencia, idolatría y explotación tienen fecha de caducidad ante el trono de Dios.\n"
        "4. Buenas nuevas de liberación: La derrota del opresor anuncia paz y adoración libre para el pueblo de Dios (Nah 1:15).\n"
        "✝ Cristo en el libro: El Mensajero de paz sobre los montes (1:15), nuestra Fortaleza segura en la aflicción y el Rey que desarma definitivamente al opresor espiritual.",
        "Nahúm 1:7",
        "• Refugiarnos en la bondad de Dios durante los días de angustia sabiendo que Él nos conoce por nombre.\n"
        "• No desesperar ante la aparente impunidad de la maldad en el mundo: la justicia de Dios es paciente pero infalible.\n"
        "• Evitar el error de Nínive de volver a los pecados perdonados después de haber recibido misericordia.\n"
        "• Proclamar con gozo las buenas nuevas de paz y liberación que Cristo ofrece a los cautivos."
    ),
    (
        35, "Hab", "OT", "Profetas Menores", 20,
        "Los creyentes fieles de Judá perplejos ante la violencia interna y la inminente invasión babilónica.",
        "c. 608–605 a.C. (inicios del reinado de Joacim, antes de la batalla de Carquemis)",
        "Mientras la reforma de Josías se desvanecía en violencia e injusticia dentro de Judá, en el horizonte emergía el feroz Imperio Neobabilónico (los caldeos). A diferencia de otros profetas que predican al pueblo, Habacuc eleva un diálogo audaz y honesto directamente a Dios sobre el problema del mal en la historia, transformándose desde la perplejidad angustiada hasta la fe triunfante.\n\n"
        "Estructura panorámica: Dos quejas sinceras de Habacuc y las respuestas soberanas de Dios (1:1–2:5), cinco «ayes» de juicio garantizado contra la arrogancia y codicia babilónica (2:6-20) y un sublime salmo teofánico de adoración incondicional (cap. 3).",
        "1. Diálogo honesto con Dios: Dios no rechaza las preguntas angustiadas de un corazón creyente que aguarda su respuesta en la atalaya (2:1).\n"
        "2. La regla áurea de la vida redimida: «He aquí que aquel cuya alma no es recta, se enorgullece; mas el justo por su fe vivirá» (Hab 2:4).\n"
        "3. Meta gloriosa de la historia: Por encima de toda crisis imperial, «la tierra será llena del conocimiento de la gloria de Jehová, como las aguas cubren el mar» (2:14).\n"
        "4. Gozo incondicional en medio de la escasez: Alabar a Dios aun cuando falten higueras, vides, olivos y ganados (Hab 3:17-19).\n"
        "✝ Cristo en el libro: El Objeto y Autor de la fe justificadora (Ro 1:17; Gá 3:11; He 10:38) y el Dios de nuestra salvación que hace nuestros pies como de ciervas en las alturas.",
        "Habacuc 3:17-18",
        "• Presentar a Dios con transparencia nuestras perplejidades sin abandonar la vigilancia de la oración y la Escritura.\n"
        "• Vivir por fe fiel y perseverante en el carácter de Dios, no por lo que dicten las noticias ni las apariencias.\n"
        "• Aprender a guardar silencio reverente delante del Señor en su santo templo cuando su plan supera nuestra lógica (2:20).\n"
        "• Practicar una alegría arraigada en la salvación de Cristo que resista incluso la pérdida económica o la prueba."
    ),
    (
        36, "Sof", "OT", "Profetas Menores", 21,
        "Los habitantes de Jerusalén y Judá en los comienzos del reinado de Josías, así como el remanente humilde de todas las naciones.",
        "c. 630–622 a.C. (antes de la gran reforma de Josías)",
        "Tras los cincuenta y cinco años de apostasía extrema de Manasés y el breve reinado de Amón, Jerusalén estaba inundada de altares a Baal, adoración astral en las azoteas, cultos a Milcom y una indiferencia espiritual acomodada. Sofonías —tataranieto del rey Ezequías— alza una voz relampagueante anunciando que el «Día de Jehová» está cerca, impulsando probablemente el despertar que culminó en la reforma de Josías.\n\n"
        "Estructura panorámica: Juicio universal y purificación de Judá y Jerusalén (1:1–2:3), oráculos contra naciones en los cuatro puntos cardinales y contra la ciudad rebelde (2:4–3:8) y promesa conmovedora de conversión de los pueblos y regocijo divino sobre el remanente (3:9-20).",
        "1. Cercanía y rigor del Día de Jehová: Juicio cósmico que deshace la falsa confianza en riquezas («ni su plata ni su oro podrá librarlos», 1:18).\n"
        "2. Peligro de la complacencia espiritual: Condena a quienes «reposan tranquilos como el vino asentado» pensando que Dios es indiferente (1:12).\n"
        "3. Refugio para los mansos y humildes: «Buscad a Jehová todos los humildes de la tierra... quizás seréis guardados en el día del enojo» (2:3).\n"
        "4. El Dios que canta de alegría por su pueblo: «Jehová está en medio de ti, poderoso, él salvará; se gozará sobre ti con alegría, callará de amor, se regocijará sobre ti con cánticos» (3:17).\n"
        "✝ Cristo en el libro: El Rey poderoso de Israel en medio de Sión que quita nuestros juicios, echa fuera al enemigo y se deleita en sus redimidos.",
        "Sofonías 3:17",
        "• Despertar de toda apatía o rutina espiritual recordando que Dios examina con lámpara el corazón (1:12).\n"
        "• Cultivar la mansedumbre, la verdad y la humildad como rasgos distintivos del remanente fiel.\n"
        "• No poner nuestra seguridad en bienes temporales que no pueden rescatar el alma en el día final.\n"
        "• Regocijarnos profundamente al comprender que Dios no nos soporta a regañadientes, sino que se deleita en nosotros con amor."
    ),
    (
        37, "Ha", "OT", "Profetas Menores", 22,
        "El gobernador Zorobabel, el sumo sacerdote Josué y el remanente repatriado en Jerusalén durante el segundo año de Darío I.",
        "520 a.C. (cuatro mensajes fechados con precisión entre agosto y diciembre)",
        "Cerca de 50.000 judíos habían regresado de Babilonia en 538 a.C. y puesto los cimientos del Segundo Templo, pero la oposición hostil de vecinos y el desánimo económico paralizaron la construcción durante dieciséis años. Mientras la casa de Dios yacía en ruinas, los repatriados se convencieron de que «no era todavía el tiempo» y se volcaron en embellecer sus propias viviendas artesonadas.\n\n"
        "Estructura panorámica: Cuatro sermones concisos y altamente efectivos: llamado a reordenar prioridades (1:1-15), consuelo ante la gloria futura de la casa (2:1-9), lección sacerdotal sobre santidad y bendición desde el día de la obediencia (2:10-19) y confirmación mesiánica sobre Zorobabel (2:20-23).",
        "1. Prioridades espirituales en orden: «Meditad bien sobre vuestros caminos» (repetido cinco veces) —descuidar a Dios produce vacío incluso trabajando sin descanso.\n"
        "2. Obediencia pronta y respaldo inmediato: Al reanudar la obra en 23 días, Dios responde con su promesa más consoladora: «Yo estoy con vosotros» (1:13; 2:4).\n"
        "3. Santidad contagiosa vs. contaminación del pecado: Las obras externas no santifican un corazón impuro; el arrepentimiento sincero abre las puertas de la bendición.\n"
        "4. La gloria postrera superior a la primera: Dios llenaría aquella casa modesta de mayor gloria al sacudir cielos y tierra (2:6-9; Hebreos 12:26).\n"
        "✝ Cristo en el libro: El Deseado de todas las naciones cuya presencia física honró el Segundo Templo y el Anillo de sello real de la línea de David (Zorobabel, Mt 1:12).",
        "Hageo 1:4",
        "• Revisar honestamente si estamos invirtiendo lo mejor de nuestro tiempo y recursos en comodidades propias mientras postergamos la obra de Dios.\n"
        "• No menospreciar la obra actual de Dios comparándola con glorias pasadas; su Espíritu permanece en medio nuestro.\n"
        "• Pasar de las excusas («todavía no es el tiempo») a la obediencia concreta hoy mismo.\n"
        "• Confiar en que cuando ponemos primero el Reino de Dios, Él bendice y sustenta nuestra labor diaria."
    ),
    (
        38, "Zac", "OT", "Profetas Menores", 23,
        "La frágil comunidad post-exílica que reconstruía el Templo y los creyentes que aguardan la manifestación plena del Reino Mesiánico.",
        "c. 520–480 a.C.",
        "Colaborador más joven de Hageo, el sacerdote-profeta Zacarías consoló a una comunidad diminuta rodeada de un imperio persa colosal, mostrándoles a través de visiones apocalípticas y oráculos mesiánicos que Jerusalén ocupaba el centro del plan redentor de Dios. Es el profeta menor más citado en los relatos evangélicos de la Pasión de Cristo y uno de los grandes pilares del Apocalipsis.\n\n"
        "Estructura panorámica: Llamado al arrepentimiento (1:1-6), ocho visiones nocturnas de consuelo y purificación sacerdotal (1:7–6:15), enseñanza sobre el ayuno auténtico y la ética comunitaria (caps. 7–8) y dos extensas cargas proféticas mesiánicas y escatológicas (caps. 9–14).",
        "1. Victoria por el Espíritu de Dios: «No con ejército, ni con fuerza, sino con mi Espíritu, ha dicho Jehová de los ejércitos» (Zac 4:6).\n"
        "2. Justificación y limpieza por gracia: El sumo sacerdote Josué, vestido de ropas viles, es absuelto de la acusación de Satanás y revestido de vestiduras de gala (cap. 3).\n"
        "3. Valor de los comienzos humildes: «¿Quién menospreció el día de las pequeñeces?» (4:10) —Dios contempla con gozo cada paso fiel.\n"
        "4. Panorama detallado del Mesías sufriente y glorioso: Rey humilde sobre un pollino (9:9), vendido por 30 monedas (11:12), traspasado y llorado (12:10), Pastor herido (13:7) y Rey sobre toda la tierra (14:9).\n"
        "✝ Cristo en el libro: El Renuevo que edifica el Templo y une realeza y sacerdocio (6:12-13), el Manantial abierto contra el pecado (13:1) y el Cordero traspasado que regresará en gloria.",
        "Zacarías 4:6",
        "• Depender del poder del Espíritu Santo y no de fuerzas, recursos o estrategias puramente humanas.\n"
        "• Rechazar la condenación del acusador recordando que Cristo nos ha quitado nuestras vestiduras viles y vestido de su justicia.\n"
        "• Practicar la verdad, la paz y la misericordia cotidiana hacia viudas, huérfanos y extranjeros (Zac 7:9-10; 8:16).\n"
        "• Mirar con fe a Aquel que fue traspasado por nosotros y vivir consagrados como «Santidad a Jehová» (14:20)."
    ),
    (
        39, "Mal", "OT", "Profetas Menores", 24,
        "Los sacerdotes y la comunidad judía de Judea en la generación posterior a Nehemías, sumidos en escepticismo y rutina religiosa.",
        "c. 433–400 a.C. (última voz profética del Antiguo Testamento)",
        "Cien años después del retorno de Babilonia, las grandiosas expectativas de prosperidad inmediata no se habían materializado; Judea seguía siendo una pequeña provincia persa y el corazón del pueblo se enfrió. Surgieron seis síntomas de decadencia que Malaquías refuta mediante un vivo diálogo de preguntas y respuestas: duda del amor de Dios, sacrificios defectuosos, corrupción sacerdotal, divorcios injustos, cinismo ante la justicia divina y retención de diezmos.\n\n"
        "Estructura panorámica: Seis disputas dialécticas entre Yahvé y el pueblo escéptico (1:2–3:15), promesa al remanente temeroso de Dios inscrito en el libro de memoria (3:16-18) y anuncio del Día ardiente, del Sol de justicia y del mensajero precursor Elías (4:1-6).",
        "1. Amor soberano y honra merecida: Dios abre afirmando «Yo os he amado» (1:2) y reclama la reverencia debida a un Padre y Señor —jamás ofrendas sobrantes o defectuosas.\n"
        "2. Santidad del pacto matrimonial: Dios es testigo del pacto con la esposa de la juventud y aborrece el repudio desleal (Mal 2:14-16).\n"
        "3. Fidelidad e inmutabilidad de Dios: «Porque yo Jehová no cambio; por esto, hijos de Jacob, no habéis sido consumidos» (Mal 3:6), llamando a probar su provisión en la generosidad (3:10).\n"
        "4. Puente hacia el Nuevo Testamento: Anuncio del precursor que preparará el camino (Juan el Bautista, 3:1; 4:5) y del Sol de justicia (4:2).\n"
        "✝ Cristo en el libro: El Ángel del Pacto que viene súbitamente a su Templo para purificar a su pueblo (3:1-3) y el Sol de Justicia que trae sanidad eterna en sus alas (4:2).",
        "Malaquías 3:10",
        "• Entregar a Dios siempre lo mejor de nuestro tiempo, energía, afectos y bienes, rechazando la mediocridad espiritual.\n"
        "• Cuidar con lealtad inquebrantable el pacto matrimonial y la reconciliación entre padres e hijos en el hogar (4:6).\n"
        "• Practicar la generosidad fiel y alegre confiando en la promesa de provisión del Dios que no cambia.\n"
        "• Vivir como parte del remanente que teme a Dios, medita en su nombre y aguarda el amanecer de Cristo."
    ),
]
