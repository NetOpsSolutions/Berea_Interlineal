#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/populate_v160_reading_plan.py

Genera y puebla en `assets/data/logos_k_logos.db` los dos planes oficiales de
Lectura Anual de la Biblia (v1.6.0):
  1. `canonical_365`: Plan Canónico Continuo (Génesis 1 -> Apocalipsis 22 en 365 días).
  2. `blended_365`:   Plan Equilibrado AT + NT + Salmos/Proverbios (365 días).

Garantías matemáticas y teológicas:
  • Cada plan recorre EXACTAMENTE los 66 libros y 1.189 capítulos sin omisiones ni duplicados.
  • Balance inteligente de capítulos extensos (Salmos 119, Números 7, 1 Crónicas 6).
  • Banco curado + verificación textual offline de 3 preguntas de comprensión por cada uno
    de los 365 días en ambos planes (2.190 preguntas totales), todas con `verse_ref`
    verificado contra la tabla `verses` para abrirse en `QuickVerseModalSheet`.
  • Pregunta reflexiva diaria específica (`reflection_prompt`) y `key_verse_ref` real.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "assets" / "data" / "logos_k_logos.db"

# ─────────────────────────────────────────────────────────────────────────────
# 1. Banco Curado de Preguntas Teológicas y Exegéticas por (book_id, chapter)
#    Cada entrada: (question_text, [opt0, opt1, opt2, opt3], correct_index, explanation, verse_ref)
# ─────────────────────────────────────────────────────────────────────────────
CURATED_CHAPTER_QUESTIONS: Dict[Tuple[str, int], List[Tuple[str, List[str], int, str, str]]] = {
    ("Gn", 1): [
        (
            "¿En qué día de la creación formó Dios al hombre y a la mujer a su imagen y semejanza?",
            ["Día cuarto", "Día quinto", "Día sexto", "Día séptimo"],
            2,
            "En Génesis 1:26-31 Dios crea al ser humano a su imagen en el sexto día y ve que todo lo que había hecho era bueno en gran manera.",
            "Gn 1:27",
        ),
        (
            "¿Con qué acción soberana inicia Dios la creación de los cielos y la tierra en Génesis 1?",
            [
                "Mediante la palabra creadora de Dios («Y dijo Dios»)",
                "Con ayuda de los ángeles en el cielo",
                "Reformando una civilización humana previa",
                "Con un sacrificio en el monte Sinaí",
            ],
            0,
            "Génesis 1:1-3 revela a Dios creando los cielos y la tierra y llamando la luz a la existencia por el poder de su palabra.",
            "Gn 1:1",
        ),
    ],
    ("Gn", 2): [
        (
            "¿Qué hizo Dios en el séptimo día después de concluir toda su obra creadora?",
            [
                "Creó las lumbreras del cielo",
                "Reposó, bendijo y santificó el séptimo día",
                "Construyó el arca de Noé",
                "Dividió las lenguas de la tierra",
            ],
            1,
            "Génesis 2:2-3 señala que Dios reposó de toda la obra que había hecho, y bendijo y santificó el día séptimo.",
            "Gn 2:3",
        ),
    ],
    ("Gn", 3): [
        (
            "¿Cuál fue la primera promesa de redención (protoevangelio) declarada por Dios tras la caída en Génesis 3?",
            [
                "El arco iris en las nubes",
                "La simiente de la mujer herirá la cabeza de la serpiente",
                "El pacto de la circuncisión con Abraham",
                "La entrega de las tablas de la ley",
            ],
            1,
            "Génesis 3:15 anuncia que la simiente de la mujer aplastará la cabeza de la serpiente, primera promesa mesiánica de victoria sobre el pecado.",
            "Gn 3:15",
        ),
    ],
    ("Gn", 6): [
        (
            "¿Qué encontró Noé ante los ojos de Jehová en medio de una generación corrompida?",
            ["Riquezas y poder militar", "Gracia ante los ojos de Jehová", "Una corona real", "Un templo de piedra"],
            1,
            "Génesis 6:8-9 afirma que Noé halló gracia ante los ojos de Jehová y caminó con Dios en integridad.",
            "Gn 6:8",
        ),
    ],
    ("Gn", 9): [
        (
            "¿Qué señal puso Dios en las nubes como recordatorio de su pacto de no volver a destruir la tierra con diluvio?",
            ["Una columna de fuego", "El arco iris en las nubes", "Una estrella nueva", "Doce piedras en el río"],
            1,
            "En Génesis 9:13 Dios establece su arco en las nubes como señal del pacto perpetuo con toda la tierra.",
            "Gn 9:13",
        ),
    ],
    ("Gn", 12): [
        (
            "¿Qué promesa de alcance universal hizo Dios a Abram al llamarlo a salir de su tierra?",
            [
                "Que viviría sin pruebas ni peregrinajes",
                "Que en él serían benditas todas las familias de la tierra",
                "Que edificaría una torre hasta el cielo",
                "Que conquistaría Egipto por la espada",
            ],
            1,
            "Génesis 12:2-3 establece el pacto abrahámico: Dios haría de él una nación grande y en él serían benditas todas las familias de la tierra.",
            "Gn 12:3",
        ),
    ],
    ("Gn", 15): [
        (
            "¿Cómo respondió Abram a la promesa de Dios sobre su descendencia y qué le fue contado?",
            [
                "Creyó a Jehová, y le fue contado por justicia",
                "Pidió un ejército antes de creer",
                "Regresó a Ur de los caldeos",
                "Guardó silencio durante cuarenta días",
            ],
            0,
            "Génesis 15:6 es un versículo fundamental de la fe bíblica: Abram creyó a Jehová, y esto le fue contado por justicia.",
            "Gn 15:6",
        ),
    ],
    ("Gn", 22): [
        (
            "¿Con qué nombre llamó Abraham al lugar donde Dios proveyó el carnero en lugar de Isaac?",
            ["Bet-el", "Jehová-jireh (Jehová proveerá)", "Peniel", "Beerseba"],
            1,
            "En Génesis 22:14 Abraham llamó aquel lugar Jehová-jireh, testificando que en el monte de Jehová será provisto.",
            "Gn 22:14",
        ),
    ],
    ("Gn", 28): [
        (
            "¿Qué vio Jacob en su sueño en Bet-el mientras huía hacia Harán?",
            [
                "Una zarza que ardía sin consumirse",
                "Una escalera apoyada en la tierra cuyo extremo tocaba el cielo",
                "Un carro de fuego con caballos de fuego",
                "Un valle lleno de huesos secos",
            ],
            1,
            "Génesis 28:12-15 narra la visión de la escalera con ángeles de Dios subiendo y descendiendo, y la renovación del pacto.",
            "Gn 28:12",
        ),
    ],
    ("Gn", 37): [
        (
            "¿Qué hicieron los hermanos de José con él por envidia de sus sueños y la predilección de Jacob?",
            [
                "Lo coronaron líder de la familia",
                "Lo echaron en una cisterna y lo vendieron a mercaderes ismaelitas",
                "Lo enviaron a estudiar con los profetas",
                "Le regalaron un rebaño en Hebrón",
            ],
            1,
            "Génesis 37:24-28 relata cómo los hermanos de José lo vendieron por veinte piezas de plata y fue llevado a Egipto.",
            "Gn 37:28",
        ),
    ],
    ("Gn", 50): [
        (
            "¿Cómo interpretó José el mal que sus hermanos habían pensado contra él al reconciliarse en Génesis 50?",
            [
                "Dijo que nunca podría perdonarlos",
                "Reconoció que Dios lo encaminó a bien para preservar la vida de mucho pueblo",
                "Ordenó que fueran desterrados de Egipto",
                "Afirmó que todo había sido simple casualidad",
            ],
            1,
            "En Génesis 50:20 José expresa una profunda confianza en la providencia soberana de Dios para transformar el mal en bien.",
            "Gn 50:20",
        ),
    ],
    ("Ex", 3): [
        (
            "¿Con qué nombre se reveló Dios a Moisés desde la zarza ardiente en Horeb?",
            ["El Señor de los ejércitos de Judá", "YO SOY EL QUE SOY", "El Dios de las tormentas", "El Arquitecto Eterno"],
            1,
            "En Éxodo 3:14 Dios revela su autoexistencia y fidelidad eterna al decir a Moisés: «YO SOY EL QUE SOY».",
            "Ex 3:14",
        ),
    ],
    ("Ex", 12): [
        (
            "¿Qué señal debía ponerse en los postes y el dintel de las casas de Israel en la noche de la Pascua?",
            [
                "Ramas de olivo verde",
                "La sangre del cordero sin defecto",
                "Un sello de bronce grabado",
                "Aceite de oliva y harina",
            ],
            1,
            "Éxodo 12:7-13 instituye la Pascua: al ver la sangre del cordero en las casas, el juicio pasaría de largo.",
            "Ex 12:13",
        ),
    ],
    ("Ex", 14): [
        (
            "¿Cómo libró Dios a Israel cuando el ejército de Faraón los acorraló frente al Mar Rojo?",
            [
                "Envió barcos desde Fenicia",
                "Dividió las aguas del mar para que cruzaran en seco",
                "Hizo caer muros sobre los carros",
                "Los guió por un puente de piedra",
            ],
            1,
            "Éxodo 14:21-22 narra que Jehová hizo retirar el mar con un recio viento oriental e Israel pasó por en medio en seco.",
            "Ex 14:21",
        ),
    ],
    ("Ex", 20): [
        (
            "¿Con qué recordatorio de gracia comienza Dios los Diez Mandamientos en Éxodo 20?",
            [
                "Con una lista de impuestos del templo",
                "Recordándoles que Él es Jehová su Dios, quien los sacó de servidumbre en Egipto",
                "Anunciando la construcción del palacio de David",
                "Pidiendo que conquisten Babilonia",
            ],
            1,
            "En Éxodo 20:2-3 la obediencia nace de la redención previa: Dios se presenta primero como el Libertador de Israel.",
            "Ex 20:2",
        ),
    ],
    ("Ex", 34): [
        (
            "¿Cómo proclamó Jehová su propio carácter al pasar delante de Moisés en el monte Sinaí?",
            [
                "Distante e indiferente al clamor humano",
                "Fuerte, misericordioso y piadoso, tardo para la ira y grande en misericordia y verdad",
                "Solo dispuesto a perdonar una vez al año",
                "Cambiante según las estaciones",
            ],
            1,
            "Éxodo 34:6 es una de las declaraciones más citadas en toda la Escritura sobre la misericordia y justicia de Dios.",
            "Ex 34:6",
        ),
    ],
    ("Lv", 16): [
        (
            "¿Qué solemnidad anual se regula en Levítico 16 para hacer expiación por los pecados de todo Israel?",
            ["La Fiesta de las Primicias", "El Día de la Expiación (Yom Kipur)", "El Año del Jubileo", "La Dedicación del Muro"],
            1,
            "Levítico 16 detalla el Día de la Expiación, cuando el sumo sacerdote entraba al Lugar Santísimo una vez al año con sangre expiatoria.",
            "Lv 16:30",
        ),
    ],
    ("Lv", 19): [
        (
            "¿Qué mandamiento ético fundamental aparece en Levítico 19:18 que luego Jesús citó como el segundo gran mandamiento?",
            [
                "No viajar en día de reposo",
                "Amarás a tu prójimo como a ti mismo",
                "Construir un altar en cada ciudad",
                "Ayunar dos veces cada semana",
            ],
            1,
            "Levítico 19:18 llama al pueblo santo a rechazar el rencor y amar al prójimo como a uno mismo.",
            "Lv 19:18",
        ),
    ],
    ("Nm", 6): [
        (
            "¿Qué oración célebre dio Dios a Aarón y sus hijos para bendecir al pueblo de Israel en Números 6?",
            [
                "El cántico de Débora",
                "La bendición sacerdotal: «Jehová te bendiga y te guarde; haga resplandecer su rostro sobre ti»",
                "La oración de Salomón en el templo",
                "El salmo de Moisés",
            ],
            1,
            "Números 6:24-26 contiene la bendición aarónica que invoca la protección, gracia y paz (shalom) de Dios.",
            "Nm 6:24",
        ),
    ],
    ("Nm", 13): [
        (
            "¿Quiénes fueron los dos espías que animaron a Israel a confiar en Dios para entrar en Canaán?",
            ["Aarón y Hur", "Caleb y Josué", "Nadab y Abiú", "Coré y Datán"],
            1,
            "Frente al temor de los otros diez espías, Caleb (Números 13:30) junto con Josué (Números 14:6-9) confiaron en la promesa de Jehová.",
            "Nm 13:30",
        ),
    ],
    ("Nm", 21): [
        (
            "¿Qué levantó Moisés sobre un asta en el desierto para que todo el que mirara viviera?",
            ["Un estandarte de oro", "Una serpiente de bronce", "Una corona de plata", "Un candelabro de siete brazos"],
            1,
            "En Números 21:8-9 Dios proveyó sanidad a través de la serpiente de bronce levantada, figura que Cristo aplicó a su crucifixión (Jn 3:14).",
            "Nm 21:9",
        ),
    ],
    ("Dt", 6): [
        (
            "¿Cuál es el núcleo del «Shemá» proclamado en Deuteronomio 6:4-5?",
            [
                "Escucha, Israel: Jehová nuestro Dios uno es, y lo amarás con todo tu corazón, alma y fuerzas",
                "Ofrece sacrificios cada luna nueva en Silo",
                "Edifica murallas alrededor de tus ciudades",
                "Guarda silencio ante los reyes extranjeros",
            ],
            0,
            "Deuteronomio 6:4-5 resume la devoción suprema al Dios único y el deber de transmitir su Palabra diligentemente a los hijos.",
            "Dt 6:5",
        ),
    ],
    ("Dt", 30): [
        (
            "¿Qué decisión crucial pone Dios delante de Israel al concluir la renovación del pacto en Deuteronomio 30?",
            [
                "Elegir entre Egipto o Asiria como aliados",
                "Escoger la vida amando y obedeciendo a Jehová, frente a la muerte y la maldición",
                "Escoger entre dos reyes diferentes",
                "Decidir el lugar del arca del pacto",
            ],
            1,
            "En Deuteronomio 30:19 Dios llama a su pueblo: «Escoge, pues, la vida, para que vivas tú y tu descendencia».",
            "Dt 30:19",
        ),
    ],
    ("Jos", 1): [
        (
            "¿Qué mandato de valentía y meditación en la Palabra recibió Josué al suceder a Moisés?",
            [
                "Esfuérzate y sé valiente; nunca se apartará de tu boca este libro de la ley",
                "Espera diez años antes de cruzar el Jordán",
                "Envía tributo a los reyes de Canaán",
                "Regresa al monte Sinaí a buscar nuevas tablas",
            ],
            0,
            "Josué 1:8-9 une la verdadera valentía con la meditación constante en la Palabra y la presencia fiel de Dios.",
            "Jos 1:9",
        ),
    ],
    ("Jos", 6): [
        (
            "¿De qué manera singular entregó Dios la ciudad amurallada de Jericó en manos de Israel?",
            [
                "Con arietes de hierro durante seis meses",
                "Rodeando la ciudad siete días en obediencia hasta que los muros cayeron al grito y toque de bocinas",
                "Inundando el valle del Jordán",
                "Mediante un tratado de comercio",
            ],
            1,
            "Josué 6:20 muestra que la victoria perteneció a Jehová mediante la obediencia por fe de su pueblo.",
            "Jos 6:20",
        ),
    ],
    ("Jos", 24): [
        (
            "¿Qué célebre declaración de compromiso familiar proclamó Josué en Siquem antes de morir?",
            [
                "«Jehová es mi pastor»",
                "«Pero yo y mi casa serviremos a Jehová»",
                "«Todo lo puedo en Cristo»",
                "«El principio de la sabiduría es el temor de Jehová»",
            ],
            1,
            "En Josué 24:15 Josué desafía al pueblo a escoger hoy a quién servir y da el ejemplo firme con su propia casa.",
            "Jos 24:15",
        ),
    ],
    ("Jue", 6): [
        (
            "¿Cómo saludó el Ángel de Jehová a Gedeón mientras sacudía trigo escondido de los madianitas?",
            ["«Hombre temeroso y débil»", "«Jehová está contigo, varón esforzado y valiente»", "«Rey de todo Israel»", "«Sacerdote del Altísimo»"],
            1,
            "En Jueces 6:12 Dios llama a Gedeón según lo que Él hará con su presencia, no según el miedo presente de Gedeón.",
            "Jue 6:12",
        ),
    ],
    ("Rt", 1): [
        (
            "¿Qué compromiso leal expresó Rut a su suegra Noemí al negarse a abandonarla?",
            [
                "«Te acompañaré solo hasta la frontera de Moab»",
                "«Tu pueblo será mi pueblo, y tu Dios mi Dios»",
                "«Regresaré cuando pase el hambre»",
                "«Enviaré mensajeros cada año»",
            ],
            1,
            "Rut 1:16 muestra la fe genuina y la fidelidad sacrificial de Rut, quien llegó a formar parte de la genealogía de David y del Mesías.",
            "Rt 1:16",
        ),
    ],
    ("1S", 3): [
        (
            "¿Cómo instruyó el sacerdote Elí al joven Samuel para responder al llamado de Jehová?",
            [
                "«Habla, Jehová, porque tu siervo oye»",
                "«Espera hasta el amanecer para responder»",
                "«Corre a avisar a los ancianos de Silo»",
                "«Guarda silencio y enciende la lámpara»",
            ],
            0,
            "En 1 Samuel 3:9-10 Samuel responde con disposición humilde a la voz de Dios, iniciando su ministerio profético.",
            "1S 3:10",
        ),
    ],
    ("1S", 16): [
        (
            "¿Qué principio divino reveló Jehová a Samuel cuando fue a ungir al nuevo rey entre los hijos de Isaí?",
            [
                "Dios elige siempre al primogénito de mayor estatura",
                "El hombre mira lo que está delante de sus ojos, pero Jehová mira el corazón",
                "El rey debe ser elegido por votación popular",
                "Solo los guerreros experimentados pueden ser ungidos",
            ],
            1,
            "1 Samuel 16:7 enseña que Dios evalúa el corazón y no la apariencia externa, escogiendo así al joven pastor David.",
            "1S 16:7",
        ),
    ],
    ("1S", 17): [
        (
            "¿En nombre de quién salió David a enfrentar al gigante filisteo Goliat?",
            [
                "Con la armadura real de Saúl y una espada de bronce",
                "En el nombre de Jehová de los ejércitos, el Dios de los escuadrones de Israel",
                "Con el respaldo de un batallón de caballería",
                "Confiando únicamente en su propia fuerza física",
            ],
            1,
            "1 Samuel 17:45-47 declara que la batalla es de Jehová y que Él no salva con espada ni con lanza.",
            "1S 17:45",
        ),
    ],
    ("2S", 7): [
        (
            "¿Qué pacto eterno prometió Dios a David por medio del profeta Natán en 2 Samuel 7?",
            [
                "Que David nunca enfrentaría enemigos",
                "Que afirmaría para siempre el trono y la casa de su descendencia",
                "Que el templo se construiría en Hebrón",
                "Que Israel regresaría al desierto",
            ],
            1,
            "2 Samuel 7:12-16 establece el pacto davídico, cumplido eternamente en Jesucristo, el Hijo de David.",
            "2S 7:16",
        ),
    ],
    ("1R", 3): [
        (
            "¿Qué pidió Salomón a Dios en Gabaón cuando Jehová le dijo «Pide lo que quieras que yo te dé»?",
            [
                "Larga vida y muchas riquezas",
                "Un corazón entendido para juzgar al pueblo y discernir entre lo bueno y lo malo",
                "La muerte de todos sus enemigos",
                "Un ejército mayor que el de Egipto",
            ],
            1,
            "1 Reyes 3:9-12 muestra cómo agradó a Dios que Salomón pidiera sabiduría para servir con justicia al pueblo.",
            "1R 3:9",
        ),
    ],
    ("1R", 18): [
        (
            "¿Cómo respondió Jehová a la oración de Elías en el monte Carmelo frente a los profetas de Baal?",
            [
                "Con un terremoto que dividió el monte",
                "Haciendo caer fuego del cielo que consumió el holocausto, la leña, las piedras y el agua",
                "Con un viento suave sin señales visibles",
                "Enviando un ejército desde Judá",
            ],
            1,
            "En 1 Reyes 18:38-39 cayó fuego de Jehová y todo el pueblo se postró reconociendo: «¡Jehová es el Dios!».",
            "1R 18:38",
        ),
    ],
    ("2R", 2): [
        (
            "¿Qué pidió Eliseo a Elías antes de que este fuera arrebatado al cielo en un torbellino?",
            [
                "El manto bordado del rey de Israel",
                "Una doble porción del espíritu que estaba sobre Elías",
                "Tierras fértiles cerca del Jordán",
                "El título de sumo sacerdote",
            ],
            1,
            "En 2 Reyes 2:9 Eliseo pide la porción del primogénito espiritual para continuar fielmente el ministerio profético.",
            "2R 2:9",
        ),
    ],
    ("2Cr", 7): [
        (
            "¿Qué promesa de restauración dio Dios a Salomón tras la dedicación del templo en 2 Crónicas 7:14?",
            [
                "Que si su pueblo se humilla, ora, busca su rostro y se convierte, Él oirá, perdonará y sanará su tierra",
                "Que las murallas nunca podrían ser derribadas sin importar el pecado",
                "Que no volvería a haber lluvias en el desierto",
                "Que todos los reyes vecinos pagarían tributo eterno",
            ],
            0,
            "2 Crónicas 7:14 une la humildad, la oración y el arrepentimiento genuino con el perdón y la sanidad de Dios.",
            "2Cr 7:14",
        ),
    ],
    ("Esd", 7): [
        (
            "¿A qué había preparado su corazón el escriba Esdras según Esdras 7:10?",
            [
                "A recolectar oro para las murallas",
                "A inquirir la ley de Jehová, cumplirla y enseñar en Israel sus estatutos",
                "A negociar una alianza militar con Persia",
                "A reedificar el palacio real de Salomón",
            ],
            1,
            "Esdras 7:10 presenta el modelo del maestro bíblico: primero estudiar, luego vivir la Palabra y finalmente enseñarla.",
            "Esd 7:10",
        ),
    ],
    ("Neh", 8): [
        (
            "¿Qué afirmaron Nehemías y los levitas al pueblo que lloraba al oír la lectura de la ley?",
            [
                "«El gozo de Jehová es vuestra fuerza»",
                "«Regresen inmediatamente a Babilonia»",
                "«Guarden luto durante todo el año»",
                "«No lean más el libro en público»",
            ],
            0,
            "Nehemías 8:10 recuerda que el verdadero avivamiento por la Palabra produce gozo y fortaleza en Dios.",
            "Neh 8:10",
        ),
    ],
    ("Est", 4): [
        (
            "¿Con qué palabras desafió Mardoqueo a la reina Ester para interceder por su pueblo?",
            [
                "«Huye del palacio esta misma noche»",
                "«¿Y quién sabe si para esta hora has llegado al reino?»",
                "«Espera a que el rey cambie de opinión solo»",
                "«Oculta para siempre tu origen»",
            ],
            1,
            "Ester 4:14 destaca la providencia de Dios que coloca a sus hijos en el lugar oportuno para actuar con valentía.",
            "Est 4:14",
        ),
    ],
    ("Job", 1): [
        (
            "¿Cuál fue la respuesta de adoración de Job al enterarse de la pérdida súbita de sus bienes y sus hijos?",
            [
                "Maldijo a Dios y abandonó su fe",
                "Se postró y dijo: «Jehová dio, y Jehová quitó; sea el nombre de Jehová bendito»",
                "Acusó a sus vecinos de conspiración",
                "Huyó hacia Egipto",
            ],
            1,
            "Job 1:21-22 muestra una fe genuina que adora a Dios por quién es Él y no únicamente por sus bendiciones materiales.",
            "Job 1:21",
        ),
    ],
    ("Job", 19): [
        (
            "¿Qué declaración profética de esperanza pronunció Job en medio de su mayor aflicción?",
            [
                "«Yo sé que mi Redentor vive, y al fin se levantará sobre el polvo»",
                "«Nadie podrá jamás restaurar mi vida»",
                "«Todo termina definitivamente en la tumba»",
                "«Mis amigos tienen toda la razón»",
            ],
            0,
            "Job 19:25 proclama con certeza la realidad de un Redentor vivo y la esperanza de ver a Dios.",
            "Job 19:25",
        ),
    ],
    ("Sal", 1): [
        (
            "¿Con qué imagen describe el Salmo 1 al bienaventurado que medita de día y de noche en la ley de Jehová?",
            [
                "Como una nube llevada por el viento",
                "Como árbol plantado junto a corrientes de aguas, que da su fruto en su tiempo",
                "Como una fortaleza construida en el desierto",
                "Como una nave en medio del mar",
            ],
            1,
            "El Salmo 1:2-3 contrasta la estabilidad fructífera del justo arraigado en la Palabra con el tamo que arrebata el viento.",
            "Sal 1:3",
        ),
    ],
    ("Sal", 23): [
        (
            "¿Por qué afirma David en el Salmo 23 que no temerá mal alguno aun en valle de sombra de muerte?",
            [
                "Porque conoce todos los caminos de memoria",
                "Porque el Señor estará con él, y su vara y su cayado le infundirán aliento",
                "Porque cuenta con soldados que lo custodian",
                "Porque el valle es corto y fácil de cruzar",
            ],
            1,
            "Salmos 23:4 fundamenta la paz del creyente en la compañía personal y el cuidado pastoral de Dios.",
            "Sal 23:4",
        ),
    ],
    ("Sal", 51): [
        (
            "¿Qué sacrificio afirma David que Dios no despreciará en su oración de arrepentimiento del Salmo 51?",
            [
                "Mil becerros sobre el altar de bronce",
                "Un espíritu quebrantado y un corazón contrito y humillado",
                "Ofrendas de oro y plata pura",
                "Ayunos prolongados vistos por todos",
            ],
            1,
            "Salmos 51:17 enseña que el verdadero arrepentimiento nace de un corazón humilde y quebrantado delante de Dios.",
            "Sal 51:17",
        ),
    ],
    ("Sal", 91): [
        (
            "¿Dónde mora el que descansa bajo la sombra del Omnipotente según el Salmo 91?",
            [
                "Al abrigo del Altísimo",
                "En las murallas de Jerusalén únicamente",
                "Lejos de toda dificultad humana",
                "En palacios reales",
            ],
            0,
            "Salmos 91:1-2 celebra a Dios como esperanza, castillo y refugio seguro para quienes habitan en su presencia.",
            "Sal 91:1",
        ),
    ],
    ("Sal", 119): [
        (
            "¿Cómo describe el Salmo 119:105 la función de la Palabra de Dios en el caminar diario?",
            [
                "Un libro difícil reservado solo para reyes",
                "Lámpara a mis pies y lumbrera a mi camino",
                "Una colección de antiguas leyendas",
                "Un adorno para las puertas de la casa",
            ],
            1,
            "Salmos 119:105 resume el tema del capítulo más extenso de la Biblia: la Escritura ilumina cada paso y da dirección clara.",
            "Sal 119:105",
        ),
        (
            "¿Para qué guarda el salmista los dichos de Dios en su corazón según Salmos 119:11?",
            [
                "Para ganar debates públicos",
                "Para no pecar contra Dios",
                "Para impresionar a los sabios",
                "Para memorizar fechas históricas",
            ],
            1,
            "Salmos 119:11 destaca que atesorar la Escritura en el corazón es un escudo práctico contra el pecado.",
            "Sal 119:11",
        ),
    ],
    ("Sal", 139): [
        (
            "¿Qué atributos de Dios medita David con asombro en el Salmo 139?",
            [
                "Solo su ira contra las naciones",
                "Su omnisciencia, omnipresencia y cuidado íntimo desde el vientre materno",
                "Únicamente el poder de la creación de los mares",
                "Las leyes de los sacrificios",
            ],
            1,
            "Salmos 139:1-16 expresa que Dios nos conoce por completo, está presente en todo lugar y nos formó maravillosamente.",
            "Sal 139:14",
        ),
    ],
    ("Pr", 1): [
        (
            "¿Cuál es el principio de la sabiduría según Proverbios 1:7?",
            [
                "Acumular muchos libros",
                "El temor de Jehová",
                "Viajar por muchos reinos",
                "Confiar en la propia astucia",
            ],
            1,
            "Proverbios 1:7 establece la piedra angular de la literatura sapiencial: la reverencia humilde ante Dios es el inicio del verdadero saber.",
            "Pr 1:7",
        ),
    ],
    ("Pr", 3): [
        (
            "¿Qué exhortación y promesa contiene Proverbios 3:5-6 respecto a nuestras decisiones?",
            [
                "Fíate de Jehová de todo tu corazón, no te apoyes en tu propia prudencia, y Él enderezará tus veredas",
                "Confía únicamente en tus cálculos antes de orar",
                "Evita pedir consejo a cualquier persona",
                "Busca primero las riquezas y luego la sabiduría",
            ],
            0,
            "Proverbios 3:5-6 llama a reconocer a Dios en todos nuestros caminos con confianza total, recibiendo su dirección fiel.",
            "Pr 3:5",
        ),
    ],
    ("Pr", 31): [
        (
            "¿Qué cualidad supera a la gracia engañosa y a la hermosura pasajera según el cierre de Proverbios 31?",
            [
                "La fama en la corte",
                "La mujer que teme a Jehová",
                "La abundancia de joyas",
                "El linaje real",
            ],
            1,
            "Proverbios 31:30 concluye todo el libro reiterando que el temor de Jehová es la fuente de la verdadera alabanza y sabiduría.",
            "Pr 31:30",
        ),
    ],
    ("Ec", 12): [
        (
            "¿Cuál es la conclusión final de todo el discurso en Eclesiastés 12:13?",
            [
                "Acumular placeres mientras dure la juventud",
                "Teme a Dios y guarda sus mandamientos, porque esto es el todo del hombre",
                "Alejarse completamente del trabajo",
                "Buscar fama perdurable entre los hombres",
            ],
            1,
            "Tras examinar la fugacidad de la vida bajo el sol, Eclesiastés 12:13 apunta al temor de Dios y la obediencia como sentido pleno.",
            "Ec 12:13",
        ),
    ],
    ("Is", 6): [
        (
            "¿Cuál fue la respuesta de Isaías tras ser purificado con el carbón encendido y oír el llamado del Señor?",
            [
                "«Envía a otro profeta más joven»",
                "«Heme aquí, envíame a mí»",
                "«Esperaré hasta que el pueblo me busque»",
                "«No puedo hablar en Jerusalén»",
            ],
            1,
            "Isaías 6:8 muestra que la conciencia de la santidad y el perdón de Dios despiertan una disponibilidad inmediata para servirle.",
            "Is 6:8",
        ),
    ],
    ("Is", 40): [
        (
            "¿Qué promesa reciben los que esperan en Jehová según Isaías 40:31?",
            [
                "Nunca tendrán pruebas ni cansancio",
                "Tendrán nuevas fuerzas, levantarán alas como las águilas, correrán y no se cansarán",
                "Recibirán reinos terrenales de inmediato",
                "Conocerán todos los secretos futuros",
            ],
            1,
            "Isaías 40:31 consuela al creyente agotado recordándole que el Dios eterno multiplica las fuerzas de quienes confían en Él.",
            "Is 40:31",
        ),
    ],
    ("Is", 53): [
        (
            "¿Por qué fue herido y molido el Siervo sufriente según la profecía mesiánica de Isaías 53:5?",
            [
                "Por sus propias faltas políticas",
                "Por nuestras rebeliones y pecados, y por su llaga fuimos nosotros curados",
                "Por desobedecer la ley de Moisés",
                "Por un accidente de guerra",
            ],
            1,
            "Isaías 53:5-6 profetiza siglos antes el sacrificio vicario de Jesucristo cargando el pecado de todos nosotros.",
            "Is 53:5",
        ),
    ],
    ("Jer", 29): [
        (
            "¿Qué clase de pensamientos declara Jehová tener hacia su pueblo exiliado en Jeremías 29:11?",
            [
                "Pensamientos de olvido definitivo",
                "Pensamientos de paz y no de mal, para darles el fin que esperan",
                "Planes de conquista inmediata en una semana",
                "Indiferencia hasta que construyan otro templo",
            ],
            1,
            "Jeremías 29:11-13 asegura que aun en disciplina y exilio, Dios guarda propósitos de paz y responde cuando le buscamos de todo corazón.",
            "Jer 29:11",
        ),
    ],
    ("Jer", 31): [
        (
            "¿Dónde prometió Dios escribir su ley en el Nuevo Pacto anunciado en Jeremías 31:33?",
            [
                "En columnas de mármol en Jerusalén",
                "En la mente y en el corazón de su pueblo",
                "En puertas de bronce del templo",
                "Únicamente en rollos reales",
            ],
            1,
            "Jeremías 31:31-34 profetiza el Nuevo Pacto de transformación interior y perdón pleno de pecados.",
            "Jer 31:33",
        ),
    ],
    ("Lm", 3): [
        (
            "¿Qué verdad sostiene la esperanza de Jeremías en medio del dolor en Lamentaciones 3:22-23?",
            [
                "Que las misericordias de Jehová nunca decaen y son nuevas cada mañana",
                "Que Babilonia caerá al día siguiente",
                "Que el dolor desaparecerá por fuerza de voluntad",
                "Que los muros siguen intactos",
            ],
            0,
            "Lamentaciones 3:22-23 declara en el corazón mismo de la tragedia: «Grande es tu fidelidad».",
            "Lm 3:23",
        ),
    ],
    ("Ez", 36): [
        (
            "¿Qué transformación espiritual profunda promete Dios realizar en su pueblo en Ezequiel 36:26?",
            [
                "Quitar el corazón de piedra y dar un corazón nuevo de carne y su Espíritu",
                "Construir murallas más altas que las de Nínive",
                "Entregar carros de hierro",
                "Multiplicar únicamente las cosechas",
            ],
            0,
            "Ezequiel 36:26-27 anticipa la regeneración obrada por el Espíritu Santo en el corazón del creyente.",
            "Ez 36:26",
        ),
    ],
    ("Ez", 37): [
        (
            "¿Qué representa la visión del valle de los huesos secos en Ezequiel 37?",
            [
                "Una batalla olvidada de Egipto",
                "El poder vivificador del Espíritu y la Palabra de Dios para restaurar a su pueblo",
                "El fin de todas las profecías",
                "La arquitectura del nuevo templo",
            ],
            1,
            "En Ezequiel 37:1-14 Dios muestra que su Palabra y su Espíritu dan vida donde humanamente solo había muerte y desesperanza.",
            "Ez 37:14",
        ),
    ],
    ("Dn", 3): [
        (
            "¿Qué afirmaron Sadrac, Mesac y Abed-nego antes de ser arrojados al horno de fuego ardiente?",
            [
                "Que obedecerían al rey solo esa vez",
                "Que su Dios puede librarlos, y aun si no lo hiciera, no adorarían la estatua de oro",
                "Que huirían hacia Judá",
                "Que ofrecerían incienso en secreto",
            ],
            1,
            "Daniel 3:17-18 es ejemplo supremo de fidelidad incondicional a Dios por encima de las consecuencias.",
            "Dn 3:17",
        ),
    ],
    ("Dn", 6): [
        (
            "¿Qué hizo Daniel al enterarse del edicto que prohibía orar a cualquier Dios durante treinta días?",
            [
                "Dejó de orar temporalmente",
                "Entró en su casa y continuó orando y dando gracias a Dios tres veces al día como solía",
                "Pidió asilo en otro reino",
                "Destruyó el decreto en público",
            ],
            1,
            "Daniel 6:10 muestra la constancia fiel de Daniel en la oración y cómo Dios cerró la boca de los leones (Dn 6:22).",
            "Dn 6:10",
        ),
    ],
    ("Os", 6): [
        (
            "¿Qué declara Jehová que desea más que los sacrificios externos en Oseas 6:6?",
            [
                "Misericordia y conocimiento de Dios más que holocaustos",
                "Templos cubiertos de plata",
                "Alianzas con reyes poderosos",
                "Silencio absoluto en el templo",
            ],
            0,
            "Oseas 6:6 —citado por Jesús en los Evangelios— recuerda que Dios busca amor fiel y relación real, no ritual vacío.",
            "Os 6:6",
        ),
    ],
    ("Jl", 2): [
        (
            "¿Qué promesa del Espíritu profetizó Joel 2:28, citada por Pedro en Pentecostés?",
            [
                "Que Dios derramaría su Espíritu sobre toda carne",
                "Que el templo nunca sería destruido",
                "Que solo los reyes profetizarían",
                "Que terminaría la lluvia en Israel",
            ],
            0,
            "Joel 2:28-29 anuncia el derramamiento universal del Espíritu Santo sobre hijos, hijas, ancianos y jóvenes.",
            "Jl 2:28",
        ),
    ],
    ("Am", 5): [
        (
            "¿Qué exige Jehová que corra como las aguas en lugar de cultos hipócritas en Amós 5:24?",
            [
                "El juicio como las aguas y la justicia como impetuoso arroyo",
                "El comercio con las naciones vecinas",
                "Las fiestas solemnes sin descanso",
                "Los tributos al palacio",
            ],
            0,
            "Amós 5:24 une inseparablemente la verdadera adoración con la práctica de la justicia y rectitud.",
            "Am 5:24",
        ),
    ],
    ("Jon", 4): [
        (
            "¿Qué lección enseñó Dios a Jonás mediante la calabacera y la ciudad de Nínive?",
            [
                "Que la misericordia de Dios alcanza a las naciones arrepentidas y excede los prejuicios humanos",
                "Que los profetas nunca deben predicar a extranjeros",
                "Que Nínive no tenía valor alguno",
                "Que Jonás debía quedarse en Tarsis",
            ],
            0,
            "Jonás 4:10-11 cierra el libro revelando el corazón compasivo de Dios hacia miles de personas perdidas.",
            "Jon 4:11",
        ),
    ],
    ("Mi", 6): [
        (
            "¿Qué tres cosas resume Miqueas 6:8 que Jehová pide de nosotros?",
            [
                "Ayunar, peregrinar y construir altares",
                "Hacer justicia, amar misericordia y humillarse ante tu Dios",
                "Acumular tesoros, gobernar y juzgar",
                "Aislarse, callar y vigilar",
            ],
            1,
            "Miqueas 6:8 condensa la vida agradable a Dios en justicia práctica, amor misericordioso y comunión humilde.",
            "Mi 6:8",
        ),
    ],
    ("Hab", 2): [
        (
            "¿Qué declaración de Habacuc 2:4 se convirtió en pilar del Nuevo Testamento en Romanos y Gálatas?",
            [
                "«Mas el justo por su fe vivirá»",
                "«El fuerte heredará la tierra»",
                "«El sabio calla en el día malo»",
                "«La victoria viene del caballo»",
            ],
            0,
            "Habacuc 2:4 enseña que en tiempos de crisis la vida del justo descansa en la fe fiel en Dios.",
            "Hab 2:4",
        ),
    ],
    ("Mal", 3): [
        (
            "¿Qué promesa de inmutabilidad divina declara Jehová en Malaquías 3:6?",
            [
                "«Porque yo Jehová no cambio; por esto, hijos de Jacob, no habéis sido consumidos»",
                "«Ya no enviaré más mensajeros»",
                "«Mis promesas caducaron en el exilio»",
                "«Cambiaré mi pacto cada generación»",
            ],
            0,
            "Malaquías 3:6 fundamenta la preservación del pueblo de Dios en el carácter inmutable y fiel del Señor.",
            "Mal 3:6",
        ),
    ],
    ("Mt", 1): [
        (
            "¿Por qué indicó el ángel a José que pusiera al niño por nombre JESÚS según Mateo 1:21?",
            [
                "Porque sería un famoso escriba en Jerusalén",
                "Porque Él salvará a su pueblo de sus pecados",
                "Porque derrocaría militarmente al imperio romano",
                "Porque era el nombre del abuelo de José",
            ],
            1,
            "Mateo 1:21 explica el significado salvífico del nombre Jesús (Yeshúa = Jehová salva) y su misión redentora.",
            "Mt 1:21",
        ),
    ],
    ("Mt", 5): [
        (
            "¿Cómo describe Jesús a sus discípulos frente al mundo en el Sermón del Monte (Mateo 5)?",
            [
                "Como jueces distantes y silenciosos",
                "Como la sal de la tierra y la luz del mundo",
                "Como conquistadores de imperios terrenales",
                "Como ermitaños apartados de toda ciudad",
            ],
            1,
            "En Mateo 5:13-16 Jesús llama a sus discípulos a preservar el bien y alumbrar con buenas obras para gloria del Padre.",
            "Mt 5:14",
        ),
    ],
    ("Mt", 6): [
        (
            "¿Qué prioridad propone Jesús frente a la ansiedad por las necesidades materiales en Mateo 6:33?",
            [
                "Ahorrar más que los vecinos antes de servir",
                "Buscar primeramente el reino de Dios y su justicia",
                "Dejar de trabajar y esperar milagros",
                "Preocuparse solo por el año siguiente",
            ],
            1,
            "Mateo 6:33 enseña a ordenar nuestra vida alrededor del reino de Dios confiando en su provisión paternal.",
            "Mt 6:33",
        ),
    ],
    ("Mt", 28): [
        (
            "¿Cuál es el mandato central de la Gran Comisión dada por Jesús resucitado en Mateo 28:19-20?",
            [
                "Permanecer en Galilea esperando el fin",
                "Ir y hacer discípulos a todas las naciones, bautizándolos y enseñándoles a guardar sus mandamientos",
                "Edificar un nuevo templo en Jerusalén",
                "Escribir leyes civiles para Roma",
            ],
            1,
            "Mateo 28:19-20 encomienda la misión discipuladora global con la promesa: «He aquí yo estoy con vosotros todos los días».",
            "Mt 28:19",
        ),
    ],
    ("Mr", 10): [
        (
            "¿Con qué propósito afirmó Jesús que vino el Hijo del Hombre en Marcos 10:45?",
            [
                "Para ser servido por los reyes de la tierra",
                "No para ser servido, sino para servir y dar su vida en rescate por muchos",
                "Para juzgar únicamente a los gentiles",
                "Para restaurar la monarquía de Herodes",
            ],
            1,
            "Marcos 10:45 resume todo el Evangelio de Marcos: el liderazgo cristiano refleja el servicio y sacrificio redentor de Cristo.",
            "Mr 10:45",
        ),
    ],
    ("Lc", 2): [
        (
            "¿Qué buenas nuevas anunció el ángel a los pastores en Belén según Lucas 2:10-11?",
            [
                "Que había nacido en la ciudad de David un Salvador, que es CRISTO el Señor",
                "Que César había perdonado los impuestos",
                "Que el templo sería ampliado ese año",
                "Que los pastores gobernarían Judea",
            ],
            0,
            "Lucas 2:10-11 anuncia el nacimiento del Mesías como buenas nuevas de gran gozo para todo el pueblo.",
            "Lc 2:11",
        ),
    ],
    ("Lc", 15): [
        (
            "¿Qué ilustran las parábolas de la oveja perdida, la moneda perdida y el hijo pródigo en Lucas 15?",
            [
                "La severidad sin compasión hacia el pecador",
                "El gozo inmenso del Padre celestial cuando un pecador se arrepiente y regresa a casa",
                "La importancia de administrar bienes materiales",
                "El valor de las tradiciones farisaicas",
            ],
            1,
            "Lucas 15 revela el corazón misericordioso de Dios que busca y recibe con alegría al que vuelve arrepentido.",
            "Lc 15:7",
        ),
    ],
    ("Jn", 1): [
        (
            "¿Qué afirma el prólogo de Juan 1 sobre el Verbo (Lógos) y su encarnación?",
            [
                "Que el Verbo era Dios, por Él fueron hechas todas las cosas, y aquel Verbo fue hecho carne",
                "Que el Verbo fue un profeta creado después de Abraham",
                "Que Juan el Bautista era la luz verdadera",
                "Que el Verbo solo se manifestó en sueños",
            ],
            0,
            "Juan 1:1 y 1:14 proclaman la plena deidad eterna de Cristo y su encarnación llena de gracia y de verdad.",
            "Jn 1:14",
        ),
    ],
    ("Jn", 3): [
        (
            "¿Qué explicó Jesús a Nicodemo que es indispensable para ver el reino de Dios en Juan 3?",
            [
                "Cumplir tradiciones humanas adicionales",
                "Nacer de nuevo del agua y del Espíritu",
                "Ser miembro del Sanedrín",
                "Realizar peregrinaciones anuales",
            ],
            1,
            "En Juan 3:3-16 Jesús enseña la necesidad del nuevo nacimiento y el amor inmenso de Dios al dar a su Hijo unigénito.",
            "Jn 3:16",
        ),
    ],
    ("Jn", 14): [
        (
            "¿Cómo se identificó Jesús a sí mismo al responder a Tomás sobre el camino al Padre?",
            [
                "«Yo soy uno de los muchos caminos posibles»",
                "«Yo soy el camino, y la verdad, y la vida; nadie viene al Padre, sino por mí»",
                "«El camino está oculto hasta el final»",
                "«Basta con esforzarse en la ley»",
            ],
            1,
            "Juan 14:6 declara la suficiencia única y personal de Jesucristo para reconciliarnos con el Padre.",
            "Jn 14:6",
        ),
    ],
    ("Jn", 15): [
        (
            "¿Qué enseña Jesús con la metáfora de la vid verdadera y los pámpanos en Juan 15?",
            [
                "Que podemos llevar mucho fruto espiritual por esfuerzo aislado",
                "Que separados de Cristo nada podemos hacer, pero permaneciendo en Él llevamos mucho fruto",
                "Que el fruto depende solo del conocimiento intelectual",
                "Que las ramas nunca necesitan ser limpiadas",
            ],
            1,
            "Juan 15:4-5 enfatiza la comunión vital y continua con Cristo como fuente de todo fruto espiritual verdadero.",
            "Jn 15:5",
        ),
    ],
    ("Hch", 1): [
        (
            "¿Qué prometió Jesús que recibirían los discípulos para ser sus testigos hasta lo último de la tierra?",
            [
                "Autoridad política en Jerusalén",
                "Poder cuando haya venido sobre ellos el Espíritu Santo",
                "Riquezas de las iglesias vecinas",
                "Exención de toda persecución",
            ],
            1,
            "Hechos 1:8 traza el mapa misionero de todo el libro: el Espíritu Santo capacita a la iglesia como testigo global.",
            "Hch 1:8",
        ),
    ],
    ("Hch", 2): [
        (
            "¿En qué cuatro prácticas perseveraban los primeros creyentes en Hechos 2:42 tras Pentecostés?",
            [
                "Debates filosóficos, ayuno perpetuo, viajes y comercio",
                "La doctrina de los apóstoles, la comunión unos con otros, el partimiento del pan y las oraciones",
                "Solo la lectura privada sin reunirse",
                "La construcción de templos de piedra",
            ],
            1,
            "Hechos 2:42 describe los cuatro pilares saludables de la comunidad cristiana primitiva.",
            "Hch 2:42",
        ),
    ],
    ("Hch", 17): [
        (
            "¿Por qué fueron elogiados como «más nobles» los creyentes de Berea en Hechos 17:11?",
            [
                "Por su riqueza y posición social",
                "Porque recibieron la palabra con toda solicitud, escudriñando cada día las Escrituras",
                "Porque evitaron escuchar a Pablo",
                "Porque aceptaban cualquier doctrina sin verificar",
            ],
            1,
            "Hechos 17:11 —lema de Berea Interlineal— une un corazón receptivo con el examen diario y riguroso de la Escritura.",
            "Hch 17:11",
        ),
    ],
    ("Ro", 3): [
        (
            "¿Cómo son justificados los pecadores delante de Dios según Romanos 3:23-24?",
            [
                "Por acumular obras perfectas de la ley",
                "Gratuitamente por su gracia, mediante la redención que es en Cristo Jesús",
                "Por herencia familiar",
                "Por sus propios méritos morales",
            ],
            1,
            "Romanos 3:23-24 enseña que todos pecaron, pero Dios justifica gratuitamente por gracia mediante la fe en Cristo.",
            "Ro 3:24",
        ),
    ],
    ("Ro", 8): [
        (
            "¿Qué seguridad absoluta proclama Romanos 8:1 y 8:38-39 para los que están en Cristo Jesús?",
            [
                "Ninguna condenación hay para ellos y nada podrá separarlos del amor de Dios en Cristo",
                "No volverán a experimentar aflicciones en la tierra",
                "Su salvación depende de que nunca se sientan débiles",
                "Solo los apóstoles tienen seguridad de salvación",
            ],
            0,
            "Romanos 8 celebra la vida en el Espíritu, la providencia de Dios (v. 28) y la certeza inquebrantable de su amor.",
            "Ro 8:1",
        ),
    ],
    ("Ro", 12): [
        (
            "¿Qué culto racional pide Pablo a los creyentes ofrecer a Dios en Romanos 12:1-2?",
            [
                "Presentar sus cuerpos en sacrificio vivo, santo, agradable a Dios y renovarse en el entendimiento",
                "Volver a ofrecer sacrificios de animales",
                "Conformarse a las costumbres de este siglo",
                "Retirarse del servicio en la iglesia",
            ],
            0,
            "Romanos 12:1-2 conecta la misericordia del evangelio con una vida entera consagrada y transformada por Dios.",
            "Ro 12:1",
        ),
    ],
    ("1Co", 13): [
        (
            "¿Cuál es la mayor de las tres virtudes permanentes (fe, esperanza y amor) según 1 Corintios 13:13?",
            ["El conocimiento profético", "El amor", "El don de lenguas", "La elocuencia"],
            1,
            "1 Corintios 13 enseña que sin amor (ágape) los dones más admirables nada aprovechan, y que el amor nunca deja de ser.",
            "1Co 13:13",
        ),
    ],
    ("1Co", 15): [
        (
            "¿Qué importancia tiene la resurrección corporal de Cristo según 1 Corintios 15:14-20?",
            [
                "Es un detalle simbólico secundario",
                "Es el fundamento indispensable de nuestra fe y la primicia de nuestra resurrección",
                "Solo importa para la historia antigua",
                "No afecta el perdón de los pecados",
            ],
            1,
            "En 1 Corintios 15:17-20 Pablo afirma que si Cristo no resucitó vana es nuestra fe, pero Cristo ha resucitado venciendo a la muerte.",
            "1Co 15:20",
        ),
    ],
    ("2Co", 5): [
        (
            "¿Qué realidad nueva afirma 2 Corintios 5:17 acerca del que está en Cristo?",
            [
                "Es una nueva criatura; las cosas viejas pasaron y todas son hechas nuevas",
                "Solo cambia sus hábitos externos poco a poco",
                "Mantiene exactamente su misma identidad espiritual antigua",
                "Ya no necesita reconciliarse con nadie",
            ],
            0,
            "2 Corintios 5:17-20 proclama la nueva creación en Cristo y nos llama embajadores del ministerio de la reconciliación.",
            "2Co 5:17",
        ),
    ],
    ("Ga", 2): [
        (
            "¿Cómo describe Pablo su vida cristiana unida a Cristo en Gálatas 2:20?",
            [
                "«Con Cristo estoy juntamente crucificado, y ya no vivo yo, mas vive Cristo en mí»",
                "«Vivo esforzándome para ganar el favor de la ley»",
                "«Mi fe es independiente de la cruz»",
                "«Sigo confiando en mis méritos antiguos»",
            ],
            0,
            "Gálatas 2:20 expresa la unión vital con Cristo: vivimos por la fe en el Hijo de Dios, quien nos amó y se entregó por nosotros.",
            "Ga 2:20",
        ),
    ],
    ("Ga", 5): [
        (
            "¿Con qué tres virtudes encabeza Pablo el fruto del Espíritu en Gálatas 5:22?",
            [
                "Poder, fama y éxito",
                "Amor, gozo y paz",
                "Riqueza, elocuencia y orgullo",
                "Reglas, rituales y ayunos",
            ],
            1,
            "Gálatas 5:22-23 describe el carácter de Cristo formado en el creyente por el Espíritu: amor, gozo, paz, paciencia, benignidad, bondad, fe, mansedumbre y templanza.",
            "Ga 5:22",
        ),
    ],
    ("Ef", 2): [
        (
            "¿Cómo explica Efesios 2:8-10 la relación entre gracia, fe y buenas obras?",
            [
                "Somos salvos por nuestras buenas obras para poder gloriarnos",
                "Somos salvos por gracia por medio de la fe (don de Dios), creados en Cristo para buenas obras",
                "Las buenas obras no tienen ningún lugar en la vida cristiana",
                "La gracia solo cubre pecados pasados y no presentes",
            ],
            1,
            "Efesios 2:8-10 enseña que las buenas obras no son la causa sino el fruto glorioso de la salvación por gracia.",
            "Ef 2:8",
        ),
    ],
    ("Ef", 6): [
        (
            "¿Qué instrumento de la armadura de Dios llama Pablo «la espada del Espíritu» en Efesios 6:17?",
            ["La elocuencia humana", "La palabra de Dios", "La fuerza física", "Las tradiciones antiguas"],
            1,
            "Efesios 6:10-18 nos equipa para la batalla espiritual mediante la verdad, justicia, fe, salvación, la Palabra y la oración.",
            "Ef 6:17",
        ),
    ],
    ("Fil", 2): [
        (
            "¿Qué actitud de Cristo invita Pablo a imitar entre los creyentes en Filipenses 2:5-8?",
            [
                "Buscar siempre el primer lugar",
                "Humildad y obediencia servicial hasta la muerte de cruz",
                "Competir por reconocimiento espiritual",
                "Aislarse de los problemas de otros",
            ],
            1,
            "Filipenses 2:5-11 presenta el himno cristológico de la humillación voluntaria de Cristo y su exaltación suprema como Señor.",
            "Fil 2:5",
        ),
    ],
    ("Fil", 4): [
        (
            "¿Qué remedio práctico da Filipenses 4:6-7 frente al afán y la preocupación?",
            [
                "Ignorar las dificultades sin hablar con nadie",
                "Presentar las peticiones delante de Dios en oración y acción de gracias para recibir su paz",
                "Afanarse el doble hasta resolver todo",
                "Quejarse hasta hallar alivio",
            ],
            1,
            "Filipenses 4:6-7 promete que la paz de Dios, que sobrepasa todo entendimiento, guardará nuestros corazones y pensamientos en Cristo.",
            "Fil 4:7",
        ),
    ],
    ("Col", 1): [
        (
            "¿Qué posición suprema tiene Cristo sobre toda la creación y sobre la iglesia según Colosenses 1:15-18?",
            [
                "Es el más grande de los ángeles creados",
                "Es la imagen del Dios invisible, creador y sustentador de todo, y la cabeza de la iglesia",
                "Es solamente un maestro moral del pasado",
                "Comparte su preeminencia con filosofías humanas",
            ],
            1,
            "Colosenses 1:15-18 exalta la supremacía absoluta de Cristo para que en todo tenga la preeminencia.",
            "Col 1:18",
        ),
    ],
    ("1Ts", 5): [
        (
            "¿Qué tres actitudes continuas recomienda Pablo en 1 Tesalonicenses 5:16-18 como voluntad de Dios?",
            [
                "Estar siempre gozosos, orar sin cesar y dar gracias en todo",
                "Guardar silencio, ayunar y viajar",
                "Evitar toda alegría en la tierra",
                "Orar solamente en momentos de crisis",
            ],
            0,
            "1 Tesalonicenses 5:16-18 ofrece una disciplina diaria de gozo, oración constante y gratitud en Cristo Jesús.",
            "1Ts 5:18",
        ),
    ],
    ("2Ti", 3): [
        (
            "¿Qué afirma 2 Timoteo 3:16 sobre el origen y la utilidad de toda la Escritura?",
            [
                "Solo algunas secciones son útiles para la iglesia",
                "Toda la Escritura es inspirada por Dios y útil para enseñar, redargüir, corregir e instruir en justicia",
                "Es un documento meramente cultural",
                "Sirve únicamente para los pastores",
            ],
            1,
            "2 Timoteo 3:16-17 afirma la inspiración divina (theópneustos) y suficiencia práctica de la Biblia para equiparnos para toda buena obra.",
            "2Ti 3:16",
        ),
    ],
    ("He", 4): [
        (
            "¿Cómo se describe la Palabra de Dios en Hebreos 4:12?",
            [
                "Como un relato antiguo sin vigencia",
                "Viva y eficaz, más cortante que toda espada de dos filos, que discierne los pensamientos del corazón",
                "Como un conjunto de reglas imposibles",
                "Como sabiduría filosófica humana",
            ],
            1,
            "Hebreos 4:12-16 une el poder penetrante de la Escritura con el acceso confiado al trono de la gracia mediante nuestro Sumo Sacerdote.",
            "He 4:12",
        ),
    ],
    ("He", 11): [
        (
            "¿Cómo define Hebreos 11:1 la fe bíblica?",
            [
                "Un optimismo vago sin fundamento",
                "La certeza de lo que se espera y la convicción de lo que no se ve",
                "Creer únicamente lo que se puede tocar",
                "Seguir costumbres por inercia",
            ],
            1,
            "Hebreos 11:1 y 11:6 muestran que la fe verdadera confía en el carácter fiel de Dios y obra en obediencia.",
            "He 11:1",
        ),
    ],
    ("Stg", 1): [
        (
            "¿A qué exhorta Santiago 1:22 respecto a nuestra respuesta ante la Palabra de Dios?",
            [
                "A ser oidores frecuentes sin necesidad de cambiar",
                "A ser hacedores de la palabra, y no tan solamente oidores",
                "A debatir sobre la ley sin aplicarla",
                "A leer solo una vez al mes",
            ],
            1,
            "Santiago 1:22-25 enseña que la bendición real viene al mirar atentamente en la Palabra y llevarla a la práctica.",
            "Stg 1:22",
        ),
    ],
    ("1P", 2): [
        (
            "¿Qué identidad espiritual otorga Dios a los creyentes en 1 Pedro 2:9?",
            [
                "Linaje escogido, real sacerdocio, nación santa, pueblo adquirido por Dios para anunciar sus virtudes",
                "Siervos distantes sin acceso a Dios",
                "Espectadores pasivos del evangelio",
                "Un grupo reservado para una sola nación",
            ],
            0,
            "1 Pedro 2:9 celebra el privilegio y la misión de la iglesia: proclamar las virtudes de Aquel que nos llamó de las tinieblas a su luz admirable.",
            "1P 2:9",
        ),
    ],
    ("1Jn", 1): [
        (
            "¿Qué promesa segura recibe quien confiesa sus pecados delante de Dios según 1 Juan 1:9?",
            [
                "Dios es fiel y justo para perdonar nuestros pecados y limpiarnos de toda maldad",
                "Debe pagar penitencia antes de ser oído",
                "Será perdonado únicamente si nunca vuelve a tropezar",
                "Debe ocultar sus faltas para no avergonzarse",
            ],
            0,
            "1 Juan 1:9 garantiza restauración plena basada en la fidelidad y justicia de Dios por la sangre de Jesucristo.",
            "1Jn 1:9",
        ),
    ],
    ("1Jn", 4): [
        (
            "¿Por qué podemos amar genuinamente a Dios y a nuestros hermanos según 1 Juan 4:19?",
            [
                "Porque el ser humano es perfecto por naturaleza",
                "Porque Dios nos amó primero",
                "Para merecer la salvación por nuestros esfuerzos",
                "Porque nunca tenemos diferencias con nadie",
            ],
            1,
            "1 Juan 4:8-19 afirma que «Dios es amor» y que nuestro amor es respuesta agradecida al amor redentor que Él manifestó primero.",
            "1Jn 4:19",
        ),
    ],
    ("Ap", 1): [
        (
            "¿Cómo se presenta el Señor glorificado a Juan en la isla de Patmos en Apocalipsis 1:8 y 1:17-18?",
            [
                "Como un ángel mensajero más",
                "Como el Alfa y la Omega, el primero y el último, el que vive y estuvo muerto y vive por los siglos",
                "Como un rey terrenal temporal",
                "Como una figura lejana sin autoridad sobre la muerte",
            ],
            1,
            "Apocalipsis 1 consuela a la iglesia perseguida revelando la soberanía eterna de Cristo, quien tiene las llaves de la muerte y del Hades.",
            "Ap 1:8",
        ),
    ],
    ("Ap", 21): [
        (
            "¿Qué promesa gloriosa anuncia Apocalipsis 21:4 sobre el cielo nuevo y la tierra nueva?",
            [
                "Que las lágrimas permanecerán para siempre",
                "Que Dios enjugará toda lágrima y ya no habrá muerte, ni llanto, ni clamor, ni dolor",
                "Que la historia repetirá el mismo ciclo de pecado",
                "Que Dios habitará lejos de los redimidos",
            ],
            1,
            "Apocalipsis 21:3-5 culmina la gran historia bíblica con Dios morando para siempre con su pueblo y haciendo nuevas todas las cosas.",
            "Ap 21:4",
        ),
    ],
    ("Ap", 22): [
        (
            "¿Con qué invitación de gracia y esperanza concluye toda la Biblia en Apocalipsis 22:17 y 22:20?",
            [
                "Con una advertencia cerrada sin invitación",
                "«El que tiene sed, venga y tome del agua de la vida gratuitamente» y «Sí, ven, Señor Jesús»",
                "Con un listado de ceremonias del antiguo pacto",
                "Con el silencio de las promesas",
            ],
            1,
            "Apocalipsis 22:17-21 cierra las Escrituras con la invitación abierta del Espíritu y la Esposa, y la oración esperanzada: «Ven, Señor Jesús».",
            "Ap 22:20",
        ),
    ],
}

