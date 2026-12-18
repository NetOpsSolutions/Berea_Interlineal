# 🔍 Plan de Implementación v1.5.0 — Fase 4: Herramientas de Estudio Bíblico e Interlineal (Referencias Cruzadas y Vistas Paralelas)

> **Documento de Especificación Técnica Oficial**: `PLAN_DESPLIEGUE_V1.5.0_FASE4_ESTUDIO_INTERLINEAL.md`  
> **Versión Objetivo**: **v1.5.0 (Edición Exegética Avanzada — Fase 4)**  
> **Alcance Funcional de la Fase 4**:
> * 🟢 **Módulo 4.1 — Referencias Cruzadas (*Treasury of Scripture Knowledge — TSK*)**: **ACTIVO / ESENCIAL** (Implementación completa 100% offline).
> * 🟢 **Módulo 4.2 — Vistas Paralelas y Comparativas de Traducciones**: **ACTIVO / ESENCIAL** (Implementación completa 100% offline con modo apilado móvil y split-screen panorámico).
> * ⏸️ **Módulo 4.3 — Pronunciación Fonética y Audio (TTS)**: **EN STANDBY / EN PAUSA** (Documentado en arquitectura como reserva futura; **NO se codifica ni se despliega todavía** hasta decidir el momento oportuno).
>
> **Estilo Visual**: **Pergamino Alejandrino** (Vitela marfil `#F5EEDB` / Códice espresso `#181412`), tipografías académicas SIL offline y contraste WCAG AAA.  
> **Arquitectura de Navegación**: Preserva intacto el **Enfoque B (Híbrido)** consolidado en v1.4.0 (Barra inferior de 3 botones + `BereaDrawer ☰`).  
> **Regla de Firmado y Publicación**: Firmado obligatorio con clave oficial `android/berea-release.jks` (`CN=NetOps Solutions`), almacenamiento en `release_builds/v1.5.0/` y publicación en GitHub Releases **estrictamente como BORRADOR (`draft: true`)**.  
> **Regla de Trabajo**: Documento de diseño y aprobación. **No tocar código fuente (`lib/`, `android/`, `assets/`) hasta aprobación explícita.**

---

## 🧭 1. Visión General de la Fase 4 y Estado de sus Componentes

Con la versión **v1.4.0** ya consolidada (Biblia canónica 100% íntegra de 1.189 capítulos, 14.197 entradas Strong con derivaciones/STEPBible/relaciones, 66 resúmenes bíblicos y 35 biografías), la **Fase 4** lleva a **Berea Interlineal** al nivel de software exegético de seminario aplicando dos pilares clásicos de la hermenéutica: **la Escritura interpreta a la Escritura** (Referencias Cruzadas) y **el contraste textual comparativo** (Vistas Paralelas).

```mermaid
flowchart TD
    F4["🔍 Fase 4: Herramientas de Estudio Bíblico (v1.5.0)"]

    F4 --> M41["🟢 Módulo 4.1: Referencias Cruzadas TSK (ACTIVO)
    • ~340.000 vínculos bíblicos 100% offline en SQLite
    • Ordenados por relevancia teológica (votes)
    • Lectura rápida en QuickVerseModalSheet sin perder posición
    • Navegación encadenada con historial de retorno"]

    F4 --> M42["🟢 Módulo 4.2: Vistas Paralelas y Comparativas (ACTIVO)
    • RV1960 + Literal Interlineal + Original Hebreo/Griego
    • Históricas y libres: Oso 1569, RV1602, RV1909, VBL, LXX (AT) y KJV
    • Comparador rápido por versículo + Capítulo paralelo
    • Adaptativo: Apilado en móvil / Split-Screen en pantalla ancha"]

    F4 -. "PAUSADO" .-> M43["⏸️ Módulo 4.3: Pronunciación Fonética y Audio TTS (EN STANDBY)
    • Reservado en hoja de ruta sin fecha activa
    • No se instala ni codifica en v1.5.0
    • Se reactivará únicamente por decisión expresa"]
```

---

## 🔗 2. Módulo 4.1 (ACTIVO): Referencias Cruzadas (*Treasury of Scripture Knowledge — TSK*)

### 2.1. Propósito Teológico y Alcance
Permitir que, al estudiar cualquier versículo de los 66 libros, el usuario descubra de inmediato qué otros pasajes del Antiguo y Nuevo Testamento citan, cumplen, amplían o aclaran esa misma verdad bíblica, sin conexión a internet y sin perder el hilo de su lectura actual.

