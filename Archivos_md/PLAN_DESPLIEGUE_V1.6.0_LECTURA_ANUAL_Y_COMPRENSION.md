# 📅 Plan de Implementación v1.6.0: Plan de Lectura Anual de la Biblia (365 Días), Notificaciones en Pantalla Bloqueada y Reflexión «¿Qué entendiste?»

> **Documento de Especificación Técnica Oficial**: `PLAN_DESPLIEGUE_V1.6.0_LECTURA_ANUAL_Y_COMPRENSION.md`  
> **Versión Objetivo**: **v1.6.0 (`version: 1.6.0+13`) — Edición Disciplina Bíblica Anual**  
> **Base Acumulativa**: Construye sobre **v1.5.0** (actualmente en borrador), preservando intactos los 1.189 capítulos, el Diccionario Strong enriquecido, Resumen Bíblico de 66 libros, 35 Biografías, Referencias Cruzadas TSK y Vistas Paralelas de 9 capas.  
> **Alcance Principal**:
> 1. **Módulo «Lectura Anual» en el Menú Lateral (`BereaDrawer ☰`)**: Plan estructurado de **365 días** que recorre el **100% de la Biblia (66 libros / 1.189 capítulos)** de principio a fin.
> 2. **Notificaciones Diarias Inteligentes (Bandeja + Pantalla Bloqueada)**: Recordatorio offline nativo visible incluso con el teléfono bloqueado (`VISIBILITY_PUBLIC`), con los pasajes del día y acceso directo en 1 toque.
> 3. **Módulo de Comprensión y Reflexión «¿Qué entendiste?»**: Serie de preguntas guiadas por cada día del plan (comprobación rápida de comprensión + reflexión escrita personal) guardadas permanentemente en el Diario Anual del usuario.
>
> **Estilo Visual**: **Pergamino Alejandrino** (Vitela marfil `#F5EEDB` / Códice espresso `#181412`), contraste WCAG AAA y tipografías académicas SIL offline.  
> **Regla de Firmado y Publicación**: Firmado oficial obligatorio con `android/berea-release.jks` (`CN=NetOps Solutions`), almacenado en `release_builds/v1.6.0/` y publicado en GitHub Releases **estrictamente como BORRADOR (`draft: true`)**.  
> **Regla de Trabajo**: Especificación de diseño y arquitectura. **No tocar código fuente (`lib/`, `android/`, `assets/`) hasta aprobación formal.**

---

## 🧭 1. Visión General y Arquitectura de la v1.6.0

El objetivo de la **v1.6.0** es acompañar al usuario cada día del año para que logre leer **toda la Biblia completa en 365 días**, recordándole con calidez qué le corresponde leer (incluso desde la pantalla bloqueada) y consolidando lo aprendido mediante preguntas de comprensión y aplicación personal.

```mermaid
flowchart TD
    Drawer["☰ BereaDrawer: '📅 Lectura Anual'"] --> PlanScreen["AnnualReadingPlanScreen (365 Días)"]
    LockScreen["🔒 Notificación Diaria (Pantalla Bloqueada / Bandeja)"] -->|"1 Toque → Deep Link"| PlanScreen

    PlanScreen --> TodayCard["📖 Lectura de Hoy (Día X de 365)
    • Capítulos del día (ej. Génesis 1–3)
    • Tiempo estimado y progreso anual (%)
    • Racha de días seguidos"]

    PlanScreen --> CalendarTab["🗓️ Calendario Completo (Meses 1–12)
    • Vista de los 365 días y los 1.189 capítulos
    • Estados: Completado / Hoy / Pendiente / Atrasado
    • Botón inteligente 'Ponerme al día'"]

    TodayCard -->|"Tocar capítulo"| BibleReader["Lector Bíblico (BibleScreen)
    • Barra sutil: 'Plan Día X • Marcar leído ✓'
    • Acceso pleno a Interlineal, TSK y Paralelo"]

    BibleReader -->|"Al completar los capítulos del día"| Quiz["✍️ '¿Qué entendiste hoy?'
    • 2–3 preguntas rápidas de comprensión (con cita)
    • 2–3 preguntas abiertas de reflexión y aplicación
    • Guardado permanente en Diario Anual SQLite"]

    Quiz --> Journal["📓 Mi Diario Anual de Reflexiones
    • Historial de lo entendido en todo el año
    • Buscador por libro o palabra clave"]
```

---

## 📖 2. Diseño del Plan de Lectura Anual (365 Días = 1.189 Capítulos Exactos)