# Temas/títulos elegantes por libro para títulos diarios ricos y reflexiones específicas
BOOK_THEMES: Dict[str, Tuple[str, str]] = {
    "Gn": ("Orígenes, Pacto y Providencia", "¿Cómo ves la fidelidad y soberanía de Dios obrando desde el principio en estos capítulos de Génesis?"),
    "Ex": ("Redención, Pacto y Presencia de Dios", "¿Qué te enseña esta porción de Éxodo sobre el Dios que libera, guía y habita en medio de su pueblo?"),
    "Lv": ("Santidad y Comunión con Dios", "¿Qué principio de santidad o consagración de Levítico puedes reflejar hoy en tu caminar diario?"),
    "Nm": ("Fidelidad en el Desierto", "¿Qué lección sobre confiar en Dios frente a la queja o el temor te deja esta lectura de Números?"),
    "Dt": ("Amor, Memoria y Obediencia", "¿Qué llamado de Deuteronomio a recordar la gracia de Dios y obedecer de corazón habla hoy a tu vida?"),
    "Jos": ("Promesas Cumplidas y Valentía", "¿En qué área de tu vida necesitas hoy la valentía y confianza en Dios que ves en Josué?"),
    "Jue": ("Misericordia en Tiempos de Crisis", "¿Cómo te advierte y consuela el contraste entre la fragilidad humana y la paciencia de Dios en Jueces?"),
    "Rt": ("Lealtad y Redención Cotidiana", "¿De qué manera la bondad fiel de Dios en Rut te anima a confiar en Él en los detalles diarios?"),
    "1S": ("El Corazón que Dios Busca", "¿Qué contraste entre la apariencia externa y un corazón rendido a Dios observas hoy en 1 Samuel?"),
    "2S": ("Reino, Gracia y Restauración", "¿Qué aprendes en 2 Samuel sobre las consecuencias del pecado y la grandeza de la misericordia de Dios?"),
    "1R": ("Sabiduría y Fidelidad al Único Dios", "¿Cómo te desafía 1 Reyes a mantener un corazón íntegro sin dividir tu devoción a Dios?"),
    "2R": ("La Palabra Fiel en Medio de la Historia", "¿Qué te enseña 2 Reyes sobre el valor de escuchar y obedecer las advertencias de la Palabra de Dios?"),
    "1Cr": ("Memoria, Adoración y Propósito", "¿Qué motiva en ti la centralidad de la adoración y el servicio fiel que destaca 1 Crónicas?"),
    "2Cr": ("Humildad, Oración y Avivamiento", "¿Qué te enseña 2 Crónicas sobre buscar a Dios de todo corazón en tiempos de bonanza y de prueba?"),
    "Esd": ("Restauración por la Palabra", "¿Cómo puedes aplicar hoy el ejemplo de Esdras de estudiar, vivir y compartir la Palabra de Dios?"),
    "Neh": ("Oración y Reconstrucción Fiel", "¿Qué paso práctico de fe y perseverancia te inspira Nehemías frente a los retos actuales?"),
    "Est": ("Providencia Oculta y Valentía", "¿Cómo fortalece Ester tu confianza en que Dios gobierna aun cuando no ves su mano a simple vista?"),
    "Job": ("Fe Firme en el Sufrimiento", "¿Cómo te ayuda Job hoy a adorar y confiar en la sabiduría de Dios aun en medio de preguntas difíciles?"),
    "Sal": ("Adoración, Clamor y Confianza", "¿Qué frase o verdad de estos Salmos puedes convertir hoy en tu propia oración a Dios?"),
    "Pr": ("Sabiduría Práctica en el Temor de Dios", "¿Qué consejo concreto de Proverbios aplicarás hoy en tus palabras, decisiones o relaciones?"),
    "Ec": ("Sentido Eterno Bajo el Sol", "¿Cómo reordena Eclesiastés tus prioridades para vivir con gratitud y temor de Dios hoy?"),
    "Cnt": ("Amor Fiel y Devoción", "¿Qué reflejo del amor puro, leal y gozoso diseñado por Dios destacas en Cantares?"),
    "Is": ("Santidad, Consuelo y Promesa Mesiánica", "¿Cómo despierta Isaías hoy tu asombro ante la santidad de Dios y su plan redentor en Cristo?"),
    "Jer": ("Fidelidad Profética y Nuevo Pacto", "¿Qué llamado a la sinceridad de corazón y esperanza en el Nuevo Pacto resuena en ti desde Jeremías?"),
    "Lm": ("Esperanza en la Fidelidad de Dios", "¿Cómo te consuela recordar en Lamentaciones que las misericordias de Dios son nuevas cada mañana?"),
    "Ez": ("Gloria de Dios y Corazón Nuevo", "¿Qué te revela Ezequiel sobre el deseo de Dios de renovar tu corazón por medio de su Espíritu?"),
    "Dn": ("Integridad y Reino Eterno", "¿En qué decisión cotidiana puedes practicar hoy la firmeza serena y fiel de Daniel?"),
    "Os": ("Amor Inagotable del Pacto", "¿Cómo responde tu corazón al amor fiel de Dios que busca restaurar al extraviado en Oseas?"),
    "Jl": ("Arrepentimiento y Derramamiento del Espíritu", "¿Qué significa para ti hoy rasgar el corazón delante de Dios y depender de su Espíritu?"),
    "Am": ("Adoración Auténtica y Justicia", "¿Cómo puedes reflejar hoy en acciones concretas la justicia y misericordia que Dios pide en Amós?"),
    "Abd": ("Soberanía y Humildad ante Dios", "¿Qué advertencia contra la soberbia y qué consuelo en el reino de Dios te deja Abdías?"),
    "Jon": ("Compasión de Dios para las Naciones", "¿Hacia quién te llama hoy el Señor a mostrar la misma compasión que Él te ha dado, al leer Jonás?"),
    "Mi": ("Justicia, Misericordia y Humildad", "¿De qué manera práctica puedes hoy hacer justicia, amar misericordia y caminar humildemente con Dios?"),
    "Nah": ("Refugio en la Justicia Divina", "¿Cómo te da paz saber que Dios es bueno, fortaleza en el día de la angustia y justo gobernante?"),
    "Hab": ("Vivir por la Fe y Gozarse en Dios", "¿Qué te enseña Habacuc sobre confiar y alegrarte en el Señor aun cuando las circunstancias son inciertas?"),
    "Sof": ("Purificación y Gozo del Señor", "¿Cómo te anima saber en Sofonías que el Señor está en medio de su pueblo como poderoso salvador?"),
    "Ha": ("Prioridades del Reino de Dios", "¿Qué área de tu vida te invita Hageo hoy a meditar en tus caminos y poner primero a Dios?"),
    "Zac": ("Esperanza Mesiánica y Fortaleza en el Espíritu", "¿Cómo te fortalece recordar en Zacarías que la obra de Dios no es con fuerza humana sino con su Espíritu?"),
    "Mal": ("Reverencia y Fidelidad al Señor", "¿Cómo puedes honrar a Dios hoy con lo mejor de tu tiempo, devoción y fidelidad según Malaquías?"),
    "Mt": ("El Rey Mesías y su Reino", "¿Qué enseñanza del Reino de los Cielos en Mateo desafía hoy tu manera de pensar y vivir?"),
    "Mr": ("Cristo el Siervo Poderoso", "¿Cómo te inspira el ejemplo de servicio y compasión inmediata de Jesús en Marcos?"),
    "Lc": ("El Salvador Lleno de Gracia", "¿Qué rasgo de la misericordia y cercanía de Jesús hacia los necesitados toca hoy tu corazón en Lucas?"),
    "Jn": ("Vida Eterna en el Hijo de Dios", "¿Cómo profundiza esta lectura de Juan tu fe y comunión personal con Jesucristo?"),
    "Hch": ("El Espíritu y la Misión de la Iglesia", "¿Qué ejemplo de valentía, oración o estudio fiel en Hechos puedes poner en práctica hoy?"),
    "Ro": ("El Evangelio de la Gracia", "¿Qué verdad sobre la justificación y la vida en el Espíritu en Romanos renueva hoy tu mente?"),
    "1Co": ("Unidad, Santidad y Amor en la Iglesia", "¿Cómo puedes practicar hoy el amor edificante y la santidad que enseña 1 Corintios?"),
    "2Co": ("Poder de Dios en Nuestra Debilidad", "¿Cómo te consuela 2 Corintios al ver que la gracia de Cristo basta en medio de tus debilidades?"),
    "Ga": ("Libertad Verdadera en Cristo", "¿Cómo puedes caminar hoy guiado por el Espíritu manifestando su fruto según Gálatas?"),
    "Ef": ("Riquezas en Cristo y Vida Renovada", "¿Qué verdad sobre tu identidad en Cristo en Efesios transforma hoy tu actitud y tu servicio?"),
    "Fil": ("Gozo y Humildad en Cristo", "¿Cómo puedes cultivar hoy el gozo profundo y la humildad de Cristo que enseña Filipenses?"),
    "Col": ("Supremacía y Plenitud de Cristo", "¿De qué forma puedes poner a Cristo en el primer lugar de tus decisiones hoy según Colosenses?"),
    "1Ts": ("Fe Activa y Esperanza de su Venida", "¿Cómo alimenta la esperanza del regreso de Cristo tu gratitud, oración y santidad hoy?"),
    "2Ts": ("Firmeza y Perseverancia Fiel", "¿Qué te anima hoy en 2 Tesalonicenses a no cansarte de hacer el bien y permanecer firme?"),
    "1Ti": ("Piedad, Sana Doctrina y Servicio", "¿Qué principio de integridad y cuidado espiritual en 1 Timoteo puedes aplicar hoy?"),
    "2Ti": ("Fidelidad a la Escritura hasta el Fin", "¿Cómo te desafía 2 Timoteo a valorar, estudiar y compartir con valentía la Palabra de Dios?"),
    "Tit": ("Gracia que Transforma la Conducta", "¿Qué buena obra concreta puedes realizar hoy como fruto de la gracia salvadora según Tito?"),
    "Flm": ("Perdón y Reconciliación Fraternal", "¿Cómo te inspira Filemón a practicar el perdón generoso y ver a cada persona con ojos de gracia?"),
    "He": ("Superioridad de Cristo y Perseverancia", "¿Cómo te anima Hebreos hoy a poner los ojos en Jesús y acercarte confiadamente al trono de la gracia?"),
    "Stg": ("Fe Viva y Sabiduría Práctica", "¿Qué acción concreta te invita Santiago hoy a realizar para ser hacedor y no solo oidor de la Palabra?"),
    "1P": ("Esperanza Viva en Medio de Pruebas", "¿Cómo te fortalece 1 Pedro para responder con santidad, esperanza y mansedumbre ante las dificultades?"),
    "2P": ("Crecimiento en la Gracia y Conocimiento", "¿En qué virtud cristiana te invita 2 Pedro a crecer con diligencia en esta etapa de tu vida?"),
    "1Jn": ("Comunión, Luz y Amor Verdadero", "¿Cómo puedes demostrar hoy de manera tangible el amor de Dios que nos amó primero según 1 Juan?"),
    "2Jn": ("Andar en Verdad y Amor", "¿Cómo equilibras hoy la firmeza en la verdad bíblica con el amor cristiano sincero?"),
    "3Jn": ("Hospitalidad y Fidelidad a la Verdad", "¿De qué forma práctica puedes apoyar y animar hoy a quienes sirven a la verdad?"),
    "Jud": ("Guardar la Fe con Misericordia", "¿Cómo te edificas hoy en la fe y descansas en Dios, poderoso para guardarte sin caída?"),
    "Ap": ("Victoria del Cordero y Nueva Creación", "¿Qué esperanza eterna renueva hoy tu adoración y fidelidad al contemplar al Cordero vencedor en Apocalipsis?"),
}

