"""İşleme: her olayı kurallardan geçirir, tekrar eden alarmı susturur, temiz girişlerden öğrenir."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta

from .alarm import Alarm
from .kurallar import GECMIS_ISTEYEN, KURALLAR, Hafiza
from .okuyucu import Olay

TEKRAR = timedelta(hours=1)


class Motor:
    def __init__(self, gecmis: Iterable[Olay] = ()) -> None:
        self.hafiza = Hafiza()
        for olay in gecmis:
            if olay.basarili:
                self.hafiza.ogren(olay)
        gecmis_var = bool(self.hafiza.profiller)
        self.kurallar = [k for k in KURALLAR if gecmis_var or k not in GECMIS_ISTEYEN]
        self.son_alarm: dict[tuple[str, str, str, str], datetime] = {}

    def incele(self, olay: Olay) -> list[Alarm]:
        alarmlar = [alarm for kural in self.kurallar if (alarm := kural(olay, self.hafiza))]
        for alarm in alarmlar:
            self.hafiza.isaretle(alarm)
        if olay.basarili and not alarmlar:
            # Alarm veren girişten öğrenilmez; yoksa saldırgan ikinci girişinde "tanıdık" olur.
            self.hafiza.ogren(olay)
        return [alarm for alarm in alarmlar if not self._tekrar_mi(alarm)]

    def _tekrar_mi(self, alarm: Alarm) -> bool:
        """Aynı kural, hesap, kaynak ve önem için saatte bir alarm yeter."""
        anahtar = (alarm.kural, alarm.hesap, alarm.kaynak, alarm.onem)
        son = self.son_alarm.get(anahtar)
        if son is not None and alarm.zaman - son < TEKRAR:
            return True
        self.son_alarm[anahtar] = alarm.zaman
        return False
