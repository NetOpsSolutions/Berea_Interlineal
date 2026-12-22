#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/send_fcm_test_push.py

Herramienta local para enviar una notificación push de prueba (opcional u obligatoria)
a través de la API HTTP v1 de Firebase Cloud Messaging (Spark $0) utilizando la llave
privada local `release_builds/*firebase-adminsdk*.json` (ignorada por .gitignore).

Ejemplos:
  python tools/send_fcm_test_push.py --tag v1.5.1 --mandatory
  python tools/send_fcm_test_push.py --tag v1.5.1 --token <DEVICE_FCM_TOKEN> --mandatory
"""

import argparse
import json
import sys
from pathlib import Path

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

ROOT = Path(__file__).resolve().parent.parent
RELEASE_BUILDS = ROOT / "release_builds"


def find_service_account_json() -> Path:
    candidates = sorted(RELEASE_BUILDS.glob("*firebase-adminsdk*.json"))
    if not candidates:
        print("[ERROR] No se encontró archivo *firebase-adminsdk*.json en release_builds/.")
        sys.exit(1)
    return candidates[0]


def main():
    parser = argparse.ArgumentParser(description="Enviar notificación FCM de prueba para Berea Interlineal")
    parser.add_argument("--tag", default="v1.5.1", help="Etiqueta de versión a anunciar (ej. v1.5.1)")
    parser.add_argument("--mandatory", action="store_true", help="Marcar la actualización como obligatoria")
    parser.add_argument("--min-version", default="", help="Versión mínima soportada opcional")
    parser.add_argument("--topic", default="berea_updates", help="Tópico FCM destino (default: berea_updates)")
    parser.add_argument("--token", default="", help="Token FCM de un dispositivo específico (anula --topic)")
    parser.add_argument("--notes", default="", help="Vista previa de notas de versión")
    args = parser.parse_args()

    sa_path = find_service_account_json()
    sa_info = json.loads(sa_path.read_text(encoding="utf-8"))
    project_id = sa_info["project_id"]

    credentials = service_account.Credentials.from_service_account_info(
        sa_info,
        scopes=["https://www.googleapis.com/auth/firebase.messaging"],
    )
    credentials.refresh(Request())

    tag = args.tag.strip()
    version = tag.lstrip("vV")
    title = (
        f"⚠️ Actualización obligatoria {tag}"
        if args.mandatory
        else f"Nueva actualización {tag} disponible"
    )
    notes = args.notes.strip() or (
        "Actualización obligatoria requerida para continuar. Tus notas, marcadores y resaltados permanecen 100% intactos."
        if args.mandatory
        else "Nueva versión lista con mejoras de estudio bíblico e interlineal."
    )

    message = {
        "android": {
            "priority": "HIGH",
            "ttl": "604800s",
        },
        "data": {
            "type": "ota_update",
            "tagName": tag,
            "version": version,
            "mandatory": "true" if args.mandatory else "false",
            "minVersion": args.min_version.strip(),
            "title": title,
            "notesPreview": notes,
        },
    }
    if args.token.strip():
        message["token"] = args.token.strip()
        target_desc = f"token={args.token[:14]}..."
    else:
        message["topic"] = args.topic.strip()
        target_desc = f"topic={args.topic.strip()}"

    url = f"https://fcm.googleapis.com/v1/projects/{project_id}/messages:send"
    print(f"[FCM] Enviando a {target_desc} | tag={tag} | mandatory={args.mandatory}")
    resp = requests.post(
        url,
        headers={
            "Authorization": f"Bearer {credentials.token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
        json={"message": message},
        timeout=20,
    )
    print(f"[FCM] HTTP {resp.status_code}: {resp.text}")
    if resp.status_code != 200:
        sys.exit(1)


if __name__ == "__main__":
    main()
