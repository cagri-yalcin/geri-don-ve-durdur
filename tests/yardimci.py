"""Testlerde kullanılan kısa yollar."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from tespit.kurallar import Hafiza
from tespit.okuyucu import Olay

TURKIYE = timezone(timedelta(hours=3))
OGLEN = datetime(2026, 12, 26, 14, 0, tzinfo=TURKIYE)
EV, OFIS, YABANCI = "198.51.100.24", "10.20.0.31", "203.0.113.66"


def giris(hesap="ayse", kaynak=EV, zaman=OGLEN, basarili=True, yontem="publickey") -> Olay:
    satir = f"{zaman.isoformat()} {hesap} {kaynak} {yontem} {'Accepted' if basarili else 'Failed'}"
    return Olay(zaman, hesap, kaynak, basarili, yontem, satir)


def yanlis(hesap="ayse", kaynak=EV, zaman=OGLEN) -> Olay:
    return giris(hesap, kaynak, zaman, basarili=False, yontem="password")


def hafiza(**son_girisler: int) -> Hafiza:
    """hafiza(ayse=1): Ayşe'nin son girişi 1 gün önce, evinden, 13:00-15:00 arası saatlerde."""
    bellek = Hafiza()
    for hesap, gun_once in son_girisler.items():
        for saat in (13, 14, 15):
            zaman = (OGLEN - timedelta(days=gun_once)).replace(hour=saat)
            if zaman < OGLEN:
                bellek.ogren(giris(hesap, EV, zaman))
        bellek.profiller[hesap].saatler.update({13, 14, 15})
    return bellek