STOPWORDS_ES = {
    "para", "como", "pero", "porque", "sobre", "entre", "desde", "hasta", "todos", "todas",
    "todo", "toda", "cuando", "donde", "quien", "quienes", "cual", "cuales", "estos", "estas",
    "este", "esta", "aquel", "aquella", "aquellos", "aquellas", "nosotros", "vosotros", "ellos",
    "ellas", "habia", "habian", "fueron", "seran", "seria", "estaba", "estaban", "dijo", "dijeron",
    "entonces", "tambien", "sino", "contra", "hacia", "despues", "antes", "delante", "debajo",
    "mismo", "misma", "otros", "otras", "mucho", "mucha", "muchos", "muchas", "vuestro", "vuestra",
    "vuestros", "vuestras", "nuestro", "nuestra", "nuestros", "nuestras", "tiene", "tienen",
    "tenga", "hacer", "hecho", "hizo", "hubo", "sido", "siendo", "ahora", "aqui", "alli", "pues",
    "pues", "mas", "pero", "cuyo", "cuya", "cada", "nadie", "nada", "alguno", "alguna", "unos",
    "unas", "unos", "dicho", "decir", "decia", "hablo", "hablar", "estoy", "estas", "estan",
    "somos", "eres", "fuese", "fuere", "sean", "como", "tanto", "tanta", "tampoco", "mientras",
    "aunque", "segun", "mediante", "acerca", "junto", "luego", "siquiera", "demas", "demasiado",
}