### 2.1. Garantía Matemática de Cobertura Total
* La Biblia consta exactamente de **66 libros y 1.189 capítulos** (929 del Antiguo Testamento + 260 del Nuevo Testamento).
* Distribuidos en **365 días**:
  * Promedio exacto: `1.189 / 365 = 3.257 capítulos por día`.
  * En la práctica: **271 días de 3 capítulos** + **94 días de 4 capítulos** = `813 + 376 = 1.189 capítulos exactos` (alrededor de 10–14 minutos diarios).
  * Los capítulos muy extensos (como **Salmos 119** con 176 versículos o **Números 7**) se asignan inteligentemente en jornadas de 1–2 capítulos para mantener un tiempo de lectura diario equilibrado.

### 2.2. Dos Modalidades de Plan Elegibles por el Usuario (Ambos cubren el 100%)
Al abrir **Lectura Anual** por primera vez, el usuario elige su modalidad preferida (pudiendo cambiar después sin perder capítulos ya marcados):

| Modalidad | Código | Estructura Diaria | Ideal para... |
| :--- | :---: | :--- | :--- |
| **1. Plan Canónico Continuo (Recomendado / Por defecto)** | `canonical_365` | Recorre en orden desde **Génesis 1** (Día 1) hasta **Apocalipsis 22** (Día 365), ~3–4 capítulos seguidos por día. | Quienes desean leer cada libro completo sin interrupciones y seguir el hilo narrativo de toda la Escritura. |
| **2. Plan Equilibrado AT + NT + Salmos** | `blended_365` | Cada día combina **2–3 capítulos del Antiguo Testamento + 1 capítulo del Nuevo Testamento** (integrando Salmos y Proverbios de forma dosificada). | Quienes prefieren leer Evangelios/Epístolas junto con el Antiguo Testamento todos los días del año. |

### 2.3. Fechas Flexibles y Manejo de Años Bisiestos
* **Dos modos de calendario**:
  1. **Año Calendario (`1 de enero – 31 de diciembre`)**: El Día 1 corresponde al 1 de enero y el Día 365 al 31 de diciembre. Si el usuario entra a mitad de año, puede seguir desde la fecha actual o iniciar desde el Día 1.
  2. **Inicio Personalizado (`Día 1 = Fecha de inicio elegida`)**: Ideal para quien instala la app en cualquier mes del año y desea completar sus 365 días consecutivos.
* **Año bisiesto (29 de febrero)**: Se presenta como **«Día de Gracia y Repaso»** para ponerse al día con lecturas pendientes o meditar en el Diario de Reflexiones sin desplazar los 365 días del plan.
* **Reajuste sin culpa («Ponerme al día»)**: Si el usuario se atrasa varios días, el plan ofrece un botón amigable que recalcula la fecha de inicio para que su próximo día pendiente pase a ser «Hoy», evitando desánimo y abandono.

---

## 🔔 3. Notificaciones Diarias (Bandeja de Notificaciones + Pantalla Bloqueada)

### 3.1. Comportamiento Esperado para el Usuario
El usuario recibe cada día, a la hora que haya configurado (por defecto **`07:00 AM`**, 100% offline), una notificación clara y solemne visible **tanto en la bandeja de notificaciones como en la pantalla bloqueada del teléfono**:

```text
┌────────────────────────────────────────────────────────────────┐
│ 📖 Berea Interlineal  •  ahora                                 │
│ Lectura Anual — Día 14 de 365                                  │
│ Hoy te corresponde: Génesis 40–42 (≈ 11 min)                   │
│ Toca para leer tu porción diaria y responder ¿Qué entendiste?  │
│                                                                │
│   [ 📖 Leer ahora ]              [ ⏰ Recordar en 1 h ]        │
└────────────────────────────────────────────────────────────────┘
```

### 3.2. Arquitectura Nativa Android (Sin Bloating, Coherente con v1.5.0)
El proyecto ya cuenta con una arquitectura nativa muy limpia en Kotlin (`MainActivity.kt`, `UpdateReminderWorker.kt`, `androidx.work:work-runtime-ktx:2.10.0` y permiso `POST_NOTIFICATIONS` ya declarado en `AndroidManifest.xml`), sin depender de librerías externas pesadas. Para mantener el APK liviano y garantizar confiabilidad en Android 12, 13, 14, 15 y 16:

