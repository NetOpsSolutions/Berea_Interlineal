# 📋 Plan Estratégico de Mejoras e Integraciones: Berea Interlineal

Este plan detalla la hoja de ruta técnica y funcional para consolidar **Berea Interlineal** como una herramienta de referencia para el estudio bíblico interlineal (Hebreo BHS / Griego Tischendorf / RV1960).

> [!NOTE] Planes de Despliegue Específicos:
> * **Despliegue v1.3.2 y Rebranding**: Consultar [PLAN_DESPLIEGUE_V1.3.2_BEREA.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_DESPLIEGUE_V1.3.2_BEREA.md) para los pasos de migración de repositorio, nuevo logo y actualización OTA.
> * **Empaquetado y Distribución iPhone**: Consultar [PLAN_IMPLEMENTACION_IPHONE.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_IMPLEMENTACION_IPHONE.md) para el pipeline de iOS (.ipa).
> * **Firmado Oficial y Play Protect**: Consultar [PLAN_FIRMADO_PRODUCCION_Y_PLAY_PROTECT.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_FIRMADO_PRODUCCION_Y_PLAY_PROTECT.md) para el keystore oficial, refirmado de v1.3.0/v1.3.1/v1.3.2 y certificación contra falsos positivos en Android.
> * **Estandarización de Guías de Uso, Limpieza de Ajustes y Releases**: Consultar [PLAN_ESTANDARIZACION_GUIAS_Y_RELEASES.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_ESTANDARIZACION_GUIAS_Y_RELEASES.md) para el despliegue de guías interactivas dinámicas por versión (v1.3.0, v1.3.1, v1.3.2, v1.4.0+), purga de menús residuales en Ajustes, almacenamiento local en `release_builds/` y publicación automatizada en GitHub Releases.
> * **Entorno Visual Pergamino e Introducción Solemne**: Consultar [PLAN_DESPLIEGUE_PERGAMINO_E_INTRODUCCION.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_DESPLIEGUE_PERGAMINO_E_INTRODUCCION.md) para la especificación del fondo cálido de Pergamino Alejandrino (Claro/Oscuro), la nueva pantalla de bienvenida con el lema de Hechos 17:11 y su documentación como novedad en la v1.3.1.
> * **Versión 1.4.0 (Resumen Bíblico, Biografías y Menú Híbrido)**: Consultar [PLAN_DESPLIEGUE_V1.4.0_MODULO_RESUMEN_Y_DRAWER.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_DESPLIEGUE_V1.4.0_MODULO_RESUMEN_Y_DRAWER.md) para la arquitectura de navegación híbrida (Barra inferior de 3 botones + Persiana lateral), la enciclopedia histórica de 66 libros, biografías de escritores y publicación como Borrador (Draft) en GitHub Releases.
> * **Enriquecimiento Progresivo del Diccionario Strong (v1.3.5, v1.3.7 y v1.4.0)**: Consultar [PLAN_ENRIQUECIMIENTO_DICCIONARIO_STRONG_DERIVACIONES_Y_SIMILITUDES.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_ENRIQUECIMIENTO_DICCIONARIO_STRONG_DERIVACIONES_Y_SIMILITUDES.md) para la estrategia escalonada: **v1.3.2 preservada y sellada en GitHub sin tocar**; **v1.3.5** (derivaciones, etimologías y STEPBible); **v1.3.7** (similitudes teológicas y familias derivadas); y **v1.4.0** (consolidación total con enciclopedia y persiana), con directorios en `release_builds/` y releases en GitHub estrictamente como Borradores (Draft: true).
> * **Versión 1.5.0 — Fase 4 (Referencias Cruzadas TSK y Vistas Paralelas)**: Consultar [PLAN_DESPLIEGUE_V1.5.0_FASE4_ESTUDIO_INTERLINEAL.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_DESPLIEGUE_V1.5.0_FASE4_ESTUDIO_INTERLINEAL.md) para la especificación completa de Referencias Cruzadas TSK (~340k enlaces), Vistas Paralelas comparativas (**RV1960, Literal, Original, Biblia del Oso 1569, RV1602, RV1909, VBL, Septuaginta LXX [AT] y KJV**) y el estado **EN STANDBY / EN PAUSA** de la Pronunciación Fonética y Audio (TTS).
> * **Versión 1.6.0 — Plan de Lectura Anual (365 Días), Notificaciones en Pantalla Bloqueada y «¿Qué entendiste?»**: Consultar [PLAN_DESPLIEGUE_V1.6.0_LECTURA_ANUAL_Y_COMPRENSION.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_DESPLIEGUE_V1.6.0_LECTURA_ANUAL_Y_COMPRENSION.md) para el diseño del módulo **Lectura Anual** en `BereaDrawer ☰` (1.189 capítulos exactos en 365 días), notificaciones diarias offline visibles en pantalla bloqueada y el módulo interactivo de preguntas y diario anual de reflexión.

---

## 🧭 Visión General de Fases y Prioridades

```mermaid
flowchart TD
    Fase1["✅ Fase 1: Optimización de Base de Datos y Arranque (COMPLETADA)"] --> Fase2["✅ Fase 2: Persistencia Real en SQLite y Actualizador GitHub OTA (COMPLETADA v1.3.1 / Pulida v1.3.2)"]
    Fase2 --> Fase3["✅ Fase 3: Experiencia de Lectura e Interfaz UI/UX (COMPLETADA v1.3.2)"]
    Fase3 --> ResumenBiblico["📜 Módulo: Resumen Bíblico y Biografías de Escritores (AT y NT)"]
    ResumenBiblico --> Fase4["🚀 Fase 4: Herramientas de Estudio Bíblico e Interlineal (PRÓXIMA FASE)"]
    Fase4 --> Fase5["Fase 5: Difusión en WhatsApp y Versículo Diario"]
    Fase5 --> Fase6["Fase 6: Búsqueda Morfológica, Respaldo y Multiplataforma"]
    Fase6 --> Fase7["🎓 Fase 7: Formación Teológica y Ministerial (Hermenéutica y Homilética)"]
    Fase7 --> Fase8["🎶 Fase 8: Himnarios Congregacionales (Gloria y Triunfo / Fe y Alabanza)"]
```

---

## ✅ Fase 1: Optimización de Base de Datos y Arranque (Completada)

- [x] Generación de base de datos SQLite preconstruida (`logos_k_logos.db` de 68.5 MB) con índices optimizados.
- [x] Copia directa de asset en primer arranque (arranque reducido de 10 minutos a pocos segundos).
- [x] Corrección de cachés de compilación en Windows (`kotlin.incremental=false`).
- [x] Corrección de bloqueo en Splash Screen con inicialización asíncrona y barra fluida.

---

## ✅ Fase 2: Persistencia Real de Datos Personales y Centro de Actualizaciones GitHub OTA (COMPLETADA y Pulida en v1.3.2)