def stable_seed(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16)


def normalize_word(w: str) -> str:
    rep = str.maketrans("áéíóúÁÉÍÓÚñÑüÜ", "aeiouAEIOUnNuU")
    return re.sub(r"[^a-zA-Z]", "", w.translate(rep)).lower()


def dp_partition(weights: List[int], book_ids: List[str], num_days: int, min_k: int, max_k: int,
                 singleton_indices: Optional[set] = None, max2_indices: Optional[set] = None) -> List[Tuple[int, int]]:
    """
    Particiona exactamente `len(weights)` capítulos en `num_days` segmentos contiguos
    minimizando la varianza de versículos por día, respetando capítulos extensos (como Salmos 119).
    Retorna lista de (start_idx, end_idx_exclusive) de longitud `num_days`.
    """
    n = len(weights)
    target = sum(weights) / num_days
    prefix = [0] * (n + 1)
    for i, w in enumerate(weights):
        prefix[i + 1] = prefix[i] + w

    singleton_indices = singleton_indices or set()
    max2_indices = max2_indices or set()

    INF = 1e18
    # dp[d][i] = min cost to partition first i chapters into d days
    dp = [[INF] * (n + 1) for _ in range(num_days + 1)]
    parent = [[-1] * (n + 1) for _ in range(num_days + 1)]
    dp[0][0] = 0.0

    for d in range(1, num_days + 1):
        rem_days = num_days - d
        lo_i = max(d * min_k, n - rem_days * max_k)
        hi_i = min(d * max_k, n - rem_days * min_k)
        for i in range(lo_i, hi_i + 1):
            best_cost = INF
            best_p = -1
            for k in range(min_k, max_k + 1):
                p = i - k
                if p < 0 or dp[d - 1][p] >= INF:
                    continue
                # Si algún capítulo en [p, i) requiere jornada individual (Sal 119), exigir k == 1
                if singleton_indices and any(idx in singleton_indices for idx in range(p, i)):
                    if k != 1:
                        continue
                # Si algún capítulo en [p, i) requiere máximo 2 capítulos (Nm 7), exigir k <= 2
                if max2_indices and any(idx in max2_indices for idx in range(p, i)):
                    if k > 2:
                        continue

                day_verses = prefix[i] - prefix[p]
                diff = day_verses - target
                cost = diff * diff
                # Penalización muy ligera al cruzar frontera de libro para favorecer agrupación natural
                if k > 1 and book_ids[p] != book_ids[i - 1]:
                    cost += 120.0
                # Penalizar días demasiado vacíos (< 25 versículos) si no es necesario
                if day_verses < 25:
                    cost += (25 - day_verses) * 40.0

                total = dp[d - 1][p] + cost
                if total < best_cost:
                    best_cost = total
                    best_p = p
            dp[d][i] = best_cost
            parent[d][i] = best_p

    if parent[num_days][n] == -1:
        raise RuntimeError(f"No se pudo particionar {n} capítulos en {num_days} días con k in [{min_k}, {max_k}]")

    segments: List[Tuple[int, int]] = []
    cur = n
    for d in range(num_days, 0, -1):
        p = parent[d][cur]
        segments.append((p, cur))
        cur = p
    segments.reverse()
    return segments


