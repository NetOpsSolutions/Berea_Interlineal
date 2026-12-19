#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/upload_v150_draft_release.py

Crea o actualiza la release v1.5.0 en GitHub Releases estrictamente como BORRADOR (draft: True),
subiendo los 4 APKs firmados con la clave oficial + checksums.txt.
Además limpia cualquier borrador previo obsoleto de v1.4.5 si existiera.
Gracias a `draft: True`, la versión NO se publica todavía ni dispara alertas OTA en producción.
"""

import os
import re
import subprocess
import sys
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
VERSION = "1.5.0"
BUILDS_DIR = ROOT / "release_builds" / f"v{VERSION}"
REPO = "NetOpsSolutions/Berea_Interlineal"
TAG_NAME = f"v{VERSION}"
RELEASE_TITLE = f"🔍 Berea Interlineal v{VERSION} [BORRADOR] • Fase 4: Referencias Cruzadas TSK y Vistas Paralelas"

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
    # Intentar git credential fill para github.com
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
        print(f"[ERROR] No existe {notes_path}. Ejecute primero tools/build_v150_release.py")
        sys.exit(1)

    release_notes = notes_path.read_text(encoding="utf-8")
    token = get_token()
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Berea-v150-Deployer",
    }

    print(f"[INFO] Consultando releases existentes en {REPO}...")
    r = requests.get(f"https://api.github.com/repos/{REPO}/releases?per_page=30", headers=headers)
    if r.status_code != 200:
        print(f"[ERROR] Error consultando releases: {r.status_code} {r.text}")
        sys.exit(1)

    existing_releases = r.json()
    release_obj = None
    for rel in existing_releases:
        if rel["tag_name"] == "v1.4.5" and rel.get("draft") is True:
            print(f"[INFO] Eliminando borrador obsoleto v1.4.5 (ID: {rel['id']}) reemplazado por v1.5.0...")
            del_old = requests.delete(
                f"https://api.github.com/repos/{REPO}/releases/{rel['id']}",
                headers=headers,
            )
            if del_old.status_code in (200, 204):
                print("  [OK] Borrador v1.4.5 eliminado de GitHub Releases.")
            else:
                print(f"  [WARN] No se pudo eliminar borrador v1.4.5: {del_old.status_code}")
        elif rel["tag_name"] == TAG_NAME:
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
    existing_assets = {a["name"]: a["id"] for a in release_obj.get("assets", [])}

    print("\n[INFO] Subiendo binarios APK firmados y checksums a la release Borrador...")
    for fname, mime_type in FILES_TO_UPLOAD:
        fpath = BUILDS_DIR / fname
        if not fpath.exists():
            print(f"[ERROR] Archivo no encontrado en builds: {fpath}")
            sys.exit(1)

        size_mb = fpath.stat().st_size / (1024 * 1024)

        if fname in existing_assets:
            aid = existing_assets[fname]
            print(f"  -> Eliminando asset anterior '{fname}' (ID: {aid})...")
            requests.delete(
                f"https://api.github.com/repos/{REPO}/releases/assets/{aid}",
                headers=headers,
            )

        print(f"  -> Subiendo '{fname}' ({size_mb:.2f} MB)...")
        up_headers = dict(headers)
        up_headers["Content-Type"] = mime_type

        with open(fpath, "rb") as f:
            up_r = requests.post(
                f"{upload_url_template}?name={fname}",
                headers=up_headers,
                data=f,
                timeout=300,
            )

        if up_r.status_code in (200, 201):
            created = up_r.json()
            print(f"     [OK] Subido con éxito (ID: {created['id']})")
        else:
            print(f"     [ERROR] Falló la subida ({up_r.status_code}): {up_r.text}")
            sys.exit(1)

    print("\n==================================================================")
    print(" DESPLIEGUE BORRADOR EN GITHUB COMPLETADO EXITOSAMENTE")
    print(f" Tag: {TAG_NAME}")
    print(f" Estado: DRAFT = {release_obj['draft']} (Borrador Privado)")
    print(f" URL: {release_obj['html_url']}")
    print("==================================================================")


if __name__ == "__main__":
    main()
