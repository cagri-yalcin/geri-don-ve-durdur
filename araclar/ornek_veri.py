"""Örnek log üretir. İçindeki kişiler ve günler uydurmadır; satır biçimi lab'daki sshd'ninkiyle aynıdır.

    python araclar/ornek_veri.py

ornekler/gecmis.log   1 Haziran - 30 Kasım 2026: araç alışkanlıkları buradan öğrenir
ornekler/temiz.log    1 - 20 Aralık 2026: saldırı yok, ama yanlış alarma yol açabilecek günler bilerek konuldu
"""

from __future__ import annotations

import random
import string
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

RASTGELE = random.Random(2021)
TURKIYE = timezone(timedelta(hours=3))
KLASOR = Path(__file__).resolve().parent.parent / "ornekler"

EV, OFIS, MOBIL, OTEL = "198.51.100.", "10.20.0.", "192.0.2.", "100.64.9."
HAFTA_ICI, HER_GUN = range(0, 5), range(0, 7)

# kişi: (çalıştığı günler, ilk saat, son saat, günlük giriş, bağlandığı adresler)
KISILER = {
    "ayse": (HAFTA_ICI, 8, 18, 1.6, [EV + "24", OFIS + "31"]),
    "mehmet": (range(0, 6), 7, 19, 2.0, [EV + "40", MOBIL + "17", MOBIL + "88"]),
    "zeynep": (HAFTA_ICI, 9, 20, 1.8, [EV + "77", OFIS + "33"]),
    "burak": (HAFTA_ICI, 8, 17, 1.2, [EV + "112"]),
    "elif": (range(0, 3), 9, 18, 1.0, [EV + "140", MOBIL + "51"]),
    "nobetci": (HER_GUN, 0, 24, 2.4, [OFIS + "40", EV + "90"]),
    "can": (HAFTA_ICI, 8, 18, 1.3, [EV + "61", OFIS + "36"]),
    "deniz": (HAFTA_ICI, 9, 19, 1.5, [EV + "73"]),
    "fatma": (HAFTA_ICI, 8, 17, 1.1, [OFIS + "37", EV + "155"]),
    "hakan": (range(0, 6), 7, 18, 1.4, [MOBIL + "23", EV + "181"]),
    "selin": (HAFTA_ICI, 10, 20, 1.7, [EV + "199"]),
    "yusuf": (HAFTA_ICI, 8, 18, 1.2, [OFIS + "39", EV + "210"]),
}
IZINLER = {
    "ayse": (date(2026, 7, 13), date(2026, 7, 26)),
    "burak": (date(2026, 8, 10), date(2026, 8, 23)),
    "selin": (date(2026, 9, 7), date(2026, 9, 27)),
    "elif": (date(2026, 11, 11), date(2026, 12, 2)),
}
PARMAK_IZI = {
    kisi: "".join(RASTGELE.choices(string.ascii_letters + string.digits, k=43)) for kisi in [*KISILER, "eski-vpn"]
}
BOTLARIN_DENEDIGI = ["root", "admin", "test", "oracle", "postgres", "ubuntu", "git", "user"]


class Log:
    def __init__(self) -> None:
        self.satirlar: list[tuple[datetime, str]] = []

    def yaz(self, zaman: datetime, metin: str) -> None:
        zaman = zaman.replace(microsecond=RASTGELE.randrange(1, 1_000_000))
        self.satirlar.append(
            (zaman, f"{zaman.isoformat()} uzak-erisim sshd[{RASTGELE.randrange(200, 32000)}]: {metin}")
        )

    def yanlis(self, zaman: datetime, hesap: str, adres: str) -> None:
        self.yaz(zaman, f"Failed password for {hesap} from {adres} port {kapi()} ssh2")

    def calisan(self, zaman: datetime, kisi: str, adres: str, yanlis: int = 0) -> None:
        """Parola + anahtarla giriş; öncesinde `yanlis` kez parola hatası."""
        for sira in range(yanlis, 0, -1):
            self.yanlis(zaman - timedelta(seconds=sira * RASTGELE.randint(8, 25)), kisi, adres)
        port = kapi()
        self.yaz(zaman, f"Partial password for {kisi} from {adres} port {port} ssh2")
        self.yaz(
            zaman + timedelta(seconds=1),
            f"Accepted publickey for {kisi} from {adres} port {port} ssh2: ED25519 SHA256:{PARMAK_IZI[kisi]}",
        )

    def kaydet(self, ad: str) -> None:
        self.satirlar.sort()
        (KLASOR / ad).write_text("".join(satir + "\n" for _, satir in self.satirlar), encoding="utf-8", newline="\n")
        print(f"{ad}: {len(self.satirlar)} satır")