1. **Canal Dedicado de Notificaciones (`berea_daily_reading`)**:
   * Nombre visible en ajustes del sistema: **«Lectura Anual Diaria»**.
   * Importancia: `NotificationManager.IMPORTANCE_HIGH` (permite aviso en pantalla bloqueada y bandeja con sonido/vibración respetuosos).
   * **Visibilidad en Pantalla Bloqueada**:
     * `channel.lockscreenVisibility = Notification.VISIBILITY_PUBLIC`
     * En el builder: `.setVisibility(NotificationCompat.VISIBILITY_PUBLIC)` + `.setCategory(NotificationCompat.CATEGORY_REMINDER)` + `NotificationCompat.BigTextStyle()`.
     * *(Nota técnica Android: Si el usuario tiene activada a nivel global de su teléfono la opción de privacidad «Ocultar contenido sensible en pantalla bloqueada», `VISIBILITY_PUBLIC` garantiza que Android sí muestre el título y los capítulos bíblicos del día en la pantalla bloqueada, al no ser un dato bancario ni privado).*
2. **Programación Confiable y Resiliente (`AlarmManager` + `BootReceiver` + `WorkManager`)**:
   * **`DailyReadingAlarmReceiver.kt`** (nuevo `BroadcastReceiver`):
     * Se dispara a la hora diaria configurada (usando `setExactAndAllowWhileIdle` si el dispositivo otorga permiso exacto o `setAndAllowWhileIdle` como fallback 100% seguro sin excepciones en Android 14/15/16).
     * Consulta en `SharedPreferences` nativas (sincronizadas desde Flutter) el resumen del día actual y verifica si la lectura de hoy **ya fue marcada como completada**. Si ya la completó, **no molesta al usuario** y reprograma silenciosamente la del día siguiente.
     * Incluye acción rápida **`Posponer 1 hora`** manejada por el mismo receiver.
   * **`DailyReadingBootReceiver.kt`** (nuevo `BroadcastReceiver`):
     * Registrado en `AndroidManifest.xml` con permiso `RECEIVE_BOOT_COMPLETED` para `ACTION_BOOT_COMPLETED`, `ACTION_TIMEZONE_CHANGED`, `ACTION_TIME_CHANGED` y `ACTION_MY_PACKAGE_REPLACED`. Reprograma automáticamente la alarma diaria al encender el teléfono o actualizar la app.
   * **Respaldo con `WorkManager`**: Al igual que `UpdateReminderWorker.kt`, una verificación ligera asegura que el calendario de la próxima notificación siempre tenga cargado el pasaje exacto de los próximos 7 días (incluso si el usuario no abre la app durante una semana).
3. **Recordatorio Nocturno Opcional y Editable («Solo si faltó leer hoy»)** *(Confirmado)*:
   * Activador independiente en `Lectura Anual` y `Ajustes`, con **selector de hora totalmente editable** (hora sugerida por defecto: **`08:30 PM` / `20:30`**).
   * Se dispara únicamente si a esa hora aún quedan capítulos pendientes del día; si el usuario ya completó su porción diaria, se suprime automáticamente.
4. **Apertura Directa (Deep Link desde Pantalla Bloqueada)**:
   * Al tocar la notificación o el botón **«Leer ahora»**, `MainActivity.kt` captura la acción `ACTION_OPEN_DAILY_READING` y la despacha a Flutter por `MethodChannel('com.netopssolutions.berea_interlineal/reading_plan')`, abriendo directamente **Lectura Anual** (o el primer capítulo pendiente de hoy en el lector).
5. **Compatibilidad iOS**:
   * Definición del mismo `MethodChannel` en `AppDelegate.swift` usando `UNUserNotificationCenter` + `UNCalendarNotificationTrigger` (visible en pantalla bloqueada por defecto en iOS), conservando la compatibilidad con el pipeline `.github/workflows/build_ios_releases.yml`.

---

## ✍️ 4. Módulo Interactivo «¿Qué entendiste?» (Comprensión y Reflexión Diaria)

Este módulo transforma la lectura anual de una simple lista de verificación en un **estudio bíblico consciente y transformador**, fiel al lema de Berea (*Hechos 17:11*).

### 4.1. Estructura de la Sesión «¿Qué entendiste?» (Al terminar la lectura del día)
Cuando el usuario completa los capítulos del día (o pulsa el botón **«Responder: ¿Qué entendiste?»** en la tarjeta del día), se abre `DailyComprehensionSheet` dividido en **dos pestañas/pasos ágiles** (2 a 4 minutos):

