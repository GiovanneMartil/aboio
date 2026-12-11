"""Avisos: toast do Windows, ntfy, Telegram e webhook. Falha de aviso nunca derruba a fila."""

from __future__ import annotations

import json
import os
import platform
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

APP_ID = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"


def _windows(titulo: str, texto: str) -> None:
    if platform.system() != "Windows":
        raise RuntimeError("toast só existe no Windows")
    xml = (f"<toast><visual><binding template='ToastGeneric'><text>{escape(titulo)}</text>"
           f"<text>{escape(texto)}</text></binding></visual></toast>")
    script = (
        "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType=WindowsRuntime] > $null;"
        "[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType=WindowsRuntime] > $null;"
        "$x = New-Object Windows.Data.Xml.Dom.XmlDocument; $x.LoadXml($env:ABOIO_TOAST);"
        f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('{APP_ID}')"
        ".Show([Windows.UI.Notifications.ToastNotification]::new($x))"
    )
    env = dict(os.environ, ABOIO_TOAST=xml)
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                   env=env, check=True, capture_output=True, timeout=30)


def _post(url: str, corpo: bytes, cabecalhos: dict[str, str]) -> None:
    req = urllib.request.Request(url, data=corpo, headers=cabecalhos, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        resp.read()


def _ntfy(cfg: dict, titulo: str, texto: str) -> None:
    url = cfg.get("ntfy_url") or os.environ.get("ABOIO_NTFY_URL", "")
    if not url:
        raise RuntimeError("ntfy_url vazio")
    titulo_ascii = titulo.encode("ascii", "ignore").decode() or "aboio"
    _post(url, texto.encode("utf-8"), {"Title": titulo_ascii, "Tags": "cow"})


def _telegram(cfg: dict, titulo: str, texto: str) -> None:
    token = os.environ.get("ABOIO_TELEGRAM_TOKEN", "")
    chat = os.environ.get("ABOIO_TELEGRAM_CHAT", "")
    if not (token and chat):
        raise RuntimeError("defina ABOIO_TELEGRAM_TOKEN e ABOIO_TELEGRAM_CHAT")
    corpo = json.dumps({"chat_id": chat, "text": f"{titulo}\n{texto}"}).encode()
    _post(f"https://api.telegram.org/bot{token}/sendMessage", corpo, {"Content-Type": "application/json"})


def _webhook(cfg: dict, titulo: str, texto: str) -> None:
    url = cfg.get("webhook_url") or os.environ.get("ABOIO_WEBHOOK_URL", "")
    if not url:
        raise RuntimeError("webhook_url vazio")
    _post(url, json.dumps({"titulo": titulo, "texto": texto}).encode(), {"Content-Type": "application/json"})


CANAIS = {
    "windows": lambda cfg, t, x: _windows(t, x),
    "ntfy": _ntfy,
    "telegram": _telegram,
    "webhook": _webhook,
}


def avisar(cfg: dict, titulo: str, texto: str, log: Path | None = None) -> list[str]:
    """Manda por todos os canais configurados. Devolve os canais que falharam."""
    falhas = []
    for canal in cfg.get("canais", ["windows"]):
        fn = CANAIS.get(canal)
        try:
            if fn is None:
                raise RuntimeError(f"canal desconhecido: {canal}")
            fn(cfg, titulo, texto)
            status = "ok"
        except Exception as erro:  # aviso é melhor esforço
            falhas.append(canal)
            status = f"falhou: {erro}"
        if log:
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8") as f:
                f.write(f"{datetime.now().isoformat(timespec='seconds')} [{canal}] {status} | {titulo} | {texto}\n")
    return falhas
