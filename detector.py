"""Geri Dön ve Durdur: uzaktan erişim loglarında Colonial Pipeline izlerini arar.

python detector.py --baseline ornekler/gecmis.log --input ornekler/saldiri_kart.log
python detector.py --baseline ornekler/gecmis.log ornekler/temiz.log --input lab/loglar/auth.log --follow
"""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Iterator
from pathlib import Path

from tespit.motor import Motor
from tespit.okuyucu import Olay, oku


def satirlar(dosya: Path, bekle: bool = False) -> Iterator[str]:
    """Dosyanın satırları. `bekle` ise sona gelince durmaz, sonradan yazılanları da verir."""
    with dosya.open(encoding="utf-8", errors="replace") as akis:
        yarim = ""
        while True:
            parca = akis.readline()
            if parca.endswith("\n"):
                yield yarim + parca.rstrip("\r\n")
                yarim = ""
            elif parca:
                yarim += parca  # satırın sonu henüz yazılmamış
            elif bekle:
                time.sleep(0.3)
            else:
                if yarim:
                    yield yarim
                return


def olaylar(dosya: Path, bekle: bool = False) -> Iterator[Olay]:
    for satir in satirlar(dosya, bekle):
        if olay := oku(satir):
            yield olay


def main(argumanlar: list[str] | None = None) -> int:
    ayristirici = argparse.ArgumentParser(
        prog="detector.py", description="SSH giriş loglarında ele geçirilmiş uzaktan erişim hesabı arar."
    )
    ayristirici.add_argument("--input", required=True, type=Path, metavar="LOG", help="incelenecek log")
    ayristirici.add_argument(
        "--baseline",
        type=Path,
        nargs="+",
        default=[],
        metavar="LOG",
        help="geçmiş loglar, eskiden yeniye; hesapların alışkanlıkları buradan öğrenilir",
    )
    ayristirici.add_argument("--follow", action="store_true", help="dosyanın sonunda durma, yeni satırları bekle")
    ayristirici.add_argument(
        "--output", type=Path, metavar="DOSYA", help="JSON alarmları dosyaya yaz, ekranda kısa özet göster"
    )
    secenek = ayristirici.parse_args(argumanlar)

    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8")  # Windows'ta Türkçe karakterler bozulmasın
    for dosya in (secenek.input, *secenek.baseline):
        if not dosya.is_file():
            ayristirici.error(f"dosya bulunamadı: {dosya}")

    if not secenek.baseline:
        print("uyarı: --baseline yok, K3, K4, K5 ve K6 kuralları kapalı", file=sys.stderr)
    motor = Motor(olay for log in secenek.baseline for olay in olaylar(log))

    okunan = 0
    cikti = secenek.output.open("w", encoding="utf-8") if secenek.output else sys.stdout
    try:
        for olay in olaylar(secenek.input, secenek.follow):
            okunan += 1
            for alarm in motor.incele(olay):
                print(alarm.json(), file=cikti, flush=True)
                if secenek.output:
                    print(alarm.ozet(), flush=True)
    except KeyboardInterrupt:
        pass  # --follow Ctrl+C ile biter
    finally:
        if secenek.output:
            cikti.close()
    if not okunan:
        print(
            "uyarı: dosyada hiç giriş satırı okunamadı. Zaman damgaları ISO 8601 olmalı: 2026-12-26T02:40:58+03:00",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