#### Parte A — Comprobación Rápida de Comprensión (2 a 3 preguntas del pasaje de hoy)
* Preguntas específicas elaboradas para la porción bíblica exacta de ese día (almacenadas 100% offline en `logos_k_logos.db`).
* **Ejemplo ilustrativo (Día 1 — Génesis 1–3)**:
  1. *¿En qué día de la creación formó Dios al hombre y a la mujer a su imagen y semejanza?*
     * (A) Día cuarto · (B) Día quinto · **(C) Día sexto** · (D) Día séptimo
     * *Explicación al responder*: «En Génesis 1:26-31 Dios crea al ser humano en el sexto día y ve que todo era bueno en gran manera.» *(Botón: «Ver Gn 1:27 en interlineal»)*.
  2. *¿Cuál fue la primera promesa de redención (protoevangelio) declarada por Dios tras la caída en Génesis 3?*
     * (A) El arco iris en las nubes · **(B) La simiente de la mujer herirá la cabeza de la serpiente (Gn 3:15)** · (C) El pacto con Abraham · (D) El arca de Noé.
* **Tono pedagógico y pastoral**: No penaliza errores; si el usuario elige otra opción, le muestra con amabilidad la respuesta correcta y el versículo exacto para que pueda abrirlo en `QuickVerseModalSheet` y verificarlo directamente en la Escritura.

#### Parte B — Reflexión Personal «¿Qué entendiste hoy?» (Preguntas Abiertas Guiadas)
* Cuaderno breve y sereno con **3 preguntas inductivas claras** (adaptadas al libro/género del día):
  1. **💡 Idea principal**: *Con tus propias palabras, ¿qué entendiste hoy de esta lectura?*
  2. **👑 Sobre Dios**: *¿Qué atributo, promesa o verdad acerca de Dios destaca en estos capítulos?*
  3. **🌱 Aplicación práctica**: *¿Qué enseñanza, mandamiento o actitud aplicarás hoy a tu vida?*
* *(Más 1 pregunta reflexiva específica de la porción del día, por ejemplo en Génesis 1–3: «¿Cómo cambia tu forma de ver tu valor personal saber que fuiste creado a imagen de Dios?»).*
* Al pulsar **«Guardar mi reflexión y completar Día X»**, se registra en el Diario Anual y se actualiza la racha y el porcentaje anual.

### 4.2. Diario Anual de Reflexiones («Mis Reflexiones del Año»)
* Pestaña dedicada dentro de `AnnualReadingPlanScreen` (y enlazada también desde `Mi Estudio`).
* Muestra cronológicamente todas las respuestas de *«¿Qué entendiste?»* ordenadas por día/mes, con buscador por libro o palabra clave, edición posterior y opción de saltar al pasaje correspondiente.

---

## 🗄️ 5. Modelo de Datos en SQLite (100% Offline y Seguro)

Se respeta estrictamente la separación arquitectónica de Berea entre **base bíblica de solo lectura** (`logos_k_logos.db`) y **base personal permanente del usuario** (`logos_user_data.db`):

### 5.1. Nuevas Tablas en `assets/data/logos_k_logos.db` (Solo lectura, ~1.5 MB adicionales)

```sql
-- 1. Catálogo de Planes Anuales
CREATE TABLE IF NOT EXISTS reading_plans (
    plan_id TEXT PRIMARY KEY,              -- 'canonical_365', 'blended_365'
    name TEXT NOT NULL,                    -- 'Plan Canónico Completo (365 Días)'
    description TEXT NOT NULL,
    total_days INTEGER NOT NULL DEFAULT 365,
    total_chapters INTEGER NOT NULL DEFAULT 1189
);

-- 2. Programación de los 365 Días por Plan
CREATE TABLE IF NOT EXISTS reading_plan_days (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id TEXT NOT NULL,                 -- FK a reading_plans(plan_id)
    day_number INTEGER NOT NULL,           -- 1..365
    title TEXT NOT NULL,                   -- Ej. 'La Creación y la Caída'
    passages_label TEXT NOT NULL,          -- Ej. 'Génesis 1–3'
    passages_json TEXT NOT NULL,           -- JSON: [{"bookId":"Gn","chapters":[1,2,3]}]
    estimated_minutes INTEGER NOT NULL DEFAULT 10,
    reflection_prompt TEXT NOT NULL,       -- Pregunta reflexiva específica del día
    key_verse_ref TEXT NOT NULL DEFAULT '',-- Versículo destacado del día (ej. 'Gn 1:1')
    UNIQUE(plan_id, day_number),
    FOREIGN KEY (plan_id) REFERENCES reading_plans(plan_id)
);

-- 3. Preguntas de Comprensión por Día ('¿Qué entendiste?')
CREATE TABLE IF NOT EXISTS reading_plan_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id TEXT NOT NULL,
    day_number INTEGER NOT NULL,           -- 1..365
    question_order INTEGER NOT NULL,       -- 1, 2, 3
    question_text TEXT NOT NULL,
    options_json TEXT NOT NULL,            -- JSON array de 4 opciones
    correct_index INTEGER NOT NULL,        -- 0..3
    explanation TEXT NOT NULL,             -- Explicación pastoral/exegética breve
    verse_ref TEXT NOT NULL,               -- Ej. 'Gn 1:27' (clickable en QuickVerseModalSheet)
    FOREIGN KEY (plan_id) REFERENCES reading_plans(plan_id)
);

CREATE INDEX IF NOT EXISTS idx_rplan_days_lookup
    ON reading_plan_days(plan_id, day_number);
CREATE INDEX IF NOT EXISTS idx_rplan_questions_lookup
    ON reading_plan_questions(plan_id, day_number, question_order);
```

