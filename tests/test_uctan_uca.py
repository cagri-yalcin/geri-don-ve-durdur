"""Aracın tamamı: saldırı içeren ve içermeyen örnek loglarla."""

import json
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

from yardimci import EV, OFIS, OGLEN, YABANCI, giris, yanlis

from tespit.motor import Motor

KOK = Path(__file__).resolve().parent.parent
ALANLAR = {"zaman", "kaynak", "hesap", "kural", "teknik", "onem", "aciklama", "kanit"}


def komut(log, *ek):
    sonuc = subprocess.run(
        [sys.executable, "detector.py", "--input", str(log), *ek],
        cwd=KOK, capture_output=True, text=True, encoding="utf-8", check=False,
    )  # fmt: skip
    assert sonuc.returncode == 0, sonuc.stderr
    return sonuc


def alarmlari(log):
    sonuc = komut(log, "--baseline", "ornekler/gecmis.log")
    return [json.loads(satir) for satir in sonuc.stdout.splitlines()]


def kurallar(alarmlar):
    return {alarm["kural"].split()[0] for alarm in alarmlar}


def test_olay_kartindaki_saldiri_dort_kurala_da_takilir():
    alarmlar = alarmlari("ornekler/saldiri_kart.log")
    assert kurallar(alarmlar) == {"K1", "K2", "K3", "K4"}
    assert all(ALANLAR <= set(alarm) and alarm["kanit"] for alarm in alarmlar)
    assert {alarm["hesap"] for alarm in alarmlar} == {"eski-vpn"}


def test_ilk_alarm_saldirgan_iceri_girmeden_calar():
    alarmlar = alarmlari("ornekler/saldiri_kart.log")
    ilk_giris = next(satir.split()[0] for satir in (KOK / "ornekler/saldiri_kart.log").open() if "Accepted" in satir)
    assert min(alarm["zaman"] for alarm in alarmlar) < ilk_giris


def test_2021deki_gibi_ilk_denemede_dogru_parola():
    """Yanlış deneme yoksa K2 çalamaz. Saldırıyı öteki üç kural ilk girişte yakalar."""
    alarmlar = alarmlari("ornekler/saldiri_gercek.log")
    assert kurallar(alarmlar) == {"K1", "K3", "K4"}
    assert len({alarm["zaman"] for alarm in alarmlar}) == 1


def test_temiz_gunlerde_yuksek_alarm_yok():
    alarmlar = alarmlari("ornekler/temiz.log")
    assert not [alarm for alarm in alarmlar if alarm["onem"] == "yüksek"]
    assert len(alarmlar) <= 8, "20 günde 8'den fazla yanlış alarm: eşiklere yeniden bak"


def test_gecmis_verilmezse_uyarir_ve_calisir():
    sonuc = komut("ornekler/saldiri_kart.log")
    assert "--baseline yok" in sonuc.stderr
    assert kurallar(map(json.loads, sonuc.stdout.splitlines())) == {"K1", "K2"}


def test_ciktiyi_dosyaya_yazar(tmp_path):
    dosya = tmp_path / "alarmlar.jsonl"
    sonuc = komut("ornekler/saldiri_kart.log", "--baseline", "ornekler/gecmis.log", "--output", str(dosya))
    assert ALANLAR <= set(json.loads(dosya.read_text(encoding="utf-8").splitlines()[0]))
    assert "eski-vpn <- 203.0.113.66" in sonuc.stdout


def test_okunamayan_log_sessizce_gecilmez(tmp_path):
    log = tmp_path / "eski.log"
    log.write_text(
        "Dec 26 02:40:58 sunucu sshd[1]: Accepted password for a from 1.2.3.4 port 1 ssh2\n", encoding="utf-8"
    )
    sonuc = komut(log)
    assert "hiç giriş satırı okunamadı" in sonuc.stderr


# ---------------------------------------------------------------- motor


def test_ayni_alarm_saatte_bir_kez():
    motor = Motor([giris(zaman=OGLEN - timedelta(days=1))])
    ilk = motor.incele(giris(kaynak=YABANCI))
    assert ilk and not motor.incele(giris(kaynak=YABANCI, zaman=OGLEN + timedelta(minutes=5)))
    assert motor.incele(giris(kaynak=YABANCI, zaman=OGLEN + timedelta(minutes=70)))


def test_alarm_veren_giris_profili_degistirmez():
    motor = Motor([giris(zaman=OGLEN - timedelta(days=1))])
    motor.incele(giris(kaynak=YABANCI))
    assert "203.0.113.0/24" not in motor.hafiza.profiller["ayse"].aglar
    motor.incele(giris(kaynak=EV))
    assert motor.hafiza.profiller["ayse"].son_giris == OGLEN


def test_ofisten_calinmis_parolayla_giris():
    """Ağ ve saat tanıdık, K1 ofise bakmıyor: bu girişi yalnızca K7 görür."""
    motor = Motor([giris(kaynak=OFIS, zaman=OGLEN - timedelta(days=1))])
    alarmlar = motor.incele(giris(kaynak=OFIS, yontem="password"))
    assert [alarm.kural.split()[0] for alarm in alarmlar] == ["K7"]


def test_hafiza_yanlis_denemelerle_sismez():
    motor = Motor([giris(zaman=OGLEN - timedelta(days=1))])
    for saat in range(200):
        motor.incele(yanlis("root", YABANCI, OGLEN + timedelta(hours=saat)))
    assert len(motor.hafiza.yanlislar["root"]) == 1
