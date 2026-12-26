"""Web paneli: doğru dosyayı, yalnızca bu bilgisayara veriyor mu?"""

import json
import threading
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from panel import KOK, canli_girisler, senaryo, sunucu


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
    assert "Kayıtlı senaryolar" in oku(kok + "/")


def test_yalnizca_bu_bilgisayardan_acilir(adres):
    assert adres[2].server_address[0] == "127.0.0.1"


def test_elle_yapilan_saldiri_ayni_alarmlari_verir(adres):
    alarmlar = [alarm for adim in json.loads(oku(adres[1] + "/senaryo/elle")) for alarm in adim["alarmlar"]]
    kayitli = (KOK / "kayitlar/elle-alarmlar.jsonl").read_text(encoding="utf-8").splitlines()
    assert alarmlar == [json.loads(satir) for satir in kayitli], "kayıttan çıkan alarmlar canlı çıkanlarla aynı olmalı"


@pytest.mark.parametrize(
    ("ad", "kurallar"),
    [
        ("siradan-gun", {"K4"}),
        ("olay-karti", {"K1", "K2", "K3", "K4"}),
        ("colonial-2021", {"K1", "K3", "K4"}),
        ("yayilma", {"K1", "K3", "K4", "K5", "K6"}),
        ("microsoft-2023", {"K1", "K3", "K4"}),
        ("change-2024", {"K1", "K4", "K7"}),
        ("snowflake-2024", {"K1", "K4", "K6", "K7"}),
    ],
)
def test_senaryolarda_calan_kurallar(ad, kurallar):
    assert {alarm["kural"][:2] for adim in senaryo(ad) for alarm in adim["alarmlar"]} == kurallar


def test_bilinmeyen_senaryo_dosya_okutmaz(adres):
    with pytest.raises(HTTPError) as hata:
        oku(adres[1] + "/senaryo/../../README.md")
    assert hata.value.code == 404


def test_canli_girisler_yarim_satiri_bekler(tmp_path):
    log = tmp_path / "auth.log"
    assert canli_girisler(log) == []
    tam = (KOK / "kayitlar/elle-saldiri.log").read_text(encoding="utf-8")
    log.write_text(tam + "2026-12-26T15:31:00+03:00 uzak-erisim sshd[1]: Failed password for ay", encoding="utf-8")
    girisler = canli_girisler(log)
    assert len(girisler) == 14 and girisler[-1]["hesap"] == "eski-vpn"


@pytest.mark.parametrize("yol", ["/", "/panel.js", "/stil.css", "/alarmlar"])
def test_tarayici_eski_sayfayi_saklamaz(adres, yol):
    with urlopen(adres[1] + yol) as cevap:
        assert cevap.headers.get_all("Cache-Control") == ["no-store"]


README_SATIRLARI = {
    "Colonial, 2021": "colonial-2021",
    "Wrong passwords first": "olay-karti",
    "Typed by hand": "elle",
    "Attacker spreads": "yayilma",
    "Microsoft, 2023 (sample data)": "microsoft-2023",
    "Change Healthcare, 2024 (sample data)": "change-2024",
    "Snowflake customers, 2024 (sample data)": "snowflake-2024",
    "An ordinary day, no attack": "siradan-gun",
}


@pytest.mark.parametrize(("baslik", "ad"), README_SATIRLARI.items())
def test_readme_tablosu_gercek_sonucu_yazar(baslik, ad):
    satirlar = (KOK / "README.md").read_text(encoding="utf-8").splitlines()
    satir = next(s for s in satirlar if s.startswith(f"| {baslik} |") and s.count("|") == 9)
    yazan = {f"K{no}": renk.strip() for no, renk in enumerate(satir.split("|")[2:9], 1) if renk.strip()}
    calan = {}
    for alarm in (alarm for adim in senaryo(ad) for alarm in adim["alarmlar"]):
        kural = alarm["kural"][:2]
        calan[kural] = "🔴" if alarm["onem"] == "yüksek" or calan.get(kural) == "🔴" else "🟡"
    assert yazan == calan