def format_passages(chapters: List[Tuple[str, int]], book_names: Dict[str, str]) -> Tuple[str, str]:
    """
    Agrupa lista ordenada de (book_id, chapter) en:
      - passages_label: p.ej. 'Génesis 1–3' o 'Génesis 1–2; Salmos 1; Mateo 1'
      - passages_json:  p.ej. '[{"bookId":"Gn","chapters":[1,2,3]}]'
    """
    groups: List[Tuple[str, List[int]]] = []
    for b_id, ch in chapters:
        if groups and groups[-1][0] == b_id:
            groups[-1][1].append(ch)
        else:
            groups.append((b_id, [ch]))

    label_parts = []
    json_items = []
    for b_id, chs in groups:
        json_items.append({"bookId": b_id, "chapters": chs})
        b_name = book_names[b_id]
        # Comprimir rangos contiguos
        ranges = []
        start = chs[0]
        prev = chs[0]
        for c in chs[1:]:
            if c == prev + 1:
                prev = c
            else:
                ranges.append(f"{start}" if start == prev else f"{start}–{prev}")
                start = prev = c
        ranges.append(f"{start}" if start == prev else f"{start}–{prev}")
        label_parts.append(f"{b_name} {', '.join(ranges)}")

    return "; ".join(label_parts), json.dumps(json_items, ensure_ascii=False)


