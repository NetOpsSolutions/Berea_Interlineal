#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
publish_v140.py
Verifica las firmas oficiales de los 4 APKs de v1.4.0, sube los binarios y checksums.txt
a la release v1.4.0 en GitHub, y la publica como Última Versión Oficial (draft: False, make_latest: "true").
"""

import os
import subprocess
import sys
import time
from pathlib import Path
import requests

try:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
except Exception:
    pass

sys.path.append(str(Path(__file__).resolve().parent))
from deploy_draft_release import get_token, REPO
from build_and_deploy_v140 import TAG_NAME, RELEASE_TITLE, RELEASE_NOTES, DEST

APKSIGNER = Path(r"C:\Users\User\AppData\Local\Android\Sdk\build-tools\36.0.0\apksigner.bat")
EXPECTED_CERT_SHA256 = "72a99b196f453a6b84795e179bdceb5d1e70fe0cd51529eef93fcf5d29fe7d78"

FILES_TO_UPLOAD = [
    ("berea_interlineal_1.4.0_arm64-v8a.apk", "application/vnd.android.package-archive"),
    ("berea_interlineal_1.4.0_armeabi-v7a.apk", "application/vnd.android.package-archive"),
    ("berea_interlineal_1.4.0_x86_64.apk", "application/vnd.android.package-archive"),
    ("berea_interlineal_1.4.0_universal.apk", "application/vnd.android.package-archive"),
    ("checksums.txt", "text/plain; charset=utf-8"),
]


def verify_signatures():
    print("[1/4] Verificando firma oficial de producción en los 4 APKs de v1.4.0...")
    for fname, _ in FILES_TO_UPLOAD:
        fpath = DEST / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Falta archivo requerido: {fpath}")
        if fname.endswith(".apk"):
            res = subprocess.run(
                [str(APKSIGNER), "verify", "--print-certs", str(fpath)],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                raise RuntimeError(f"Firma inválida en {fname}: {res.stderr}")
            cert_sha = ""
            for line in res.stdout.splitlines():
                if "Signer #1 certificate SHA-256 digest:" in line:
                    cert_sha = line.split(":", 1)[1].strip()
                    break
            if cert_sha.lower() != EXPECTED_CERT_SHA256.lower():
                raise ValueError(f"Certificado inesperado en {fname}: {cert_sha}")
            print(f"  [OK] {fname} ({fpath.stat().st_size / (1024*1024):.2f} MB) -> Cert SHA-256 verificado")


def publish_release():
    token = get_token()
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Berea-Production-Publisher",
    }

    print(f"\n[2/4] Consultando releases en {REPO} para tag '{TAG_NAME}'...")
    r = requests.get(f"https://api.github.com/repos/{REPO}/releases?per_page=30", headers=headers)
    if r.status_code != 200:
        raise RuntimeError(f"Error consultando releases: {r.status_code} {r.text}")

    release_obj = None
    for rel in r.json():
        if rel.get("tag_name") == TAG_NAME:
            release_obj = rel
            print(f"  -> Release existente encontrada: ID={rel['id']}, draft={rel['draft']}")
            break

    # Primero asegurar existencia/metadata (si es nueva, crear como draft para subir assets antes de hacer pública)
    if release_obj is None:
        create_payload = {
            "tag_name": TAG_NAME,
            "target_commitish": "master",
            "name": RELEASE_TITLE,
            "body": RELEASE_NOTES,
            "draft": True,
            "prerelease": False,
        }
        cr = requests.post(
            f"https://api.github.com/repos/{REPO}/releases",
            headers=headers,
            json=create_payload,
        )
        if cr.status_code not in (200, 201):
            raise RuntimeError(f"No se pudo crear release: {cr.status_code} {cr.text}")
        release_obj = cr.json()
        print(f"  -> Release creada (ID={release_obj['id']})")

    release_id = release_obj["id"]
    upload_url_template = release_obj["upload_url"].split("{")[0]
    existing_assets = {a["name"]: a["id"] for a in release_obj.get("assets", [])}

    print(f"\n[3/4] Subiendo los 4 APKs oficiales y checksums.txt a release {release_id}...")
    for fname, mime_type in FILES_TO_UPLOAD:
        fpath = DEST / fname
        size_mb = fpath.stat().st_size / (1024 * 1024)
        if fname in existing_assets:
            aid = existing_assets[fname]
            print(f"  -> Reemplazando asset anterior '{fname}' (ID: {aid})...")
            del_r = requests.delete(
                f"https://api.github.com/repos/{REPO}/releases/assets/{aid}",
                headers=headers,
            )
            if del_r.status_code not in (200, 204):
                print(f"  [WARN] Delete asset devolvió {del_r.status_code}")
            time.sleep(0.4)

        print(f"  -> Subiendo '{fname}' ({size_mb:.2f} MB)...")
        up_headers = dict(headers)
        up_headers["Content-Type"] = mime_type
        with open(fpath, "rb") as f:
            up_r = requests.post(
                f"{upload_url_template}?name={fname}",
                headers=up_headers,
                data=f,
                timeout=240,
            )
        if up_r.status_code not in (200, 201):
            raise RuntimeError(f"Error subiendo {fname}: {up_r.status_code} {up_r.text}")
        print(f"     [OK] '{fname}' subido (ID: {up_r.json().get('id')})")

    print(f"\n[4/4] Publicando release {TAG_NAME} como ÚLTIMA VERSIÓN OFICIAL (draft=False, make_latest='true')...")
    pub_payload = {
        "tag_name": TAG_NAME,
        "target_commitish": "master",
        "name": RELEASE_TITLE,
        "body": RELEASE_NOTES,
        "draft": False,
        "prerelease": False,
        "make_latest": "true",
    }
    pr = requests.patch(
        f"https://api.github.com/repos/{REPO}/releases/{release_id}",
        headers=headers,
        json=pub_payload,
    )
    if pr.status_code != 200:
        raise RuntimeError(f"Error publicando release: {pr.status_code} {pr.text}")

    published = pr.json()
    print(f"  [OK] Publicada: {published['name']}")
    print(f"  [OK] Tag: {published['tag_name']} | Draft: {published['draft']} | Prerelease: {published['prerelease']}")
    print(f"  [OK] URL: {published['html_url']}")

    # Verificación pública del endpoint /releases/latest (el que usan usuarios y OTA)
    print("\n[VERIFICACIÓN PÚBLICA] Consultando /releases/latest...")
    lat = requests.get(f"https://api.github.com/repos/{REPO}/releases/latest")
    if lat.status_code != 200:
        raise RuntimeError(f"Error consultando /releases/latest: {lat.status_code} {lat.text}")
    latest = lat.json()
    print(f"  -> Latest Tag: {latest.get('tag_name')}")
    print(f"  -> Latest Name: {latest.get('name')}")
    print(f"  -> Latest URL: {latest.get('html_url')}")
    print(f"  -> Assets ({len(latest.get('assets', []))}):")
    for a in latest.get("assets", []):
        print(f"     - {a['name']} ({a['size'] / (1024*1024):.2f} MB)")

    if latest.get("tag_name") != TAG_NAME:
        raise RuntimeError(f"ATENCIÓN: /releases/latest reporta {latest.get('tag_name')} en lugar de {TAG_NAME}")
    print("\n[EXITO TOTAL] Berea Interlineal v1.4.0 publicada y marcada como Latest Release.")


if __name__ == "__main__":
    verify_signatures()
    publish_release()