### 2.2. Fuente de Datos Abierta y Curación
* **Dataset base**: Compilación pública de *OpenBible.info Cross-References* derivada del clásico *Treasury of Scripture Knowledge (TSK)* (dominio público / licencia abierta CC-BY, ~344.000 pares versículo-a-versículo/rango con puntuación de relevancia `votes`).
* **Mapeo canónico estricto**:
  * Un script dedicado `tools/populate_v150_cross_references.py` traducirá las abreviaturas estándar OSIS (`Gen`, `Exod`, `Hag`, `Matt`, `Rev`...) a los 66 IDs exactos de `books` en Berea (`Gn`, `Ex`, `Ha`, `Mt`, `Ap`...).
  * Se validará que el 100% de las referencias apunten a versículos reales presentes en la tabla `verses` (cero referencias rotas o huérfanas).
  * Se clasificarán automáticamente etiquetas útiles de relación:
    * `at_nt`: Conexión entre Antiguo y Nuevo Testamento (profecía/cumplimiento o cita apostólica).
    * `mismo_testamento`: Paralelo dentro del mismo testamento (ej. Evangelios sinópticos o Reyes/Crónicas).

### 2.3. Modelo de Datos en SQLite (`assets/data/logos_k_logos.db`)

Para minimizar el peso en disco y lograr consultas en **`< 2 ms`**, la tabla vincula el origen mediante `from_verse_id` (clave entera directa a `verses.id`):

```sql
-- Tabla de Referencias Cruzadas (TSK)
CREATE TABLE IF NOT EXISTS cross_references (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_verse_id INTEGER NOT NULL,        -- FK a verses(id) del versículo origen
    to_book_id TEXT NOT NULL,              -- ID del libro destino (ej. 'Is', 'Jn', 'Ro')
    to_chapter INTEGER NOT NULL,           -- Capítulo destino
    to_verse_start INTEGER NOT NULL,       -- Versículo inicial destino
    to_verse_end INTEGER NOT NULL,         -- Versículo final destino (= start si es 1 solo verso)
    votes INTEGER NOT NULL DEFAULT 0,      -- Peso de relevancia TSK/OpenBible (mayor = más directa)
    relation_scope TEXT NOT NULL DEFAULT 'general', -- 'at_nt', 'sinoptico', 'mismo_libro', 'general'
    FOREIGN KEY (from_verse_id) REFERENCES verses(id)
);

-- Índice principal de consulta ultrarrápida ordenada por relevancia
CREATE INDEX IF NOT EXISTS idx_xref_from_votes
    ON cross_references(from_verse_id, votes DESC);
```

* **Nuevo modelo en Dart (`lib/data/models.dart`)**:
  ```dart
  class CrossReferenceItem {
    final int id;
    final int fromVerseId;
    final String toBookId;
    final int toChapter;
    final int toVerseStart;
    final int toVerseEnd;
    final int votes;
    final String relationScope;
    final String? previewText; // Texto RV1960 del versículo inicial para lectura instantánea

    String get formattedRef; // Ej: "Isaías 53:5" o "Juan 1:1-3"
  }
  ```
* **Nuevos métodos en `DatabaseService` (`lib/data/database_service.dart`)**:
  * `Future<List<CrossReferenceItem>> getCrossReferencesForVerse(int verseId, {int limit = 25, String? testamentFilter})` — retorna referencias ordenadas por `votes DESC` ya hidratadas con la vista previa RV1960 del destino mediante un `LEFT JOIN` rápido.
  * `Future<Map<int, int>> getCrossReferenceCountsForChapter(String bookId, int chapter)` — consulta en un solo `GROUP BY` cuántas referencias tiene cada versículo del capítulo actual (`< 3 ms`) para mostrar badges discretos sin penalizar el scroll.
  * `Future<List<Verse>> getVerseRange(String bookId, int chapter, int startVerse, int endVerse)` — permite mostrar rangos completos (ej. *Isaías 53:4-6*) dentro del modal rápido.

### 2.4. Experiencia de Usuario (UI/UX) en Pergamino Alejandrino