### 5.2. Migración Limpia en `logos_user_data.db` (`_userDbVersion: 2 → 3`)

> [!CAUTION]
> **Preservación Absoluta de Datos del Usuario**: En `StudyService._openUserDatabase()`, la migración `onUpgrade` de versión `2` a `3` solo ejecutará `CREATE TABLE IF NOT EXISTS` para las nuevas tablas del plan anual, dejando **100% intactos** todos los marcadores, resaltados teológicos, notas de versículos, notas Strong e historial existentes de los usuarios que actualicen desde v1.3.x, v1.4.0 o v1.5.0.

```sql
-- 1. Progreso por Día y Capítulo del Plan Anual
CREATE TABLE IF NOT EXISTS user_reading_progress (
    id TEXT PRIMARY KEY,                   -- '{plan_id}_{day_number}'
    plan_id TEXT NOT NULL,
    day_number INTEGER NOT NULL,
    completed_chapters_json TEXT NOT NULL DEFAULT '[]', -- Ej. '["Gn:1","Gn:2","Gn:3"]'
    is_day_completed INTEGER NOT NULL DEFAULT 0,        -- 1 cuando todos los capítulos del día están leídos
    quiz_score INTEGER,                                 -- Ej. 3 (aciertos en comprensión)
    quiz_total INTEGER,                                 -- Ej. 3 (total preguntas)
    completed_at INTEGER,                               -- Timestamp epoch ms
    updated_at INTEGER NOT NULL
);

-- 2. Diario de Reflexiones Escritas ('¿Qué entendiste?')
CREATE TABLE IF NOT EXISTS user_reading_reflections (
    id TEXT PRIMARY KEY,                   -- '{plan_id}_{day_number}'
    plan_id TEXT NOT NULL,
    day_number INTEGER NOT NULL,
    passages_label TEXT NOT NULL,
    summary_answer TEXT NOT NULL DEFAULT '',            -- ¿Qué entendiste hoy?
    god_character_answer TEXT NOT NULL DEFAULT '',      -- ¿Qué aprendiste sobre Dios?
    application_answer TEXT NOT NULL DEFAULT '',        -- ¿Cómo lo aplicarás hoy?
    daily_prompt_answer TEXT NOT NULL DEFAULT '',       -- Respuesta a la pregunta específica del día
    updated_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_user_rp_plan_day
    ON user_reading_progress(plan_id, day_number);
CREATE INDEX IF NOT EXISTS idx_user_rr_plan_day
    ON user_reading_reflections(plan_id, day_number DESC);
```

* **Configuración en `user_settings` (tabla ya existente)**:
  * `reading_plan_active_id`: `'canonical_365'` o `'blended_365'` *(ambas modalidades habilitadas)*
  * `reading_plan_start_date`: fecha ISO (`YYYY-MM-DD`) o `'calendar_year'`
  * `reading_plan_notif_enabled`: `'true'` / `'false'`
  * `reading_plan_notif_hour`: `'7'` (0–23, totalmente editable)
  * `reading_plan_notif_minute`: `'0'` (0–59, totalmente editable)
  * `reading_plan_evening_reminder`: `'false'` / `'true'` (segundo recordatorio suave si falta leer hoy)
  * `reading_plan_evening_hour`: `'20'` (0–23, totalmente editable)
  * `reading_plan_evening_minute`: `'30'` (0–59, totalmente editable)

---

## 🎨 6. Integración en la Interfaz (UI/UX) en Pergamino Alejandrino

