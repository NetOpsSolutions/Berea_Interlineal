#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/build_v160_release.py

Compila los 4 APKs oficiales de producción para Berea Interlineal v1.6.0
(Edición Disciplina Bíblica Anual):
  - berea_interlineal_1.6.0_arm64-v8a.apk
  - berea_interlineal_1.6.0_armeabi-v7a.apk
  - berea_interlineal_1.6.0_x86_64.apk
  - berea_interlineal_1.6.0_universal.apk

Verifica criptográficamente la firma oficial (CN=NetOps Solutions, SHA-256 72a99b196f45...7d78)
mediante `apksigner verify --print-certs`, genera `checksums.txt` y guarda `RELEASE_NOTES.md`
en `release_builds/v1.6.0/`.
"""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.6.0"
OUTPUT_DIR = ROOT / "release_builds" / f"v{VERSION}"
FLUTTER_APK_DIR = ROOT / "build" / "app" / "outputs" / "flutter-apk"
EXPECTED_SHA256_PREFIX = "72a99b196f45"

RELEASE_NOTES_CONTENT = """# 📅 Berea Interlineal v1.6.0 — Edición Disciplina Bíblica Anual

> **ESTADO DE PUBLICACIÓN**: **BORRADOR PRIVADO (DRAFT)**.  
> Esta versión está en etapa de validación y auditoría técnica. Gracias al atributo `draft: true`, **no dispara notificaciones OTA automáticas** a los usuarios en producción hasta su publicación oficial.

---

## 📅 Novedades Principales de la Versión 1.6.0

### 📖 1. Plan de Lectura Anual de la Biblia (365 Días = 1.189 Capítulos Exactos)
* Nuevo acceso destacado **«📅 Lectura Anual»** en la parte superior del Menú Lateral (`BereaDrawer ☰`), con progreso dinámico en vivo.
* **Dos modalidades completas 100% offline** (ambas cubren exactamente los **66 libros y 1.189 capítulos** sin omisiones ni duplicados, permitiendo cambiar entre ellas sin perder los capítulos ya leídos):
  1. **Plan Canónico Continuo (`canonical_365`)**: Recorre toda la Escritura en orden desde **Génesis 1** (Día 1) hasta **Apocalipsis 22** (Día 365), con tiempos diarios equilibrados (Salmos 119 asignado como jornada individual).
  2. **Plan Equilibrado AT + NT + Salmos (`blended_365`)**: Combina cada día porciones del Antiguo Testamento con el Nuevo Testamento y Salmos/Proverbios.
* **Calendario completo de 12 meses (365 días)** con filtros (*Todos*, *Pendientes*, *Completados*), modo **Año Calendario** o **Inicio Personalizado**, manejo del **29 de febrero como «Día de Gracia y Repaso»** y botón amigable **«Ponerme al día sin culpa»**.
* **Experiencia integrada en el Lector Bíblico (`BibleScreen`)**: Cintillo contextual discreto al abrir un capítulo desde el Plan Anual (`Día X • Libro Cap`, `[ ✓ Marcar leído ]`, `[ Siguiente › ]`).

### 🔔 2. Notificaciones Diarias en Bandeja y Pantalla Bloqueada (100% Offline)
* Canal dedicado **`Lectura Anual Diaria`** (`berea_daily_reading`) con `IMPORTANCE_HIGH` y **`VISIBILITY_PUBLIC`** para mostrarse con claridad incluso con el teléfono bloqueado, indicando el día y los capítulos exactos de hoy.
* **Hora principal totalmente editable** (sugerida inicialmente `7:00 AM`) + **segundo recordatorio nocturno opcional y editable** (sugerido `8:30 PM`, se dispara únicamente si aún faltó completar la porción de hoy).
* **Supresión inteligente**: Si ya completaste tu lectura del día, el sistema omite el aviso automáticamente; incluye acción rápida **`⏰ Recordar en 1 h`** y reprogramación automática tras reinicio, cambio de zona horaria o actualización (`DailyReadingBootReceiver` + `WorkManager`).
* **Acceso directo en 1 toque (Deep Link)**: Al tocar la notificación desde la pantalla bloqueada o bandeja, abre directamente **Lectura Anual** en tu jornada de hoy.

### ✍️ 3. Módulo Interactivo «¿Qué entendiste?» y Diario Anual SQLite
* **Capa A — Comprobación rápida de comprensión**: 3 preguntas curadas y verificadas para los capítulos de cada día del año (2.190 preguntas totales offline), con explicación pastoral y **citas bíblicas clickeables** que abren directamente `QuickVerseModalSheet` en interlineal.
* **Capa B — Reflexión personal escrita**: Preguntas inductivas guiadas (*Idea principal*, *Sobre Dios*, *Aplicación práctica* + *Pregunta específica del día*), guardadas permanentemente en el **Diario Anual** (`logos_user_data.db` migrado de forma segura de v2 → v3 sin alterar notas, marcadores ni resaltados previos).
* Pestaña **«Reflexiones»** con buscador instantáneo, edición posterior y acceso directo también desde **Mi Estudio**.

