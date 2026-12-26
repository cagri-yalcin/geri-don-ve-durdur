"""Girdi: sshd'nin log satırını giriş olayına çevirir."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from ipaddress import ip_address, ip_network

# Örnek satır:
# 2026-12-26T02:40:58+03:00 uzak-erisim sshd[107]: Accepted password for eski-vpn from 203.0.113.66 port 55238 ssh2
#
# Hesap adını saldırgan seçer, içine " from 1.2.3.4 port 1 ssh2" bile yazabilir. (?P<hesap>.*)
# bu yüzden açgözlü: satırdaki SON "from ... port ... ssh2" alınır, onu sshd kendisi yazar.
SATIR = re.compile(
    r"^(?P<zaman>\S+) \S+ sshd[\w-]*\[\d+\]: "
    r"(?P<sonuc>Accepted|Failed) (?P<yontem>\S+) for (?:invalid user )?(?P<hesap>.*) "
    r"from (?P<kaynak>\S+) port \d+ ssh2"
)


@dataclass(frozen=True)
class Olay:
    """Bir giriş denemesi."""

    zaman: datetime
    hesap: str
    kaynak: str  # IP adresi
    basarili: bool
    yontem: str  # password, publickey, ...
    satir: str  # logdaki hâli; alarmda kanıt olarak gösterilir


def oku(satir: str) -> Olay | None:
    """Satır bir giriş denemesiyse Olay, değilse None."""
    bulunan = SATIR.match(satir)
    if not bulunan:
        return None
    try:
        zaman = datetime.fromisoformat(bulunan["zaman"].replace("Z", "+00:00"))  # Python 3.10 "Z"yi tanımaz
    except ValueError:
        return None
    if zaman.tzinfo is None:
        return None  # saat dilimi bilinmeyen zaman, geçmişle karşılaştırılamaz
    return Olay(
        zaman=zaman,
        hesap=bulunan["hesap"],
        kaynak=bulunan["kaynak"],
        basarili=bulunan["sonuc"] == "Accepted",
        yontem=bulunan["yontem"],
        satir=satir,
    )


def ag(kaynak: str) -> str:
    """Adresin ağı: 198.51.100.24 için 198.51.100.0/24. Ev bağlantısında son sayı sık değişir."""
    try:
        adres = ip_address(kaynak)
    except ValueError:
        return kaynak
    return str(ip_network(f"{adres}/{24 if adres.version == 4 else 64}", strict=False))