> [!NOTE]
> Desplegada inicialmente en **v1.3.1** y perfeccionada en **v1.3.2**:
> 1. **Persistencia SQLite de Usuario**: Implementada en `logos_user_data.db` v2 (separada de la base bíblica de solo lectura), con tablas dedicadas (`user_bookmarks`, `user_highlights`, `user_verse_notes`, `user_strong_notes`, `user_history`, `user_settings`), soporte de transacciones ACID y migrador automático.
> 2. **Centro de Actualizaciones GitHub OTA + Estrategia Híbrida Inteligente (v1.3.1)**: Integrado con detección nativa de arquitecturas (`arm64-v8a`, `armeabi-v7a`, `x86_64`, `universal`), notificación nativa en la barra de estado de Android (`POST_NOTIFICATIONS` + `NotificationCompat`), visualización de notas de versión y confirmación explícita de descarga e instalación. Cuenta con la **Estrategia Híbrida 4 en 1**: arranque suave con espera de 15 segundos, detección reactiva al recuperar conexión o volver a la app (`resumed`), ventana de enfriamiento de seguridad (*cooldown* de 5 min), ciclo periódico relajado de 15 minutos y cabeceras HTTP `ETag` (`304 Not Modified`) que consumen 0 peticiones de la cuota de tasa de GitHub (evitando bloqueos de IP).
> 3. **Corrección de Contraste Visual WCAG AAA**: Solucionado el problema de contraste ilegible en avisos de actualización (`SnackBar` / botones) tanto en tema claro como en tema oscuro, y eliminada la opción de depuración *"Vista previa visual (Simulador de diseño)"*.
> 4. **Entorno Visual Pergamino Alejandrino e Introducción Solemne**: Incorporación del fondo cálido de papiro/vitela (#F5EEDB en Claro, #181412 en Oscuro) y la pantalla de bienvenida cinematográfica con atmósfera de cuero, halo dorado y el lema de Hechos 17:11 (documentado como novedad oficial en v1.3.1).

```mermaid
flowchart LR
    subgraph S1["2.1 Persistencia SQLite"]
        UI["Acción de Usuario (Nota/Marcador/Resaltado)"] --> DB["Tablas SQLite Dedicadas (v2)"]
        DB --> Disk["Almacenamiento Permanente Seguro"]
    end
    subgraph S2["2.2 y 2.3 Actualizador OTA + Android"]
        Check["Consultar GitHub Releases API"] --> SysNotif["Notificación Nativa en Android"]
        SysNotif --> Tap["Usuario Pulsa Notificación"]
        Tap --> Modal["Notas de Versión + Pregunta de Confirmación"]
        Modal --> Download["Descarga In-App con Progreso"]
        Download --> Install["Lanzar Instalador APK Nativo"]
    end
```

### 2.1. Migración de Persistencia a Tablas SQLite Dedicadas
- **Diagnóstico del problema**: Originalmente `StudyService` guardaba notas y marcadores serializados en cadenas JSON dentro de `SharedPreferences`, mecanismo volátil ante cierres forzados.
- **Solución técnica en SQLite (`logos_user_data.db` v2)**:
  - Tablas nativas permanentes con índices dedicados:
    - `user_bookmarks`: `(id, book_id, chapter, verse, preview, created_at)`
    - `user_highlights`: `(id, book_id, chapter, verse, color_key, preview, selected_text, updated_at)`
    - `user_verse_notes`: `(id, book_id, chapter, verse, note, updated_at)`
    - `user_strong_notes`: `(id, language, code, lemma, note, updated_at)`
    - `user_history`: `(id, book_id, chapter, verse, preview, visited_at)`
    - `user_settings`: `(key, value)`
  - Transacciones atómicas ACID y migración automática transparente entre versiones de esquema (`onUpgrade` v1 → v2).

---

### 2.2. Sistema de Actualización In-App desde GitHub Releases (OTA Updater)
- **Repositorio Oficial del Proyecto**: [https://github.com/NetOpsSolutions/Berea_Interlineal.git](https://github.com/NetOpsSolutions/Berea_Interlineal.git)
  - **Owner**: `NetOpsSolutions` | **Repo**: `Berea_Interlineal`
  - **API Endpoint de Releases**: `https://api.github.com/repos/NetOpsSolutions/Berea_Interlineal/releases/latest`
- **Flujo de Funcionamiento**:
  1. **Comprobación de Versión**: Consulta el endpoint de GitHub y compara semánticamente la versión instalada contra el último tag publicado, filtrando automáticamente el `.apk` compatible con el procesador del dispositivo (`arm64-v8a`, `armeabi-v7a`, `x86_64` o `universal`).
  2. **Notificación en el Centro de Notificaciones de Android** *(Nuevo en v1.3.2)*: Cuando existe una nueva actualización disponible, Android muestra una notificación expandible (`BigTextStyle`) en la bandeja del sistema con el número de versión y avance de novedades.
  3. **Apertura Directa, Notas y Confirmación de Descarga**: Al pulsar la notificación en Android, la app se abre directamente en la hoja modal de actualización mostrando las **notas completas de la versión**, el paquete detectado para la arquitectura del equipo y la **pregunta explícita de confirmación** (*«¿Deseas descargar e instalar la versión vX.Y.Z ahora?»*).
  4. **Descarga con Progreso e Instalación Nativa**: Al confirmar, cancela automáticamente la notificación de la bandeja, descarga el `.apk` con indicador de velocidad y porcentaje (`XX MB / XX MB`), y lanza `ACTION_INSTALL_PACKAGE` mediante `FileProvider` preservando el 100% de los datos del usuario.

---

### 2.3. Correcciones de Accesibilidad Visual y Limpieza de Interfaz OTA (Documentadas y Resueltas en v1.3.2)
- **Corrección de contraste ilegible en notificaciones de actualización**:
  - **Causa raíz detectada**: En Material 3 con **Modo Oscuro** activo, el `SnackBar` predeterminado renderizaba un fondo claro (`inverseSurface: #E6E1E5`) mientras los íconos y la acción *«VER NOVEDADES»* usaban `Colors.amberAccent` fijo (amarillo brillante sobre fondo casi blanco, resultando invisible). Adicionalmente, el botón *«Buscar actualizaciones»* en Ajustes se comprimía en 3 líneas cortadas en pantallas estrechas.
  - **Solución desplegada**: Se diseñó `AppSnackBar` y `SnackBarThemeData` adaptativos en `lib/core/theme.dart` con superficies oscuras/claras dedicadas, bordes definidos y acentos de contraste **WCAG AAA (> 9:1)** garantizados en ambos temas. Se reestructuró la tarjeta `_UpdaterCard` a ancho completo para evitar cortes de texto.
- **Eliminación del Simulador de Diseño**:
  - Se retiró por completo el bloque de depuración *«Vista previa visual (Simulador de diseño)»* en `SettingsScreen` para mantener una interfaz de producción limpia y profesional.

---

### 2.4. Entorno Visual Pergamino Alejandrino y Nueva Introducción Solemne (Novedad Oficial en v1.3.1)
- **Motivación y Feedback de Usuarios**:
  - Sustituir el fondo blanco/gris plano de la versión 1.3.0 por un entorno inmersivo y didáctico que reduzca el cansancio visual y transporte al usuario a los manuscritos bíblicos antiguos.
- **Implementación Visual en v1.3.1**:
  - **Modo Claro (Pergamino Alejandrino)**: Arena marfil cálido (`#F5EEDB`) con tinta sepia oscura (`#261D17`, ratio >12:1) y tarjetas flotantes en papiro suave con sombras sutiles.
  - **Modo Oscuro (Códice a la Luz de la Vela)**: Cuero espresso profundo y papiro en penumbra (`#181412`), con tipografía en oro champaña y marfil luminoso (`#EAD8BA`).
  - **Pantalla de Bienvenida Cinematográfica (`SplashScreen`)**:
    - Atmósfera de cuero oscuro (`#14110E`), halo celestial dorado irradiando detrás del logotipo Berea, barra de progreso en oro ámbar y la integración del lema bíblico oficial: *«...escudriñando cada día las Escrituras» (Hechos 17:11)*.
    - Se elimina la pantalla de arranque vacía donde el logo flotaba solo en un fondo negro.
- **Visibilidad en Notas de Versión**:
  - Este cambio se documenta formalmente como novedad principal de la **v1.3.1** (visible para usuarios que actualizan desde la v1.3.0 en la tarjeta de novedades de Ajustes, la notificación OTA y el changelog de GitHub).
  - En la **v1.3.2** y posteriores, este entorno visual permanece activo como la identidad estándar de la aplicación.
  - *Especificación técnica completa*: [PLAN_DESPLIEGUE_PERGAMINO_E_INTRODUCCION.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_DESPLIEGUE_PERGAMINO_E_INTRODUCCION.md).

---

## ✅ 📖 Fase 3: Experiencia de Lectura e Interfaz (UI/UX) (COMPLETADA — v1.3.2)

> [!IMPORTANT]
> Desplegada en **v1.3.2** (`release_builds/v1.3.2/`, mantenida en entorno local de desarrollo sin publicar aún en GitHub hasta culminar el pulido integral de la fase).

```mermaid
flowchart TD
    A["Capítulo Completo (getChapterVerses ~6.8 ms)"] --> B["Scroll Vertical Continuo + Swipe Lateral"]
    A --> C["Panel Interlineal y Herramientas Expansibles en Línea"]
    B --> D["5 Resaltadores Teológicos (Versículo o Frase Seleccionada)"]
    C --> E["Tipografías Académicas Offline SIL OFL (Hebreo / Griego)"]
    E --> F["Guía Visual Animada Post-Actualización (1 Sola Vez por Versión)"]
```

### 1. Lectura por Capítulo Completo y Navegación Ágil
- **Consulta SQLite indexada de alto rendimiento**: Nuevo método `DatabaseService.getChapterVerses(bookId, chapter)` en 2 pasos sobre `idx_verses_book_ch_vs` e `idx_words_verse_pos` (carga los 176 versículos y 1,323 tokens de Salmos 119 en **~6.8 ms**).
- **Vista corrida con scroll vertical fluido**: Muestra todos los versículos del capítulo en lectura continua con selector instantáneo para alternar entre *Capítulo Completo* y *Versículo Individual*.
- **Interlineal y estudio expandible al toque**: Pulsar cualquier versículo ilumina suavemente el bloque y despliega en línea (`AnimatedSize`) su análisis interlineal palabra por palabra (RTL para Hebreo BHS, LTR para Griego Koiné), notas personales, marcadores y paleta de resaltado sin perder el contexto de lectura.
- **Gestos *Swipe* y Selector de Pasaje en 3 toques**: Deslizamiento horizontal (*swipe* izquierda/derecha) para avanzar o retroceder de capítulo (incluyendo transición automática entre libros consecutivos) y hoja modal rápida por pestañas (*1. Libro → 2. Capítulo → 3. Versículo*).

### 2. Tipografías Académicas Offline para Lenguas Originales (SIL Open Font License)
- Fuentes empaquetadas **100% offline** en `assets/fonts/` con soporte completo de vocalización tiberiana (*nikud*), cantilaciones hebreas y diacríticos griegos politónicos:
  - **Hebreo Bíblico (AT)**: *Ezra SIL* (`EzraSIL`) y *Frank Ruhl Libre* (`FrankRuhlLibre`).
  - **Griego Koiné (NT)**: *Cardo* (`Cardo` Regular/Bold) y *Gentium Plus* (`GentiumPlus` Regular/Bold).
- Selector tipográfico en vivo con vista previa inmediata y control deslizante de escala de lectura (`85%` a `145%`) accesible desde el lector (`Aa`) y desde *Ajustes*, aplicado transversalmente en Biblia, Diccionario Strong, Notas y Búsqueda Global.

### 3. Marcado y Resaltado Visual Teológico (Highlighters)
- **5 Categorías Teológicas con Paleta Adaptativa Claro/Oscuro**:
  1. 🟡 **Promesas** (Ámbar) — Pactos, bendiciones y fidelidad divina.
  2. 🟢 **Mandamientos** (Esmeralda) — Exhortaciones, obediencia y vida práctica.
  3. 🔵 **Atributos de Dios** (Azul) — Carácter divino, soberanía y doctrina.
  4. 🌸 **Advertencias** (Rosa) — Llamados al arrepentimiento, juicio y exhortación solemne.
  5. 🟣 **Profecía / Cristo** (Violeta) — Mesianismo, tipología y cumplimiento profético.
- **Doble modalidad de resaltado**:
  - **Versículo completo**: Un toque sobre la paleta del versículo expandido.
  - **Selección de palabras o frases**: Menú contextual personalizado (`_TheologicalSelectionToolbar`) al seleccionar cualquier fragmento de texto en el versículo.
- **Pestaña dedicada «Resaltados» en Mi Estudio**: Permite filtrar versículos resaltados por categoría teológica, saltar al pasaje en un toque o gestionar cada resaltado con persistencia permanente en SQLite (`user_highlights`).

### 4. Guía Visual Interactiva Post-Actualización (`InteractiveTourOverlay`)
- **Aparición única automática tras actualizar**: Al abrir la aplicación por primera vez en una versión nueva (ej. `v1.3.2`), `StudyService.shouldShowVersionTour` verifica la versión registrada en `logos_user_data.db` (`logos_last_seen_tour_version_v1`), despliega el recorrido interactivo animado **una única vez** y marca la versión como vista (`markVersionTourSeen`).
- **Recorrido animado paso a paso (*Spotlight* + puntero direccional + micro-demostraciones)**:
  1. **Biblia (Novedades v1.3.2)**: Despliega en vivo el versículo 1 con interlineal Hebreo/Griego, códigos Strong, paleta de 5 resaltadores teológicos y gestos *swipe* laterales.
  2. **Controles Superiores del Lector**: Alternancia *Capítulo Completo / Versículo Individual*, *Modo de Lectura Fluida* y selector tipográfico `TT` (*Ezra SIL*, *Cardo*, etc.).
  3. **Búsqueda Global**: Puntero animado y demostración tipo máquina de escribir con citas, palabras en español y códigos Strong (`G3056`).
  4. **Diccionario Strong**: Demostración animada para alternar entre Griego y Hebreo y consultar raíces o códigos (`H7225`, `λόγος`).
  5. **Mi Estudio**: Guía visual de *Marcadores*, *Resaltados Teológicos*, *Notas* e *Historial*.
  6. **Ajustes de Lectura y Apariencia**: Modo Claro / Modo Oscuro, Lectura por Capítulo Completo, Modo de Lectura Fluida y control deslizante de tamaño de letra.
  7. **Actualizaciones OTA**: Comprobación de versiones y notificaciones nativas en Android.
  8. **Repetición Manual Bajo Demanda**: Opción permanente **«Ver guía de uso»** ubicada en *Ajustes → Información de la aplicación*, justo debajo de *«Ver animación de bienvenida»*, para volver a iniciar la guía animada cuando el usuario lo desee.

### 5. Estandarización Universal de Guías y Depuración de Ajustes Multi-Versión
> [!IMPORTANT]
> **Aclaración de Alcance**: Esta tarea **no corresponde a una versión v1.4**. Se trata de actualizar y refirmar con la clave oficial permanente las **mismas 3 versiones que ya existen en el proyecto y en GitHub: v1.3.0, v1.3.1 y v1.3.2**, incorporando en cada una su guía interactiva correspondiente, la limpieza de ajustes y la sustitución de APKs en sus releases existentes.

Para garantizar que estas versiones ofrezcan la misma experiencia pulida, libre de herramientas residuales de depuración y con firma oficial:

* **Identidad de Marca 100% Unificada en las 3 Versiones**:
  * **Mismo Nombre Oficial**: `Berea Interlineal` en todas las plataformas y pantallas.
  * **Mismo Logotipo e Iconos**: El nuevo diseño oficial (Biblia abierta iluminada con la lupa sobre Hechos 17:11).
  * **Misma Animación de Bienvenida (Splash Screen)**: Presentación elegante de entrada con barra de progreso ágil y textos solemnes.
  * **Mismo Sistema de Notificaciones**: Soporte completo para avisos en la barra del sistema de Android.
  * **Misma Firma Oficial Permanente**: Clave de producción `android/berea-release.jks`.
  * **La Única Diferencia**: Las funciones de estudio e interlineal que ofrece o añade cada versión (v1.3.0 base, v1.3.1 SQLite + OTA, v1.3.2 Capítulo continuo + SIL + Resaltadores), explicadas fielmente en su propia guía interactiva.
* **Guías Dinámicas por Versión**:
  * Cada una de las 3 versiones incluye su recorrido interactivo adaptado fielmente a las características introducidas en esa versión específica.
  * Al actualizar o instalar cualquiera de ellas, el sistema verifica `StudyService.shouldShowVersionTour(appVersion)` y lanza el tour correspondiente automáticamente en el primer inicio.
  * En *Ajustes*, el botón **«Ver guía de uso»** permite reproducir el recorrido correspondiente en cualquier momento.
* **Depuración de la Pantalla de Ajustes**:
  * Purgar por completo herramientas de prueba o simulación (como el *"Simulador de diseño / Demo OTA"*).
  * Sustituir las listas kilométricas acumuladas de cambios por **tarjetas limpias y concisas** que resuman únicamente los 4 a 7 hitos clave de esa versión concreta.
  * Botón a ancho completo para *"Comprobar actualizaciones"*, eliminando cortes o desbordes de texto.
* **Firmado Oficial de Producción y Despliegue en GitHub**:
  * Las 3 versiones se compilan o refirman con el **Keystore Oficial** (`android/berea-release.jks`, alias `berea_key`), se alinean con `zipalign` y se validan en esquemas v1, v2 y v3 con `apksigner`.
  * Se resguardan localmente en `release_builds/v1.3.0`, `release_builds/v1.3.1` y `release_builds/v1.3.2` con sus respectivos `checksums.txt`.
  * El agente programador automatiza la sustitución de los binarios con firma de depuración en cada Release existente de GitHub (`1.3.0`, `1.3.1`, `1.3.2`) vía API/CLI sin requerir intervención manual en la web.
  * *Documento completo de especificación técnica*: [PLAN_ESTANDARIZACION_GUIAS_Y_RELEASES.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_ESTANDARIZACION_GUIAS_Y_RELEASES.md).

---

## 📜 Módulo Especial: Resumen Bíblico y Biografías de Escritores (AT y NT)

> [!NOTE]
> Este módulo dota a **Berea Interlineal** de una base enciclopédica, histórica y pastoral profunda. Permite al usuario comprender el trasfondo exacto de cada libro antes o durante su lectura, así como profundizar en la vida, llamamiento y ministerio de los escritores inspirados por Dios.
> Aprovecha la totalidad de la base de datos de Antiguo y Nuevo Testamento (`logos_k_logos.db`) para vincular cada resumen directamente con el texto hebreo, griego e interlineal.

```mermaid
flowchart TD
    subgraph UI["1. Acceso en la Aplicación"]
        Lector["Lector Bíblico (AppBar / Botón Ficha)"] --> Modal["Hoja Modal Deslizable (BottomSheet)"]
        MenuNav["Menú Principal (Módulo Resumen Bíblico)"] --> PantallaCentral["Pantalla Central de Resúmenes y Personajes"]
    end
    subgraph Modulo["2. Contenido del Resumen Bíblico"]
        Modal & PantallaCentral --> TabLibros["66 Libros (AT y NT)"]
        Modal & PantallaCentral --> TabPersonajes["Biografías de Escritores y Personajes Clave"]
    end
    subgraph DetalleLibro["3. Estructura de Cada Libro"]
        TabLibros --> C1["👤 Escritor / Autor"]
        TabLibros --> C2["🎯 Destinatarios Originales"]
        TabLibros --> C3["📅 Fecha y Año de Redacción"]
        TabLibros --> C4["🏛️ Contexto Histórico y Político"]
        TabLibros --> C5["⭐ Puntos Resaltantes y Temas Clave"]
        TabLibros --> C6["🌱 Aplicación Práctica para Hoy"]
    end
    subgraph DB["4. Capa de Datos (SQLite Local Offline)"]
        TabLibros & TabPersonajes --> SQLite["logos_k_logos.db (Tablas indexadas < 1 ms)"]
        SQLite --> Interlineal["Navegación al Texto Bíblico / Interlineal"]
    end
```

---

### 1. Estructura Obligatoria para los 66 Libros de la Biblia

Cada libro del Antiguo y Nuevo Testamento contará con una ficha técnica exhaustiva y redactada con rigor histórico-gramatical y calidez pastoral, compuesta por los 6 campos esenciales:

1. **👤 Escritor / Autor**: Identidad del escritor según la evidencia bíblica e histórica, su profesión, oficio original y antecedentes espirituales.
2. **🎯 Destinatarios Originales**: Audiencia inmediata a la que fue remitido el libro (el pueblo de Israel en el desierto, comunidades bajo el imperio babilónico, iglesias gentiles de Asia Menor, o individuos como Teófilo, Timoteo y Tito).
3. **📅 Fecha y Año de Redacción**: Cronología precisa o rango estimado de redacción (a.C. o d.C.).
4. **🏛️ Contexto Histórico, Político y Cultural**: Situación del pueblo de Dios, imperios dominantes de la época (Egipto, Asiria, Babilonia, Medo-Persia, Grecia ptolemaica/seléucida, Imperio Romano), y los desafíos espirituales o herejías que se enfrentaban.
5. **⭐ Puntos Más Resaltantes y Temas Clave**: Estructura temática condensada, eventos culminantes, palabras y doctrinas cardinales, junto con su **versículo lema / clave** con hipervínculo interactivo.
6. **🌱 Aplicación Práctica y Pastoral para Nuestra Vida**: Lecciones espirituales, éticas y devocionales aplicables al creyente contemporáneo, respondiendo a la pregunta: *«¿Cómo impacta este libro mi vida diaria hoy?»*.

---

### 2. Clasificación Canónica de los 66 Libros en el Sistema

#### Antiguo Testamento (39 Libros en Hebreo/Arameo BHS):
* **El Pentateuco / La Ley (Torá) [5 Libros]**:
  * *Génesis*: El libro de los orígenes (creación, caída, diluvio, pacto abrahámico y los patriarcas).
  * *Éxodo*: Redención de la esclavitud en Egipto, la pascua, travesía del mar y el pacto de la Ley en el Sinaí.
  * *Levítico*: La santidad de Dios, el sistema sacrificial, las fiestas solemnes y el sacerdocio aarónico.
  * *Números*: El censo y la peregrinación en el desierto de Sinaí a Moab; lealtad e incredulidad.
  * *Deuteronomio*: La repetición y renovación del pacto a la nueva generación antes de entrar a Canaán; el gran mandamiento (*Shemá*).
* **Libros Históricos [12 Libros]**:
  * *Josué*: Conquista y repartición de la Tierra Prometida; fidelidad de Dios.
  * *Jueces*: El ciclo continuo de apostasía, opresión, clamor y liberación.
  * *Rut*: La providencia divina, la redención del pariente cercano y el linaje de David.
  * *1 y 2 Samuel*: La transición de la teocracia a la monarquía; Saúl y el reinado de David.
  * *1 y 2 Reyes*: El reino unido bajo Salomón, la construcción del Templo, la división del reino (Israel y Judá) y el posterior cautiverio.
  * *1 y 2 Crónicas*: Perspectiva sacerdotal de la historia sagrada centrada en el pacto davídico y el culto.
  * *Esdras y Nehemías*: El retorno del remanente del exilio babilónico, la reconstrucción del altar, del Templo y de los muros de Jerusalén.
  * *Ester*: La providencia y soberanía oculta de Dios preservando a su pueblo en el Imperio Persa.
* **Libros Poéticos y Sapienciales [5 Libros]**:
  * *Job*: El misterio del sufrimiento del justo, la soberanía inescrutable de Dios y la fe inquebrantable.
  * *Salmos*: El himnario y devocional de Israel; oraciones, lamentos, alabanzas mesiánicas y adoración.
  * *Proverbios*: Sabiduría práctica inspirada para la vida diaria fundada en el temor de Jehová.
  * *Eclesiastés*: La vanidad de la vida terrenal separada de Dios («debajo del sol») y el deber supremo del hombre.
  * *Cantares*: La belleza, pureza y fidelidad del amor conyugal como reflejo del amor divino.
* **Profetas Mayores [5 Libros]**:
  * *Isaías*: Juicio a las naciones y gloriosa consolación; el profeta evangélico y los cantos del Siervo Sufriente.
  * *Jeremías*: El profeta de lágrimas advirtiendo la caída de Jerusalén y profetizando el Nuevo Pacto interior.
  * *Lamentaciones*: Cinco elegías acrósticas de dolor desgarrador sobre la ruina de Sion y la fidelidad matutina de Dios.
  * *Ezequiel*: Visiones sacerdotales y apocalípticas entre los exiliados junto al río Quebar; el valle de los huesos secos y el nuevo corazón.
  * *Daniel*: La soberanía universal de Dios sobre los imperios humanos, fidelidad bajo persecución y profecías del reino eterno del Mesías.
* **Profetas Menores [12 Libros]**:
  * *Oseas, Joel, Amós, Abdías, Jonás, Miqueas, Nahúm, Habacuc, Sofonías, Hageo, Zacarías y Malaquías*.

#### Nuevo Testamento (27 Libros en Griego Koiné Tischendorf):
* **Evangelios y Hechos [5 Libros]**:
  * *Mateo*: Presentación de Jesús como el Rey Mesiánico prometido, cumplimiento de las profecías del AT.
  * *Marcos*: Jesús como el Siervo de Dios obediente y lleno de poder en acción inmediata.
  * *Lucas*: Jesús como el Hijo del Hombre compasivo, salvador de los marginados y redentor de la humanidad.
  * *Juan*: Jesús como el Verbo eterno de Dios encarnado; señales milagrosas para creer y tener vida.
  * *Hechos de los Apóstoles*: El derramamiento del Espíritu Santo en Pentecostés y la expansión indetenible de la iglesia primitiva desde Jerusalén hasta Roma.
* **Epístolas Paulinas [14 Libros]**:
  * *Romanos*: La magna exposición doctrinal de la justificación por la fe, la gracia y la vida en el Espíritu.
  * *1 y 2 Corintios*: Solución a divisiones eclesiásticas, dones espirituales, la resurrección y el ministerio de consolación.
  * *Gálatas*: La carta magna de la libertad cristiana frente al legalismo de la ley.
  * *Efesios*: La iglesia como cuerpo de Cristo y las riquezas de la gracia en los lugares celestiales.
  * *Filipenses*: La epístola del gozo constante y la mente humilde de Cristo en medio de la adversidad.
  * *Colosenses*: La supremacía absoluta y suficiencia de Cristo sobre toda filosofía humana.
  * *1 y 2 Tesalonicenses*: La esperanza viva de la segunda venida de Cristo y la santificación diaria.
  * *1 y 2 Timoteo & Tito*: Epístolas pastorales sobre el orden eclesiástico, sana doctrina y liderazgo piadoso.
  * *Filemón*: La reconciliación cristiana y la hermandad en Cristo por encima de las barreras sociales.
  * *Hebreos*: La superioridad absoluta de Cristo como sumo sacerdote y mediador de un pacto mejor que el levítico.
* **Epístolas Generales [7 Libros]**:
  * *Santiago*: La fe viva demostrada por las obras prácticas y el control de la lengua.
  * *1 y 2 Pedro*: Esperanza viva en medio del sufrimiento y advertencia solemne contra falsos maestros.
  * *1, 2 y 3 Juan*: Comunión con Dios en luz y amor, discernimiento de espíritus y verdad encarnada.
  * *Judas*: Llamado urgente a contender ardientemente por la fe dada una vez a los santos.
* **Profecía Apocalíptica [1 Libro]**:
  * *Apocalipsis*: La revelación triunfal de Jesucristo, la victoria final del Cordero sobre el mal, el juicio universal y los cielos nuevos y tierra nueva.

---

### 3. Galería Biográfica: Escritores Bíblicos y Personajes Clave

Dentro de la misma sección se integrarán perfiles biográficos completos de los principales escritores y líderes del relato bíblico:

```mermaid
classDiagram
    class PersonajeBiblico {
        +int id
        +String nombre
        +String nombreOriginalHebreoGriego
        +String oficioRol
        +String epocaHistorica
        +List~String~ librosEscritos
        +String biografiaYMinisterio
        +String pasajesClave
        +String leccionesDeVida
    }
```

#### Perfiles Principales a Incluir:
1. **Moisés**:
   * *Trasfondo*: Nacido bajo decreto de muerte, criado en la corte real de Egipto, 40 años en Madián como pastor.
   * *Llamamiento*: La zarza ardiente en Horeb; libertador de Israel de la esclavitud faraónica.
   * *Obras escritas*: El Pentateuco (Génesis a Deuteronomio) y el Salmo 90.
   * *Lección de vida*: Mansedumbre, intercesión apasionada por el pueblo y dependencia de la presencia de Dios.
2. **David**:
   * *Trasfondo*: El menor de la casa de Isaí, pastor en Belén, arpista ante Saúl, vencedor de Goliat.
   * *Llamamiento*: Ungido por Samuel como rey sobre Israel; hombre conforme al corazón de Dios.
   * *Obras escritas*: Más de 73 Salmos inspirados.
   * *Lección de vida*: Arrepentimiento genuino ante el pecado (Salmo 51), adoración en la adversidad y confianza en el pacto eterno.
3. **Salomón**:
   * *Trasfondo*: Hijo de David y Betsabé; tercer rey de Israel en la era dorada de paz y esplendor.
   * *Llamamiento*: Petición de sabiduría para gobernar; edificador del Templo en Jerusalén.
   * *Obras escritas*: Proverbios, Eclesiastés y Cantares (y los Salmos 72 y 127).
   * *Lección de vida*: El peligro de las componendas mundanas y la conclusión suprema de que «temer a Dios y guardar sus mandamientos es el todo del hombre».
4. **Los Profetas Mayores**:
   * **Isaías**: De linaje noble en Jerusalén; vio la santidad de Dios en el Templo (Is 6); proclamó al Mesías sufriente y resucitado (Is 53).
   * **Jeremías**: Hijo del sacerdote Hilcías de Anatot; profeta desde su juventud; padeció calabozos y rechazo; proclamó el Nuevo Pacto (Jer 31:31).
   * **Ezequiel**: Sacerdote transportado al cautiverio en Babilonia; profeta de visiones celestiales portentosas y del renacimiento espiritual del pueblo (Ez 36-37).
   * **Daniel**: Príncipe de Judá llevado cautivo a Babilonia; mantuvo su fidelidad alimentaria y de oración; primer ministro en los imperios Babilónico y Persa; vidente del reino eterno de Dios.
5. **Los Evangelistas y Apóstoles**:
   * **Mateo (Leví)**: Publicano marginado llamado en su mesa de recaudación; testigo ocular que demostró a los judíos que Jesús es el Rey prometido.
   * **Marcos (Juan Marcos)**: Joven discípulo restaurado tras abandonar el primer viaje misionero; compañero de Pedro y Pablo; cronista dinámico del Siervo en acción.
   * **Lucas**: «El médico amado»; gentil e historiador meticuloso; compañero de viajes de Pablo; autor de Lucas y Hechos.
   * **Juan**: Pescador del mar de Galilea («hijo del trueno»); el discípulo a quien Jesús amaba; testigo al pie de la cruz; autor del Evangelio de Juan, 1, 2, 3 Juan y Apocalipsis en Patmos.
   * **Pedro (Simón Pedro)**: Pescador de Capernaúm; líder impetuoso de los doce; restaurado por Jesús junto al mar; pilar en Pentecostés y apóstol a los judíos; autor de 1 y 2 Pedro.
   * **Pablo (Saulo de Tarso)**: Fariseo instruido a los pies de Gamaliel; perseguidor de la iglesia transformado camino a Damasco; apóstol a los gentiles, plantador de iglesias y redactor de 13 o 14 epístolas.
   * **Santiago y Judas**: Hermanos del Señor Jesús; líderes de la iglesia primitiva en Jerusalén; redactores de cartas de profunda exigencia ética y celo doctrinal.

---

### 4. Modelo Técnico en Base de Datos SQLite (`logos_k_logos.db`)

Para garantizar que el módulo funcione **100% offline**, con carga inmediata (< 1 milisegundo) y sin consumo de red:

```sql
-- Tabla de Introducciones y Resúmenes de los 66 Libros
CREATE TABLE IF NOT EXISTS biblical_book_introductions (
    book_id INTEGER PRIMARY KEY,           -- 1 a 66 (Mapeado con la tabla 'books')
    book_name TEXT NOT NULL,               -- Nombre del libro (ej: 'Génesis', 'Romanos')
    testament TEXT NOT NULL,               -- 'AT' o 'NT'
    category TEXT NOT NULL,                -- 'Pentateuco', 'Evangelios', etc.
    author TEXT NOT NULL,                  -- 'Moisés', 'Pablo', etc.
    recipients TEXT NOT NULL,              -- Destinatarios originales
    date_written TEXT NOT NULL,            -- Año o rango cronológico
    historical_context TEXT NOT NULL,      -- Contexto histórico y político
    key_themes TEXT NOT NULL,              -- Temas cardinales y puntos resaltantes
    key_verse_ref TEXT NOT NULL,           -- Cita del versículo lema (ej: 'Hechos 17:11')
    key_verse_text TEXT NOT NULL,          -- Texto del versículo en RV1960
    practical_application TEXT NOT NULL    -- Aplicación para la vida actual
);

-- Tabla de Personajes y Escritores Bíblicos
CREATE TABLE IF NOT EXISTS biblical_characters (
    character_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,                    -- Nombre en español (ej: 'Moisés')
    original_name TEXT,                    -- Nombre en hebreo/griego original (ej: 'מֹשֶׁה')
    role_title TEXT NOT NULL,              -- 'Libertador y Legislador de Israel'
    era TEXT NOT NULL,                     -- Época (ej: 'c. 1526 – 1406 a.C.')
    authored_books TEXT,                   -- Lista de libros que escribió
    biography TEXT NOT NULL,               -- Reseña biográfica estructurada
    character_traits TEXT NOT NULL,        -- Virtudes y rasgos espirituales
    life_lessons TEXT NOT NULL,            -- Lecciones para el creyente
    icon_symbol TEXT                       -- Identificador de icono o arte temático
);

-- Índices de consulta ultrarrápida
CREATE INDEX IF NOT EXISTS idx_book_intro_testament ON biblical_book_introductions(testament);
CREATE INDEX IF NOT EXISTS idx_book_intro_category ON biblical_book_introductions(category);
CREATE INDEX IF NOT EXISTS idx_characters_name ON biblical_characters(name);
```

---

### 5. Experiencia de Usuario e Integración en la Interfaz (UI/UX)

```mermaid
sequenceDiagram
    autonumber
    actor Usuario
    participant Lector as Lector Bíblico (Berea)
    participant Sheet as Modal Resumen Bíblico
    participant DB as SQLite (logos_k_logos.db)

    Usuario->>Lector: Toca ícono de pergamino / Ficha en AppBar
    Lector->>DB: Consulta getBookIntroduction(bookId)
    DB-->>Lector: Retorna datos del libro en < 1 ms
    Lector->>Sheet: Despliega BottomSheet interactivo con pestañas
    Usuario->>Sheet: Lee "Contexto", "Puntos Clave" y "Aplicación"
    Usuario->>Sheet: Toca "Sobre el Escritor"
    Sheet->>DB: Consulta getCharacterInfo(authorName)
    DB-->>Sheet: Retorna biografía, trasfondo y lecciones
    Usuario->>Sheet: Toca el versículo lema
    Sheet->>Lector: Salta directamente al versículo con su interlineal
```

* **Acceso Contextual en el Lector Bíblico**:
  * En la cabecera superior de cada capítulo aparecerá un icono elegante de pergamino sagrado.
  * Al pulsarlo, se despliega una hoja inferior fluida (*DraggableScrollableSheet*) con navegación por 4 pestañas:
    1. 🏷️ **Ficha Técnica**: Autor, destinatarios, fecha estimada y mapa/esquema del contexto político.
    2. ⭐ **Puntos Clave**: Bosquejo condensado, versículo lema resaltado con enlace interactivo.
    3. 🌱 **Aplicación para Hoy**: Tres lecciones devocionales y prácticas directamente aplicables a la vida diaria.
    4. 👤 **El Escritor**: Acceso directo a la biografía del autor del libro que se está leyendo.
* **Módulo Independiente en el Menú Principal**:
  * Entrada dedicada en la navegación: **«Resumen Bíblico»**.
  * Permite explorar los 66 libros clasificados por testamento y género literario, con buscador en tiempo real por nombre, autor o tema.
  * Pestaña complementaria **«Escritores Bíblicos»** para explorar las biografías completas con cronología visual.

---

## 🔍 Fase 4: Herramientas de Estudio Bíblico e Interlineal (Plan Detallado v1.5.0)

> [!NOTE]
> *Especificación técnica detallada*: [PLAN_DESPLIEGUE_V1.5.0_FASE4_ESTUDIO_INTERLINEAL.md](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/Archivos_md/PLAN_DESPLIEGUE_V1.5.0_FASE4_ESTUDIO_INTERLINEAL.md)

### 1. Referencias Cruzadas (Cross-References) — 🟢 ACTIVO (v1.5.0)
- Integrar la base de datos de referencias cruzadas (*Treasury of Scripture Knowledge - TSK*, ~340.000 vínculos offline en SQLite ordenados por relevancia).
- Al pie de cada versículo expandido, mostrar las citas bíblicas correlacionadas con navegación en modal (`QuickVerseModalSheet`) sin perder la posición original, filtros AT/NT y navegación encadenada.

### 2. Vista Paralela / Comparativa de Traducciones — 🟢 ACTIVO (v1.5.0)
- Permitir dos modalidades responsivas (Comparador rápido por versículo + Vista paralela de capítulo completo: apilada en móvil vertical y *Split-Screen* de 2 columnas sincronizadas en pantalla ancha/horizontal) para contrastar:
  - Reina-Valera 1960 (base actual)
  - Traducción literal palabra por palabra (desde el interlineal)
  - Texto hebreo/griego original (fuentes SIL, RTL/LTR)
  - Traducciones históricas y libres / dominio público offline: **Biblia del Oso (1569)**, **Reina-Valera 1602 (del Cántaro)**, **RV1909**, **VBL (Versión Biblia Libre)**, **Septuaginta LXX (Antiguo Testamento en griego)** y **KJV (King James Version)**.

### 3. Pronunciación Fonética y Audio (TTS) — ⏸️ EN STANDBY / EN PAUSA
- **Estado**: En pausa estratégica hasta decidir en qué momento y con qué estrategia de audio se implementará (evaluando audio curado vs. TTS nativo y guía interactiva de transliteración fonética offline).
- No se implementará en la entrega inicial de v1.5.0.

---

## 📲 Fase 5: Difusión en WhatsApp y Devocional Diario

```mermaid
flowchart TD
    Versiculo["Versículo Bíblico"] --> CompartirTexto["Compartir como Texto Estilizado"]
    Versiculo --> CreadorImagen["Creador de Tarjetas Gráficas"]
    CreadorImagen --> WhatsApp["Estados y Chats de WhatsApp"]
    CreadorImagen --> Redes["Instagram / Telegram / Galería"]
    Notificaciones["Programador Diario"] --> VersiculoDia["Versículo del Día"]
    VersiculoDia --> NotificacionLocal["Notificación Local Matutina"]
    VersiculoDia --> AccesoInterlineal["Acceso Directo al Análisis Interlineal"]
```

### 1. Compartir por WhatsApp y Redes Sociales
- **Modo Texto Estilizado (WhatsApp / Portapapeles)**:
  - Formato estructurado con cita, versión, texto en español y opcionalmente el texto original en hebreo/griego.
- **Modo Creador de Tarjetas Visuales (Imágenes para Estados / Historias)**:
  - Generador visual integrado (`RepaintBoundary` exportado a PNG de alta resolución):
    - Selector de fondos: degradados sobrios, texturas de pergamino antiguo, amaneceres o fondos minimalistas oscuros.
    - Opciones tipográficas elegantes para la cita y el texto bíblico.
    - Botón directo de **«Compartir en WhatsApp»** (chat o Estado), **Instagram Stories** o guardar en galería.

### 2. Versículo del Día y Notificaciones Devocionales
- **Selección Curada de Pasajes**: Banco temático de versículos de bendición, consuelo y doctrina bíblica.
- **Notificaciones Locales Programadas**: Notificación matutina configurable (ej. 7:00 AM) que funciona **100% offline** o conectada sin consumir batería ni datos en segundo plano (`flutter_local_notifications`).
- **Banner Devocional en Inicio**: Tarjeta destacada al abrir la app con el pasaje del día y botón **«Estudiar interlineal»** para saltar directamente al análisis de sus palabras originales.

---

## 💾 Fase 6: Búsqueda Morfológica, Respaldo y Multiplataforma

### 1. Búsqueda Potenciada y Desglose Morfológico
- Búsqueda avanzada con filtros (por libro, testamento, rango, lema, código Strong exacto).
- Desglose legible de abreviaturas morfológicas (`V-AAI-3S` → *"Verbo Aoristo Activo Indicativo 3ª Sing"*).
- Gráficos de distribución de frecuencia por libro bíblico.

### 2. Respaldo y Multiplataforma
- Exportación e importación de notas, marcadores, resaltados y configuraciones en formato estándar `.json` o archivo `.backup`.
- Soporte para compilaciones en **Windows Desktop** y **Web PWA**.

### 3. Empaquetado y Distribución para iOS (iPhone / iPad)
- **Compatibilidad de Versiones de iOS y Modelos de iPhone**:
  - **Versión Mínima de Sistema Operativo**: **iOS 15.0 o superior** (`IPHONEOS_DEPLOYMENT_TARGET = 15.0`), compatible hasta **iOS 18+** y versiones futuras.
  - **Cobertura de Mercado**: Más del **98%** de los iPhones y iPads activos globalmente.
  - **Tabla de Dispositivos Soportados**:

| Generación | Modelos Compatibles | Versión Máxima Soportada |
|---|---|---|
| **iPhone 16 Series** (2024) | iPhone 16, 16 Plus, 16 Pro, 16 Pro Max | iOS 18+ |
| **iPhone 15 Series** (2023) | iPhone 15, 15 Plus, 15 Pro, 15 Pro Max | iOS 18+ |
| **iPhone 14 Series** (2022) | iPhone 14, 14 Plus, 14 Pro, 14 Pro Max | iOS 18+ |
| **iPhone 13 Series & SE 3** (2021-2022) | iPhone 13, 13 mini, 13 Pro, 13 Pro Max, iPhone SE (3ª gen) | iOS 18+ |
| **iPhone 12 Series** (2020) | iPhone 12, 12 mini, 12 Pro, 12 Pro Max | iOS 18+ |
| **iPhone 11 Series & SE 2** (2019-2020) | iPhone 11, 11 Pro, 11 Pro Max, iPhone SE (2ª gen) | iOS 18+ |
| **iPhone XR, XS & XS Max** (2018) | iPhone XR, iPhone XS, iPhone XS Max | iOS 18+ |
| **iPhone X & iPhone 8** (2017) | iPhone X, iPhone 8, iPhone 8 Plus | iOS 16.7.x (Soporte completo) |
| **iPhone 7 & 7 Plus** (2016) | iPhone 7, iPhone 7 Plus | iOS 15.8.x (Soporte completo) |
| **iPhone 6s & SE 1** (2015-2016) | iPhone 6s, iPhone 6s Plus, iPhone SE (1ª gen) | iOS 15.8.x (Soporte completo) |
| **Gama iPad** | Todos los iPad, iPad Air, iPad mini y iPad Pro compatibles con iPadOS 15.0+ | iPadOS 15 a 18+ |

- **Desafío técnico (Entorno de compilación)**:
  - iOS requiere **macOS** con **Xcode** y CocoaPods para compilar y generar archivos ejecutables `.ipa`. Dado que el desarrollo local se realiza en Windows, la compilación no se puede ejecutar directamente en local sin una Mac.
- **Solución: Pipeline Automatizado en la Nube (GitHub Actions CI/CD)**:
  - Configurar un workflow automatizado en el repositorio (`.github/workflows/build_releases.yml`) ejecutándose en runners de Apple (`macos-latest`).
  - Al crear una nueva versión (tag) en GitHub, el runner compila automáticamente:
    1. El instalador para Android (`app-release.apk`).
    2. El paquete para iOS (`Berea_Interlineal.ipa` / archivo Xcode Archive).
  - Ambos archivos se adjuntan automáticamente a la misma **GitHub Release**, quedando listos para descarga.
- **Mecanismos de Distribución para iPhone**:
  - **Distribución Externa / Sideloading (Sin App Store / Costo $0)**:
    - Publicar el `.ipa` en las releases de GitHub para usuarios con herramientas como *AltStore*, *Sideloadly*, *TrollStore* o *Scarlet*.
  - **Distribución Oficial (Apple Developer Program - $99/año)**:
    - Generación de certificados de distribución y perfiles de aprovisionamiento en GitHub Secrets para compilar con firma válida y subir a **TestFlight** (hasta 10,000 beta testers) o publicar en la **App Store**.
- **Adaptaciones requeridas en iOS**:
  - Configuración de `Info.plist` (permisos de red, guardado de imágenes en galería al compartir versículos, notificaciones locales).
  - Comportamiento del actualizador GitHub OTA en iPhone: Como iOS restringe la instalación directa de archivos `.ipa` desde dentro de una app, el actualizador en iOS detectará la nueva versión, mostrará el changelog en Markdown y proporcionará el enlace directo de actualización a la Release / TestFlight.

---

## 🎓 Fase 7: Módulo de Formación Teológica y Ministerial (Hermenéutica, Homilética y Exégesis)

> [!NOTE]
> **PROPÓSITO ACADÉMICO Y PASTORAL**:
> Este módulo dota a **Berea Interlineal** de una dimensión pedagógica de instituto bíblico y seminario teológico. Está diseñado para creyentes, líderes, predicadores, maestros de escuela dominical y estudiantes que buscan herramientas rigurosas para la interpretación fiel de las Escrituras, la confección homilética de sermones y el desenvolvimiento ético y elocuente en el púlpito.

```mermaid
flowchart LR
    subgraph S1["1. Hermenéutica Bíblica"]
        H1["Reglas de Interpretación"] --> H2["Exégesis vs. Eiségesis"]
        H2 --> H3["Géneros Literarios"]
    end
    subgraph S2["2. Homilética y Bosquejos"]
        HM1["Tipos de Sermón (Expositivo, Textual, Temático)"] --> HM2["Pasos para Construir un Sermón"]
        HM2 --> HM3["Plantillas de Bosquejo en SQLite"]
    end
    subgraph S3["3. Desenvolvimiento Pastoral"]
        O1["Oratoria y Voz"] --> O2["Lenguaje Corporal y Conexión"]
        O2 --> O3["Errores Frecuentes al Predicar"]
    end
    S1 & S2 & S3 --> BereaInterlineal["Enlace con Interlineal y Diccionario Strong"]
```

### 1. Hermenéutica Bíblica: La Ciencia y el Arte de la Interpretación
1. **Fundamentos Esenciales**:
   * **¿Qué es la Hermenéutica?**: Del griego *hermeneuo* (G2059 - interpretar, traducir, explicar). La disciplina que establece los principios y reglas para comprender el significado exacto del texto sagrado.
   * **Exégesis vs. Eiségesis (La Distinción Cardinal)**:
     * **Exégesis** (*sacar hacia afuera*): El método piadoso y científico que busca extraer del texto lo que el autor bíblico original quiso decir a sus primeros lectores bajo la inspiración divina.
     * **Eiségesis** (*meter hacia adentro*): El grave error de proyectar ideas preconcebidas, doctrinas humanas o prejuicios personales dentro del texto bíblico, forzando a la Biblia a decir lo que el lector desea.
2. **Las 5 Reglas de Oro de la Interpretación Bíblica**:
   * *Regla 1: La Escritura es su propio intérprete (Analogía de la Fe)*: Los pasajes oscuros o difíciles deben entenderse a la luz de los pasajes claros.
   * *Regla 2: El Contexto es Rey*: El contexto inmediato (versículos anteriores y posteriores), el contexto del libro y el contexto canónico completo. «Un texto fuera de contexto es un pretexto».
   * *Regla 3: Significado Gramatical e Histórico*: Estudio etimológico de las raíces hebreas y griegas (usando directamente los códigos Strong integrados en Berea) y la situación histórica de la época.
   * *Regla 4: Sentido Literal y Tipológico*: Entender el texto en su sentido natural y ordinario, a menos que el lenguaje figurado, parabólico o poético indique lo contrario.
   * *Regla 5: El Propósito Redentor Centrado en Cristo*: Toda la Escritura apunta al plan soberano de redención en Jesucristo (Lucas 24:27, 44).
3. **Guía por Géneros Literarios**:
   * *Narrativa Histórica*: Cómo extraer principios sin convertir descripciones en mandamientos normativos.
   * *Poesía y Sabiduría*: Paralelismos hebreos (sinónimo, antitético, sintético) y figuras retóricas.
   * *Profecía y Apocalíptica*: Simbolismo bíblico, cumplimiento histórico y cumplimiento escatológico.
   * *Epístolas*: Argumentación lógica, resolución de controversias doctrinales y aplicación ética.

---

### 2. Homilética Bíblica: El Arte y la Preparación del Sermón
1. **¿Qué es la Homilética?**: Del griego *homilia* (G3657 - plática, conversación, comunión). La disciplina pastoral que enseña a comunicar la verdad bíblica con fidelidad textual, claridad pedagógica y poder transformador para el corazón del oyente.
2. **Los 3 Tipos Clásicos de Sermón**:
   * **Sermón Expositivo (El Estándar Supremo)**:
     * Nace de un pasaje bíblico continuo (uno o varios versículos). El tema, los puntos principales y las subdivisiones provienen directamente de la estructura del texto sagrado.
   * **Sermón Textual**:
     * Basado en un solo versículo o frase bíblica que provee tanto la proposición central como las divisiones principales.
   * **Sermón Temático**:
     * Se enfoca en una doctrina o tema específico (ej. la justificación por fe, el perdón, la oración) reuniendo pasajes de diferentes libros bíblicos bajo una tesis coherente.
3. **Los 7 Pasos Metodológicos para Construir un Sermón (Del Estudio al Púlpito)**:
   * **Paso 1: Oración y Lectura Devocional**: Dependencia del Espíritu Santo y lectura repetida del pasaje en diferentes versiones.
   * **Paso 2: Análisis Exegético con Berea**: Consulta del texto original en hebreo/griego, análisis de raíces con Strong y cotejo de términos morfológicos.
   * **Paso 3: Descubrimiento de la Proposición Central (*Big Idea*)**: Formular en una sola frase clara y contundente: *«¿Cuál es la verdad única que el pasaje enseña?»*.
   * **Paso 4: Formulación del Título y Bosquejo**:
     * Título atractivo, bíblico y memorizable.
     * Puntos principales (2 a 4 divisiones con paralelismo sintáctico y sustento bíblico).
   * **Paso 5: La Introducción**: Cómo captar la atención en los primeros 90 segundos, crear interés y plantear la necesidad humana que el texto resolverá.
   * **Paso 6: Ilustraciones Relevantes**: Ventanas que dejan entrar la luz a la verdad; cómo usar relatos cotidianos o históricos sin eclipsar el texto sagrado.
   * **Paso 7: Conclusión y Llamado Práctico**: La respuesta a la pregunta: *«¿Y ahora qué debo hacer con esta verdad?»*. Aplicación pastoral y decisión.

---

### 3. Desenvolvimiento Pastoral, Oratoria y Ética del Predicador
1. **La Vida del Mensajero como el Sermón Principal**:
   * La autoridad espiritual emana de la integridad personal, la comunión secreta con Dios y la humildad pastoral.
2. **Desenvolvimiento en el Púlpito y Expresión Corporal**:
   * **Contacto Visual**: Mirar a toda la congregación de forma natural, sin fijar la vista en el techo, en las notas o en un solo sector.
   * **Postura y Ademanes**: Movimientos corporales naturales que refuercen las palabras; evitar rigidez artificial o teatralidad exagerada.
   * **Manejo de la Voz**: Modulación, ritmo, pausas enfáticas y claridad fonética; evitar tanto la monotonía soporífera como los gritos histriónicos continuos.
   * **Manejo del Tiempo**: Respeto riguroso por el horario establecido (un buen sermón no es el más largo, sino el más claro y bíblico).
3. **Decálogo de Errores Comunes al Predicar**:
   * *Error 1: Moralismo sin Evangelio* (enseñar conducta sin la gracia capacitadora de Cristo).
   * *Error 2: El sermón autobiográfico* (el predicador como protagonista en vez de Cristo).
   * *Error 3: Saltar de versículo en versículo sin explicar ninguno*.
   * *Error 4: Falta de aplicación práctica al mundo real*.
   * *Error 5: Falta de preparación* (confundir la improvisación con la guía del Espíritu Santo).

---

### 4. Integración Práctica en Berea Interlineal
* **Acceso desde el Menú Lateral Persiana**: Entrada dedicada titulada **«🎓 Instituto Bíblico y Formación Ministerial»**.
* **Cuaderno Homilético de Sermones**: Espacio integrado con la base SQLite para que el usuario redacte, ordene y guarde sus propios bosquejos de sermones vinculados a los versículos estudiados.
* **Fichas Didácticas Desplegables**: Formato interactivo tipo acordeón con modo lectura en Pergamino Alejandrino.

---

## 🎶 Fase 8: Módulo de Himnología y Alabanza Congregacional (Gloria y Triunfo / Fe y Alabanza)

> [!NOTE]
> **PROPÓSITO DEVOCIONAL Y LITÚRGICO**:
> La adoración congregacional y la himnodia histórica son inseparables del estudio bíblico y la vida de la iglesia. Este módulo incorpora dos de los himnarios más emblemáticos, amados y utilizados por las congregaciones hispanas: **«Gloria y Triunfo»** y **«Fe y Alabanza»**, ofreciendo a creyentes, directores de alabanza, pastores y músicos una herramienta litúrgica completa, 100% offline y vinculada directamente con las Sagradas Escrituras.

```mermaid
flowchart LR
    subgraph Himnarios["1. Colecciones Integradas"]
        H1["📖 Himnario Gloria y Triunfo"]
        H2["📖 Himnario Fe y Alabanza"]
    end
    subgraph Funciones["2. Herramientas Litúrgicas"]
        F1["Búsqueda por Número (#) y Letra"]
        F2["Índice Temático y Doctrinal"]
        F3["Modo Atril / Púlpito (Pantalla Activa)"]
        F4["Listas de Alabanza para Cultos"]
    end
    subgraph Vinculacion["3. Ecosistema Berea"]
        V1["Pasajes Bíblicos Lema"] --> V2["Salto al Interlineal Hebreo/Griego"]
        V3["Estética Pergamino Alejandrino"]
    end
    Himnarios --> Funciones --> Vinculacion
```

### 1. Himnarios Incluidos y Rigor Textual
1. **Himnario «Gloria y Triunfo»**:
   * Himnario evangélico histórico con centenares de himnos clásicos de la fe reformada, metodista, pentecostal y de avivamiento.
   * Contenido fielmente digitalizado: número oficial, título original, autor de la letra, compositor de la música y año de composición.
2. **Himnario «Fe y Alabanza»**:
   * Colección fundamental de alabanza congregacional, himnos solemnes y cánticos espirituales de profunda riqueza doctrinal, consagración y adoración.

---

### 2. Características y Funcionalidades del Módulo
* **Búsqueda Ultrarrápida Dual**:
  * *Por Número*: Ingreso directo del número del himno (ej. `#1`, `#84`, `#245`) para acceso inmediato durante el servicio de culto.
  * *Por Texto o Letra*: Búsqueda en tiempo real por título, estrofa, palabras clave o coro.
* **Clasificación Temática Canónica**:
  * Adoración y Alabanza a Dios
  * Salvación, Redención y Gracia
  * La Sangre de Cristo y el Perdón
  * El Espíritu Santo y Avivamiento
  * Consagración, Santidad y Vida Cristiana
  * Oración, Fe y Consolación
  * La Segunda Venida y Esperanza Celestial
  * Misiones y Evangelismo
  * Santa Cena y Bautismo
* **Visualizador de Himno en Pergamino Alejandrino**:
  * Estrofas claramente numeradas con sangría litúrgica.
  * Coro / Estribillo resaltado en estilo distintivo (negrita ámbar/bronce) para fácil seguimiento en el canto congregacional.
  * Ajuste de tamaño de fuente dinámico (slider o gesto pellizco) para lectura a distancia desde el púlpito o banco.
  * Modo atril (*Keep Awake*): Opción de mantener la pantalla encendida mientras se entona el himno para evitar bloqueos involuntarios.
* **Conexión Bíblica con Berea Interlineal**:
  * Cada himno cuenta con su **pasaje bíblico lema o de inspiración** (ej. *«Cuan grande es Él»* ➔ *Salmo 8:1* / *«Castillo Fuerte»* ➔ *Salmo 46:1*).
  * Al pulsar la referencia bíblica, la aplicación abre directamente el pasaje en el lector interlineal con sus raíces originales en hebreo y griego.
* **Herramientas para Líderes y Músicos**:
  * *Favoritos*: Guardar himnos preferidos para devocional personal.
  * *Listas de Culto*: Capacidad de crear y ordenar listas de cánticos para servicios semanales (ej. «Culto de Oración - Martes», «Santa Cena»).
  * *Compartir Letra*: Compartir la letra completa del himno con formato limpio y estilizado a través de WhatsApp o portapapeles.

---

### 3. Modelo de Datos SQLite Local (`logos_k_logos.db`)

Para garantizar respuesta inmediata (< 1 ms) y disponibilidad 100% offline:

```sql
-- 1. Catálogo de Himnarios
CREATE TABLE IF NOT EXISTS hymnals (
    hymnal_id INTEGER PRIMARY KEY,          -- 1 = Gloria y Triunfo, 2 = Fe y Alabanza
    name TEXT NOT NULL,                     -- Nombre oficial
    code TEXT NOT NULL UNIQUE,              -- 'gloria_y_triunfo', 'fe_y_alabanza'
    description TEXT
);

-- 2. Tabla de Himnos
CREATE TABLE IF NOT EXISTS hymns (
    hymn_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hymnal_id INTEGER NOT NULL,             -- Clave foránea hacia hymnals
    number INTEGER NOT NULL,                -- Número oficial del himno en el himnario
    title TEXT NOT NULL,                    -- Título del himno
    author TEXT,                            -- Autor de la letra (ej. 'Martín Lutero', 'Fanny Crosby')
    composer TEXT,                          -- Compositor musical (ej. 'John B. Dykes')
    category TEXT NOT NULL,                 -- Categoría temática
    biblical_reference TEXT,                -- Cita bíblica lema (ej. 'Salmo 46:1')
    lyrics TEXT NOT NULL,                   -- Estrofas completas estructuradas
    chorus TEXT,                            -- Letra del coro/estribillo
    FOREIGN KEY (hymnal_id) REFERENCES hymnals(hymnal_id)
);

-- Índices de búsqueda y ordenamiento
CREATE INDEX IF NOT EXISTS idx_hymns_number ON hymns(hymnal_id, number);
CREATE INDEX IF NOT EXISTS idx_hymns_category ON hymns(category);
CREATE INDEX IF NOT EXISTS idx_hymns_title ON hymns(title);
```

---

### 4. Integración en la Interfaz de Berea
* **Acceso desde el Menú Lateral Persiana (Drawer)**:
  * Entrada dedicada: **«🎶 Himnarios Cristianos»**.
  * Selector intuitivo en la cabecera entre **Gloria y Triunfo** y **Fe y Alabanza**.
* **Acceso Rápido desde Mi Estudio**:
  * Pestaña complementaria para consultar «Mis Himnos Favoritos» y listas de culto preparadas.

---

## 🗓️ Hoja de Ruta Actualizada (Milestones)

| Hito | Alcance | Estado / Prioridad |
|---|---|---|
| **M1: Persistencia SQLite de Usuario** | Mover notas, marcadores, resaltados e historial a tablas nativas SQLite permanentes | ✅ Completada (v1.3.1 / v1.3.2) |
| **M2: Actualizador GitHub OTA + Notificaciones Android** | GitHub Releases, notificación en bandeja Android, contraste WCAG AAA, confirmación de descarga e instalación APK | ✅ Completada (v1.3.1 / Pulida v1.3.2) |
| **M6: Modo Capítulo Continuo** | Lectura continua de capítulos bíblicos completos con scroll vertical, swipe lateral e interlineal en línea | ✅ Completada (v1.3.2) |
| **M7: Tipografías Académicas y Resaltadores** | Fuentes offline *Ezra SIL*, *Frank Ruhl Libre*, *Cardo* y *Gentium Plus* + 5 resaltadores teológicos | ✅ Completada (v1.3.2) |
| **M3: Depuración final de Assets** | Excluir JSONs duplicados del bundle para optimizar peso final del APK | ⭐⭐⭐ Alta |
| **M4: Difusión en WhatsApp y Redes** | Compartir texto estilizado y generador de imágenes de versículos para Estados | ⭐⭐⭐ Alta |
| **M5: Versículo del Día** | Notificación matutina, tarjeta devocional y salto al interlineal | ⭐⭐⭐ Alta |
| **M8: Referencias Cruzadas & Audio** | Dataset TSK de referencias cruzadas, vista paralela y pronunciación fonética | ⭐⭐ Media |
| **M9: Empaquetado y Pipeline iOS (iPhone)** | GitHub Actions con runner macOS para compilar y adjuntar `.ipa` en cada Release | ⭐⭐ Media |
| **M10: Resumen Bíblico y Biografías** | Fichas técnicas de los 66 libros (autor, fecha, destinatarios, contexto, puntos clave, aplicación) y perfiles biográficos de escritores | ⭐⭐⭐ Alta |
| **M11: Estandarización Universal de Guías y Releases** | Adaptar guías interactivas a cada versión (v1.3.0, v1.3.1, v1.3.2, v1.4.0+), purgar ajustes de depuración, firmar con release key y desplegar en GitHub Releases | ⭐⭐⭐ Alta |
| **M12: Entorno Pergamino Alejandrino & Intro Solemne** | Fondo papiro/vitela (#F5EEDB / #181412), splash con halo dorado y Hechos 17:11 (documentado como novedad oficial en v1.3.1) | ⭐⭐⭐ Alta |
| **M13: Instituto de Formación Ministerial** | Módulo de Hermenéutica (Exégesis vs Eiségesis), Homilética (pasos para sermones), oratoria pastoral y cuaderno de bosquejos | ⭐⭐ Media (v1.5.0+) |
| **M14: Himnarios Congregacionales** | Integración de los himnarios Gloria y Triunfo y Fe y Alabanza con búsqueda por número/letra, índice temático, favoritos y enlace a versículos | ⭐⭐ Media (v1.6.0+) |
| **M15: Integridad Bíblica y Limpieza de UI (v1.3.5, v1.3.7, v1.4.0)** | Parchado de Hageo 2, Salmos 104/105 y 18 capítulos truncados (323 versículos faltantes en BD) + eliminación de botones redundantes de final de capítulo (`Cap. Anterior / Siguiente`) en UI (ver `PLAN_CORRECCION_BIBLIA_Y_LIMPIEZA_UI_V135_V137_V140.md`) | ✅ Completada |
| **M16: Plan de Lectura Anual 365 Días + «¿Qué entendiste?» (v1.6.0)** | Entrada **Lectura Anual** en `BereaDrawer ☰` con **ambas modalidades** (Canónico + Combinado AT/NT, 1.189 caps en 365 días), notificaciones diarias offline editables (07:00 AM + recordatorio nocturno opcional si falta leer) visibles en pantalla bloqueada, y «¿Qué entendiste?» mixto (preguntas de comprensión con cita + reflexión escrita en Diario Anual) (ver `PLAN_DESPLIEGUE_V1.6.0_LECTURA_ANUAL_Y_COMPRENSION.md`) | ⭐⭐⭐ Aprobada (v1.6.0) |