### 6.1. Entrada Destacada en el Menú Lateral (`lib/shell/widgets/berea_drawer.dart`)
Se añade una sección superior clara justo debajo de la cabecera del `BereaDrawer`:
* **SECCIÓN: `DISCIPLINA Y DEVOCIONAL`**
  * 📅 **`Lectura Anual`**
    * *Subtítulo dinámico*: `'Plan de la Biblia en 365 días • Día X (Y%)'` (o `'Lee toda la Biblia en un año con metas diarias'` si aún no ha comenzado).
    * *Icono*: `Icons.calendar_month_rounded` en tono ámbar/oro del Pergamino Alejandrino.

### 6.2. Pantalla Principal: `AnnualReadingPlanScreen` (3 Pestañas Limpias)
1. **Pestaña 1 — «Hoy»**:
   * **Cabecera de Progreso Anual**: Anillo o barra estilizada en oro/bronce mostrando `X / 1.189 capítulos`, porcentaje total (`XX.X%`), **racha actual** (`🔥 N días seguidos`) y estado (`Al día` o `N días por recuperar`).
   * **Tarjeta «Lectura del Día X»**:
     * Fecha legible + título temático del día + tiempo estimado.
     * Lista interactiva de capítulos de hoy con checkbox y botón **`Leer ›`** que lleva directo al capítulo en `BibleScreen`.
     * Botón destacado **`✍️ ¿Qué entendiste hoy?`** (cambia a **`✅ Reflexión guardada • Editar`** una vez respondido).
   * **Barra rápida de configuración de recordatorios**: Muestra `🔔 Recordatorio diario: 7:00 AM (Editable • Pantalla bloqueada)` + interruptor/hora editable del **recordatorio nocturno** (`8:30 PM si falta leer hoy`).
2. **Pestaña 2 — «365 Días» (Calendario Completo del Año)**:
   * Selector horizontal por **Mes (`Mes 1` a `Mes 12` o `Ene` a `Dic`)** + filtro (`Todos`, `Pendientes`, `Completados`).
   * Lista completa de los 365 días mostrando cada jornada, sus capítulos exactos y su estado visual, de modo que el usuario pueda ver **todo el recorrido anual completo** y navegar a cualquier día.
3. **Pestaña 3 — «Mis Reflexiones» (Diario «¿Qué entendiste?»)**:
   * Feed de tarjetas tipo pergamino con las reflexiones guardadas por el usuario durante el año, su puntaje de comprensión y buscador instantáneo.

### 6.3. Experiencia Integrada dentro del Lector Bíblico (`BibleScreen`)
* Cuando el usuario entra a un capítulo **desde el Plan de Lectura Anual**, aparece un cintillo discreto y elegante sobre el área de lectura (sin estorbar el texto ni reintroducir botones redundantes):
  * `📅 Día 14 • Génesis 40` — botón compacto `[ ✓ Marcar leído ]` y `[ Siguiente del día › ]`.
* Al marcar el último capítulo asignado del día, aparece un diálogo amable: **«¡Lectura del Día X completada! ¿Deseas responder las preguntas de ¿Qué entendiste??»** (`[ Responder ahora ]` / `[ Más tarde ]`).

---

## 🗂️ 7. Mapa de Archivos Nuevos y Modificados (Cuando se Apruebe)