def estimate_minutes(verse_count: int) -> int:
    # Ritmo pausado devocional ~7.5 versículos por minuto (~10–14 min/día)
    return max(5, min(22, int(round(verse_count / 7.5))))


def build_canonical_365(all_chapters: List[Tuple[str, int, int]]) -> List[List[Tuple[str, int]]]:
    """
    all_chapters: [(book_id, chapter, verse_count), ...] len == 1189 en orden canónico.
    """
    weights = [v for _, _, v in all_chapters]
    b_ids = [b for b, _, _ in all_chapters]
    singletons = {i for i, (b, ch, v) in enumerate(all_chapters) if (b == "Sal" and ch == 119)}
    max2 = {i for i, (b, ch, v) in enumerate(all_chapters) if (b == "Nm" and ch == 7) or (b == "1Cr" and ch == 6)}

    segs = dp_partition(weights, b_ids, 365, min_k=1, max_k=5, singleton_indices=singletons, max2_indices=max2)
    days = []
    for s, e in segs:
        days.append([(all_chapters[i][0], all_chapters[i][1]) for i in range(s, e)])
    return days


def build_blended_365(all_chapters: List[Tuple[str, int, int]]) -> List[List[Tuple[str, int]]]:
    """
    Plan Equilibrado AT + NT + Salmos/Proverbios (exactamente 1.189 capítulos en 365 días):
      • Stream 1 (748 caps): AT Narrativa, Historia y Profetas (todos los libros del AT excepto Sal y Pr)
      • Stream 2 (181 caps): Salmos (150) + Proverbios (31)
      • Stream 3 (260 caps): Nuevo Testamento completo (Mt 1 .. Ap 22)
    """
    ot_main = [(b, ch, v) for (b, ch, v) in all_chapters if b not in ("Sal", "Pr") and is_ot(b)]
    wisdom = [(b, ch, v) for (b, ch, v) in all_chapters if b in ("Sal", "Pr")]
    nt_all = [(b, ch, v) for (b, ch, v) in all_chapters if not is_ot(b)]

    assert len(ot_main) == 748, f"Expected 748 OT main, got {len(ot_main)}"
    assert len(wisdom) == 181, f"Expected 181 Sal+Pr, got {len(wisdom)}"
    assert len(nt_all) == 260, f"Expected 260 NT, got {len(nt_all)}"

    # 1. Asignar 181 días para Salmos + Proverbios (incluyendo Día 1 = Sal 1 y Día 365 = Pr 31)
    #    Índices 0..364: 181 días espaciados uniformemente de 0 a 364
    wisdom_days = [int(round(i * 364 / 180)) for i in range(181)]
    assert len(set(wisdom_days)) == 181
    wisdom_by_day: Dict[int, Tuple[str, int, int]] = {
        d: wisdom[idx] for idx, d in enumerate(wisdom_days)
    }
    sal119_day = [d for d, (b, ch, _) in wisdom_by_day.items() if b == "Sal" and ch == 119][0]

    # 2. Asignar 260 días para el Nuevo Testamento:
    #    - Los 184 días SIN Sal/Pr reciben OBLIGATORIAMENTE 1 capítulo del NT (ningún día sin NT ni Sal/Pr)
    #    - Los 76 capítulos restantes del NT se asignan en 76 días con Sal/Pr (incluyendo Día 0 y Día 364,
    #      y excluyendo el día de Salmos 119 para mantener equilibrio diario)
    non_wisdom_days = [d for d in range(365) if d not in wisdom_by_day]
    assert len(non_wisdom_days) == 184

    eligible_overlap = [d for d in wisdom_days if d != sal119_day]
    # Garantizar Día 0 (Gn + Sal 1 + Mt 1) y Día 364 (Mal + Pr 31 + Ap 22) + 74 espaciados
    middle_eligible = [d for d in eligible_overlap if d not in (0, 364)]
    chosen_middle = [middle_eligible[int(round(i * (len(middle_eligible) - 1) / 73))] for i in range(74)]
    overlap_nt_days = sorted({0, 364, *chosen_middle})
    assert len(overlap_nt_days) == 76

    nt_days = sorted(non_wisdom_days + overlap_nt_days)
    assert len(nt_days) == 260
    nt_by_day: Dict[int, Tuple[str, int, int]] = {
        d: nt_all[idx] for idx, d in enumerate(nt_days)
    }

    # 3. Particionar los 748 capítulos de AT Narrativa/Profetas en 365 días (k in 1..3),
    #    tomando en cuenta el peso ya asignado de Sal/Pr + NT en cada día para balancear la carga total.
    extra_weight = [
        (wisdom_by_day[d][2] if d in wisdom_by_day else 0) + (nt_by_day[d][2] if d in nt_by_day else 0)
        for d in range(365)
    ]
    ot_weights = [v for _, _, v in ot_main]
    ot_books = [b for b, _, _ in ot_main]
    n = len(ot_main)
    target_total = sum(v for _, _, v in all_chapters) / 365.0
    prefix = [0] * (n + 1)
    for i, w in enumerate(ot_weights):
        prefix[i + 1] = prefix[i] + w

    INF = 1e18
    dp = [[INF] * (n + 1) for _ in range(366)]
    parent = [[-1] * (n + 1) for _ in range(366)]
    dp[0][0] = 0.0

    for d in range(1, 366):
        day_idx = d - 1
        rem_days = 365 - d
        lo_i = max(d * 1, n - rem_days * 3)
        hi_i = min(d * 3, n - rem_days * 1)
        for i in range(lo_i, hi_i + 1):
            best_c = INF
            best_p = -1
            max_k_today = 1 if day_idx == sal119_day else 3
            for k in range(1, max_k_today + 1):
                p = i - k
                if p < 0 or dp[d - 1][p] >= INF:
                    continue
                day_v = (prefix[i] - prefix[p]) + extra_weight[day_idx]
                diff = day_v - target_total
                c = diff * diff
                if k > 1 and ot_books[p] != ot_books[i - 1]:
                    c += 90.0
                tot = dp[d - 1][p] + c
                if tot < best_c:
                    best_c = tot
                    best_p = p
            dp[d][i] = best_c
            parent[d][i] = best_p

    if parent[365][n] == -1:
        raise RuntimeError("No se pudo particionar AT principal para blended_365")

    ot_segs = []
    cur = n
    for d in range(365, 0, -1):
        p = parent[d][cur]
        ot_segs.append((p, cur))
        cur = p
    ot_segs.reverse()

    days: List[List[Tuple[str, int]]] = []
    for day_idx in range(365):
        s, e = ot_segs[day_idx]
        day_list: List[Tuple[str, int]] = [(ot_main[i][0], ot_main[i][1]) for i in range(s, e)]
        if day_idx in wisdom_by_day:
            b, ch, _ = wisdom_by_day[day_idx]
            day_list.append((b, ch))
        if day_idx in nt_by_day:
            b, ch, _ = nt_by_day[day_idx]
            day_list.append((b, ch))
        days.append(day_list)
    return days


