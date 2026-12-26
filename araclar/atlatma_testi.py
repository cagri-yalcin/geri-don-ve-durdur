"""Kendi aracıma, yönergenin izin verdiği atlatma teknikleriyle saldırır (kaynak IP değiştirme, yavaşlatma).
Akran atlatma günü değil; kendi yaptığım dayanıklılık testi. Çıktı: kayitlar/atlatma-*.log

    python araclar/atlatma_testi.py
"""

from __future__ import annotations

from datetime import datetime, timedelta

from ornek_veri import TURKIYE, Log, kapi

KLASOR = __import__("pathlib").Path(__file__).resolve().parent.parent / "kayitlar"


def yavas_deneme() -> None:
    """1. teknik: yavaşlatma. eski-vpn'e 5 yanlış parola, aralarında 16 dakika; sonra doğrusu.

    Amaç K2'nin 10 dakikalık penceresini boşa düşürmek.
    """
    log = Log()
    t = datetime(2026, 12, 26, 3, 0, tzinfo=TURKIYE)
    for _ in range(5):
        log.yanlis(t, "eski-vpn", "203.0.113.66")
        t += timedelta(minutes=16)
    log.yaz(t, f"Accepted password for eski-vpn from 203.0.113.66 port {kapi()} ssh2")
    (KLASOR / "atlatma-1-yavas.log").write_text(
        "".join(s + "\n" for _, s in sorted(log.satirlar)), encoding="utf-8", newline="\n"
    )
    print("atlatma-1-yavas.log yazıldı")


def ip_rotasyonu() -> None:
    """2. teknik: kaynak IP değiştirme. Beş çalışan hesabına birer yanlış parola, her biri farklı adresten.

    Amaç K5 ve K6'yı boşa düşürmek: ikisi de adrese bakıyor, her adres tek hesap görüyor.
    """
    log = Log()
    t = datetime(2026, 12, 22, 11, 0, tzinfo=TURKIYE)
    for sira, hesap in enumerate(["ayse", "burak", "elif", "mehmet", "zeynep"]):
        log.yanlis(t + timedelta(seconds=40 * sira), hesap, f"203.0.113.{10 + sira}")
    (KLASOR / "atlatma-2-rotasyon.log").write_text(
        "".join(s + "\n" for _, s in sorted(log.satirlar)), encoding="utf-8", newline="\n"
    )
    print("atlatma-2-rotasyon.log yazıldı")


if __name__ == "__main__":
    yavas_deneme()
    ip_rotasyonu()