| Archivo | Tipo | Responsabilidad |
| :--- | :---: | :--- |
| `tools/populate_v160_reading_plan.py` | Nuevo (Script) | Genera y valida los 2 planes de 365 días (exactamente 1.189 capítulos cada uno sin omisiones ni duplicados) + banco curado de preguntas de comprensión para los 365 días en `logos_k_logos.db`. |
| `tools/verify_reading_plan_integrity.py` | Nuevo (Script) | Verifica matemáticamente que ambos planes cubran los 66 libros y los 1.189 capítulos exactos, que existan preguntas válidas y citas reales en `verses`. |
| `android/.../DailyReadingAlarmReceiver.kt` | Nuevo (Kotlin) | Dispara la notificación diaria en bandeja y **pantalla bloqueada (`VISIBILITY_PUBLIC`)**, omite si ya leyó hoy y gestiona acción «Posponer 1h». |
| `android/.../DailyReadingBootReceiver.kt` | Nuevo (Kotlin) | Reprograma automáticamente la alarma diaria tras reinicio del teléfono, cambio de zona horaria o actualización OTA. |
| `android/.../MainActivity.kt` | Modificación | Registra canal `berea_daily_reading`, expone `MethodChannel` de programación/cancelación/prueba y captura el deep link `ACTION_OPEN_DAILY_READING`. |
| `android/app/src/main/AndroidManifest.xml` | Modificación | Declara `RECEIVE_BOOT_COMPLETED` y registra los receivers del recordatorio diario. |
| `lib/data/reading_plan_models.dart` | Nuevo (Dart) | Modelos `ReadingPlan`, `ReadingPlanDay`, `ReadingPassageRef`, `ComprehensionQuestion`, `UserReadingProgress` y `UserReadingReflection`. |
| `lib/data/reading_plan_service.dart` | Nuevo (Dart) | Motor de cálculo del día actual, racha (*streak*), reajuste de fechas, persistencia SQLite (`logos_user_data.db` v3) y sincronización con el canal nativo de notificaciones. |
| `lib/data/database_service.dart` | Modificación | Consultas indexadas a `reading_plans`, `reading_plan_days` y `reading_plan_questions`. |
| `lib/data/study_service.dart` | Modificación | Migración segura `onUpgrade` v2 → v3 creando `user_reading_progress` y `user_reading_reflections` sin tocar tablas previas. |
| `lib/features/reading_plan/annual_reading_plan_screen.dart` | Nuevo (UI) | Pantalla completa de **Lectura Anual** (pestañas *Hoy*, *365 Días* y *Mis Reflexiones*) + configuración de plan y hora de notificación. |
| `lib/features/reading_plan/daily_comprehension_sheet.dart` | Nuevo (UI) | Hoja interactiva **«¿Qué entendiste hoy?»** (comprobación rápida con citas + reflexión escrita guiada). |
| `lib/features/bible/bible_screen.dart` | Modificación | Cintillo contextual discreto únicamente cuando se abre un capítulo en sesión de Plan Anual. |
| `lib/shell/widgets/berea_drawer.dart` | Modificación | Nueva entrada destacada **`📅 Lectura Anual`** con progreso dinámico y etiqueta `Versión 1.6.0`. |
| `lib/shell/home_shell.dart` | Modificación | Conecta el deep link desde la notificación de pantalla bloqueada para abrir `AnnualReadingPlanScreen` y el acceso desde el Drawer. |
| `lib/features/settings/settings_screen.dart` | Modificación | Sección «Notificación de Lectura Anual» (activar/desactivar, selector de hora, recordatorio nocturno y botón de verificación) + tarjeta de novedades `v1.6.0`. |
| `lib/core/tour/tour_steps_factory.dart` | Modificación | Guía interactiva actualizada para **`v1.6.0`** presentando el Plan de Lectura Anual, notificaciones diarias y preguntas de comprensión. |
| `test/v160_reading_plan_test.dart` | Nuevo (Tests) | Suite de pruebas: cobertura exacta de 1.189 capítulos en 365 días, cálculo de racha, año bisiesto, migración SQLite v2→v3 y widget tests de `¿Qué entendiste?`. |

---

## 🧪 8. Protocolo de Pruebas en Emulador, Firmado y Despliegue (`v1.6.0`)

### 8.1. Validación Automática Previa
1. `python tools/verify_bible_integrity.py` + `python tools/verify_reading_plan_integrity.py`:
   * Confirmar 66 libros / 1.189 capítulos / 31.100 versículos intactos.
   * Confirmar que `canonical_365` y `blended_365` suman exactamente **1.189 capítulos en 365 días** (0 capítulos faltantes, 0 duplicados) y 100% de las citas en preguntas existen en la BD.
2. `flutter analyze` → **0 errores**.
3. `flutter test` → 100% de suites pasando (incluyendo no-regresión de v1.4.0 y v1.5.0).

### 8.2. Pruebas Funcionales en Emulador Android
> [!IMPORTANT]
> **Protocolo de Arranque Limpio**: Al instalar `v1.6.0` desde cero en el emulador, pulsar primero **«Omitir»** en la Guía Interactiva inicial para ejecutar todas las pruebas funcionales con fluidez, y al final abrir `BereaDrawer ☰ → Guía de Uso v1.6.0` para validar el recorrido guiado completo.

