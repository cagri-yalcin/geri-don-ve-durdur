"""Colonial'a benzeyen üç gerçek olayın giriş anını örnek log olarak yazar.

    python araclar/gercek_olaylar.py

Kaynaklarda yazan yalnızca girişin biçimidir. Hesap adları, adresler, saatler ve deneme sayıları
uydurmadır; roller lab'daki hesaplarla oynanır. Kaynaklar: docs/8-dunyadan-olaylar.md
"""

from __future__ import annotations

from datetime import datetime, timedelta

from ornek_veri import EV, TURKIYE, Log, kapi

SALDIRGAN = "203.0.113."


def parolayla(log: Log, zaman: datetime, hesap: str, adres: str) -> None:
    log.yaz(zaman, f"Accepted password for {hesap} from {adres} port {kapi()} ssh2")


def change_healthcare() -> None:
    """2024: çalınmış parola, MFA'sız uzaktan erişim. Burada hesap kullanımda, yani K3'e takılmaz."""
    log, gun = Log(), datetime(2026, 12, 22, 10, 0, tzinfo=TURKIYE)
    log.calisan(gun, "deniz", EV + "73")
    log.calisan(gun + timedelta(seconds=25), "can", EV + "61")
    parolayla(log, gun + timedelta(seconds=55), "fatma", SALDIRGAN + "20")
    log.calisan(gun + timedelta(seconds=80), "ayse", EV + "24")
    log.kaydet("olay_change_2024.log")


def microsoft() -> None:
    """2023: az sayıda hesapta parola denemesi, sonra MFA'sız eski bir test hesabı."""
    log, gun = Log(), datetime(2026, 12, 23, 14, 0, tzinfo=TURKIYE)
    for sira, hesap in enumerate(["burak", "selin", "eski-vpn"]):
        log.yanlis(gun + timedelta(minutes=20 * sira), hesap, f"{SALDIRGAN}{31 + sira}")
    log.calisan(gun + timedelta(minutes=50), "yusuf", EV + "210")
    parolayla(log, gun + timedelta(minutes=60), "eski-vpn", SALDIRGAN + "34")
    log.kaydet("olay_microsoft_2023.log")


def snowflake() -> None:
    """2024: çalınmış parolalarla birçok hesaba, her birine ilk seferde giriş."""
    log, gun = Log(), datetime(2026, 12, 24, 11, 0, tzinfo=TURKIYE)
    log.calisan(gun, "nobetci", EV + "90")
    for sira, hesap in enumerate(["selin", "hakan", "deniz"]):
        parolayla(log, gun + timedelta(seconds=30 + 40 * sira), hesap, SALDIRGAN + "50")
    log.kaydet("olay_snowflake_2024.log")


if __name__ == "__main__":
    change_healthcare()
    microsoft()
    snowflake()