### 🧭 4. Base Acumulativa Intacta y Guía Interactiva v1.6.0
* Preserva al 100% los 66 libros / 1.189 capítulos / 31.100 versículos, **344.742 referencias cruzadas TSK**, **Vista Paralela de 9 capas**, **Diccionario Strong enriquecido**, **66 Resúmenes**, **35 Biografías**, **5 Resaltadores Teológicos** y **Pergamino Alejandrino** (Claro/Oscuro WCAG AAA).
* **Guía Interactiva v1.6.0** renovada destacando Lectura Anual, Notificaciones en Pantalla Bloqueada y «¿Qué entendiste?».

---

## 🔒 Verificación Criptográfica (SHA-256)
Consulte el archivo adjunto `checksums.txt`. Todos los paquetes están firmados con la clave oficial de producción `berea-release.jks` (`CN=NetOps Solutions`).
"""


def sha256_file(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def find_apksigner() -> Path:
    local_app = Path(os.environ.get("LOCALAPPDATA", ""))
    bt = local_app / "Android" / "Sdk" / "build-tools"
    if bt.exists():
        candidates = sorted(bt.glob("*/apksigner.bat"), reverse=True)
        if candidates:
            return candidates[0]
    found = shutil.which("apksigner") or shutil.which("apksigner.bat")
    if found:
        return Path(found)
    print("[ERROR] No se encontró apksigner en el SDK de Android.")
    sys.exit(1)


def run_cmd(cmd: list[str]):
    print(f"[RUN] {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=ROOT, text=True, shell=True)
    if res.returncode != 0:
        print(f"[ERROR] Comando falló con código {res.returncode}")
        sys.exit(res.returncode)


def verify_apk_signature(apksigner: Path, apk_path: Path):
    res = subprocess.run(
        [str(apksigner), "verify", "--print-certs", str(apk_path)],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        print(f"[ERROR] Firma inválida en {apk_path.name}:\n{res.stderr}")
        sys.exit(1)
    out = res.stdout
    if "Android Debug" in out:
        print(f"[ERROR] {apk_path.name} está firmado con clave DEBUG!")
        sys.exit(1)
    if EXPECTED_SHA256_PREFIX not in out.lower():
        print(f"[ERROR] Huella SHA-256 inesperada en {apk_path.name}:\n{out}")
        sys.exit(1)
    dn_line = [l.strip() for l in out.splitlines() if "certificate DN:" in l]
    sha_line = [l.strip() for l in out.splitlines() if "SHA-256 digest:" in l]
    print(f"     [SIGN OK] {dn_line[0] if dn_line else ''} | {sha_line[0] if sha_line else ''}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    apksigner = find_apksigner()

    print("==================================================================")
    print(f" Compilando Berea Interlineal v{VERSION} (Split ABIs + Universal)")
    print("==================================================================")

    print("\n[PASO 1/4] Compilando Split APKs (arm64-v8a, armeabi-v7a, x86_64)...")
    run_cmd(["flutter", "build", "apk", "--release", "--split-per-abi"])

    print("\n[PASO 2/4] Compilando Universal APK...")
    run_cmd(["flutter", "build", "apk", "--release"])

    print(f"\n[PASO 3/4] Recopilando binarios y verificando firma oficial en release_builds/v{VERSION}/...")
    mappings = [
        ("app-arm64-v8a-release.apk", f"berea_interlineal_{VERSION}_arm64-v8a.apk"),
        ("app-armeabi-v7a-release.apk", f"berea_interlineal_{VERSION}_armeabi-v7a.apk"),
        ("app-x86_64-release.apk", f"berea_interlineal_{VERSION}_x86_64.apk"),
        ("app-release.apk", f"berea_interlineal_{VERSION}_universal.apk"),
    ]

    checksums = []
    for src_name, dst_name in mappings:
        src = FLUTTER_APK_DIR / src_name
        dst = OUTPUT_DIR / dst_name
        if not src.exists():
            print(f"[ERROR] Archivo fuente no encontrado: {src}")
            sys.exit(1)
        shutil.copy2(src, dst)
        size_mb = dst.stat().st_size / (1024 * 1024)
        csum = sha256_file(dst)
        checksums.append(f"{csum}  {dst_name}")
        print(f"  -> {dst_name} ({size_mb:.2f} MB, sha256: {csum[:12]}...)")
        verify_apk_signature(apksigner, dst)

    print("\n[PASO 4/4] Guardando checksums.txt y RELEASE_NOTES.md...")
    checksum_file = OUTPUT_DIR / "checksums.txt"
    checksum_file.write_text("\n".join(checksums) + "\n", encoding="utf-8")

    notes_file = OUTPUT_DIR / "RELEASE_NOTES.md"
    notes_file.write_text(RELEASE_NOTES_CONTENT.strip() + "\n", encoding="utf-8")

    print(f"[OK] Artefactos guardados en {OUTPUT_DIR}")
    print(f"[EXITO] Compilación y verificación criptográfica v{VERSION} completadas.")


if __name__ == "__main__":
    main()
