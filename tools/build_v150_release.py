#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/build_v150_release.py

Compila los 4 APKs oficiales de producción para Berea Interlineal v1.5.0 (Fase 4):
  - berea_interlineal_1.5.0_arm64-v8a.apk
  - berea_interlineal_1.5.0_armeabi-v7a.apk
  - berea_interlineal_1.5.0_x86_64.apk
  - berea_interlineal_1.5.0_universal.apk

Verifica criptográficamente la firma oficial (CN=NetOps Solutions, SHA-256 72a99b196f45...7d78)
mediante `apksigner verify --print-certs`, genera `checksums.txt` y guarda `RELEASE_NOTES.md`
en `release_builds/v1.5.0/`.
"""

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.5.0"
OUTPUT_DIR = ROOT / "release_builds" / f"v{VERSION}"
FLUTTER_APK_DIR = ROOT / "build" / "app" / "outputs" / "flutter-apk"
EXPECTED_SHA256_PREFIX = "72a99b196f45"

RELEASE_NOTES_CONTENT = """# 🔍 Berea Interlineal v1.5.0 — Edición Exegética Avanzada (Fase 4)

> **ESTADO DE PUBLICACIÓN**: **BORRADOR PRIVADO (DRAFT)**.  
> Esta versión está en etapa de validación y auditoría técnica. Gracias al atributo `draft: true`, **no dispara notificaciones OTA automáticas** a los usuarios en producción hasta su publicación oficial.

---

## 🔍 Novedades Principales de la Versión 1.5.0 (Fase 4)

### 🔗 1. Referencias Cruzadas TSK (~344.742 Vínculos 100% Offline)
* Integración completa del clásico *Treasury of Scripture Knowledge (TSK / OpenBible.info)* indexada en SQLite con consultas en `< 3 ms` y **0 referencias huérfanas**.
* **Filtros rápidos**: *Todas*, *Más relevantes*, *Antiguo Testamento*, *Nuevo Testamento* y conexiones *AT ↔ NT*.
* **Vista previa condensada en el versículo expandido**: Chips táctiles con las referencias clave + botón **«Referencias (N)»**.
* **Lectura en `QuickVerseModalSheet` mejorado**: Soporta rangos completos (ej. *Isaías 53:4-6*), exploración encadenada de referencias con historial (*breadcrumbs*) y retorno instantáneo sin perder tu capítulo actual.

### ⚖️ 2. Vistas Paralelas y Comparador Multi-Versión (9 Capas Offline)
Contrasta sin conexión y con fuentes 100% legales y de dominio público / licencia abierta:
1. **Reina-Valera 1960 (RV60)** — Base de Berea Interlineal
2. **Literal Interlineal** — Traducción directa palabra por palabra
3. **Texto Original (BHS / Koiné)** — Manuscrito hebreo RTL y griego LTR con fuentes académicas SIL
4. **Biblia del Oso (1569)** — Casiodoro de Reina *(Dominio Público)*
5. **Reina-Valera 1602 (del Cántaro)** — Cipriano de Valera *(Dominio Público)*
6. **Reina-Valera 1909 (RV1909)** — *(Dominio Público)*
7. **Versión Biblia Libre (VBL)** — *(CC BY-SA 4.0)*
8. **Septuaginta (LXX)** — Antiguo Testamento en griego koiné *(Dominio Público, 39 libros del AT)* con manejo elegante en libros del NT y salto rápido a Griego Koiné NT
9. **King James Version (KJV 1769)** — *(Dominio Público)*

* **Modalidad 1 — Comparador Rápido (`⚖️ Comparar`)**: Hoja deslizable por versículo con todas tus versiones activas, selector personalizable y copiado limpio al portapapeles.
* **Modalidad 2 — Vista Paralela de Capítulo Completo**: Toggle en la barra superior con sub-barra `[ Vers A ▾ ] ⇄ [ Vers B ▾ ]` y **diseño responsivo automático**:
  * **Móvil vertical (`< 680dp`)**: Tarjetas sincronizadas apiladas en Pergamino Alejandrino.
  * **Tablet / Horizontal (`>= 680dp`)**: **Split-Screen de 2 columnas** exactamente alineadas versículo a versículo.

### ⏸️ 3. Módulo 4.3 (Pronunciación Fonética y Audio TTS) — En Standby
* Mantenido en pausa estratégica por decisión del proyecto; sin botones inactivos ni dependencias de audio en esta entrega.

### 🧭 4. Mejoras de Experiencia de Estudio, Reanudación y Copiado
* **Vista Paralela Inteligente**: Bloqueo visual e intercambio automático para impedir seleccionar la misma traducción en ambos lados simultáneamente.
* **Reanudación Automática de Lectura**: Al cerrar y volver a abrir la aplicación, Berea retorna exactamente al último libro, capítulo y versículo en el que te encontrabas.
* **Selección y Copiado Formateado (Estilo WhatsApp)**: Habilitada la selección libre de texto (`SelectionArea`) y botones de copiado rápido con formato WhatsApp (`*negrita*` en títulos y sello `*_— Berea Interlineal (Hechos 17:11)_*`) en **Resúmenes de los 66 Libros**, **Biografías de Escritores**, **Diccionario Strong** (con concordancia), **Detalle de Palabra**, **Comparador** y **Vista Rápida**.
* **Guía Interactiva Renovada v1.5.0**: Recorrido guiado actualizado destacando Vista Paralela y Referencias Cruzadas TSK junto a la Enciclopedia y Diccionario Strong, con 100% de preservación de `logos_user_data.db`.

### 🔔 5. Notificaciones Push Instantáneas (Firebase FCM) y Soporte de Actualizaciones Obligatorias
* **Avisos Push en Segundo Plano**: Integración nativa con **Firebase Cloud Messaging (FCM)** suscrita al canal `berea_updates` para entregar notificaciones inmediatas en Android incluso con la aplicación cerrada.
* **Política de Actualización Obligatoria**: Soporte integrado para releases marcadas con `UPDATE_POLICY: MANDATORY` o `MIN_VERSION`, mostrando un modal bloqueante sin pérdida de datos (`logos_user_data.db` 100% intacto) con descarga directa del APK exacto para la arquitectura del teléfono.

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

    # 1. Compilar Split APKs
    print("\n[PASO 1/4] Compilando Split APKs (arm64-v8a, armeabi-v7a, x86_64)...")
    run_cmd(["flutter", "build", "apk", "--release", "--split-per-abi"])

    # 2. Compilar Universal APK
    print("\n[PASO 2/4] Compilando Universal APK...")
    run_cmd(["flutter", "build", "apk", "--release"])

    # 3. Mapear, Copiar y Verificar Firma Oficial con apksigner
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

    # 4. Guardar checksums.txt y RELEASE_NOTES.md
    print("\n[PASO 4/4] Guardando checksums.txt y RELEASE_NOTES.md...")
    checksum_file = OUTPUT_DIR / "checksums.txt"
    checksum_file.write_text("\n".join(checksums) + "\n", encoding="utf-8")

    notes_file = OUTPUT_DIR / "RELEASE_NOTES.md"
    notes_file.write_text(RELEASE_NOTES_CONTENT.strip() + "\n", encoding="utf-8")

    print(f"[OK] Artefactos guardados en {OUTPUT_DIR}")
    print(f"[EXITO] Compilación y verificación criptográfica v{VERSION} completadas.")


if __name__ == "__main__":
    main()