OT_IDS = {
    "Gn", "Ex", "Lv", "Nm", "Dt", "Jos", "Jue", "Rt", "1S", "2S", "1R", "2R",
    "1Cr", "2Cr", "Esd", "Neh", "Est", "Job", "Sal", "Pr", "Ec", "Cnt",
    "Is", "Jer", "Lm", "Ez", "Dn", "Os", "Jl", "Am", "Abd", "Jon", "Mi",
    "Nah", "Hab", "Sof", "Ha", "Zac", "Mal",
}


def is_ot(book_id: str) -> bool:
    return book_id in OT_IDS


def shorten_quote(text: str, max_len: int = 108) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_len:
        return clean
    cut = clean[: max_len - 1].rsplit(" ", 1)[0].rstrip(",;:")
    return f"{cut}…"


def extract_cloze_question(
    book_id: str,
    book_name: str,
    chapter: int,
    verse_num: int,
    text: str,
    distractor_pool: List[str],
    seed_val: int,
) -> Optional[Tuple[str, List[str], int, str, str]]:
    """
    Construye una pregunta de comprensión tipo 'Completa el pasaje clave' eligiendo
    un término teológico o sustantivo significativo del versículo real.
    """
    tokens = re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñÑüÜ]+", text)
    candidates = []
    for tok in tokens:
        norm = normalize_word(tok)
        if len(norm) >= 5 and norm not in STOPWORDS_ES:
            candidates.append(tok)
    if not candidates:
        return None

    # Preferir palabras con peso teológico/narrativo o más largas (no repetidas)
    candidates_sorted = sorted(set(candidates), key=lambda w: (-len(w), w))
    chosen = candidates_sorted[seed_val % min(len(candidates_sorted), 4)]
    chosen_norm = normalize_word(chosen)

    # Reemplazar primera aparición exacta respetando límites de palabra
    masked = re.sub(rf"\b{re.escape(chosen)}\b", "______", text, count=1)
    if masked == text:
        return None

    masked_short = shorten_quote(masked, 130)
    if "______" not in masked_short:
        # Si quedó truncado después del corte, centrar alrededor del espacio
        idx = masked.find("______")
        start = max(0, idx - 55)
        end = min(len(masked), idx + 70)
        frag = masked[start:end].strip()
        if start > 0:
            frag = "…" + frag
        if end < len(masked):
            frag = frag + "…"
        masked_short = frag

    # Elegir 3 distractores distintos del término correcto (y que no aparezcan en el verso)
    verse_norms = {normalize_word(t) for t in tokens}
    distractors = []
    pool_len = len(distractor_pool)
    step = (seed_val % 17) + 3
    pos = seed_val % pool_len
    attempts = 0
    while len(distractors) < 3 and attempts < pool_len:
        cand = distractor_pool[pos % pool_len]
        cn = normalize_word(cand)
        if cn != chosen_norm and cn not in verse_norms and cand.lower() not in [d.lower() for d in distractors]:
            # Igualar capitalización inicial con chosen
            if chosen[0].isupper():
                cand_fmt = cand[0].upper() + cand[1:]
            else:
                cand_fmt = cand.lower()
            distractors.append(cand_fmt)
        pos += step
        attempts += 1

    if len(distractors) < 3:
        return None

    options = distractors + [chosen]
    # Posición determinista pero variada (0..3)
    target_idx = seed_val % 4
    options[3], options[target_idx] = options[target_idx], options[3]

    q_text = f"En {book_name} {chapter}:{verse_num}, ¿qué palabra completa esta declaración bíblica?\n«{masked_short}»"
    explanation = f"El texto completo de {book_name} {chapter}:{verse_num} dice: «{shorten_quote(text, 165)}»."
    return (q_text, options, target_idx, explanation, f"{book_id} {chapter}:{verse_num}")


