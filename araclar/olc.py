"""Tespit sonuç tablosu: saldırı hangi adımda, kaçıncı saniyede yakalandı, sıradan günlerde kaç yanlış alarm var?

python araclar/olc.py                                    örnek loglarla
python araclar/olc.py kayitlar/saldiri.log               kendi kaydınla
"""

from __future__ import annotations

import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))

from detector import olaylar  # noqa: E402
from tespit.motor import Motor  # noqa: E402

GECMIS = KOK / "ornekler/gecmis.log"
SALDIRGAN = "203.0.113."  # lab'da saldırganın ağı


def saldiri(log: Path) -> str:
    motor = Motor(olaylar(GECMIS))
    denemeler = [(olay, motor.incele(olay)) for olay in olaylar(log) if olay.kaynak.startswith(SALDIRGAN)]
    if not denemeler:
        return f"| {log.name} | saldırganın ağından ({SALDIRGAN}0/24) hiç deneme yok | | | |"
    baslangic = denemeler[0][0].zaman
    giris = next((olay.zaman for olay, _ in denemeler if olay.basarili), None)
    alarmlar = [alarm for _, bulunan in denemeler for alarm in bulunan]
    if not alarmlar:
        return f"| {log.name} | **yakalanmadı** | | | |"
    ilk = min(alarm.zaman for alarm in alarmlar)
    if giris is None:
        adim, fark = "1. yanlış parolalar", "saldırgan giremedi"
    elif ilk < giris:
        adim, fark = "1. yanlış parolalar", f"{(giris - ilk).total_seconds():.0f} sn önce"
    else:
        adim, fark = "2. ilk giriş", f"{(ilk - giris).total_seconds():.0f} sn sonra"
    kurallar = ", ".join(sorted({alarm.kural.split()[0] for alarm in alarmlar}))
    return f"| {log.name} | {adim} | {(ilk - baslangic).total_seconds():.0f} sn | {fark} | {kurallar} |"


def temiz(log: Path) -> str:
    motor = Motor(olaylar(GECMIS))
    giris = 0
    alarmlar = []
    gunler = set()
    for olay in olaylar(log):
        giris += olay.basarili
        gunler.add(olay.zaman.date())
        alarmlar += motor.incele(olay)
    satirlar = [
        f"{len(gunler)} gün, {giris} başarılı giriş, **{len(alarmlar)} yanlış alarm** "
        f"(100 girişte {100 * len(alarmlar) / giris:.1f}), "
        f"bunlardan yüksek önemli olan: {sum(alarm.onem == 'yüksek' for alarm in alarmlar)}",
        "",
        "| Zaman | Hesap | Kural | Önem | Neden |",
        "|---|---|---|---|---|",
    ]
    for alarm in alarmlar:
        kural = alarm.kural.split()[0]
        satirlar.append(f"| {alarm.zaman:%d.%m %H:%M} | {alarm.hesap} | {kural} | {alarm.onem} | {alarm.aciklama} |")
    return "\n".join(satirlar)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    loglar = [Path(ad) for ad in sys.argv[1:]] or [
        KOK / "ornekler/saldiri_kart.log",
        KOK / "ornekler/saldiri_gercek.log",
    ]
    print("## Saldırı kayıtları\n")
    print("| Kayıt | Yakalandığı adım | İlk izden sonra | Saldırganın girişine göre | Çalan kurallar |")
    print("|---|---|---|---|---|")
    for log in loglar:
        print(saldiri(log))
    print("\n## Saldırı olmayan günler\n")
    print(temiz(KOK / "ornekler/temiz.log"))
