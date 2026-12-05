# -*- coding: utf-8 -*-
"""
v140_books_nt_data.py
Resúmenes canónicos, históricos, doctrinales y devocionales enriquecidos
para los 27 libros del Nuevo Testamento (Berea Interlineal v1.4.0).

Estructura de cada tupla:
  (book_id, book_code, testament, category, author_id,
   recipients, date_written, historical_context, key_themes, key_verse_ref, practical_application)
"""

BOOKS_NT_DATA = [
    # --- EVANGELIOS (40-43) ---
    (
        40, "Mt", "NT", "Evangelios", 28,
        "Lectores judeocristianos que necesitaban confirmar el cumplimiento de las Escrituras en Jesús, y la Iglesia universal comisionada a todas las naciones.",
        "c. 60–65 d.C. (antes de la destrucción del Templo en el año 70 d.C.)",
        "Situado magistralmente como puente entre el Antiguo y el Nuevo Testamento, el Evangelio de Mateo responde a la gran interrogante judía del siglo I: ¿es Jesús de Nazaret el Mesías prometido a Abraham y David? El Templo aún operaba en Jerusalén y la oposición farisea crecía; Mateo cita más de 60 pasajes del Antiguo Testamento demostrando que Jesús no vino a abrogar la Ley ni los Profetas, sino a llevarlos a su plenitud.\n\n"
        "Estructura panorámica: Prólogo genealógico y nacimiento del Rey (caps. 1–2), cinco grandes bloques alternando narración y discurso magistral —Sermón del Monte (5–7), misión apostólica (10), parábolas del Reino (13), vida eclesial y perdón (18) y discurso escatológico del Olivar (24–25)—, culminando en la Pasión, Resurrección y Gran Comisión (caps. 26–28).",
        "1. El Reino de los Cielos inaugurado: Expresión característica de Mateo (32 veces) que anuncia el gobierno soberano y salvador de Dios en Cristo.\n"
        "2. La justicia superior del Sermón del Monte: Ética del corazón que trasciende el formalismo externo hacia la pureza, la misericordia y el amor al enemigo (Mt 5–7).\n"
        "3. La Iglesia (Ekklesía) edificada sobre la confesión de Cristo: Único Evangelio que emplea explícitamente el término «iglesia» (16:18; 18:17).\n"
        "4. La Gran Comisión universal: El Rey resucitado con toda potestad envía a hacer discípulos a todas las naciones prometiendo su presencia perpetua (28:18-20).\n"
        "✝ Cristo en el libro: El Rey Mesiánico, Hijo de David e Hijo de Abraham, Emanuel («Dios con nosotros», 1:23; 28:20) y nuevo Legislador mayor que Moisés.",
        "Mateo 28:18-20",
        "• Someter cada área de nuestra vida al señorío real de Jesucristo buscando primero su Reino y su justicia (6:33).\n"
        "• Practicar los valores contraculturales de las Bienaventuranzas: mansedumbre, misericordia, pureza y paz.\n"
        "• Edificar nuestra vida sobre la roca obedeciendo activamente las palabras de Jesús y no solo escuchándolas.\n"
        "• Participar con valentía en la Gran Comisión confiando en que Cristo está con nosotros todos los días."
    ),
    (
        41, "Mr", "NT", "Evangelios", 29,
        "Creyentes gentiles en Roma enfrentando hostilidad social y los inicios de la persecución bajo el emperador Nerón.",
        "c. 55–65 d.C. (testimonio temprano recogido de la predicación del apóstol Pedro)",
        "Escrito para lectores romanos —acostumbrados a la acción, al poder y ajenos a las costumbres judías, por lo que Marcos traduce frases arameas y explica ritos hebreos—, es el Evangelio más breve y vertiginoso. Casi el 40% de su contenido se concentra en la última semana de Jesús en Jerusalén, demostrando que la cruz no fue un accidente trágico sino la meta gloriosa de su misión.\n\n"
        "Estructura panorámica: Dos grandes actos articulados alrededor de la confesión de Pedro en Cesarea de Filipo (8:29): Autoridad poderosa del Siervo en Galilea y alrededores (1:1–8:26) y el camino del Siervo hacia la cruz, tumba vacía y resurrección en Jerusalén (8:27–16:20).",
        "1. Jesús el Siervo poderoso en acción: Marcado por el adverbio «inmediatamente» (más de 40 veces), muestra autoridad soberana sobre demonios, tempestades, enfermedades y muerte.\n"
        "2. El «secreto mesiánico» y la cruz necesaria: Jesús revela progresivamente que el verdadero Mesías debe padecer, morir y resucitar al tercer día.\n"
        "3. Costo y grandeza del discipulado: «El que quiera venir en pos de mí, niéguese a sí mismo, y tome su cruz, y sígame» (Mr 8:34); el mayor es el servidor de todos.\n"
        "4. Confesión gentil al pie de la cruz: El centurión romano declara el clímax del libro: «Verdaderamente este hombre era Hijo de Dios» (15:39).\n"
        "✝ Cristo en el libro: El Siervo sufriente de Yahvé y el Hijo de Dios que dio su vida en rescate por muchos (10:45).",
        "Marcos 10:45",
        "• Imitar la grandeza paradójica de Jesús sirviendo con humildad y prontitud en lugar de buscar protagonismo.\n"
        "• Seguir a Cristo con determinación radical, dispuestos a cargar la cruz en medio de presiones o incomprensión.\n"
        "• Clamar con honestidad como el padre afligido de Marcos 9:24: «Creo; ayuda mi incredulidad».\n"
        "• Confiar en la autoridad soberana de Jesús para apaciguar las tormentas y temores que sacuden nuestra barca."
    ),
    (
        42, "Lc", "NT", "Evangelios", 30,
        "El «excelentísimo Teófilo» (posible funcionario romano creyente) y el mundo grecorromano educado que buscaba certeza histórica del Evangelio.",
        "c. 60–62 d.C. (compuesto probablemente durante el encarcelamiento de Pablo en Cesarea)",
        "Lucas, médico e historiador riguroso, escribe el primer volumen de una obra histórica monumental (Lucas–Hechos) tras investigar cuidadosamente desde el principio con testigos oculares (1:1-4). Sincroniza la vida de Jesús con emperadores y gobernadores romanos (Augusto, Tiberio, Cirenio, Pilato) para demostrar que la fe cristiana está anclada en hechos históricos comprobables y no en mitos.\n\n"
        "Estructura panorámica: Prólogo e infancia de Juan y Jesús con sus himnos de alabanza (1:1–2:52), preparación y ministerio en Galilea (3:1–9:50), la gran sección exclusiva del viaje hacia Jerusalén con sus parábolas inolvidables (9:51–19:27) y Pasión, Resurrección, Emaús y Ascensión (19:28–24:53).",
        "1. Compasión universal por los marginados: Jesús busca y salva activamente a publicanos (Zaqueo), samaritanos, mujeres, pobres, leprosos y al ladrón arrepentido.\n"
        "2. Centralidad de la oración y el Espíritu Santo: Retrata a Jesús orando en cada momento decisivo y enseña a orar siempre sin desmayar (Lc 11; 18).\n"
        "3. El gozo del perdón paternal: Las tres parábolas de lo perdido y hallado (cap. 15: oveja, moneda e hijo pródigo) revelan el corazón festivo del Padre.\n"
        "4. Cumplimiento de toda la Escritura: En el camino a Emaús, Jesús enseña que Moisés, los Profetas y los Salmos testifican de su cruz y resurrección (Lc 24:27, 44).\n"
        "✝ Cristo en el libro: El Hijo del Hombre perfecto, Médico divino y Salvador misericordioso de todo el mundo (19:10).",
        "Lucas 19:10",
        "• Extender la gracia hospitalaria de Cristo hacia las personas olvidadas, heridas o rechazadas a nuestro alrededor.\n"
        "• Cultivar una vida constante de oración dependiente y gozosa a ejemplo de Jesús.\n"
        "• Administrar los bienes materiales con generosidad eterna, guardándonos de toda avaricia (Lc 12:15).\n"
        "• Leer toda la Biblia con ojos cristocéntricos como Jesús enseñó a los discípulos rumbo a Emaús."
    ),
    (
        43, "Jn", "NT", "Evangelios", 31,
        "La Iglesia universal hacia fines del siglo I y todo buscador espiritual, «para que creáis que Jesús es el Cristo, el Hijo de Dios, y para que creyendo, tengáis vida en su nombre» (20:31).",
        "c. 85–95 d.C. (redactado por el apóstol Juan en Éfeso)",
        "Más del 90% del material de Juan es único y complementario a los Evangelios Sinópticos. Escrito en Éfeso cuando circulaban las primeras semillas del docetismo y gnosticismo (que cuestionaban o bien la plena deidad o bien la verdadera encarnación de Jesús), Juan profundiza en el significado teológico eterno de la persona y obra del Verbo hecho carne.\n\n"
        "Estructura panorámica: Prólogo cósmico del Verbo (1:1-18), el «Libro de las Señales» con siete milagros seleccionados y siete declaraciones del «Yo Soy» (1:19–12:50), el «Libro de la Gloria» con el lavatorio de pies, el discurso del Aposento Alto y la Oración Sacerdotal (caps. 13–17), y Pasión, Resurrección y restauración de Pedro (caps. 18–21).",
        "1. Plena deidad y encarnación real del Verbo: «En el principio era el Verbo... el Verbo era Dios... Y aquel Verbo fue hecho carne» (Jn 1:1, 14).\n"
        "2. Las siete afirmaciones del «Yo Soy» (Egō Eimí): Pan de vida, Luz del mundo, Puerta, Buen Pastor, Resurrección y Vida, Camino/Verdad/Vida y Vid Verdadera.\n"
        "3. El Nuevo Nacimiento y la fe salvadora: Salvación recibida por gracia mediante la obra del Espíritu (cap. 3) y la fe personal en Cristo (el verbo «creer» aparece casi 100 veces).\n"
        "4. Promesa del Consolador (Parácleto) y amor mutuo: El Espíritu Santo mora en los creyentes, cuyo distintivo ante el mundo es amarse unos a otros (13:34-35).\n"
        "✝ Cristo en el libro: El Cordero de Dios que quita el pecado del mundo (1:29), el Hijo unigénito igual al Padre y la fuente de vida eterna abundante.",
        "Juan 20:31",
        "• Creer y confesar personalmente a Jesucristo como «Señor mío, y Dios mío» (20:28), hallando en Él vida eterna.\n"
        "• Permanecer íntimamente unidos a Cristo como pámpanos en la Vid para llevar fruto espiritual perdurable (cap. 15).\n"
        "• Adorar al Padre en espíritu y en verdad, y servir con la humildad de quien lava los pies a sus hermanos.\n"
        "• Demostrar con amor fraternal tangible que somos verdaderos discípulos de Jesús."
    ),

    # --- HISTORIA DE LA IGLESIA PRIMITIVA (44) ---
    (
        44, "Hch", "NT", "Historia de la Iglesia Primitiva", 30,
        "Teófilo y toda la Iglesia cristiana, narrando cómo Jesús resucitado continúa actuando y enseñando por medio del Espíritu Santo a través de los apóstoles.",
        "c. 62–64 d.C. (concluye con Pablo predicando libremente bajo arresto domiciliario en Roma)",
        "Segunda parte de la obra histórica de Lucas, cubre aproximadamente treinta años decisivos (30–62 d.C.) que transformaron a un grupo de 120 discípulos en un aposento alto de Jerusalén en una comunidad misionera multiétnica extendida hasta el corazón del Imperio Romano. Conocido con acierto como «Los Hechos del Espíritu Santo», ofrece el marco histórico indispensable para comprender las epístolas paulinas.\n\n"
        "Estructura panorámica: Trazada por el propio versículo programático de Hechos 1:8: Testimonio en Jerusalén —Pentecostés, comunidad, persecución y Esteban— (caps. 1–7), expansión en Judea y Samaria —Felipe, conversión de Saulo y Cornelio— (caps. 8–12) y misión hasta lo último de la tierra —tres viajes de Pablo y travesía a Roma— (caps. 13–28).",
        "1. Poder soberano del Espíritu Santo: Pentecostés revierte la confusión de Babel y reviste de denuedo, unidad y dones a la Iglesia naciente (Hch 2).\n"
        "2. Vitalidad de la iglesia local: Perseverancia en la doctrina de los apóstoles, comunión fraterna, partimiento del pan y oración constante (Hch 2:42).\n"
        "3. Apertura radical a los gentiles: Conversión de Cornelio (cap. 10) y resolución del Concilio de Jerusalén (cap. 15) afirmando la salvación por sola gracia.\n"
        "4. Imparable avance de la Palabra: Ni cárceles, ni apedreamientos, ni naufragios detienen el Evangelio; los nobles de Berea examinan diariamente las Escrituras (17:11).\n"
        "✝ Cristo en el libro: El Señor ascendido y entronizado a la diestra de Dios que derrama su Espíritu, salva a sus perseguidores y edifica su Iglesia.",
        "Hechos 1:8",
        "• Cultivar el espíritu noble de los bereanos (Hechos 17:11), escudriñando cada día las Escrituras para verificar toda enseñanza.\n"
        "• Depender de la oración unida y del poder del Espíritu Santo para dar testimonio valiente de Cristo.\n"
        "• Participar comprometidamente en la comunión, generosidad y misión de la iglesia local.\n"
        "• Mantener paz y coraje en medio de la oposición, sabiendo que la Palabra de Dios sigue creciendo y multiplicándose."
    ),

    # --- EPÍSTOLAS PAULINAS (45-57) ---
    (
        45, "Ro", "NT", "Epístolas Paulinas", 32,
        "La comunidad cristiana de Roma —formada por creyentes judíos y gentiles en tensión tras el regreso del edicto de Claudio— y la Iglesia de todos los siglos.",
        "c. 57 d.C. (escrita desde Corinto durante el tercer viaje misionero de Pablo, dictada a Tercio)",
        "Antes de llevar la ofrenda de las iglesias gentiles a Jerusalén y proyectar su misión hacia España, Pablo escribe su obra maestra teológica a una iglesia que todavía no había visitado. Con lucidez jurídica y fuego pastoral, expone sistemáticamente el Evangelio como «poder de Dios para salvación» (1:16), fundamentando la unidad entre judíos y gentiles en la gracia común recibida en Cristo.\n\n"
        "Estructura panorámica: Condenación universal bajo el pecado (1:18–3:20), justificación por la fe sola en Cristo (3:21–5:21), santificación, victoria sobre el pecado y vida en el Espíritu (caps. 6–8), soberanía de Dios e Israel en el plan redentor (caps. 9–11) y ética cristiana práctica como sacrificio vivo (caps. 12–16).",
        "1. Pecaminosidad universal y justicia imputada: «Por cuanto todos pecaron... siendo justificados gratuitamente por su gracia, mediante la redención que es en Cristo Jesús» (3:23-24).\n"
        "2. Paz y seguridad inquebrantable en Cristo: «Ninguna condenación hay para los que están en Cristo Jesús... ni la muerte, ni la vida... nos podrá separar del amor de Dios» (8:1, 38-39).\n"
        "3. El misterio de la misericordia soberana: Dios no ha desechado a su pueblo Israel y ha injertado a los gentiles en el buen olivo para que toda gloria sea suya (caps. 9–11).\n"
        "4. Transformación práctica por la misericordia: Renovar la mente, amar sin fingimiento, vencer el mal con el bien y recibir al hermano débil en la fe (caps. 12–15).\n"
        "✝ Cristo en el libro: El Segundo Adán cuya obediencia trae justicia y vida (cap. 5), la Propiciación por la fe en su sangre (3:25) y el Señor resucitado de vivos y muertos.",
        "Romanos 1:16-17",
        "• Descansar con paz inconmovible en la justificación gratuita por la fe en Cristo, abandonando la culpa y el orgullo religioso.\n"
        "• Presentar diariamente nuestro cuerpo y mente a Dios como sacrificio vivo, negándonos a amoldarnos a este siglo (12:1-2).\n"
        "• Caminar en el poder del Espíritu Santo para hacer morir las obras de la carne y clamar con confianza «¡Abba, Padre!».\n"
        "• Practicar el amor paciente hacia hermanos con distintas convicciones en asuntos secundarios, buscando siempre la edificación mutua."
    ),
    (
        46, "1Co", "NT", "Epístolas Paulinas", 32,
        "La iglesia de Dios en Corinto, próspera metrópoli portuaria famosa por su filosofía, comercio cosmopolita y culto inmoral a Afrodita.",
        "c. 55 d.C. (escrita desde Éfeso durante el tercer viaje misionero de Pablo)",
        "Fundada por Pablo unos años antes, la joven congregación corintia mostraba abundancia de dones espirituales pero grave inmadurez ética: facciones en torno a predicadores (Pablo, Apolos, Cefas), tolerancia de un escándalo de incesto, pleitos entre creyentes ante tribunales paganos, abusos en la Cena del Señor, desorden en el culto público y dudas griegas sobre la resurrección corporal.\n\n"
        "Estructura panorámica: Respuesta a informes de divisiones, inmoralidad y litigios (caps. 1–6), respuestas pastorales a preguntas de la iglesia sobre matrimonio, alimentos sacrificados a ídolos, orden del culto, Cena del Señor y dones espirituales coronados por el himno al amor (caps. 7–14), defensa monumental de la resurrección (cap. 15) y colecta y planes finales (cap. 16).",
        "1. La sabiduría paradójica de la cruz: «La palabra de la cruz es locura a los que se pierden; pero a los que se salvan... es poder de Dios» (1 Co 1:18).\n"
        "2. Santidad del cuerpo y de la iglesia: El cuerpo del creyente es templo del Espíritu Santo comprado por precio; debemos glorificar a Dios en él (6:19-20).\n"
        "3. Unidad en la diversidad y supremacía del amor (ágape): Los dones espirituales sin amor son ruido vacío; el amor edifica al Cuerpo de Cristo (caps. 12–14).\n"
        "4. Certeza histórica de la resurrección corporal: «Si Cristo no resucitó, vana es nuestra fe... Mas ahora Cristo ha resucitado, primicias de los que durmieron» (cap. 15).\n"
        "✝ Cristo en el libro: Sabiduría, justificación, santificación y redención (1:30), nuestra Pascua sacrificada (5:7) y el Postrer Adán que vence definitivamente a la muerte.",
        "1 Corintios 15:58",
        "• Rechazar el partidismo eclesial y la idolatría a celebridades humanas, centrando toda nuestra lealtad en Cristo crucificado.\n"
        "• Honrar a Dios con nuestra sexualidad, integridad y uso responsable de la libertad cristiana sin ser tropiezo para otros.\n"
        "• Evaluar cada talento, palabra y servicio con el espejo del amor descrito en 1 Corintios 13.\n"
        "• Permanecer firmes, constantes y crecientes en la obra del Señor sabiendo que en Cristo resucitado nuestro trabajo no es en vano."
    ),
    (
        47, "2Co", "NT", "Epístolas Paulinas", 32,
        "La iglesia de Corinto y todos los santos en la provincia de Acaya, tras una dolorosa crisis pastoral y reconciliación parcial.",
        "c. 56 d.C. (escrita desde Macedonia tras reencontrarse con Tito)",
        "Es la epístola más personal, emocional y autobiográfica de Pablo. Tras una visita dolorosa y una carta escrita con lágrimas, Tito le trajo el gozoso informe del arrepentimiento de la mayoría en Corinto; sin embargo, una minoría influida por «superapóstoles» arrogantes seguía desacreditando el ministerio humilde y sufriente de Pablo. El apóstol abre su alma para definir el verdadero ministerio cristiano.\n\n"
        "Estructura panorámica: Explicación y defensa gloriosa del ministerio del Nuevo Pacto en vasijas de barro (caps. 1–7), enseñanza modelo sobre la generosidad graciosa en la colecta para Jerusalén (caps. 8–9) y vigorosa defensa apostólica frente a los falsos maestros culminando en el «aguijón en la carne» (caps. 10–13).",
        "1. El Dios de toda consolación: Dios nos consuela en nuestras tribulaciones para capacitarnos a consolar a otros con ese mismo consuelo (2 Co 1:3-4).\n"
        "2. Tesoro en vasos de barro y nueva creación: «De modo que si alguno está en Cristo, nueva criatura es» y portador del ministerio de la reconciliación (4:7; 5:17-20).\n"
        "3. Generosidad alegre inspirada en la gracia: Cristo se hizo pobre por nosotros para enriquecernos; «Dios ama al dador alegre» (8:9; 9:7).\n"
        "4. Poder perfeccionado en la debilidad: Ante el aguijón no removido, la respuesta eterna es: «Bástate mi gracia; porque mi poder se perfecciona en la debilidad» (12:9).\n"
        "✝ Cristo en el libro: El «Sí» y el «Amén» de todas las promesas de Dios (1:20), el Sin Pecado hecho pecado por nosotros para que fuésemos hechos justicia de Dios (5:21).",
        "2 Corintios 12:9",
        "• Entender nuestras pruebas y limitaciones como escenarios donde resplandece el poder suficiente de la gracia de Cristo.\n"
        "• Ejercer el llamado diario de embajadores de reconciliación llevando paz y perdón a un mundo quebrantado.\n"
        "• Practicar la generosidad voluntaria, planificada y alegre sin presiones ni manipulaciones.\n"
        "• Mantener integridad y transparencia total en nuestro servicio cristiano, evitando la vanagloria y la comparación."
    ),
    (
        48, "Ga", "NT", "Epístolas Paulinas", 32,
        "Las iglesias recién plantadas de Galacia (Antioquía de Pisidia, Iconio, Listra y Derbe en Asia Menor), sacudidas por una crisis doctrinal urgente.",
        "c. 48–49 d.C. (posiblemente la primera carta escrita por Pablo, poco antes del Concilio de Jerusalén)",
        "Conocida como la «Carta Magna de la libertad cristiana», Gálatas es el único escrito paulino que omite la acción de gracias inicial debido a la gravedad de la emergencia: maestros judaizantes afirmaban que la fe en Cristo no bastaba y que los gentiles debían circuncidarse y someterse a la ley mosaica para ser salvos. Pablo responde con fuego apostólico defendiendo que añadir obras humanas a la cruz destruye el Evangelio mismo.\n\n"
        "Estructura panorámica: Defensa autobiográfica del origen divino de su apostolado y Evangelio (caps. 1–2), exposición teológica de la justificación por fe y la adopción filial usando a Abraham y la función pedagógica de la Ley (caps. 3–4) y ética de la libertad verdadera mediante el Espíritu Santo (caps. 5–6).",
        "1. Exclusividad de la gracia en Cristo: «Con Cristo estoy juntamente crucificado, y ya no vivo yo, mas vive Cristo en mí» (Gá 2:20); si por la Ley fuese la justicia, por demás murió Cristo.\n"
        "2. Adopción plena e igualdad en Cristo: Por la fe somos hijos y herederos de Dios sin barreras de estatus: «ya no hay judío ni griego... porque todos vosotros sois uno en Cristo Jesús» (3:28).\n"
        "3. Libertad para servir en amor, nunca para el libertinaje: «Estad, pues, firmes en la libertad con que Cristo nos hizo libres» (5:1, 13).\n"
        "4. El fruto sobrenatural del Espíritu: Amor, gozo, paz, paciencia, benignidad, bondad, fe, mansedumbre y templanza frente a las obras de la carne (5:22-23).\n"
        "✝ Cristo en el libro: Nuestro Libertador que se entregó por nuestros pecados (1:4) y nos redimió de la maldición de la Ley haciéndose maldición por nosotros (3:13).",
        "Gálatas 2:20",
        "• Rechazar firmemente cualquier legalismo que pretenda medir nuestro valor ante Dios por méritos humanos en vez de la cruz.\n"
        "• Cultivar una vida guiada diariamente por el Espíritu Santo, permitiendo que produzca su fruto de nueve virtudes en nuestro carácter.\n"
        "• Restaurar con espíritu de mansedumbre al hermano que cae y sobrellevar mutuamente las cargas (6:1-2).\n"
        "• Gloriarnos únicamente en la cruz de nuestro Señor Jesucristo sin cansarnos jamás de hacer el bien (6:9, 14)."
    ),
    (
        49, "Ef", "NT", "Epístolas Paulinas", 32,
        "La iglesia de Éfeso y, como carta circular, las congregaciones de la provincia romana de Asia Menor.",
        "c. 60–62 d.C. (primera de las cuatro Epístolas de la Prisión, redactada en Roma y enviada con Tíquico)",
        "Éfeso era el centro cosmopolita del culto a la diosa Artemisa (Diana) y de prósperas artes mágicas, donde Pablo había ministrado casi tres años (Hch 19). Desde su prisión en Roma, sin corregir un escándalo específico, Pablo escribe una sinfonía teológica majestuosa que eleva a los creyentes para contemplar la grandeza cósmica de Cristo y el diseño eterno de la Iglesia.\n\n"
        "Estructura panorámica: Dos mitades perfectamente equilibradas: Riquezas y posición del creyente «en Cristo» —elección trinitaria, salvación por gracia, reconciliación de judíos y gentiles y oración por plenitud— (caps. 1–3) y el andar digno práctico —unidad del Cuerpo, nueva vida moral, hogar redimido y armadura espiritual— (caps. 4–6).",
        "1. Bendición trinitaria eterna: Elegidos por el Padre, redimidos por la sangre del Hijo y sellados con el Espíritu Santo como arras de nuestra herencia (Ef 1:3-14).\n"
        "2. Salvación exclusiva por gracia para buenas obras: «Porque por gracia sois salvos por medio de la fe... no por obras... creados en Cristo Jesús para buenas obras» (Ef 2:8-10).\n"
        "3. Unidad y madurez de la Iglesia: Cristo derribó la pared de enemistad creando «un solo y nuevo hombre» equipado con ministerios para crecer en amor (2:14; 4:11-16).\n"
        "4. Transformación doméstica y guerra espiritual: Matrimonios que reflejan a Cristo y su Iglesia, crianza amorosa y la armadura completa de Dios contra las asechanzas del mal (5:21–6:20).\n"
        "✝ Cristo en el libro: Cabeza suprema de todas las cosas y de la Iglesia, nuestra Paz, Piedra Angular y Esposo abnegado que santifica a su pueblo.",
        "Efesios 2:8-9",
        "• Vivir desde nuestra identidad segura en Cristo («sentados en lugares celestiales») en lugar de buscar aprobación constante.\n"
        "• Esforzarnos activamente por guardar la unidad del Espíritu en el vínculo de la paz, perdonando como Dios nos perdonó en Cristo.\n"
        "• Reflejar el Evangelio dentro del hogar mediante respeto, amor sacrificial, honestidad y mansedumbre.\n"
        "• Vestirnos cada día de toda la armadura de Dios —verdad, justicia, evangelio, fe, salvación, Escritura y oración— para permanecer firmes."
    ),
    (
        50, "Fil", "NT", "Epístolas Paulinas", 32,
        "La amada congregación de Filipos (Macedonia), primera iglesia fundada por Pablo en Europa y socia financiera más fiel de su ministerio.",
        "c. 61–62 d.C. (escrita desde su prisión en Roma)",
        "Conocida afectuosamente como la «Epístola del Gozo» (el gozo y el regocijarse aparecen 16 veces en apenas cuatro capítulos), Filipenses ofrece la paradoja más hermosa del cristianismo: un anciano encadenado a la guardia pretoriana, difamado por rivales y ante un posible veredicto de muerte, desborda gratitud y ánimo hacia sus amigos en Filipos que le habían enviado una ofrenda por medio de Epafrodito.\n\n"
        "Estructura panorámica: Gratitud y avance del Evangelio a través de las cadenas (cap. 1), humildad a ejemplo del Himno Cristológico de la Kénosis junto a Timoteo y Epafrodito (cap. 2), excelencia de conocer a Cristo sobre todo mérito propio (cap. 3) y unidad, paz frente a la ansiedad y contentamiento misionero (cap. 4).",
        "1. Gozo inexpugnable en el Señor: No depende de comodidades externas sino de la certeza de que «para mí el vivir es Cristo, y el morir es ganancia» (1:21; 4:4).\n"
        "2. Humildad sublime de Cristo (Kénosis, Fil 2:5-11): Siendo en forma de Dios, se despojó tomando forma de siervo hasta muerte de cruz, y Dios le exaltó sobre todo nombre.\n"
        "3. Justicia que viene por la fe y carrera hacia la meta: Pablo considera todos sus privilegios religiosos como pérdida con tal de conocer a Cristo y prosigue al blanco (cap. 3).\n"
        "4. Paz sobre todo entendimiento y contentamiento: Oración con acción de gracias en lugar de afán, mente enfocada en lo puro y fortaleza en Cristo (4:6-8, 13).\n"
        "✝ Cristo en el libro: El Siervo divino exaltado ante quien toda rodilla se doblará, nuestra Vida, nuestra Justicia y nuestra Fortaleza suficiente.",
        "Filipenses 4:13",
        "• Reemplazar la queja y la ansiedad por oración agradecida, experimentando la paz de Dios que guarda el corazón y la mente.\n"
        "• Adoptar deliberadamente el sentir humilde de Cristo, mirando no solo por lo propio sino también por el bien de los demás.\n"
        "• Nutrir nuestros pensamientos con todo lo verdadero, honesto, justo, puro, amable y de buen nombre (4:8).\n"
        "• Aprender el secreto cristiano del contentamiento tanto en la abundancia como en la escasez, confiando en Cristo que nos fortalece."
    ),
    (
        51, "Col", "NT", "Epístolas Paulinas", 32,
        "La iglesia de Colosas (valle del Lico, Frigia, en la actual Turquía), fundada probablemente por Epafras durante el ministerio de Pablo en Éfeso.",
        "c. 60–62 d.C. (escrita desde prisión en Roma y enviada junto a Filemón mediante Tíquico y Onésimo)",
        "Epafras viajó hasta Roma para consultar a Pablo sobre una peligrosa «herejía colosense» de carácter sincretista que degradaba la suficiencia de Cristo, combinando filosofías especulativas, observancias rituales legalistas (días de fiesta, lunas nuevas), ascetismo severo y misticismo angélico como supuestos escalones necesarios para alcanzar plenitud espiritual. La respuesta de Pablo es uno de los cantos más elevados a la supremacía cósmica de Cristo.\n\n"
        "Estructura panorámica: Acción de gracias y el gran Himno de la Preeminencia de Cristo (cap. 1), plenitud del creyente en Cristo y refutación del sincretismo legalista (cap. 2), vida resucitada puesta en las cosas de arriba y ética familiar/laboral (caps. 3:1–4:6) y saludos personales (4:7-18).",
        "1. Supremacía cósmica y eclesial de Cristo: Imagen del Dios invisible, Creador y Sustentador del universo y Cabeza de la Iglesia «para que en todo tenga la preeminencia» (1:15-18).\n"
        "2. Suficiencia absoluta en Él: «Porque en él habita corporalmente toda la plenitud de la Deidad, y vosotros estáis completos en él» (2:9-10), habiendo anulado en la cruz el acta de decretos contraria.\n"
        "3. Vida oculta con Cristo en Dios: Despojarnos del viejo hombre (ira, malicia, mentira) y vestirnos de entrañable misericordia, humildad, perdón y amor (cap. 3).\n"
        "4. La Palabra de Cristo morando en abundancia: Todo lo que hacemos —en el hogar, trabajo y conversación con gracia— hacerlo «de corazón, como para el Señor» (3:16, 23).\n"
        "✝ Cristo en el libro: El Creador eterno, Reconciliador cósmico, Tesoro de toda sabiduría y conocimiento, y «Cristo en vosotros, la esperanza de gloria» (1:27).",
        "Colosenses 1:18",
        "• Rechazar cualquier espiritualidad sincretista, superstición o filosofía que pretenda añadir requisitos extras a la obra completa de Cristo.\n"
        "• Enfocar diariamente nuestra mente y afectos en las realidades eternas donde está Cristo sentado a la diestra de Dios.\n"
        "• Dejar que la Palabra de Cristo habite ricamente en nuestro corazón, transformando nuestro carácter y relaciones familiares.\n"
        "• Trabajar con excelencia y hablar con sabiduría y «sazonados con sal» para testificar con gracia a los de afuera (4:5-6)."
    ),
    (
        52, "1Ts", "NT", "Epístolas Paulinas", 32,
        "La joven y ejemplar congregación de Tesalónica (capital de Macedonia), que soportaba intensa persecución cívica y religiosa desde su nacimiento.",
        "c. 51 d.C. (escrita desde Corinto; una de las cartas más tempranas del Nuevo Testamento)",
        "Obligado a salir apresuradamente de Tesalónica tras apenas unas semanas de predicación a causa de un alboroto (Hch 17:1-10), Pablo envió a Timoteo para confirmar su fe. Al regresar Timoteo con un informe radiante de su amor y perseverancia —junto a dudas sinceras sobre el destino de los creyentes fallecidos antes del regreso de Cristo—, Pablo escribe esta cálida carta pastoral impregnada de esperanza escatológica.\n\n"
        "Estructura panorámica: Gratitud por su fe ejemplar y defensa afectuosa de la integridad del ministerio apostólico (caps. 1–3), exhortaciones a la santidad moral y amor fraternal (4:1-12), consuelo sobre el regreso del Señor y la vigilancia del Día del Señor (4:13–5:11) y normas breves de vida comunitaria (5:12-28).",
        "1. Evangelio auténtico y liderazgo afectuoso: Recibido con poder del Espíritu y vivido por pastores tiernos como una nodriza y un padre que exhorta (caps. 1–2).\n"
        "2. Llamamiento innegociable a la santificación: «La voluntad de Dios es vuestra santificación; que os apartéis de fornicación» y viváis con honradez laboral (4:3-12).\n"
        "3. Consuelo de la Segunda Venida y resurrección: Los muertos en Cristo resucitarán primero y los creyentes serán arrebatados para «estar siempre con el Señor» (4:16-17).\n"
        "4. Vigilancia sobria y espiritualidad gozosa: «Estad siempre gozosos. Orad sin cesar. Dad gracias en todo... Examinadlo todo; retened lo bueno» (5:16-21).\n"
        "✝ Cristo en el libro: El Hijo resucitado que viene de los cielos, nos libra de la ira venidera (1:10) y nos reunirá eternamente consigo.",
        "1 Tesalonicenses 4:16-17",
        "• Consolarnos ante el duelo sabiendo que nuestra despedida de los creyentes es temporal y no lloramos «como los otros que no tienen esperanza».\n"
        "• Honrar a Dios cuidando la pureza sexual, el trabajo diligente y el testimonio intachable ante nuestros vecinos.\n"
        "• Practicar el ritmo diario de gozo constante, oración continua, gratitud en toda circunstancia y discernimiento bíblico.\n"
        "• Vivir despiertos y sobrios como hijos de luz, alentándonos mutuamente mientras esperamos el regreso del Señor."
    ),
    (
        53, "2Ts", "NT", "Epístolas Paulinas", 32,
        "Los creyentes de Tesalónica, pocos meses después de la primera carta, afectados por mayor persecución y por desinformación apocalíptica.",
        "c. 51–52 d.C. (escrita desde Corinto junto a Silvano y Timoteo)",
        "Poco después de recibir 1 Tesalonicenses, la iglesia fue sacudida por rumores e incluso por una carta falsamente atribuida a Pablo que aseguraba que «el día del Señor ya estaba presente». Esta alarma escatológica paralizó a algunos hermanos, quienes abandonaron sus empleos y vivían ociosa y desordenadamente a expensas de la comunidad. Pablo responde con claridad doctrinal y firmeza práctica.\n\n"
        "Estructura panorámica: Consuelo ante la persecución y justa retribución divina en la venida gloriosa de Cristo (cap. 1), corrección profética sobre las señales previas al Día del Señor (cap. 2) y oración por el avance de la Palabra y ética firme del trabajo honesto (cap. 3).",
        "1. Justicia final en la revelación de Cristo: Dios consolará a los atribulados y retribuirá con justicia a quienes rechazaron la verdad del Evangelio (1:6-10).\n"
        "2. Claridad escatológica contra el sensacionalismo: Antes del Día del Señor vendrán la apostasía y la manifestación del «hombre de pecado», a quien el Señor destruirá con el resplandor de su venida (cap. 2).\n"
        "3. Firmeza en la doctrina y fidelidad divina: «Fiel es el Señor, que os afirmará y guardará del mal» (3:3).\n"
        "4. Dignidad del trabajo diario: La espera de Cristo jamás justifica la pereza ni el entrometimiento: «Si alguno no quiere trabajar, tampoco coma» (3:10).\n"
        "✝ Cristo en el libro: El Señor fiel que guarda a los suyos, triunfa sin esfuerzo sobre toda rebelión final y concede paz continua en toda circunstancia (3:16).",
        "2 Tesalonicenses 3:3",
        "• Mantener equilibrio bíblico y serenidad frente a rumores apocalípticos o fechas sensacionalistas.\n"
        "• Retener con fidelidad la sana enseñanza apostólica sin dejarnos mover fácilmente de nuestro modo de pensar.\n"
        "• Honrar al Señor trabajando con responsabilidad, tranquilidad y diligencia para ganar nuestro propio pan.\n"
        "• Confiar en la fidelidad del Señor para fortalecernos en toda buena obra y guardarnos del maligno."
    ),
    (
        54, "1Ti", "NT", "Epístolas Paulinas", 32,
        "Timoteo, joven discípulo e hijo espiritual de Pablo, encargado de ordenar y pastorear la estratégica iglesia de Éfeso.",
        "c. 63–65 d.C. (primera de las Epístolas Pastorales, escrita tras la liberación del primer arresto en Roma)",
        "Tras ser absuelto de su primer encarcelamiento romano, Pablo dejó a Timoteo en Éfeso para frenar a falsos maestros locales que promovían fábulas, genealogías especulativas, mal uso de la Ley y ascetismo antibíblico (prohibiendo casarse y ciertos alimentos). Esta carta establece el manual eclesiológico permanente sobre «cómo debes conducirte en la casa de Dios, que es la iglesia del Dios viviente, columna y baluarte de la verdad» (3:15).\n\n"
        "Estructura panorámica: Defensa del Evangelio de gracia frente a falsas doctrinas (cap. 1), oración pública por autoridades y orden en la adoración (cap. 2), perfil moral de obispos/ancianos y diáconos (cap. 3), disciplina personal del ministro ejemplar (cap. 4), cuidado pastoral de viudas y ancianos (cap. 5) y piedad con contentamiento frente al amor al dinero (cap. 6).",
        "1. El corazón del Evangelio: «Palabra fiel y digna de ser recibida por todos: que Cristo Jesús vino al mundo para salvar a los pecadores, de los cuales yo soy el primero» (1:15).\n"
        "2. Único Mediador y oración universal: Orar por todos los gobernantes sabiendo que «hay un solo Dios, y un solo mediador entre Dios y los hombres, Jesucristo hombre» (2:5).\n"
        "3. Integridad del liderazgo eclesial: Los requisitos para pastores y diáconos se miden ante todo por su carácter irreprensible, gobierno del hogar y dominio propio (cap. 3).\n"
        "4. Gran ganancia de la piedad con contentamiento: Advertencia tajante contra el amor al dinero («raíz de todos los males») y llamado a pelear la buena batalla de la fe (cap. 6).\n"
        "✝ Cristo en el libro: El Único Mediador que se dio en rescate por todos, el Gran Misterio de la piedad manifestado en carne (3:16) y el Rey de reyes que habita en luz inaccesible.",
        "1 Timoteo 2:5",
        "• Orar fielmente por los gobernantes y autoridades civiles buscando una vida quieta, piadosa y honesta.\n"
        "• Cuidar nuestro testimonio personal y nuestra doctrina con coherencia, siendo ejemplo en palabra, conducta, amor, fe y pureza (4:12).\n"
        "• Ejercitarnos diariamente para la piedad y cultivar el contentamiento, huyendo de la codicia material.\n"
        "• Honrar y apoyar a nuestras familias, viudas necesitadas y líderes fieles que enseñan la Palabra."
    ),
    (
        55, "2Ti", "NT", "Epístolas Paulinas", 32,
        "Timoteo, amado colaborador en Éfeso enfrentando desánimo y presión social, y cada nueva generación de creyentes y maestros de la Palabra.",
        "c. 67 d.C. (último escrito de Pablo, redactado desde una fría mazmorra en Roma poco antes de su decapitación bajo Nerón)",
        "Si 1 Timoteo es el manual de la iglesia, 2 Timoteo es el testamento espiritual y último abrazo de un apóstol anciano abandonado por casi todos, con el invierno acercándose y la sentencia de muerte ya sobre su cabeza («yo ya estoy para ser sacrificado», 4:6). Con ternura paternal y urgencia sagrada, pasa la antorcha del Evangelio a Timoteo llamándolo a avivar el don de Dios sin temor ni vergüenza.\n\n"
        "Estructura panorámica: Llamado a la valentía y a guardar el buen depósito (cap. 1), metáforas de fidelidad —maestro multiplicador, buen soldado, atleta, labrador y obrero aprobado— (cap. 2), tiempos peligrosos y suficiencia absoluta de la Escritura inspirada (cap. 3) y encargo solemne de predicar la Palabra junto al adiós victorioso de Pablo (cap. 4).",
        "1. Espíritu de poder, amor y dominio propio: No avergonzarse del testimonio del Señor ni de sufrir penalidades por el Evangelio (1:7-8).\n"
        "2. Discipulado multiplicador y fidelidad hermenéutica: Encargar la verdad a hombres fieles capaces de enseñar a otros, usando bien la palabra de verdad (2:2, 15).\n"
        "3. Inspiración y suficiencia de toda la Escritura: «Toda la Escritura es inspirada por Dios (theópneustos), y útil para enseñar, para redargüir, para corregir, para instruir en justicia» (3:16-17).\n"
        "4. Una carrera bien acabada: «He peleado la buena batalla, he acabado la carrera, he guardado la fe» (4:7).\n"
        "✝ Cristo en el libro: El Vencedor que quitó la muerte y sacó a luz la vida y la inmortalidad por el Evangelio (1:10), Juez justo que otorgará la corona de justicia (4:8).",
        "2 Timoteo 3:16-17",
        "• Estudiar y manejar con rigor, humildad y obediencia toda la Escritura como Palabra exhalada por Dios.\n"
        "• Vencer el temor y la timidez recordando que Dios nos ha dado un espíritu de poder, amor y dominio propio.\n"
        "• Invertir nuestra vida en discipular fielmente a otros para que el Evangelio siga avanzando de generación en generación.\n"
        "• Perseverar con lealtad hasta el final de nuestros días, predicando y viviendo la Palabra a tiempo y fuera de tiempo."
    ),
    (
        56, "Tit", "NT", "Epístolas Paulinas", 32,
        "Tito, fiel y capaz colaborador gentil de Pablo, dejado en la isla mediterránea de Creta para consolidar las iglesias recién formadas.",
        "c. 63–65 d.C. (escrita probablemente desde Macedonia entre el primer y segundo encarcelamiento romano)",
        "Creta tenía notoriedad en el mundo antiguo por su cultura turbulenta, insubordinación y falsedad —cita famosa del propio poeta cretense Epiménides en 1:12—. Pablo encarga a Tito dos tareas indivisibles: establecer liderazgo local íntegro (ancianos en cada ciudad) y demostrar que la sana doctrina jamás es teoría estéril, sino que produce una comunidad transformada y «celosa de buenas obras» que adorna el Evangelio ante la sociedad.\n\n"
        "Estructura panorámica: Ordenación de ancianos irreprensibles y refutación de maestros insubordinados (cap. 1), ética transformada para todas las edades y el himno pedagógico de la Gracia (cap. 2) y conducta cívica ejemplar fundamentada en la regeneración por el Espíritu (cap. 3).",
        "1. Vínculo inseparable entre sana doctrina y vida santa: La verdad que es según la piedad transforma matrimonios, jóvenes, ancianos y trabajadores (cap. 2).\n"
        "2. La pedagogía transformadora de la Gracia: «La gracia de Dios se ha manifestado para salvación a todos los hombres, enseñándonos que, renunciando a la impiedad... vivamos en este siglo sobria, justa y piadosamente» (2:11-12).\n"
        "3. Regeneración por pura misericordia: «Nos salvó, no por obras de justicia que nosotros hubiéramos hecho, sino por su misericordia, por el lavamiento de la regeneración y por la renovación en el Espíritu Santo» (3:5).\n"
        "4. Buen testimonio ciudadano y rechazo de contiendas estériles: Ser pacíficos, amables y prontos para toda buena obra, evitando discusiones necias que dividen (cap. 3).\n"
        "✝ Cristo en el libro: «Nuestro gran Dios y Salvador Jesucristo» (declaración cristalina de su deidad en 2:13), nuestra esperanza bienaventurada que nos redimió de toda iniquidad.",
        "Tito 2:11-12",
        "• Permitir que la gracia de Dios eduque diariamente nuestro carácter hacia la sobriedad, la justicia y la piedad.\n"
        "• Adornar la doctrina de Dios con una ética intachable en la familia, el empleo y el trato respetuoso hacia todos.\n"
        "• Evitar discusiones estériles o divisiones y ocuparnos activamente en buenas obras útiles para el prójimo.\n"
        "• Vivir mirando con esperanza gozosa hacia la manifestación gloriosa de nuestro gran Dios y Salvador Jesucristo."
    ),
    (
        57, "Flm", "NT", "Epístolas Paulinas", 32,
        "Filemón, creyente generoso de Colosas, junto a Apia, Arquipo y la iglesia que se congregaba en su casa.",
        "c. 60–62 d.C. (escrita desde prisión en Roma y enviada junto con Colosenses)",
        "En el Imperio Romano la esclavitud era una institución legal omnipresente y un esclavo fugitivo podía ser castigado hasta con la muerte. Onésimo (cuyo nombre significa «útil») había huido de su amo Filemón —posiblemente sustrayéndole bienes— y, en la providencia de Dios, conoció a Pablo preso en Roma y se convirtió a Cristo. Pablo redacta esta joya epistolar de 25 versículos de incomparable tacto, amor y diplomacia espiritual.\n\n"
        "Estructura panorámica: Saludo y elogio al amor hospitalario de Filemón (vv. 1–7), súplica afectuosa por Onésimo —ahora «útil» y hermano amado— apelando al amor más que a la autoridad (vv. 8–16), sustitución voluntaria de Pablo asumiendo cualquier deuda (vv. 17–21) y confianza final y saludos (vv. 22–25).",
        "1. El Evangelio como fuerza transformadora social: Sin llamar a una revuelta violenta, el Evangelio dinamita la esclavitud desde adentro al igualar al amo y al esclavo como «hermano amado... tanto en la carne como en el Señor» (v. 16).\n"
        "2. Sustitución e imputación redentora: «Si en algo te dañó, o te debe, ponlo a mi cuenta... yo lo pagaré» (vv. 18–19) —retrato vívido de lo que Cristo hizo por nosotros ante el Padre.\n"
        "3. Liderazgo que apela al amor voluntario: Pablo renuncia a imponer órdenes para que el bien de Filemón no sea por necesidad sino voluntario (v. 14).\n"
        "4. Reconciliación y segundas oportunidades: Quien antes fue «inútil» es restaurado por Cristo para ser de gran provecho en el Reino (v. 11).\n"
        "✝ Cristo en el libro: El Intercesor supremo que tomó sobre su cuenta la deuda impagable de nuestra rebelión para que el Padre nos reciba como hijos amados.",
        "Filemón 1:17",
        "• Practicar el perdón radical y la reconciliación hacia personas que nos fallaron o perjudicaron en el pasado.\n"
        "• Tratar a todo hermano en la fe con plena dignidad e igualdad sin distinciones económicas, sociales ni laborales.\n"
        "• Interceder con tacto, humildad y disposición sacrificial para sanar relaciones rotas en nuestra comunidad.\n"
        "• Agradecer que Cristo puso nuestra deuda a su propia cuenta y transformó nuestra vida para hacerla útil a su servicio."
    ),

    # --- EPÍSTOLA A LOS HEBREOS (58) ---
    (
        58, "He", "NT", "Epístola a los Hebreos", 32,
        "Creyentes judeocristianos de segunda generación que sufrían hostigamiento, despojo de bienes y la tentación de retroceder al culto levítico para evitar la persecución.",
        "c. 64–68 d.C. (escrita antes de la destrucción del Templo de Jerusalén en el año 70 d.C.)",
        "Homilía escrita de altísima elocuencia griega —la propia carta se autodefine como «palabra de exhortación» (13:22)— cuyo autor inspirado (históricamente asociado al círculo paulino) demuestra a judíos creyentes que abandonar a Jesús por el Antiguo Pacto sería cambiar la realidad luminosa por su sombra pasajera. La palabra clave «mejor» aparece trece veces.\n\n"
        "Estructura panorámica: Superioridad absoluta de Cristo sobre profetas, ángeles, Moisés y Josué (1:1–4:13), supremacía del sacerdocio eterno de Cristo según Melquisedec, del Nuevo Pacto y de su sacrificio único en el santuario celestial (4:14–10:18), el gran Salón de la Fe y la disciplina paternal (10:19–12:29) y exhortaciones finales de amor fraternal (cap. 13). Entrelaza cinco solemnes advertencias contra la apostasía.",
        "1. Revelación final y supremacía de Cristo: El Hijo es «el resplandor de su gloria, y la imagen misma de su sustancia» (He 1:3), superior a toda mediación anterior.\n"
        "2. Sacerdocio compasivo y acceso confiado: No tenemos un sumo sacerdote insensible, sino uno tentado en todo sin pecado; «acerquémonos, pues, confiadamente al trono de la gracia» (4:15-16).\n"
        "3. Sacrificio único y definitivo: A diferencia de sacrificios anuales que nunca quitaban el pecado, Cristo «con una sola ofrenda hizo perfectos para siempre a los santificados» (10:14).\n"
        "4. Perseverancia por la fe: La nube de testigos del capítulo 11 impulsa a despojarnos de todo peso y correr la carrera «puestos los ojos en Jesús, el autor y consumador de la fe» (12:1-2).\n"
        "✝ Cristo en el libro: Sumo Sacerdote eterno según Melquisedec, Mediador de un mejor Pacto, Sacrificio perfecto y «el mismo ayer, y hoy, y por los siglos» (13:8).",
        "Hebreos 4:14-16",
        "• Acudir cada día sin temor ni culpa al trono de la gracia mediante la sangre de Cristo para recibir misericordia oportuna.\n"
        "• Perseverar en la congregación animándonos mutuamente al amor y a las buenas obras sin dejar de congregarnos (10:24-25).\n"
        "• Aceptar con madurez la disciplina amorosa del Padre sabiendo que produce fruto apacible de justicia (cap. 12).\n"
        "• Mantener la vista fija en Jesús y no en las dificultades ni en nostalgias espirituales del pasado."
    ),

    # --- EPÍSTOLAS GENERALES (59-65) ---
    (
        59, "Stg", "NT", "Epístolas Generales", 33,
        "«Las doce tribus que están en la dispersión»: comunidades judeocristianas tempranas esparcidas fuera de Palestina tras la persecución de Esteban.",
        "c. 45–49 d.C. (probablemente el primer libro redactado del Nuevo Testamento)",
        "Escrita por Santiago (Jacobo el Justo), hermano del Señor y líder de la iglesia en Jerusalén, con un estilo sapiencial incisivo, directo y cargado de imágenes vivaces (olas del mar, espejos, frenos de caballo, timones, incendios forestales, fuentes de agua) que reflejan estrechamente el Sermón del Monte de Jesús. Combate una fe puramente verbal, pasiva y clasista.\n\n"
        "Estructura panorámica: Gozo y sabiduría en las pruebas y obediencia a la Palabra (cap. 1), rechazo del favoritismo hacia ricos y demostración de la fe viva mediante obras (cap. 2), poder de la lengua y contraste entre sabiduría terrenal y celestial (cap. 3), origen de las guerras del corazón, humildad y sumisión a la voluntad divina (cap. 4) y advertencia contra riquezas opresoras, paciencia de Job y poder de la oración eficaz (cap. 5).",
        "1. Pruebas como taller de madurez: La prueba de nuestra fe produce paciencia y entereza; si falta sabiduría, Dios la da abundantemente y sin reproche (1:2-5).\n"
        "2. Fe auténtica evidenciada en obras: La fe sin obras es muerta; la fe genuina —como la de Abraham y Rahab— se manifiesta visiblemente en obediencia y misericordia (cap. 2).\n"
        "3. Dominio de la lengua y sabiduría de lo alto: La sabiduría divina es «primeramente pura, después pacífica, amable, benigna, llena de misericordia» (3:17).\n"
        "4. Humildad y oración ferviente: «Dios resiste a los soberbios, y da gracia a los humildes... La oración eficaz del justo puede mucho» (4:6; 5:16).\n"
        "✝ Cristo en el libro: El glorioso Señor Jesucristo (2:1), el único Legislador y Juez que está a las puertas (4:12; 5:9) y el Señor muy misericordioso y compasivo.",
        "Santiago 1:22",
        "• Ser hacedores concretos de la Palabra —no solo lectores frecuentes— permitiendo que el espejo bíblico cambie nuestra conducta.\n"
        "• Tratar a todas las personas con igual honra en la iglesia y en la vida, erradicando todo prejuicio socioeconómico.\n"
        "• Practicar ser «pronto para oír, tardo para hablar, tardo para airarse» (1:19), refrenando críticas y murmuraciones.\n"
        "• Someter nuestros planes futuros al señorío de Dios («Si el Señor quiere») y perseverar en la oración intercesora."
    ),
    (
        60, "1P", "NT", "Epístolas Generales", 34,
        "Creyentes expatriados y perseguidos en cinco provincias romanas de Asia Menor (Ponto, Galacia, Capadocia, Asia y Bitinia).",
        "c. 63–64 d.C. (escrita desde Roma —llamada metafóricamente «Babilonia»— con la ayuda de Silvano)",
        "Al difundirse la calumnia popular y la hostilidad oficial poco antes del estallido de la persecución neroniana, los cristianos sufrían marginación laboral, insultos familiares y acusaciones injustas por rehusar el culto imperial y los excesos paganos. Pedro cumple el encargo de Jesús («confirma a tus hermanos», Lc 22:32) recordándoles su gloriosa identidad celestial y enseñándoles a responder al sufrimiento con gracia.\n\n"
        "Estructura panorámica: Grandeza de nuestra salvación, esperanza viva y llamado a la santidad (1:1–2:10), testimonio intachable como extranjeros y peregrinos ante autoridades, empleadores y en el matrimonio (2:11–3:12), el sufrimiento injusto siguiendo las pisadas de Cristo (3:13–4:19) y pastoreo humilde, sobriedad y firmeza frente al adversario (cap. 5).",
        "1. Esperanza viva e herencia incorruptible: Renacidos por la resurrección de Jesucristo para una herencia reservada en los cielos que ni la prueba de fuego puede destruir (1:3-7).\n"
        "2. Identidad sublime de la Iglesia: «Linaje escogido, real sacerdocio, nación santa, pueblo adquirido por Dios» para anunciar las virtudes de quien nos llamó a su luz admirable (2:9).\n"
        "3. Sufrir haciendo el bien a ejemplo de Cristo: Jesús nos dejó ejemplo sin devolver maldición por maldición, llevando nuestros pecados en su cuerpo sobre el madero (2:21-24).\n"
        "4. Humildad, descanso y vigilancia: «Echando toda vuestra ansiedad sobre él, porque él tiene cuidado de vosotros» mientras resistimos firmes en la fe (5:7-9).\n"
        "✝ Cristo en el libro: El Cordero sin mancha ni contaminación (1:19), la Piedra viva y Angular (2:4-6), el Pastor y Obispo de nuestras almas (2:25) y el Príncipe de los pastores (5:4).",
        "1 Pedro 2:9",
        "• Vivir con conciencia de nuestra identidad real en Cristo como extranjeros y peregrinos cuya ciudadanía definitiva está en el cielo.\n"
        "• Estar siempre preparados para presentar defensa de nuestra esperanza con mansedumbre y reverencia (3:15).\n"
        "• Responder al trato injusto o a la burla con bien, integridad y oración, silenciando las calumnias con una vida recta.\n"
        "• Entregar activamente nuestras preocupaciones a Dios descansando en su cuidado soberano y tierno."
    ),
    (
        61, "2P", "NT", "Epístolas Generales", 34,
        "Los mismos creyentes de Asia Menor y todos los que han alcanzado una fe igualmente preciosa, ahora amenazados por falsos maestros desde adentro.",
        "c. 65–68 d.C. (testamento espiritual de Pedro poco antes de su martirio en Roma)",
        "Mientras 1 Pedro fortalecía a la iglesia contra la persecución externa, 2 Pedro la alerta contra un veneno interno más sutil: falsos profetas y maestros codiciosos que prometían libertad moral, introducían herejías destructoras, negaban al Señor y se burlaban escépticamente de la promesa de la segunda venida de Cristo. Pedro dedica sus últimas fuerzas a anclar a la iglesia en el conocimiento verdadero y en la Escritura profética.\n\n"
        "Estructura panorámica: Crecimiento diligente en las virtudes cristianas y autoridad segura de la Escritura inspirada (cap. 1), denuncia fulminante del carácter, codicia y juicio cierto de los falsos maestros (cap. 2) y defensa de la certeza del Día del Señor y la paciencia salvadora de Dios (cap. 3).",
        "1. Suficiencia divina y escalera de virtudes: Su divino poder nos ha dado todo lo necesario para la vida y la piedad; añadid a vuestra fe virtud, conocimiento, dominio propio, paciencia, piedad, afecto fraternal y amor (1:3-7).\n"
        "2. Origen divino infalible de las Escrituras: Testimonio ocular de la Transfiguración y «la palabra profética más segura... los santos hombres de Dios hablaron siendo inspirados por el Espíritu Santo» (1:16-21).\n"
        "3. Discernimiento frente a falsos maestros: Prometen libertad siendo esclavos de corrupción; el Señor sabe librar de tentación a los piadosos y reservar a los injustos para el juicio (cap. 2).\n"
        "4. Paciencia redentora y cielos nuevos: Dios no retarda su promesa, sino que es paciente «no queriendo que ninguno perezca, sino que todos procedan al arrepentimiento» (3:9).\n"
        "✝ Cristo en el libro: Nuestro Dios y Salvador Jesucristo (1:1), el Lucero de la mañana que amanece en nuestros corazones (1:19) y el Rey cuyo Reino eterno y nuevos cielos esperamos.",
        "2 Pedro 3:18",
        "• Crecer intencionalmente cada semana en la gracia y en el conocimiento personal de Jesucristo para no quedar estériles.\n"
        "• Atender la Biblia como antorcha encendida en lugar oscuro y contrastar toda enseñanza contemporánea con la Escritura.\n"
        "• Valorar la paciencia de Dios como oportunidad misionera para compartir el Evangelio antes del Día del Señor.\n"
        "• Vivir en santa y piadosa manera de vivir esperando «cielos nuevos y tierra nueva, en los cuales mora la justicia» (3:11-13)."
    ),
    (
        62, "1Jn", "NT", "Epístolas Generales", 31,
        "Las iglesias de Asia Menor alrededor de Éfeso, sacudidas por una escisión promovida por maestros protognósticos.",
        "c. 85–95 d.C. (escrita por el apóstol anciano Juan, estrechamente vinculada al cuarto Evangelio)",
        "Un grupo de falsos maestros había salido de las congregaciones alegando poseer una iluminación mística superior; negaban que Jesús el Cristo hubiera venido verdaderamente en carne humana (docetismo/cerintianismo) y afirmaban estar libres de pecado mientras vivían sin obediencia ni amor hacia los hermanos. Juan escribe como un padre espiritual («hijitos míos») para restaurar la certeza plena de la salvación.\n\n"
        "Estructura panorámica: Desarrollada en espirales temáticas alrededor de tres verdades absolutas —Dios es Luz (1:5–2:29), Dios es Justo y Padre (3:1–4:6) y Dios es Amor (4:7–5:21)— aplicando tres pruebas diagnósticas de la vida eterna: fe apostólica, obediencia moral y amor fraternal.",
        "1. Comunión en la Luz y limpieza del pecado: «Si confesamos nuestros pecados, él es fiel y justo para perdonar nuestros pecados, y limpiarnos de toda maldad» (1:9).\n"
        "2. Abogado divino y propiciación universal: Jesucristo el Justo es nuestro Abogado ante el Padre y la propiciación por nuestros pecados (2:1-2).\n"
        "3. El amor como esencia de Dios y prueba de regeneración: «Dios es amor» (4:8, 16); «Nosotros le amamos a él, porque él nos amó primero» y el perfecto amor echa fuera el temor.\n"
        "4. Certeza gozosa de la vida eterna: «Estas cosas os he escrito... para que sepáis que tenéis vida eterna... El que tiene al Hijo, tiene la vida» (5:12-13).\n"
        "✝ Cristo en el libro: El Verbo de vida tocado por manos apostólicas (1:1), nuestro Abogado justo, la Propiciación y «el verdadero Dios, y la vida eterna» (5:20).",
        "1 Juan 5:13",
        "• Caminar en transparencia delante de Dios, confesando con prontitud nuestras faltas en lugar de ocultarlas o justificarlas.\n"
        "• Examinar los espíritus y enseñanzas mediante la confesión bíblica de la encarnación y obra redentora de Cristo (4:1-3).\n"
        "• Traducir nuestro amor cristiano en acciones concretas hacia hermanos necesitados, no solo de palabra o lengua (3:18).\n"
        "• Disfrutar con paz profunda de la seguridad de la salvación sabiendo que nuestra fe vence al mundo (5:4)."
    ),
    (
        63, "2Jn", "NT", "Epístolas Generales", 31,
        "«La señora elegida y sus hijos» (expresión afectuosa para una congregación local de Asia Menor y sus miembros, o una piadosa anfitriona de iglesia doméstica).",
        "c. 85–95 d.C.",
        "En el siglo I, ante la precariedad e inmoralidad de las posadas romanas, los predicadores itinerantes dependían de la hospitalidad de los hogares cristianos. Falsos maestros docetas aprovechaban esa generosidad para infiltrarse en las congregaciones y negar la encarnación real de Cristo. En apenas trece versículos, «el anciano» Juan equilibra magistralmente la calidez del amor cristiano con la firmeza del discernimiento doctrinal.\n\n"
        "Estructura panorámica: Saludo arraigado en la verdad eterna (vv. 1–3), regocijo por quienes andan en la verdad y renovación del mandamiento del amor obediente (vv. 4–6), alerta contra los engañadores que niegan a Cristo venido en carne (vv. 7–11) y deseo de visita cara a cara (vv. 12–13).",
        "1. Equilibrio inseparable entre Verdad y Amor: El amor cristiano genuino jamás sacrifica la verdad apostólica, y la ortodoxia verdadera siempre se expresa en amor (vv. 1–6).\n"
        "2. Definición bíblica del amor: «Este es el amor, que andemos según sus mandamientos» (v. 6) —no mero sentimentalismo sino lealtad práctica.\n"
        "3. Alerta contra progresismos que abandonan a Cristo: «Cualquiera que se extravía, y no persevera en la doctrina de Cristo, no tiene a Dios» (v. 9).\n"
        "4. Límites responsables de la hospitalidad ministerial: No patrocinar ni legitimar a propagandistas de herejías cristológicas para no participar en sus malas obras (vv. 10–11).\n"
        "✝ Cristo en el libro: El Hijo del Padre venido verdaderamente en carne humana (vv. 3, 7), fundamento innegociable de toda comunión con Dios.",
        "2 Juan 1:6",
        "• Unir firmeza doctrinal con ternura personal, evitando tanto el relativismo tibio como la dureza sin amor.\n"
        "• Velar por nuestra fidelidad espiritual para no perder el fruto de lo trabajado y recibir galardón completo (v. 8).\n"
        "• Ejercer discernimiento bíblico antes de recomendar, financiar o abrir plataforma a enseñanzas espirituales.\n"
        "• Valorar la comunión personal cara a cara con la familia de la fe para que nuestro gozo sea cumplido (v. 12)."
    ),
    (
        64, "3Jn", "NT", "Epístolas Generales", 31,
        "Gayo, amado líder local ejemplar por su hospitalidad hacia los misioneros y su caminar íntegro en la verdad.",
        "c. 85–95 d.C.",
        "Complemento perfecto de 2 Juan: mientras 2 Juan advierte a quién NO hospedar (falsos maestros), 3 Juan enseña a quién SÍ apoyar con generosidad (fieles misioneros que salieron por amor al Nombre sin aceptar sostén de los gentiles). En catorce versículos ofrece tres retratos humanos eternos dentro de la vida eclesial: la hospitalidad fiel de Gayo, la tiranía egocéntrica de Diótrefes y el testimonio intachable de Demetrio.\n\n"
        "Estructura panorámica: Oración afectuosa por la salud integral y prosperidad del alma de Gayo (vv. 1–4), elogio de su hospitalidad como «colaborador de la verdad» (vv. 5–8), denuncia contra el autoritarismo de Diótrefes (vv. 9–10), recomendación de Demetrio (vv. 11–12) y saludos personales (vv. 13–14).",
        "1. El mayor gozo del pastor espiritual: «No tengo yo mayor gozo que este, el oír que mis hijos andan en la verdad» (v. 4).\n"
        "2. Hospitalidad como sociedad misionera: Quienes hospedan y envían dignamente a los obreros fieles se hacen «colaboradores con la verdad» (vv. 6–8).\n"
        "3. Peligro del autoritarismo en la iglesia: Diótrefes —«al cual le gusta tener el primer lugar»— rechazaba la autoridad apostólica, difamaba y expulsaba hermanos (vv. 9–10).\n"
        "4. Criterio moral claro: «Amado, no imites lo malo, sino lo bueno. El que hace lo bueno es de Dios» (v. 11), ejemplificado en Demetrio.\n"
        "✝ Cristo en el libro: «El Nombre» supremo (v. 7) por amor al cual los misioneros salen al mundo y la Verdad viva en la que caminan sus discípulos.",
        "3 Juan 1:4",
        "• Apoyar con hospitalidad, oración y recursos a los obreros y misioneros que predican fielmente el Evangelio.\n"
        "• Cuidar la salud espiritual de nuestra alma tanto o más que nuestro bienestar físico o material (v. 2).\n"
        "• Rechazar cualquier deseo de control personalista en la iglesia, recordando que solo Cristo tiene el primer lugar.\n"
        "• Cultivar una reputación íntegra respaldada por nuestra conducta diaria y por la verdad misma como Demetrio."
    ),
    (
        65, "Jud", "NT", "Epístolas Generales", 35,
        "«Los llamados, santificados en Dios Padre, y guardados en Jesucristo», amenazados por libertinos infiltrados en las comidas fraternales.",
        "c. 65–80 d.C.",
        "Judas, hermano terrenal de Jacobo y de Jesús, deseaba escribir una carta sosegada sobre «nuestra común salvación», pero una emergencia pastoral lo obligó a tocar trompeta de alerta: impostores impíos se habían colado encubiertamente en las congregaciones, torciendo la gracia de Dios en permiso para la inmoralidad sexual, despreciando toda autoridad y sembrando divisiones.\n\n"
        "Estructura panorámica: Llamado urgente a contender por la fe una vez dada a los santos (vv. 1–4), tríadas históricas de juicio seguro contra la rebelión —Egipto, ángeles caídos, Sodoma; Caín, Balaam, Coré— y retratos vívidos de los impostores (vv. 5–16), defensa espiritual constructiva y misericordia evangelística (vv. 17–23) y la gran doxología final (vv. 24–25).",
        "1. Defensa vigilante del depósito apostólico: «Contended ardientemente por la fe que ha sido una vez dada a los santos» (v. 3) —la verdad del Evangelio es definitiva y no negociable.\n"
        "2. Alerta contra la gracia barata: La verdadera gracia jamás autoriza el libertinaje moral ni la rebeldía contra el señorío de Cristo (v. 4).\n"
        "3. Fortaleza positiva del creyente: Edificarnos sobre nuestra santísima fe, orar en el Espíritu Santo, conservarnos en el amor de Dios y aguardar la misericordia de Cristo (vv. 20–21).\n"
        "4. Compasión con discernimiento y seguridad eterna: Rescatar con misericordia a los que dudan, descansando en Aquel que es poderoso para guardarnos sin caída (vv. 22–25).\n"
        "✝ Cristo en el libro: Nuestro único Soberano y Señor Jesucristo (v. 4), el Libertador que sacó a su pueblo de Egipto (v. 5) y el Poderoso Guardador que nos presentará sin mancha con gran alegría.",
        "Judas 1:24-25",
        "• Conocer bien la sana doctrina para defenderla con firmeza, respeto y fidelidad cuando sea distorsionada.\n"
        "• Edificar activamente nuestra fe mediante la Escritura, la oración en el Espíritu y la comunión en el amor de Dios.\n"
        "• Mostrar paciencia y misericordia hacia las personas con dudas sinceras, tendiéndoles una mano firme de rescate.\n"
        "• Descansar y adorar en la certeza de que Dios mismo es quien nos sostiene sin tropiezo hasta su presencia gloriosa."
    ),

    # --- PROFECÍA APOCALÍPTICA (66) ---
    (
        66, "Ap", "NT", "Profecía Apocalíptica", 31,
        "Las siete iglesias históricas de la provincia romana de Asia (Éfeso, Esmirna, Pérgamo, Tiatira, Sardis, Filadelfia y Laodicea) y la Iglesia militante de todos los siglos.",
        "c. 95 d.C. (recibido por el apóstol Juan durante su destierro en la isla penal de Patmos bajo el emperador Domiciano)",
        "Su nombre griego Apokálypsis significa «revelación» o «correr el velo» —no para ocultar con enigmas sombríos, sino para revelar a Jesucristo glorificado y sostener a creyentes acorralados por el culto obligatorio al emperador romano, la presión económica de los gremios idolátricos, la tibieza interna y el martirio. Entreteje más de 400 alusiones al Antiguo Testamento (Daniel, Ezequiel, Isaías, Éxodo y Zacarías), coronando sinfónicamente toda la Biblia.\n\n"
        "Estructura panorámica: Trazada en 1:19 («las cosas que has visto, las que son y las que han de ser»): Visión de Cristo glorificado entre los candeleros (cap. 1), siete cartas pastorales a las iglesias de Asia (caps. 2–3), adoración celestial al Cordero digno (caps. 4–5), juicios progresivos de los siete sellos, siete trompetas y siete copas intercalados con visiones de la Iglesia preservada (caps. 6–18), caída de Babilonia y regreso triunfal del Rey de reyes (caps. 19–20) y Cielo Nuevo, Tierra Nueva y Nueva Jerusalén (caps. 21–22).",
        "1. Soberanía absoluta del Trono y del Cordero: Por encima del aparente triunfo del imperio y de la bestia, el Cordero inmolado tiene el libro de la historia en sus manos (caps. 4–5).\n"
        "2. Llamado a vencer en la Iglesia presente: Las siete cartas diagnostican peligros permanentes —pérdida del primer amor, temor al sufrimiento, sincretismo, apariencia muerta y tibieza— ofreciendo promesas gloriosas al vencedor (caps. 2–3).\n"
        "3. Adoración celestial y victoria definitiva sobre el mal: Satanás, la muerte y el Hades son vencidos para siempre; los redimidos vencen «por medio de la sangre del Cordero y de la palabra del testimonio» (12:11).\n"
        "4. Consolación eterna y restauración del Edén: «Enjugará Dios toda lágrima... ya no habrá muerte, ni habrá más llanto, ni clamor, ni dolor... He aquí, yo hago nuevas todas las cosas» (21:4-5).\n"
        "✝ Cristo en el libro: El Alfa y la Omega, el Primero y el Último, el Cordero inmolado y León de Judá, el Fiel y Verdadero, Rey de reyes y Señor de señores, la Estrella resplandeciente de la mañana.",
        "Apocalipsis 21:3-4",
        "• Mantener encendido nuestro primer amor por Cristo, resistiendo la tibieza espiritual y las presiones idolátricas de cada cultura.\n"
        "• Leer la historia y las noticias mundiales desde la perspectiva del Trono celestial sabiendo que el Cordero ya ha vencido.\n"
        "• Hallar profundo consuelo ante la enfermedad y el duelo en la promesa de la Nueva Jerusalén donde Dios morará con nosotros.\n"
        "• Vivir en santidad, adoración y misión diaria clamando con esperanza ardiente: «¡Amén; sí, ven, Señor Jesús!» (22:20)."
    ),
]