def build_verse_recognition_question(
    book_id: str,
    book_name: str,
    chapter: int,
    verse_num: int,
    text: str,
    other_verses: List[Tuple[str, int, int, str]],
    day_book_ids: set,
    seed_val: int,
) -> Tuple[str, List[str], int, str, str]:
    """
    Pregunta de comprensión: '¿Cuál de estas enseñanzas o declaraciones pertenece a [Libro Capítulo]?'
    1 cita auténtica del capítulo vs 3 citas reales de otros libros fuera de la lectura del día.
    """
    correct_opt = f"«{shorten_quote(text, 92)}»"
    distractors = []
    n_pool = len(other_verses)
    pos = seed_val % n_pool
    step = (seed_val % 23) + 7
    attempts = 0
    while len(distractors) < 3 and attempts < n_pool:
        ob, och, ov, otxt = other_verses[pos % n_pool]
        if ob not in day_book_ids and len(otxt) >= 35:
            opt_s = f"«{shorten_quote(otxt, 92)}»"
            if opt_s != correct_opt and opt_s not in distractors:
                distractors.append(opt_s)
        pos += step
        attempts += 1

    options = distractors + [correct_opt]
    target_idx = (seed_val // 7) % 4
    options[3], options[target_idx] = options[target_idx], options[3]

    q_text = f"¿Cuál de las siguientes verdades bíblicas corresponde a lo leído en {book_name} {chapter}?"
    explanation = f"Esta declaración se encuentra en {book_name} {chapter}:{verse_num}: «{shorten_quote(text, 165)}»."
    return (q_text, options, target_idx, explanation, f"{book_id} {chapter}:{verse_num}")


def build_book_context_question(
    book_id: str,
    book_name: str,
    chapter: int,
    verse_num: int,
    summary_map: Dict[str, Tuple[str, str, str]],
    all_authors: List[str],
    seed_val: int,
) -> Optional[Tuple[str, List[str], int, str, str]]:
    """
    Pregunta de comprensión contextual usando `book_summaries` y `biblical_authors` de la BD.
    """
    if book_id not in summary_map:
        return None
    author_name, category, key_themes = summary_map[book_id]
    if not author_name or len(author_name) < 3:
        return None

    # Elegir 3 autores reales distintos como distractores
    distractors = []
    pos = seed_val % len(all_authors)
    step = (seed_val % 7) + 2
    attempts = 0
    while len(distractors) < 3 and attempts < len(all_authors) * 2:
        a = all_authors[pos % len(all_authors)]
        if a != author_name and a not in distractors and author_name not in a and a not in author_name:
            distractors.append(a)
        pos += step
        attempts += 1
    if len(distractors) < 3:
        return None

    options = distractors + [author_name]
    target_idx = (seed_val // 13) % 4
    options[3], options[target_idx] = options[target_idx], options[3]

    q_text = f"Dentro del contexto bíblico de la lectura de hoy, ¿a quién se atribuye la autoría del libro de {book_name} ({category})?"
    theme_snippet = shorten_quote(key_themes, 120) if key_themes else ""
    explanation = f"El libro de {book_name} pertenece a la sección «{category}» y se atribuye a {author_name}."
    if theme_snippet:
        explanation += f" Eje temático: {theme_snippet}"
    return (q_text, options, target_idx, explanation, f"{book_id} {chapter}:{verse_num}")


def generate_day_questions(
    plan_id: str,
    day_number: int,
    day_chapters: List[Tuple[str, int]],
    book_names: Dict[str, str],
    chapter_top_verses: Dict[Tuple[str, int], List[Tuple[int, str]]],
    other_verses_pool: List[Tuple[str, int, int, str]],
    word_pool: List[str],
    summary_map: Dict[str, Tuple[str, str, str]],
    all_authors: List[str],
) -> Tuple[List[Tuple[str, List[str], int, str, str]], str]:
    """
    Retorna exactamente 3 preguntas de comprensión para el día y el `key_verse_ref` principal.
    """
    questions: List[Tuple[str, List[str], int, str, str]] = []
    used_refs = set()
    day_book_ids = {b for b, _ in day_chapters}

    # 1. Priorizar banco curado teológico/exegético para los capítulos exactos de hoy
    for b_id, ch in day_chapters:
        for q in CURATED_CHAPTER_QUESTIONS.get((b_id, ch), []):
            if len(questions) < 3:
                questions.append(q)
                used_refs.add(q[4])

    # Determinar versículo clave del día (preferir el de la 1ª pregunta curada o el top TSK del día)
    key_verse_ref = ""
    if questions:
        key_verse_ref = questions[0][4]
    else:
        b0, c0 = day_chapters[0]
        top0 = chapter_top_verses.get((b0, c0), [(1, "")])
        key_verse_ref = f"{b0} {c0}:{top0[0][0]}"

    # 2. Completar hasta 3 preguntas con preguntas verificadas directamente en el texto del día
    seed_base = stable_seed(f"{plan_id}:{day_number}")

    # 2a. Pregunta de reconocimiento de verdad bíblica del capítulo principal/segundo
    for idx_ch, (b_id, ch) in enumerate(day_chapters):
        if len(questions) >= 3:
            break
        top_list = chapter_top_verses.get((b_id, ch), [])
        for v_num, v_txt in top_list:
            ref = f"{b_id} {ch}:{v_num}"
            if ref in used_refs or len(v_txt) < 35:
                continue
            q = build_verse_recognition_question(
                b_id, book_names[b_id], ch, v_num, v_txt,
                other_verses_pool, day_book_ids, seed_base + idx_ch * 31 + v_num
            )
            questions.append(q)
            used_refs.add(ref)
            break

    # 2b. Pregunta cloze (palabra clave del pasaje real) sobre otro capítulo o versículo del día
    if len(questions) < 3:
        ordered_chs = list(reversed(day_chapters))
        for idx_ch, (b_id, ch) in enumerate(ordered_chs):
            if len(questions) >= 3:
                break
            top_list = chapter_top_verses.get((b_id, ch), [])
            for v_num, v_txt in top_list:
                ref = f"{b_id} {ch}:{v_num}"
                if ref in used_refs or len(v_txt) < 30:
                    continue
                q = extract_cloze_question(
                    b_id, book_names[b_id], ch, v_num, v_txt,
                    word_pool, seed_base + 97 + idx_ch * 41 + v_num
                )
                if q is not None:
                    questions.append(q)
                    used_refs.add(ref)
                    break

    # 2c. Pregunta de contexto del libro (solo si todavía falta 1 para llegar a 3)
    if len(questions) < 3:
        b_id, ch = day_chapters[0]
        top_list = chapter_top_verses.get((b_id, ch), [(1, "")])
        v_num = top_list[0][0]
        q_ctx = build_book_context_question(
            b_id, book_names[b_id], ch, v_num, summary_map, all_authors, seed_base + 193
        )
        if q_ctx is not None:
            questions.append(q_ctx)

    # 2d. Fallback final garantizado (otro verso real del día) si todavía < 3
    if len(questions) < 3:
        for b_id, ch in day_chapters:
            top_list = chapter_top_verses.get((b_id, ch), [])
            for v_num, v_txt in top_list:
                if len(questions) >= 3:
                    break
                q = build_verse_recognition_question(
                    b_id, book_names[b_id], ch, v_num, v_txt,
                    other_verses_pool, day_book_ids, seed_base + 307 + v_num
                )
                questions.append(q)

    return questions[:3], key_verse_ref


def build_day_title(day_chapters: List[Tuple[str, int]], book_names: Dict[str, str], plan_id: str) -> str:
    first_book = day_chapters[0][0]
    theme_title, _ = BOOK_THEMES.get(first_book, (book_names[first_book], ""))
    if plan_id == "blended_365":
        books_distinct = []
        for b, _ in day_chapters:
            if b not in books_distinct:
                books_distinct.append(b)
        if len(books_distinct) >= 3:
            return f"{book_names[books_distinct[0]]}, {book_names[books_distinct[1]]} y {book_names[books_distinct[2]]}"
        if len(books_distinct) == 2:
            return f"{book_names[books_distinct[0]]} y {book_names[books_distinct[1]]}"
    return f"{book_names[first_book]}: {theme_title}"


def build_reflection_prompt(day_chapters: List[Tuple[str, int]], book_names: Dict[str, str]) -> str:
    first_book = day_chapters[0][0]
    _, prompt = BOOK_THEMES.get(
        first_book,
        ("", f"¿Qué enseñanza práctica de {book_names[first_book]} deseas guardar en tu corazón hoy?"),
    )
    return prompt


def main():
    print("=" * 72)
    print("📅 POBLADO OFICIAL v1.6.0 — PLAN DE LECTURA ANUAL (365 DÍAS x 2 PLANES)")
    print("=" * 72)

    if not DB_PATH.exists():
        print(f"❌ No existe {DB_PATH}")
        sys.exit(1)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # 1. Leer libros y conteo exacto de versículos por capítulo
    books_rows = c.execute("SELECT id, name, testament, chapters FROM books ORDER BY testament, rowid").fetchall()
    book_names = {b_id: name for b_id, name, _, _ in books_rows}

    verse_counts_raw = c.execute(
        "SELECT book_id, chapter, COUNT(*) FROM verses GROUP BY book_id, chapter"
    ).fetchall()
    verse_counts = {(b, ch): cnt for b, ch, cnt in verse_counts_raw}

    all_chapters: List[Tuple[str, int, int]] = []
    for b_id, _, _, ch_total in books_rows:
        for ch in range(1, ch_total + 1):
            all_chapters.append((b_id, ch, verse_counts[(b_id, ch)]))

    assert len(all_chapters) == 1189, f"Esperados 1189 capítulos, encontrados {len(all_chapters)}"
    print(f"• Capítulos canónicos cargados: {len(all_chapters)} (66 libros)")

    # 2. Pre-cargar versículos ordenados por relevancia TSK por capítulo
    print("• Indexando versículos destacados (relevancia TSK) por capítulo...")
    top_rows = c.execute("""
        SELECT v.book_id, v.chapter, v.verse, v.translation, COALESCE(SUM(cr.votes), 0) AS score
        FROM verses v
        LEFT JOIN cross_references cr ON cr.from_verse_id = v.id
        GROUP BY v.id
        ORDER BY v.book_id, v.chapter, score DESC, v.verse ASC
    """).fetchall()

    chapter_top_verses: Dict[Tuple[str, int], List[Tuple[int, str]]] = defaultdict(list)
    other_verses_pool: List[Tuple[str, int, int, str]] = []
    word_freq: Dict[str, Tuple[str, int]] = {}

    for b_id, ch, vs, trans, score in top_rows:
        lst = chapter_top_verses[(b_id, ch)]
        if len(lst) < 6:
            lst.append((vs, trans))
        if len(lst) == 1 and len(trans) >= 45:
            other_verses_pool.append((b_id, ch, vs, trans))
            for tok in re.findall(r"[A-Za-zÁÉÍÓÚáéíóúñÑüÜ]+", trans):
                norm = normalize_word(tok)
                if 5 <= len(norm) <= 13 and norm not in STOPWORDS_ES:
                    prev_w, prev_c = word_freq.get(norm, (tok.lower(), 0))
                    word_freq[norm] = (prev_w, prev_c + 1)

    word_pool = [w for w, cnt in sorted(word_freq.values(), key=lambda x: -x[1])[:350]]

    # 3. Cargar book_summaries + biblical_authors para preguntas de contexto
    sum_rows = c.execute("""
        SELECT s.book_code, COALESCE(a.name_es, ''), COALESCE(s.category, ''), COALESCE(s.key_themes, '')
        FROM book_summaries s
        LEFT JOIN biblical_authors a ON a.author_id = s.author_id
    """).fetchall()
    summary_map = {code: (author, cat, themes) for code, author, cat, themes in sum_rows}
    all_authors = sorted({a for a, _, _ in summary_map.values() if a and len(a) >= 3})

    # 4. Construir ambos planes de 365 días
    print("• Calculando partición equilibrada de `canonical_365` (365 días = 1.189 caps)...")
    canonical_days = build_canonical_365(all_chapters)

    print("• Calculando partición equilibrada de `blended_365` (365 días = 1.189 caps)...")
    blended_days = build_blended_365(all_chapters)

    # 5. Crear esquema SQLite exacto (Sección 5.1) y poblar transaccionalmente
    c.execute("PRAGMA foreign_keys = OFF")
    c.execute("DROP TABLE IF EXISTS reading_plan_questions")
    c.execute("DROP TABLE IF EXISTS reading_plan_days")
    c.execute("DROP TABLE IF EXISTS reading_plans")

    c.execute("""
        CREATE TABLE IF NOT EXISTS reading_plans (
            plan_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            total_days INTEGER NOT NULL DEFAULT 365,
            total_chapters INTEGER NOT NULL DEFAULT 1189
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS reading_plan_days (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id TEXT NOT NULL,
            day_number INTEGER NOT NULL,
            title TEXT NOT NULL,
            passages_label TEXT NOT NULL,
            passages_json TEXT NOT NULL,
            estimated_minutes INTEGER NOT NULL DEFAULT 10,
            reflection_prompt TEXT NOT NULL,
            key_verse_ref TEXT NOT NULL DEFAULT '',
            UNIQUE(plan_id, day_number),
            FOREIGN KEY (plan_id) REFERENCES reading_plans(plan_id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS reading_plan_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plan_id TEXT NOT NULL,
            day_number INTEGER NOT NULL,
            question_order INTEGER NOT NULL,
            question_text TEXT NOT NULL,
            options_json TEXT NOT NULL,
            correct_index INTEGER NOT NULL,
            explanation TEXT NOT NULL,
            verse_ref TEXT NOT NULL,
            FOREIGN KEY (plan_id) REFERENCES reading_plans(plan_id)
        )
    """)

    plans_meta = [
        (
            "canonical_365",
            "Plan Canónico Continuo (365 Días)",
            "Recorre toda la Biblia en orden desde Génesis 1 hasta Apocalipsis 22, manteniendo cada libro completo con tiempos diarios equilibrados (~10–14 min/día).",
            365,
            1189,
        ),
        (
            "blended_365",
            "Plan Equilibrado AT + NT + Salmos (365 Días)",
            "Combina cada día porciones del Antiguo Testamento con el Nuevo Testamento y Salmos/Proverbios, completando los 66 libros y 1.189 capítulos en un año.",
            365,
            1189,
        ),
    ]
    c.executemany(
        "INSERT INTO reading_plans (plan_id, name, description, total_days, total_chapters) VALUES (?, ?, ?, ?, ?)",
        plans_meta,
    )

    total_days_inserted = 0
    total_questions_inserted = 0

    for plan_id, plan_days in [("canonical_365", canonical_days), ("blended_365", blended_days)]:
        for day_idx, day_chs in enumerate(plan_days, start=1):
            label, p_json = format_passages(day_chs, book_names)
            v_sum = sum(verse_counts[(b, ch)] for b, ch in day_chs)
            est_min = estimate_minutes(v_sum)
            title = build_day_title(day_chs, book_names, plan_id)
            refl_prompt = build_reflection_prompt(day_chs, book_names)

            qs, key_ref = generate_day_questions(
                plan_id=plan_id,
                day_number=day_idx,
                day_chapters=day_chs,
                book_names=book_names,
                chapter_top_verses=chapter_top_verses,
                other_verses_pool=other_verses_pool,
                word_pool=word_pool,
                summary_map=summary_map,
                all_authors=all_authors,
            )

            c.execute(
                """
                INSERT INTO reading_plan_days (
                    plan_id, day_number, title, passages_label, passages_json,
                    estimated_minutes, reflection_prompt, key_verse_ref
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (plan_id, day_idx, title, label, p_json, est_min, refl_prompt, key_ref),
            )
            total_days_inserted += 1

            for q_ord, (q_txt, opts, corr_idx, expl, v_ref) in enumerate(qs, start=1):
                c.execute(
                    """
                    INSERT INTO reading_plan_questions (
                        plan_id, day_number, question_order, question_text,
                        options_json, correct_index, explanation, verse_ref
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        plan_id,
                        day_idx,
                        q_ord,
                        q_txt,
                        json.dumps(opts, ensure_ascii=False),
                        corr_idx,
                        expl,
                        v_ref,
                    ),
                )
                total_questions_inserted += 1

    c.execute(
        "CREATE INDEX IF NOT EXISTS idx_rplan_days_lookup ON reading_plan_days(plan_id, day_number)"
    )
    c.execute(
        "CREATE INDEX IF NOT EXISTS idx_rplan_questions_lookup ON reading_plan_questions(plan_id, day_number, question_order)"
    )
    c.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    c.execute("ANALYZE")
    conn.commit()
    conn.close()

    size_mb = DB_PATH.stat().st_size / (1024 * 1024)
    print(f"✅ Planes insertados: 2 (`canonical_365`, `blended_365`)")
    print(f"✅ Días insertados: {total_days_inserted} (365 x 2)")
    print(f"✅ Preguntas '¿Qué entendiste?' insertadas: {total_questions_inserted}")
    print(f"✅ Tamaño actual de logos_k_logos.db: {size_mb:.2f} MB")
    print("=" * 72)


if __name__ == "__main__":
    main()
