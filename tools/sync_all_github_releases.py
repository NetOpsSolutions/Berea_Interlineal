#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/sync_all_github_releases.py

Sincroniza en GitHub Releases (`NetOpsSolutions/Berea_Interlineal`) los 4 APKs firmados
y `checksums.txt` de TODAS las versiones compiladas en `release_builds/v<ver>/`:
  - 1.3.0, 1.3.1, 1.3.2, 1.3.3, 1.3.5, 1.3.7, 1.4.0, 1.5.0

Configura:
  1. Etiqueta invisible `<!-- UPDATE_POLICY: MANDATORY -->` en 1.3.1..1.4.0 (para que cada
     salto de versión sea obligatorio con pre-descarga Wi-Fi + 1 toque + Novedades).
  2. Estado inicial para las pruebas escalonadas desde 1.3.0:
     - PUBLICADAS (`draft: false`): 1.3.0 y 1.3.1
     - EN BORRADOR (`draft: true`): 1.3.2, 1.3.3, 1.3.5, 1.3.7, 1.4.0 y v1.5.0
       (con todos sus binarios ya subidos y listos para publicar con 1 comando).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
import requests

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
OWNER = "NetOpsSolutions"
REPO = "Berea_Interlineal"
API_BASE = f"https://api.github.com/repos/{OWNER}/{REPO}"

# Mapeo exacto: versión -> (tag esperado en GitHub, obligatorio?, borrador inicial?)
RELEASE_PLAN = [
    ("1.3.0", "1.3.0",  False, False),  # Publicada (base de prueba)
    ("1.3.1", "1.3.1",  True,  False),  # Publicada (objetivo inmediato de 1.3.0 -> 1.3.1)
    ("1.3.2", "1.3.2",  True,  True),   # Borrador listo para publicar al confirmar 1.3.1
    ("1.3.3", "1.3.3",  True,  True),   # Borrador listo
    ("1.3.5", "v1.3.5", True,  True),   # Borrador listo
    ("1.3.7", "v1.3.7", True,  True),   # Borrador listo (se publicará antes de 1.4.0)
    ("1.4.0", "v1.4.0", True,  True),   # Borrador listo
    ("1.5.0", "v1.5.0", False, True),   # Borrador (permanece en borrador)
]


def get_github_token() -> str:
    env_tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if env_tok:
        return env_tok.strip()
    proc = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        text=True,
        capture_output=True,
    )
    for line in proc.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("No se encontró token de GitHub en git credential fill.")


def find_release(releases: list[dict], version: str, preferred_tag: str) -> dict | None:
    for r in releases:
        tag = (r.get("tag_name") or "").strip()
        if tag == preferred_tag or tag.lstrip("vV") == version:
            return r
    return None


def main() -> None:
    token = get_github_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }

    selected = [a.lstrip("vV") for a in sys.argv[1:] if not a.startswith("--")]

    resp = requests.get(f"{API_BASE}/releases?per_page=30", headers=headers, timeout=20)
    resp.raise_for_status()
    all_releases = resp.json()

    for version, tag_name, mandatory, target_draft in RELEASE_PLAN:
        if selected and version not in selected:
            continue

        rel_dir = ROOT / "release_builds" / f"v{version}"
        apks = sorted(rel_dir.glob("*.apk"))
        checksum_file = rel_dir / "checksums.txt"
        if len(apks) < 4 or not checksum_file.exists():
            raise FileNotFoundError(
                f"Faltan artefactos en {rel_dir} (apks={len(apks)}, checksums={checksum_file.exists()})"
            )

        rel = find_release(all_releases, version, tag_name)
        if not rel:
            raise RuntimeError(f"No se encontró release en GitHub para v{version} (tag {tag_name})")

        rel_id = rel["id"]
        cur_tag = rel["tag_name"]
        cur_body = rel.get("body") or ""
        marker = "<!-- UPDATE_POLICY: MANDATORY -->"
        new_body = cur_body
        if mandatory and marker not in cur_body:
            new_body = f"{marker}\n{cur_body}"

        print(f"\n==================================================================")
        print(f" Sincronizando v{version} (GitHub ID={rel_id}, tag={cur_tag}, draft={target_draft}, mandatory={mandatory})")
        print(f"==================================================================")

        # 1. Actualizar metadata (body + draft)
        patch_resp = requests.patch(
            f"{API_BASE}/releases/{rel_id}",
            headers=headers,
            json={"body": new_body, "draft": target_draft},
            timeout=25,
        )
        patch_resp.raise_for_status()
        updated_rel = patch_resp.json()
        upload_url = updated_rel["upload_url"].split("{")[0]
        print(f"  [OK] Metadata actualizada -> draft={updated_rel['draft']}")

        # 2. Eliminar assets antiguos (.apk, .sha1, checksums.txt) conservando .ipa si existe
        for asset in updated_rel.get("assets", []):
            aname = asset["name"]
            if aname.lower().endswith((".apk", ".sha1")) or aname == "checksums.txt":
                print(f"  -> Eliminando asset anterior '{aname}' (ID {asset['id']})...")
                del_r = requests.delete(
                    f"{API_BASE}/releases/assets/{asset['id']}",
                    headers=headers,
                    timeout=20,
                )
                del_r.raise_for_status()

        # 3. Subir los 4 nuevos APKs + checksums.txt
        files_to_upload = apks + [checksum_file]
        for fpath in files_to_upload:
            size_mb = fpath.stat().st_size / (1024 * 1024)
            ctype = "application/vnd.android.package-archive" if fpath.suffix == ".apk" else "text/plain"
            print(f"  -> Subiendo '{fpath.name}' ({size_mb:.2f} MB)...")
            with open(fpath, "rb") as fh:
                up_r = requests.post(
                    f"{upload_url}?name={fpath.name}",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Accept": "application/vnd.github+json",
                        "Content-Type": ctype,
                    },
                    data=fh,
                    timeout=300,
                )
            if up_r.status_code not in (200, 201):
                raise RuntimeError(f"Error subiendo {fpath.name}: HTTP {up_r.status_code} {up_r.text}")
            print(f"     [OK] ID {up_r.json()['id']}")

    print("\n==================================================================")
    print(" SINCRONIZACIÓN DE RELEASES EN GITHUB COMPLETADA EXITOSAMENTE")
    print("==================================================================")


if __name__ == "__main__":
    main()