```mermaid
sequenceDiagram
    autonumber
    actor Usuario
    participant Lector as BibleScreen (Capítulo o Versículo)
    participant Sheet as CrossReferencesSheet
    participant Modal as QuickVerseModalSheet (Mejorado)
    participant DB as SQLite (logos_k_logos.db)

    Usuario->>Lector: Expande un versículo (ej. Juan 1:1)
    Lector->>DB: getCrossReferenceCountsForChapter()
    Lector-->>Usuario: Muestra chip "🔗 Referencias (24)"
    Usuario->>Lector: Pulsa "🔗 Referencias"
    Lector->>DB: getCrossReferencesForVerse(verseId)
    Lector->>Sheet: Abre hoja deslizable con filtros (Todas / AT / NT) y vista previa RV1960
    Usuario->>Sheet: Pulsa "Génesis 1:1"
    Sheet->>Modal: Abre QuickVerseModalSheet con texto + interlineal hebreo
    Note over Modal: El usuario NO pierde su lugar en Juan 1:1
    Usuario->>Modal: Puede explorar referencias encadenadas o pulsar "Ir al capítulo"
```

1. **Integración no invasiva en `_ChapterVerseBlock` y `_SingleVerseView` (`lib/features/bible/bible_screen.dart`)**:
   * En la barra de acciones del versículo expandido (junto a Marcador y Nota), se agrega el botón compacto **`🔗 Referencias (N)`** en tono bronce/ámbar del Pergamino Alejandrino.
   * Dentro del panel expandido, opcionalmente se muestra una vista previa condensada con los **3–5 pasajes más relevantes** como chips táctiles rápidos + botón **«Ver todas (N)»**.
2. **Hoja Completa de Referencias (`lib/features/bible/cross_references_sheet.dart`)**:
   * `DraggableScrollableSheet` estilizado en Pergamino Alejandrino.
   * Filtros rápidos en píldoras: **«Todas»**, **«Antiguo Testamento»**, **«Nuevo Testamento»**, **«Más relevantes»**.
   * Cada tarjeta muestra:
     * Cita formateada en negrita ámbar (ej. `Génesis 1:1`, `Proverbios 8:22-30`).
     * Etiqueta contextual (`AT ↔ NT` si cruza testamentos).
     * Texto completo del versículo destino en RV1960 (con el tamaño de fuente configurado por el usuario).
     * Dos acciones claras: tocar la tarjeta abre `QuickVerseModalSheet` (con su interlineal hebreo/griego); icono de salto directo navega al capítulo completo.
3. **Evolución de `QuickVerseModalSheet` (`lib/features/bible/quick_verse_modal_sheet.dart`)**:
   * Soporte para **rangos de versículos** (`toVerseStart..toVerseEnd`, ej. *Salmos 22:16-18*).
   * Botón interno **«Ver referencias de este pasaje»** con pila de navegación (*breadcrumb* ej. `Juan 1:1 → Génesis 1:1 → Hebreos 11:3`) y botón **«Volver a mi lectura»** para nunca perder el capítulo original.

---

## ⚖️ 3. Módulo 4.2 (ACTIVO): Vistas Paralelas y Comparativas de Traducciones

### 3.1. Propósito Exegético y Traducciones Incluidas (100% Legales y Offline)
Permitir contrastar la traducción base **RV1960** frente a otras traducciones y frente al propio texto original/literal sin salir de la aplicación ni depender de internet.

Para garantizar **cero conflictos de derechos de autor** y máxima riqueza histórica y exegética, se incorpora un catálogo inicial extensible de **9 capas comparables**:

