"""Çıktı: bir alarm ve onun JSON hâli."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime

from .okuyucu import Olay


@dataclass(frozen=True)
class Alarm:
    zaman: datetime  # alarmı doğuran log satırının zamanı
    kaynak: str
    hesap: str
    kural: str
    teknik: str  # MITRE ATT&CK teknik kimliği
    onem: str  # orta ya da yüksek
    aciklama: str
    kanit: tuple[str, ...]  # ilgili log satırları

    def json(self) -> str:
        return json.dumps(
            {
                "zaman": self.zaman.isoformat(),
                "kaynak": self.kaynak,
                "hesap": self.hesap,
                "kural": self.kural,
                "teknik": self.teknik,
                "onem": self.onem,
                "aciklama": self.aciklama,
                "kanit": list(self.kanit),
            },
            ensure_ascii=False,
        )

    def ozet(self) -> str:
        return (
            f"{self.zaman:%d.%m.%Y %H:%M:%S}  {self.onem.upper():6}  {self.kural}  [{self.teknik}]\n"
            f"    {self.hesap} <- {self.kaynak}: {self.aciklama}"
        )


def alarm_yaz(
    olay: Olay, *, kural: str, teknik: str, onem: str, aciklama: str, kanit: list[str] | None = None
) -> Alarm:
    """Olaydan alarm üretir. `kanit` verilmezse olayın kendi satırı kanıttır."""
    return Alarm(
        zaman=olay.zaman,
        kaynak=olay.kaynak,
        hesap=olay.hesap,
        kural=kural,
        teknik=teknik,
        onem=onem,
        aciklama=aciklama,
        kanit=tuple(kanit or [olay.satir]),
    )