Checklist obligatoria en emulador (Tema Claro **Pergamino Alejandrino** y Tema Oscuro **Códice**):
1. **Menú y Navegación**: Abrir `BereaDrawer ☰` → pulsar **«📅 Lectura Anual»**, elegir modalidad y verificar que los 365 días se listan correctamente del Mes 1 al Mes 12.
2. **Flujo de Lectura Diaria**: Pulsar el primer capítulo del Día 1 desde `Lectura Anual`, verificar el cintillo superior en `BibleScreen`, marcar los capítulos como leídos y confirmar el avance del porcentaje anual y la racha.
3. **Módulo «¿Qué entendiste?»**: Responder las preguntas rápidas de comprensión (comprobar retroalimentación con cita clickeable en `QuickVerseModalSheet`), llenar las reflexiones personales, guardar y verificar que aparecen en la pestaña **«Mis Reflexiones»** tras cerrar y reabrir la app.
4. **Notificación en Bandeja y Pantalla Bloqueada**:
   * Configurar una alarma a +1 minuto desde el emulador y bloquear la pantalla del emulador (`adb shell input keyevent 26`).
   * Confirmar que la notificación aparece **visible en la pantalla bloqueada** con el día y los capítulos correspondientes.
   * Desbloquear y pulsar la notificación: comprobar que abre directamente la pantalla de **Lectura Anual** en el día de hoy.
   * Marcar el día como completado y verificar que no envía recordatorios duplicados.
5. **No Regresión**: Confirmar que Referencias Cruzadas TSK, Vistas Paralelas (9 capas), Diccionario Strong, Resumen Bíblico, Biografías, Resaltadores y Notas personales siguen funcionando al 100%.

### 8.3. Compilación, Firmado Oficial y Release Borrador en GitHub
1. Actualizar `pubspec.yaml` a `version: 1.6.0+13` y `UpdateService.fallbackVersion = '1.6.0'`.
2. Compilar los 4 APKs en modo `--release` firmados con **`android/berea-release.jks`** (`alias: berea_key`, `CN=NetOps Solutions`):
   * `berea_interlineal_1.6.0_arm64-v8a.apk`
   * `berea_interlineal_1.6.0_armeabi-v7a.apk`
   * `berea_interlineal_1.6.0_x86_64.apk`
   * `berea_interlineal_1.6.0_universal.apk`
3. **Verificación obligatoria con `apksigner`**: Confirmar huella oficial SHA-256 `72:A9:9B:19:6F:45:...7D:78` en los 4 archivos.
4. Guardar los 4 APKs, `checksums.txt` y `RELEASE_NOTES.md` en `release_builds/v1.6.0/`.
5. Publicar en GitHub Releases bajo el tag **`v1.6.0`** estrictamente en estado **BORRADOR (`draft: true`)**, manteniendo a salvo a los usuarios en producción hasta que decidas liberarla.

---

## ✅ 9. Alcance y Decisiones Confirmadas para v1.6.0 (Listo para Implementación)

Las siguientes especificaciones han sido **confirmadas y aprobadas** para la construcción de la versión `1.6.0`:

1. **Dos Modalidades de Plan Anual (Ambas Incluidas — 100% de la Biblia en 365 Días)**:
   * **Plan Canónico Continuo (`canonical_365`)**: Génesis 1 → Apocalipsis 22 en orden secuencial.
   * **Plan Equilibrado AT + NT + Salmos (`blended_365`)**: Porciones diarias combinadas de Antiguo Testamento, Nuevo Testamento y Salmos/Proverbios.
   * Ambas modalidades recorren exactamente los **66 libros y 1.189 capítulos** y permiten cambiar entre sí sin perder los capítulos ya completados.
2. **Módulo «¿Qué entendiste?» en Formato Mixto Completo (Ambas Capas Incluidas)**:
   * **Capa A — Comprobación rápida de comprensión**: 2 a 3 preguntas concretas del pasaje diario con explicación pastoral y cita bíblica clickeable (`QuickVerseModalSheet`).
   * **Capa B — Reflexión personal escrita**: Preguntas abiertas guiadas (*¿Qué entendiste hoy?*, *¿Qué aprendiste sobre Dios?*, *¿Qué aplicarás hoy?* + pregunta específica de la porción del día), guardadas de forma permanente en el **Diario Anual** (`logos_user_data.db` v3).
3. **Sistema Dual de Notificaciones Diarias (Editables + Pantalla Bloqueada)**:
   * **Recordatorio principal diario**: Sugerido inicialmente a las **`07:00 AM`**, **100% editable** en hora y minutos por el usuario, con visibilidad pública garantizada en **pantalla bloqueada (`VISIBILITY_PUBLIC`)** y bandeja de notificaciones.
   * **Segundo recordatorio nocturno opcional**: Interruptor independiente y **hora editable** (sugerida **`08:30 PM` / `20:30`**) que se dispara **solo si el usuario aún no ha completado** su porción de lectura del día.