| Código | Nombre en UI | Idioma | Alcance | Origen / Licencia | Peso en BD | Valor Exegético e Histórico |
| :--- | :--- | :---: | :---: | :--- | :---: | :--- |
| **`rv60`** | **Reina-Valera 1960** | Español | AT + NT | Base actual de Berea (`verses.translation`) | `0 MB` (ya existe) | Texto clásico de referencia en la iglesia hispana. |
| **`literal`** | **Literal Interlineal** | Español | AT + NT | Generado dinámicamente desde `words.translation` | `0 MB` | Traducción directa palabra por palabra desde el hebreo/griego. |
| **`original`** | **Texto Original (BHS / Koiné)** | Hebreo / Griego | AT + NT | Generado dinámicamente desde `words.surface` con fuentes SIL | `0 MB` | Lectura limpia del manuscrito original (RTL en AT, LTR en NT) sin cajas interlineales. |
| **`ssee1569`** | **Biblia del Oso (1569)** | Español | AT + NT | Casiodoro de Reina (1569) — Dominio Público | `~3.8 MB` | Primera traducción completa al castellano directo de lenguas originales; joya histórica y lingüística. |
| **`rv1602`** | **Reina-Valera 1602 (del Cántaro)** | Español | AT + NT | Cipriano de Valera (1602) — Dominio Público | `~3.8 MB` | Primera gran revisión clásica de la Biblia del Oso, muy solicitada para estudio histórico y textual. |
| **`rv1909`** | **Reina-Valera 1909** | Español | AT + NT | Dominio Público | `~3.8 MB` | Contraste directo de la familia Reina-Valera previa a 1960. |
| **`vbl`** | **Versión Biblia Libre (VBL)** | Español | AT + NT | Libre (CC BY-SA 4.0) | `~3.8 MB` | Español contemporáneo y claro para contrastar pasajes complejos. |
| **`lxx`** | **Septuaginta (LXX)** | Griego Koiné | **AT (39 libros)** | Texto griego clásico (Rahlfs/Brenton/Swete) — Dominio Público | `~3.5 MB` | El Antiguo Testamento en griego usado por Jesús y los apóstoles; vital para rastrear citas del AT en el NT. |
| **`kjv`** | **King James Version (KJV)** | Inglés | AT + NT | Dominio Público (1769) | `~3.5 MB` | Puente directo con las definiciones originales de James Strong (1890). |

> [!NOTE]
> **Precisiones Técnicas y Legales**:
> * **Reina-Valera 1602**: Se empleará estrictamente el texto histórico de **Cipriano de Valera 1602 (Biblia del Cántaro, Dominio Público)**, evitando ediciones modernas protegidas por copyright.
> * **Septuaginta (LXX) en libros del Nuevo Testamento**: Como la LXX cubre únicamente los 39 libros del Antiguo Testamento (`scope = 'ot'`), si el usuario abre un libro del NT con `LXX` seleccionada como columna paralela, Berea mostrará una tarjeta informativa elegante (*«La Septuaginta LXX corresponde al Antiguo Testamento»*) con un botón de 1 toque para cambiar a **Griego Koiné Original (NT)**, sin mostrar filas vacías ni errores. Además, el texto griego de la LXX se renderizará automáticamente con las fuentes académicas SIL (*Cardo* / *Gentium Plus*) configuradas por el usuario.

> [!TIP]
> **Arquitectura abierta a futuras traducciones**: El esquema SQLite permite incorporar en el futuro otras versiones de dominio público (como *WEB* o versiones críticas adicionales) simplemente ejecutando el script poblador sin modificar la interfaz de Flutter.

### 3.2. Modelo de Datos en SQLite (`assets/data/logos_k_logos.db`)

```sql
-- Catálogo de Traducciones Disponibles
CREATE TABLE IF NOT EXISTS translations (
    code TEXT PRIMARY KEY,                 -- 'rv60', 'ssee1569', 'rv1602', 'rv1909', 'vbl', 'lxx', 'kjv', 'literal', 'original'
    name TEXT NOT NULL,                    -- Nombre completo (ej. 'Biblia del Oso (1569)', 'Septuaginta (LXX)')
    short_name TEXT NOT NULL,              -- Sigla para chips (ej. 'OSO 1569', 'RV1602', 'RV09', 'VBL', 'LXX', 'KJV')
    language TEXT NOT NULL,                -- 'es', 'en', 'gr', 'he_gr'
    scope TEXT NOT NULL DEFAULT 'all',     -- 'all' (AT+NT) o 'ot' (solo Antiguo Testamento, ej. LXX)
    is_virtual INTEGER NOT NULL DEFAULT 0, -- 1 si se construye desde verses/words ('rv60','literal','original')
    license TEXT NOT NULL DEFAULT '',      -- 'Dominio Público', 'CC BY-SA 4.0', etc.
    description TEXT NOT NULL DEFAULT '',  -- Breve nota histórica/académica de la traducción
    sort_order INTEGER NOT NULL DEFAULT 0
);

-- Textos de Traducciones Adicionales (indexados por verse_id)
CREATE TABLE IF NOT EXISTS verse_translations (
    verse_id INTEGER NOT NULL,             -- FK a verses(id)
    translation_code TEXT NOT NULL,        -- FK a translations(code)
    text TEXT NOT NULL,
    PRIMARY KEY (verse_id, translation_code),
    FOREIGN KEY (verse_id) REFERENCES verses(id),
    FOREIGN KEY (translation_code) REFERENCES translations(code)
);

CREATE INDEX IF NOT EXISTS idx_vtrans_code_verse
    ON verse_translations(translation_code, verse_id);
```

