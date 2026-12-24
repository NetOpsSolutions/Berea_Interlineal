#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/publish_release.py

Publica una release específica en GitHub (cambia `draft: false` y limpia `[BORRADOR]` del título),
disparando automáticamente el workflow de GitHub Actions que envía la notificación Push FCM
a todos los dispositivos suscritos a `berea_updates`.

Uso:
  python tools/publish_release.py 1.3.2
  python tools/publish_release.py 1.3.7
"""

from __future__ import annotations

import os
import subprocess
import sys
import requests

OWNER = "NetOpsSolutions"
REPO = "Berea_Interlineal"
API_BASE = f"https://api.github.com/repos/{OWNER}/{REPO}"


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
    raise RuntimeError("No se encontró token de GitHub.")


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python tools/publish_release.py <version> [version2 ...]")
        sys.exit(1)

    token = get_github_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
    }
    releases = requests.get(f"{API_BASE}/releases?per_page=30", headers=headers, timeout=20).json()

    for raw_ver in sys.argv[1:]:
        clean_ver = raw_ver.lstrip("vV").strip()
        target = None
        for r in releases:
            if (r.get("tag_name") or "").lstrip("vV").strip() == clean_ver:
                target = r
                break
        if not target:
            print(f"[ERROR] No se encontró release para versión {clean_ver}")
            sys.exit(1)

        rel_id = target["id"]
        cur_name = target.get("name") or f"Berea Interlineal v{clean_ver}"
        clean_name = cur_name.replace(" [BORRADOR]", "").replace("[BORRADOR] ", "").replace("[BORRADOR]", "").strip()
        cur_body = target.get("body") or ""
        marker = "<!-- UPDATE_POLICY: MANDATORY -->"
        if marker not in cur_body:
            cur_body = f"{marker}\n{cur_body}"
        cur_body = cur_body.replace("**BORRADOR PRIVADO (DRAFT: TRUE)**", "**VERSIÓN PÚBLICA OFICIAL (PRODUCCIÓN)**")

        resp = requests.patch(
            f"{API_BASE}/releases/{rel_id}",
            headers=headers,
            json={"name": clean_name, "body": cur_body, "draft": False},
            timeout=25,
        )
        resp.raise_for_status()
        out = resp.json()
        print(f"[PUBLICADA] {out['tag_name']} (ID {out['id']}) -> draft={out['draft']} | {out['html_url']}")


if __name__ == "__main__":
    main()
