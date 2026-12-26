"""Web paneli: doğru dosyayı, yalnızca bu bilgisayara veriyor mu?"""

import json
import threading
from urllib.request import urlopen

import pytest

from panel import KAYIT, sunucu


@pytest.fixture
def adres(tmp_path):
    dosya = tmp_path / "alarmlar.jsonl"
    hizmet = sunucu(dosya, 0)
    threading.Thread(target=hizmet.serve_forever, daemon=True).start()
    yield dosya, f"http://127.0.0.1:{hizmet.server_port}", hizmet
    hizmet.shutdown()
    hizmet.server_close()


def oku(adres):
    with urlopen(adres) as cevap:  # yalnızca testin açtığı yerel sunucu
        return cevap.read().decode("utf-8")


def test_dosya_henuz_yoksa_bos_doner(adres):
    _, kok, _ = adres
    assert oku(kok + "/alarmlar") == ""


def test_alarmlari_oldugu_gibi_verir(adres):
    dosya, kok, _ = adres
    metin = '{"onem": "yüksek"}\r\n'  # Windows'ta satır sonu iki karakter
    dosya.write_bytes(metin.encode("utf-8"))
    assert oku(kok + "/alarmlar") == metin


def test_sayfayi_verir(adres):
    _, kok, _ = adres
    assert "Saldırı nereye kadar geldi?" in oku(kok + "/")


def test_yalnizca_bu_bilgisayardan_acilir(adres):
    assert adres[2].server_address[0] == "127.0.0.1"


def test_kayit_araci_yeniden_calistirir(adres):
    _, kok, _ = adres
    kayit = json.loads(oku(kok + "/kayit"))
    alarmlar = [alarm for adim in kayit for alarm in adim["alarmlar"]]
    kayitli = (KAYIT.parent / "elle-alarmlar.jsonl").read_text(encoding="utf-8").splitlines()
    assert alarmlar == [json.loads(satir) for satir in kayitli], "kayıttan çıkan alarmlar canlı çıkanlarla aynı olmalı"


@pytest.mark.parametrize("yol", ["/", "/panel.js", "/stil.css", "/alarmlar"])
def test_tarayici_eski_sayfayi_saklamaz(adres, yol):
    with urlopen(adres[1] + yol) as cevap:
        assert cevap.headers.get_all("Cache-Control") == ["no-store"]
