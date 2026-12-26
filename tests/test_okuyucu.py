"""Girdi: log satırı doğru okunuyor mu?"""

from tespit.okuyucu import ag, oku

BAS = "2026-12-26T02:40:58.844417+03:00 uzak-erisim sshd[107]: "


def test_basarili_giris():
    olay = oku(BAS + "Accepted password for eski-vpn from 203.0.113.66 port 55238 ssh2")
    assert (olay.hesap, olay.kaynak, olay.yontem, olay.basarili) == ("eski-vpn", "203.0.113.66", "password", True)
    assert olay.zaman.isoformat() == "2026-12-26T02:40:58.844417+03:00"


def test_anahtarla_giris():
    olay = oku(BAS + "Accepted publickey for ayse from 198.51.100.24 port 46862 ssh2: ED25519 SHA256:BvUmp4T/f7Y6z")
    assert (olay.hesap, olay.yontem) == ("ayse", "publickey")


def test_yanlis_parola_ve_olmayan_kullanici():
    assert oku(BAS + "Failed password for ayse from 198.51.100.24 port 1 ssh2").basarili is False
    assert oku(BAS + "Failed password for invalid user admin from 198.18.1.2 port 1 ssh2").hesap == "admin"


def test_yeni_surumlerde_surec_adi_degisiyor():
    satir = BAS.replace("sshd[", "sshd-session[") + "Accepted password for eski-vpn from 203.0.113.66 port 1 ssh2"
    assert oku(satir).hesap == "eski-vpn"


def test_giris_olmayan_satirlar_atlanir():
    for metin in (
        "Partial password for ayse from 198.51.100.24 port 46862 ssh2",  # ilk adım; giriş henüz bitmedi
        "pam_unix(sshd:session): session opened for user ayse(uid=1000) by ayse(uid=0)",
        "Server listening on 0.0.0.0 port 22.",
        "",
    ):
        assert oku(BAS + metin) is None
    assert oku("Dec 26 02:40:58 uzak-erisim sshd[107]: Accepted password for a from 1.2.3.4 port 1 ssh2") is None


def test_hesap_adina_sahte_ip_yazan_kandiramaz():
    olay = oku(BAS + "Failed password for invalid user x from 10.20.0.5 port 1 ssh2 from 203.0.113.66 port 55238 ssh2")
    assert olay.kaynak == "203.0.113.66"


def test_ag():
    assert ag("198.51.100.24") == ag("198.51.100.200") == "198.51.100.0/24"
    assert ag("2001:db8::1") == "2001:db8::/64"
    assert ag("UNKNOWN") == "UNKNOWN"


def test_saat_dilimi_olmayan_satir_okunmaz():
    """Okunsaydı saat dilimli geçmişle karşılaştırılırken araç çökerdi."""
    satir = "2026-12-26T02:40:58 uzak-erisim sshd[1]: Accepted password for ayse from 203.0.113.66 port 1 ssh2"
    assert oku(satir) is None


def test_utc_yazan_satir_okunur():
    satir = "2026-12-26T02:40:58Z uzak-erisim sshd[1]: Accepted password for ayse from 203.0.113.66 port 1 ssh2"
    assert oku(satir).zaman.utcoffset().total_seconds() == 0