* **Persistencia de preferencias del usuario (`logos_user_data.db` → `user_settings`)**:
  * `parallel_mode_enabled`: `'true'` / `'false'` (si la vista paralela de capítulo está activa).
  * `parallel_primary_code`: por defecto `'rv60'`.
  * `parallel_secondary_code`: por defecto `'vbl'` (o `'literal'`).
  * `compare_selected_codes`: lista ordenada para el comparador rápido por versículo (por defecto `['rv60', 'rv1602', 'ssee1569', 'rv1909', 'vbl', 'literal', 'original', 'lxx', 'kjv']`, filtrando automáticamente `lxx` cuando se consulta un versículo del NT).

### 3.3. Diseño de Interfaz (UI/UX): Dos Modos Complementarios

Para evitar el error típico de otras apps bíblicas donde dos columnas en un teléfono estrecho vuelven ilegible el texto, Berea implementa **dos modalidades inteligentes y responsivas**:

#### Modalidad 1: Comparador Rápido de un Versículo (`ParallelCompareSheet`)
* Accesible con 1 toque desde el botón **`⚖️ Comparar`** dentro de cualquier versículo expandido (o en `_SingleVerseView`).
* Abre una hoja modal deslizable (`lib/features/bible/parallel_compare_sheet.dart`) que muestra **todas las traducciones activas apiladas** para ese versículo:
  ```text
  ┌──────────────────────────────────────────────────────────┐
  │ ⚖️ Comparativa — Juan 1:1                    [Configurar] │
  ├──────────────────────────────────────────────────────────┤
  │ [RV60]                                                   │
  │ En el principio era el Verbo, y el Verbo era con Dios,   │
  │ y el Verbo era Dios.                                     │
  ├──────────────────────────────────────────────────────────┤
  │ [VBL]                                                    │
  │ En el principio ya existía la Palabra. La Palabra estaba │
  │ con Dios, y la Palabra era Dios.                         │
  ├──────────────────────────────────────────────────────────┤
  │ [LITERAL]                                                │
  │ En principio era el Verbo y el Verbo era hacia el Dios   │
  │ y Dios era el Verbo.                                     │
  ├──────────────────────────────────────────────────────────┤
  │ [ORIGINAL • GRIEGO KOINÉ]                                │
  │ Ἐν ἀρχῇ ἦν ὁ λόγος, καὶ ὁ λόγος ἦν πρὸς τὸν θεόν...      │
  ├──────────────────────────────────────────────────────────┤
  │ [KJV]                                                    │
  │ In the beginning was the Word, and the Word was with     │
  │ God, and the Word was God.                               │
  └──────────────────────────────────────────────────────────┘
  ```
* Permite copiar la comparativa completa al portapapeles con formato limpio y activar/desactivar qué versiones aparecen.

