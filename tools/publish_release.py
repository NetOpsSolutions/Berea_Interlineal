#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/publish_release.py

Publica una release específica en GitHub (cambia `draft: false` y limpia `[BORRADOR]` del título)
y envía al instante la notificación Push de alta prioridad vía Firebase Cloud Messaging (FCM)
al tópico `berea_updates`, garantizando entrega inmediata (~2 segundos) tanto para releases
nuevas como para releases re-publicadas (donde GitHub no vuelve a emitir el webhook `published`).

Uso:
  python tools/publish_release.py 1.3.3
  python tools/publish_release.py 1.3.7
"""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
import requests

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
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


def send_fcm_release_push(tag_name: str, body: str, is_mandatory: bool) -> None:
    sa_candidates = sorted((ROOT / "release_builds").glob("*firebase-adminsdk*.json"))
    if not sa_candidates:
        print("  [WARN] No se encontró *firebase-adminsdk*.json local; omitiendo push FCM directo.")
        return

    sa = json.loads(sa_candidates[0].read_text(encoding="utf-8"))
    project_id = sa["project_id"]

    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding

    def b64url(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

    now = int(time.time())
    header = b64url(json.dumps({"alg": "RS256", "typ": "JWT"}).encode("utf-8"))
    claims = b64url(
        json.dumps(
            {
                "iss": sa["client_email"],
                "scope": "https://www.googleapis.com/auth/firebase.messaging",
                "aud": sa["token_uri"],
                "iat": now,
                "exp": now + 3600,
            }
        ).encode("utf-8")
    )
    signing_input = f"{header}.{claims}".encode("ascii")
    private_key = serialization.load_pem_private_key(sa["private_key"].encode("utf-8"), password=None)
    sig = private_key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
    jwt_token = f"{header}.{claims}.{b64url(sig)}"

    tok_resp = requests.post(
        sa["token_uri"],
        data={
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": jwt_token,
        },
        timeout=20,
    )
    tok_resp.raise_for_status()
    access_token = tok_resp.json()["access_token"]

    cleaned = re.sub(r"<!--[\s\S]*?-->", "", body)
    preview_lines = []
    for line in cleaned.splitlines():
        s = re.sub(r"^#+\s*", "", line).replace("**", "").strip()
        s = re.sub(r"^[\-\*]\s+", "• ", s)
        if not s or s.startswith(">") or s.startswith("---") or s.startswith("|"):
            continue
        preview_lines.append(s)
        if len(preview_lines) >= 3:
            break
    notes_preview = "\n".join(preview_lines)[:260] or "Nueva versión disponible con mejoras de estudio bíblico."

    version = tag_name.lstrip("vV")
    payload = {
        "message": {
            "topic": "berea_updates",
            "android": {"priority": "HIGH", "ttl": "604800s"},
            "data": {
                "type": "ota_update",
                "tagName": tag_name,
                "version": version,
                "mandatory": "true" if is_mandatory else "false",
                "minVersion": "",
                "title": "✨ ¡No te pierdas las novedades de Berea Interlineal!",
                "notesPreview": notes_preview,
            },
        }
    }

    fcm_url = f"https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"
    fcm_resp = requests.post(
        fcm_url,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
        json=payload,
        timeout=20,
    )
    print(f"  [FCM] HTTP {fcm_resp.status_code}: {fcm_resp.text.strip()}")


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
            tag = (r.get("tag_name") or "").strip()
            name = (r.get("name") or "").strip()
            if tag.lstrip("vV") == clean_ver or f"v{clean_ver}" in name or clean_ver in name:
                target = r
                break
        if not target:
            print(f"[ERROR] No se encontró release para versión {clean_ver}")
            sys.exit(1)

        rel_id = target["id"]
        cur_tag = (target.get("tag_name") or "").strip()
        final_tag = cur_tag if (cur_tag and not cur_tag.startswith("untagged-")) else f"v{clean_ver}"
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
            json={"tag_name": final_tag, "name": clean_name, "body": cur_body, "draft": False},
            timeout=25,
        )
        resp.raise_for_status()
        out = resp.json()
        print(f"[PUBLICADA] {out['tag_name']} (ID {out['id']}) -> draft={out['draft']} | {out['html_url']}")
        send_fcm_release_push(out["tag_name"], cur_body, is_mandatory=True)


if __name__ == "__main__":
    main()
