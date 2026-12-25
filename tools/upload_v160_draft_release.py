#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/upload_v160_draft_release.py

Crea o actualiza la release v1.6.0 en GitHub Releases estrictamente como BORRADOR (draft: True),
subiendo los 4 APKs firmados con la clave oficial + checksums.txt.
Gracias a `draft: True`, la versión NO se publica todavía ni dispara alertas OTA en producción.
"""

import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.6.0"
BUILDS_DIR = ROOT / "release_builds" / f"v{VERSION}"
REPO = "NetOpsSolutions/Berea_Interlineal"
TAG_NAME = f"v{VERSION}"
RELEASE_TITLE = f"📅 Berea Interlineal v{VERSION} [BORRADOR] • Plan de Lectura Anual (365 Días) y «¿Qué entendiste?»"

FILES_TO_UPLOAD = [
    (f"berea_interlineal_{VERSION}_arm64-v8a.apk", "application/vnd.android.package-archive"),
    (f"berea_interlineal_{VERSION}_armeabi-v7a.apk", "application/vnd.android.package-archive"),
    (f"berea_interlineal_{VERSION}_x86_64.apk", "application/vnd.android.package-archive"),
    (f"berea_interlineal_{VERSION}_universal.apk", "application/vnd.android.package-archive"),
    ("checksums.txt", "text/plain; charset=utf-8"),
]


def get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return token
    try:
        url = subprocess.check_output(["git", "remote", "get-url", "origin"], text=True).strip()
        match = re.search(r"https://([^@:]+)@", url)
        if match:
            return match.group(1)
    except Exception:
        pass
    try:
        p = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            timeout=10,
        )
        for line in p.stdout.splitlines():
            if line.startswith("password="):
                pwd = line.split("=", 1)[1].strip()
                if pwd:
                    return pwd
    except Exception:
        pass
    print("[ERROR] Variable GITHUB_TOKEN no encontrada ni deducible de git remote/credentials.")
    sys.exit(1)


def main():
    notes_path = BUILDS_DIR / "RELEASE_NOTES.md"
    if not notes_path.exists():
        print(f"[ERROR] No existe {notes_path}. Ejecute primero tools/build_v160_release.py")
        sys.exit(1)

    release_notes = notes_path.read_text(encoding="utf-8")
    token = get_token()
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Berea-v160-Deployer",
    }

    print(f"[INFO] Consultando releases existentes en {REPO}...")
    r = requests.get(f"https://api.github.com/repos/{REPO}/releases?per_page=30", headers=headers)
    if r.status_code != 200:
        print(f"[ERROR] Error consultando releases: {r.status_code} {r.text}")
        sys.exit(1)

    existing_releases = r.json()
    release_obj = None
    for rel in existing_releases:
        if rel["tag_name"] == TAG_NAME:
            release_obj = rel
            print(f"[INFO] Encontrada release existente con tag {TAG_NAME} (ID: {rel['id']}, draft: {rel['draft']})")

    payload = {
        "tag_name": TAG_NAME,
        "name": RELEASE_TITLE,
        "body": release_notes,
        "draft": True,  # <-- CRÍTICO: Borrador privado, aún NO publicada
        "prerelease": False,
    }

    if release_obj is None:
        print(f"[INFO] Creando nueva release BORRADOR (draft: True) con tag {TAG_NAME}...")
        create_res = requests.post(
            f"https://api.github.com/repos/{REPO}/releases",
            headers=headers,
            json=payload,
        )
        if create_res.status_code not in (200, 201):
            print(f"[ERROR] No se pudo crear la release: {create_res.status_code} {create_res.text}")
            sys.exit(1)
        release_obj = create_res.json()
        print(f"[EXITO] Release BORRADOR creada (ID: {release_obj['id']})")
    else:
        print("[INFO] Actualizando metadata de release existente (forzando draft: True)...")
        patch_res = requests.patch(
            f"https://api.github.com/repos/{REPO}/releases/{release_obj['id']}",
            headers=headers,
            json=payload,
        )
        if patch_res.status_code in (200, 201):
            release_obj = patch_res.json()
            print("[EXITO] Release BORRADOR actualizada.")
        else:
            print(f"[ERROR] No se pudo actualizar la release: {patch_res.status_code} {patch_res.text}")
            sys.exit(1)

    upload_url_template = release_obj["upload_url"].split("{")[0]
    existing_assets = {a["name"]: a for a in release_obj.get("assets", [])}

    print("\n[INFO] Subiendo binarios APK firmados y checksums a la release Borrador...")
    for fname, mime_type in FILES_TO_UPLOAD:
        fpath = BUILDS_DIR / fname
        if not fpath.exists():
            print(f"[ERROR] Archivo no encontrado en builds: {fpath}")
            sys.exit(1)

        fsize = fpath.stat().st_size
        fmtime = datetime.fromtimestamp(fpath.stat().st_mtime, tz=timezone.utc)
        size_mb = fsize / (1024 * 1024)

        existing = existing_assets.get(fname)
        if existing is not None:
            ex_state = existing.get("state", "")
            ex_size = existing.get("size", -1)
            ex_updated_raw = existing.get("updated_at") or existing.get("created_at") or ""
            ex_updated = None
            if ex_updated_raw:
                try:
                    ex_updated = datetime.fromisoformat(ex_updated_raw.replace("Z", "+00:00"))
                except Exception:
                    ex_updated = None
            if ex_state == "uploaded" and ex_size == fsize and ex_updated is not None and ex_updated >= fmtime:
                print(f"  -> [OMITIDO] '{fname}' ({size_mb:.2f} MB) ya está subido y actualizado (ID: {existing['id']}).")
                continue

            aid = existing["id"]
            print(f"  -> Eliminando asset anterior '{fname}' (ID: {aid}, state={ex_state})...")
            requests.delete(
                f"https://api.github.com/repos/{REPO}/releases/assets/{aid}",
                headers=headers,
                timeout=30,
            )

        up_headers = dict(headers)
        up_headers["Content-Type"] = mime_type

        uploaded_ok = False
        for attempt in range(1, 4):
            print(f"  -> Subiendo '{fname}' ({size_mb:.2f} MB) [intento {attempt}/3]...")
            try:
                with open(fpath, "rb") as f:
                    up_r = requests.post(
                        f"{upload_url_template}?name={fname}",
                        headers=up_headers,
                        data=f,
                        timeout=600,
                    )
                if up_r.status_code in (200, 201):
                    created = up_r.json()
                    print(f"     [OK] Subido con éxito (ID: {created['id']})")
                    uploaded_ok = True
                    break
                else:
                    print(f"     [WARN] Falló la subida ({up_r.status_code}): {up_r.text}")
            except Exception as ex:
                print(f"     [WARN] Error de red/SSL en intento {attempt}: {ex}")

            # Limpiar asset parcial (state=starter) antes de reintentar
            try:
                chk = requests.get(
                    f"https://api.github.com/repos/{REPO}/releases/{release_obj['id']}",
                    headers=headers,
                    timeout=30,
                )
                if chk.status_code == 200:
                    for a in chk.json().get("assets", []):
                        if a["name"] == fname:
                            requests.delete(
                                f"https://api.github.com/repos/{REPO}/releases/assets/{a['id']}",
                                headers=headers,
                                timeout=30,
                            )
            except Exception:
                pass
            time.sleep(5)

        if not uploaded_ok:
            print(f"     [ERROR] No se pudo subir '{fname}' tras 3 intentos.")
            sys.exit(1)

    print("\n==================================================================")
    print(" DESPLIEGUE BORRADOR EN GITHUB COMPLETADO EXITOSAMENTE")
    print(f" Tag: {TAG_NAME}")
    print(f" Estado: DRAFT = {release_obj['draft']} (Borrador Privado)")
    print(f" URL: {release_obj['html_url']}")
    print("==================================================================")


if __name__ == "__main__":
    main()