def kapi() -> int:
    return RASTGELE.randrange(32768, 61000)


def an(gun: date, ilk_saat: float, son_saat: float) -> datetime:
    dakika = RASTGELE.uniform(ilk_saat * 60, son_saat * 60 - 1)
    return datetime.combine(gun, time(), TURKIYE) + timedelta(minutes=dakika)


def siradan_gunler(log: Log, ilk: date, son: date) -> None:
    gun = ilk
    while gun <= son:
        for kisi, (gunler, ilk_saat, son_saat, siklik, adresler) in KISILER.items():
            izin = IZINLER.get(kisi)
            if gun.weekday() not in gunler or (izin and izin[0] <= gun <= izin[1]):
                continue
            adet = int(siklik) + (RASTGELE.random() < siklik % 1)
            for _ in range(adet):
                yanlis = RASTGELE.choices([0, 1, 2, 3], weights=[88, 9, 2.4, 0.6])[0]
                log.calisan(an(gun, ilk_saat, son_saat), kisi, RASTGELE.choice(adresler), yanlis)
        # İnternete açık her SSH sunucusunda görülen sonuçsuz denemeler
        for _ in range(RASTGELE.randint(4, 14)):
            bot = f"198.18.{RASTGELE.randrange(256)}.{RASTGELE.randrange(1, 255)}"
            ad = RASTGELE.choice(BOTLARIN_DENEDIGI)
            log.yanlis(an(gun, 0, 24), ad if ad == "root" else f"invalid user {ad}", bot)
        gun += timedelta(days=1)


def gecmis() -> None:
    log = Log()
    siradan_gunler(log, date(2026, 6, 1), date(2026, 11, 30))
    # Dışarıdan bir danışmanın hesabı. İşi 12 Haziran'da bitti, hesap kapatılmadı.
    for gun in (1, 2, 4, 8, 9, 11, 12):
        log.yaz(an(date(2026, 6, gun), 10, 16), f"Accepted password for eski-vpn from {EV}200 port {kapi()} ssh2")
    log.kaydet("gecmis.log")


def temiz() -> None:
    log = Log()
    siradan_gunler(log, date(2026, 12, 1), date(2026, 12, 20))
    # Yanlış alarma yol açabilecek günler:
    log.calisan(an(date(2026, 12, 2), 9, 10), "burak", EV + "112", yanlis=4)  # yeni parolasını hatırlayamadı
    log.calisan(an(date(2026, 12, 3), 10, 12), "elif", EV + "140", yanlis=2)  # 22 gün izinden döndü
    for gun in (8, 9, 10):  # iş gezisinde otelden bağlandı
        log.calisan(an(date(2026, 12, gun), 9, 18), "mehmet", OTEL + str(RASTGELE.randrange(2, 250)))
    log.calisan(an(date(2026, 12, 11), 23.2, 23.9), "zeynep", EV + "77")  # gece geç saatte iş yetiştirdi
    log.calisan(an(date(2026, 12, 16), 6, 6.8), "fatma", EV + "155")  # erken toplantı
    log.kaydet("temiz.log")


if __name__ == "__main__":
    KLASOR.mkdir(exist_ok=True)
    gecmis()
    temiz()