#### Modalidad 2: Vista Paralela de Capítulo Completo (Toggle en el Lector)
* Botón dedicado **`⚖️` (`Icons.view_column_rounded` / `Icons.compare_arrows_rounded`)** en el `AppBar` de [bible_screen.dart](file:///d:/user/Desktop/SMART%20FILES/OCHOA%20MORA/TRABAJOS%20EN%20PHYTON/LogosKLogos/V0/lib/features/bible/bible_screen.dart#L582-L611) (junto a los controles de lectura existentes).
* Al activarse, aparece una **sub-barra compacta de selección de versiones** estilo Pergamino Alejandrino justo debajo de la barra de pasaje:
  * `[ RV1960 ▾ ]  ⇄  [ VBL ▾ ]` (el botón central `⇄` intercambia versión principal y secundaria; tocar cualquier chip abre el selector rápido entre las 9 capas, agrupadas en *Español*, *Lenguas Originales / LXX* e *Inglés*).
* **Layout Responsivo Automático**:
  * **En Teléfono Vertical (`width < 680dp`) — Vista Sincronizada Apilada por Versículo**:
    * Cada versículo se presenta en una tarjeta serena con el número del versículo, el texto de la **Versión A** arriba y el texto de la **Versión B** debajo (en bloque suavemente tintado en tono pergamino secundario `#EDE4CE` / `#241D19`), garantizando lectura cómoda sin palabras cortadas.
    * Mantiene intactos los resaltados teológicos, marcadores, notas y la expansión interlineal al pulsar el versículo.
  * **En Tablet / Teléfono Horizontal (`width >= 680dp`) — Vista Split-Screen de 2 Columnas Sincronizadas**:
    * Cada versículo renderiza una fila de 2 columnas (`Row` con `Expanded` 50% / 50% y divisor vertical bronce sutil) donde el versículo `N` de la Versión A queda **exactamente alineado horizontalmente** con el versículo `N` de la Versión B.

---

## ⏸️ 4. Módulo 4.3 (EN STANDBY / EN PAUSA): Pronunciación Fonética y Audio (TTS)

> [!WARNING]
> **ESTADO OFICIAL: EN STANDBY / EN PAUSA**  
> Por decisión estratégica del proyecto, este sub-módulo **queda en pausa y NO se implementará en la versión v1.5.0**. Se deja especificado en este plan únicamente como reserva técnica y arquitectónica para cuando se decida en qué momento retomarlo.

### 4.1. Motivos de la Pausa Estratégica
1. **Rigor Fonético en Lenguas Bíblicas**: Los motores TTS nativos de Android/iOS pronuncian hebreo israelí moderno y griego moderno, que difieren fonéticamente del hebreo bíblico tiberiano y del griego koiné histórico. Introducir un TTS genérico apresurado podría confundir a los estudiantes.
2. **Priorización de Valor Exegético**: Entregar primero **Referencias Cruzadas (TSK)** y **Vistas Paralelas** maximiza la profundidad de estudio sin añadir dependencias nativas de audio ni permisos adicionales en esta iteración.

### 4.2. Alcance Reservado para el Momento en que se Reactive
Cuando se autorice salir de standby (en una futura versión `v1.5.x` o posterior), el módulo contemplará dos etapas limpias:
1. **Etapa A — Guía Interactiva de Pronunciación y Transliteración (100% Offline, sin TTS)**:
   * Referencia interactiva del alefato hebreo (consonantes, *nikud* / puntos vocálicos, *dagesh*) y del alfabeto griego koiné (vocales, diptongos, espíritus áspero/suave y acentos), accesible desde el Diccionario Strong y `WordDetailSheet`.
   * Mejora del despliegue fonético paso a paso sobre el campo `strong_entries.pronunciation` ya presente en la base de datos.
2. **Etapa B — Audio / Síntesis de Voz (TTS o Clips Curados)**:
   * Definición de estrategia óptima al momento de reactivación:
     * *Alternativa 1*: Paquete de audio curado (o descargable opcionalmente) para las raíces más frecuentes del AT y NT.
     * *Alternativa 2*: Integración de motor TTS (`flutter_tts`) con selector de pronunciación (moderna/aproximada) y advertencia pedagógica transparente.
   * **Puntos de anclaje futuros ya compatibles** (sin añadir botones vacíos ahora): cabecera de `StrongDetailScreen` y ficha `WordDetailSheet`.

---

## 🧭 5. Integración en la Aplicación, Guía Interactiva y Ajustes

### 5.1. Archivos Nuevos y Modificados Previstos (Cuando se apruebe la implementación)

| Archivo | Tipo | Responsabilidad |
| :--- | :---: | :--- |
| `tools/populate_v150_cross_references.py` | Nuevo (Script) | Procesa e inserta ~340k referencias TSK en `cross_references` + validación de integridad. |
| `tools/populate_v150_translations.py` | Nuevo (Script) | Inserta catálogo `translations` y textos **Biblia del Oso 1569, RV1602, RV1909, VBL, Septuaginta LXX (AT) y KJV** en `verse_translations` + `VACUUM`/`ANALYZE`. |
| `lib/data/models.dart` | Modificación | Modelos `CrossReferenceItem`, `BibleTranslation` y `ParallelVerseBundle`. |
| `lib/data/database_service.dart` | Modificación | Consultas indexadas de referencias cruzadas, rangos de versículos y capítulos paralelos. |
| `lib/data/study_service.dart` | Modificación | Persistencia en `user_settings` de traducciones paralelas elegidas y estado del modo paralelo. |
| `lib/features/bible/cross_references_sheet.dart` | Nuevo (UI) | Hoja modal completa de referencias cruzadas con filtros AT/NT y vista previa RV1960. |
| `lib/features/bible/parallel_compare_sheet.dart` | Nuevo (UI) | Comparador rápido multi-versión para un versículo individual. |
| `lib/features/bible/quick_verse_modal_sheet.dart` | Modificación | Soporte para rangos (`vStart..vEnd`), botón de referencias encadenadas y retorno rápido. |
| `lib/features/bible/bible_screen.dart` | Modificación | Botón toggle de Vista Paralela, sub-barra selector de traducciones, layout apilado/split-screen y chips `🔗 Referencias` / `⚖️ Comparar`. |
| `lib/core/tour/tour_steps_factory.dart` | Modificación | Nueva guía interactiva para **`v1.5.0`** destacando Vista Paralela y Referencias Cruzadas junto con las herramientas existentes. |
| `lib/features/settings/settings_screen.dart` | Modificación | Preferencias de traducciones paralelas predeterminadas y tarjeta de novedades `v1.5.0`. |
| `lib/shell/widgets/berea_drawer.dart` | Modificación | Actualización de etiqueta a `Versión 1.5.0 • Edición Exegética` y `Guía de Uso v1.5.0`. |
| `test/v150_phase4_study_tools_test.dart` | Nuevo (Tests) | Suite de pruebas unitarias y de widgets para TSK, vistas paralelas y no-regresión. |

### 5.2. Actualización de la Guía de Uso Interactiva (`v1.5.0`)
Siguiendo el estándar de `InteractiveTourOverlay`, al iniciar la **v1.5.0** por primera vez el usuario verá el recorrido actualizado que incluirá:
1. **Novedad — Vista Paralela**: Señala el nuevo botón en el `AppBar` del lector y explica cómo contrastar RV1960 con Biblia del Oso 1569, RV1602, RV1909, VBL, Literal Interlineal, Original Hebreo/Griego, Septuaginta LXX (AT) y KJV.
2. **Novedad — Referencias Cruzadas (TSK)**: Señala el chip `🔗 Referencias` dentro del versículo expandido y explica cómo leer pasajes correlacionados en modal sin perder la lectura actual.
3. **Recorrido de funciones consolidadas**: Menú Persiana (`BereaDrawer ☰`), Barra Inferior Enfoque B (Biblia, Diccionario, Mi Estudio), Diccionario Strong enriquecido (derivaciones, STEPBible, similitudes y familia) y Resumen Bíblico de los 66 libros.

---

## 📊 6. Impacto en Tamaño, Rendimiento y Seguridad de Datos

| Métrica | Estado Actual (`v1.4.0`) | Estimado (`v1.5.0`) | Criterio de Aceptación |
| :--- | :---: | :---: | :--- |
| **`logos_k_logos.db` sin comprimir** | `79.6 MB` | `~108 – 113 MB` | Compactada con `VACUUM` y `ANALYZE` (incluye TSK + 6 traducciones extra). |
| **APK `arm64-v8a` (comprimido)** | `~45.7 MB` | `~58 – 63 MB` | El texto comprime ~3:1 dentro del APK; mantener por debajo de `68 MB`. |
| **Consulta referencias de un capítulo** | N/A | `< 3 ms` | Un solo query `GROUP BY` por capítulo. |
| **Carga capítulo paralelo completo** | `~6.8 ms` (1 versión) | `< 14 ms` (2 versiones) | Sin tirones de frames (60 fps fluidos). |
| **Datos del usuario (`logos_user_data.db`)** | Independiente (SQLite v2) | 100% Preservada | Cero pérdida de notas, marcadores, resaltados e historial al actualizar desde v1.3.x / v1.4.0. |

---

## 🧪 7. Protocolo de Verificación en Emulador, Firmado y Despliegue (`v1.5.0`)

### 7.1. Validación Automática Previa
1. `python tools/verify_bible_integrity.py` → verificar que los 66 libros, 1.189 capítulos y 31.100 versículos base siguen intactos + nueva verificación de 0 referencias cruzadas huérfanas y cobertura completa de **Biblia del Oso 1569, RV1602, RV1909, VBL, Septuaginta LXX (AT) y KJV**.
2. `flutter analyze` → **0 errores y 0 advertencias críticas**.
3. `flutter test` → 100% de suites pasando (`widget_test`, `update_service_test`, `strong_enrichment_test`, `v140_enciclopedia_test` y la nueva `v150_phase4_study_tools_test`).

### 7.2. Pruebas Funcionales en Emulador Android
> [!IMPORTANT]
> **Protocolo de Arranque Limpio**: Al instalar `v1.5.0` desde cero en el emulador, el desarrollador pulsará **«Omitir»** en la Guía Interactiva inicial para ejecutar primero las pruebas funcionales directas, y al final abrirá `BereaDrawer ☰ → Guía de Uso v1.5.0` para validar el tour interactivo completo paso a paso.

Checklist obligatoria en emulador (Tema Claro **Pergamino Alejandrino** y Tema Oscuro **Códice**):
1. **Referencias Cruzadas**:
   * Abrir **Génesis 1:1**, **Isaías 53:5**, **Juan 1:1**, **Romanos 3:23** y **Hageo 2:9**.
   * Verificar que aparece el contador de referencias, que abren ordenadas por relevancia, que el filtro AT/NT funciona y que tocar una cita abre `QuickVerseModalSheet` (incluyendo rangos ej. *v.1-3*) sin perder el capítulo original.
   * Probar navegación encadenada de 2 niveles y botón de retorno a la lectura original.
2. **Vistas Paralelas**:
   * Activar el toggle de **Vista Paralela** en el lector y alternar entre `RV60 + Oso 1569`, `RV60 + RV1602`, `RV60 + RV1909`, `RV60 + VBL`, `RV60 + Literal`, `RV60 + Original (Hebreo RTL / Griego LTR)`, `RV60 + Septuaginta LXX` (en AT, ej. Génesis 1 e Isaías 7:14) y `RV60 + KJV`.
   * Verificar el comportamiento elegante al abrir un libro del **Nuevo Testamento** con `LXX` seleccionada (muestra aviso claro con acceso rápido a Griego Koiné NT).
   * Probar el botón `⇄` de intercambio de versiones y el comparador rápido **`⚖️ Comparar`** de un versículo individual.
   * Rotar el emulador a modo **Horizontal (Landscape)** para validar el cambio automático a **Split-Screen de 2 columnas alineadas**.
3. **Confirmación de Standby (Módulo 4.3)**:
   * Verificar que **no aparezca ningún botón inactivo ni menú roto** de audio/TTS en la interfaz.
4. **No Regresión**:
   * Confirmar que resaltadores teológicos, notas, marcadores, swipe entre capítulos, diccionario Strong, resumen bíblico y biografías siguen funcionando al 100%.

### 7.3. Compilación, Firmado Oficial y Release Borrador en GitHub
1. Actualizar `pubspec.yaml` a `version: 1.5.0+11` (y `UpdateService.fallbackVersion = '1.5.0'`).
2. Compilar los 4 binarios en modo `--release` firmados con **`android/berea-release.jks`** (`alias: berea_key`, `CN=NetOps Solutions`):
   * `berea_interlineal_1.5.0_arm64-v8a.apk`
   * `berea_interlineal_1.5.0_armeabi-v7a.apk`
   * `berea_interlineal_1.5.0_x86_64.apk`
   * `berea_interlineal_1.5.0_universal.apk`
3. **Verificación obligatoria con `apksigner`**: Confirmar que los 4 APKs tienen la huella oficial SHA-256 `72:A9:9B:19:6F:45:...7D:78` (nunca `Android Debug`).
4. Guardar los 4 APKs, `checksums.txt` y `RELEASE_NOTES.md` en `release_builds/v1.5.0/`.
5. Crear la Release en GitHub bajo tag **`v1.5.0`** con estado estricto **`--draft` (`draft: true`)**, protegiendo a los usuarios en producción contra notificaciones OTA prematuras hasta el lanzamiento oficial.

---

## ✅ 8. Resumen de Alcance Confirmado para v1.5.0

1. **Catálogo de traducciones paralelas (9 capas offline)**: `RV1960` (base) + `Literal Interlineal` + `Original Hebreo/Griego` + **`Biblia del Oso 1569`** + **`Reina-Valera 1602 (del Cántaro)`** + **`RV1909`** + **`VBL (Versión Biblia Libre)`** + **`Septuaginta LXX (AT)`** + **`KJV (Inglés)`**.
2. **Peso estimado del APK**: Incorporar ~340.000 referencias TSK + las 6 traducciones históricas/libres sumará aprox. **12 a 17 MB** al APK descargable (quedando alrededor de ~58–63 MB en `arm64-v8a`, 100% offline y de carga instantánea).
3. **Alcance estricto de v1.5.0**: Ejecutar **Referencias Cruzadas (Módulo 4.1)** + **Vistas Paralelas (Módulo 4.2)**, manteniendo **Pronunciación Fonética / Audio TTS (Módulo 4.3) en STANDBY** hasta que indiques el momento de reactivarlo.
