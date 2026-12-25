"""Dört kuralın ne yapması gerektiği. Tek tek çalıştırmak için:

python -m pytest -k ogren
python -m pytest -k k1
"""

from datetime import timedelta

from yardimci import EV, OFIS, OGLEN, YABANCI, giris, hafiza, yanlis

from tespit.kurallar import (
    ESIK,
    UYKU,
    Hafiza,
    k1_mfasiz_parola,
    k2_yanlislardan_sonra_dogru,
    k3_uyuyan_hesap,
    k4_alisilmadik_giris,
)

DAKIKA, GUN = timedelta(minutes=1), timedelta(days=1)


# ---------------------------------------------------------------- hafıza


def test_ogren_agi_saati_ve_son_girisi_yazar():
    bellek = Hafiza()
    bellek.ogren(giris("ayse", EV, OGLEN - GUN))
    bellek.ogren(giris("ayse", OFIS, OGLEN))
    profil = bellek.profiller["ayse"]
    assert profil.aglar == {"198.51.100.0/24", "10.20.0.0/24"}
    assert profil.saatler == {14}
    assert profil.son_giris == OGLEN


def test_ogren_hesaplari_karistirmaz():
    bellek = Hafiza()
    bellek.ogren(giris("ayse", EV))
    bellek.ogren(giris("burak", OFIS))
    assert bellek.profiller["burak"].aglar == {"10.20.0.0/24"}


# ---------------------------------------------------------------- K1: MFA'sız parola (imza)


def test_k1_disaridan_yalniz_parolayla_giris():
    olay = giris("eski-vpn", YABANCI, yontem="password")
    alarm = k1_mfasiz_parola(olay, Hafiza())
    assert alarm.teknik == "T1133" and alarm.onem == "yüksek"
    assert alarm.kanit == (olay.satir,)


def test_k1_anahtarla_giren_calisana_calmaz():
    assert k1_mfasiz_parola(giris(yontem="publickey"), Hafiza()) is None


def test_k1_ofisten_parolayla_girise_calmaz():
    assert k1_mfasiz_parola(giris(kaynak=OFIS, yontem="password"), Hafiza()) is None


def test_k1_yanlis_parolaya_calmaz():
    assert k1_mfasiz_parola(yanlis(kaynak=YABANCI), Hafiza()) is None


# ---------------------------------------------------------------- K2: yanlışlardan sonra doğru (eşik)


def dene(bellek, adet, bitis=OGLEN, hesap="ayse", kaynaklar=(YABANCI,)):
    """`adet` yanlış deneme, sonuncusu `bitis`ten bir dakika önce. K2 bunların hiçbirinde çalmamalı."""
    for sira in range(adet):
        olay = yanlis(hesap, kaynaklar[sira % len(kaynaklar)], bitis - DAKIKA - sira * timedelta(seconds=20))
        assert k2_yanlislardan_sonra_dogru(olay, bellek) is None


def test_k2_esik_kadar_yanlistan_sonra_dogru():
    bellek = Hafiza()
    dene(bellek, ESIK)
    alarm = k2_yanlislardan_sonra_dogru(giris(kaynak=YABANCI), bellek)
    assert alarm.teknik == "T1110" and alarm.onem == "yüksek"
    assert len(alarm.kanit) == ESIK + 1, "kanıtta yanlış denemeler ve son giriş olmalı"


def test_k2_esigin_bir_altinda_calmaz():
    bellek = Hafiza()
    dene(bellek, ESIK - 1)
    assert k2_yanlislardan_sonra_dogru(giris(), bellek) is None


def test_k2_dunku_yanlislari_saymaz():
    bellek = Hafiza()
    dene(bellek, ESIK - 1, bitis=OGLEN - 26 * timedelta(hours=1))
    dene(bellek, 2)
    assert k2_yanlislardan_sonra_dogru(giris(), bellek) is None


def test_k2_ip_degistirmek_saklamaz():
    bellek = Hafiza()
    dene(bellek, ESIK, kaynaklar=(YABANCI, "198.18.4.4", "198.18.9.9"))
    assert k2_yanlislardan_sonra_dogru(giris(kaynak="198.18.7.7"), bellek)


def test_k2_baska_hesabin_yanlislarini_saymaz():
    bellek = Hafiza()
    dene(bellek, ESIK, hesap="burak")
    assert k2_yanlislardan_sonra_dogru(giris("ayse"), bellek) is None


def test_k2_dogru_giristen_sonra_sayac_sifirlanir():
    bellek = Hafiza()
    dene(bellek, ESIK)
    assert k2_yanlislardan_sonra_dogru(giris(), bellek)
    assert k2_yanlislardan_sonra_dogru(giris(zaman=OGLEN + DAKIKA), bellek) is None


# ---------------------------------------------------------------- K3: uyuyan hesap (davranış)


def test_k3_uyuyan_hesap_girince():
    alarm = k3_uyuyan_hesap(giris("eski-vpn", YABANCI), hafiza(**{"eski-vpn": 197}))
    assert alarm.teknik == "T1078" and alarm.onem == "yüksek"


def test_k3_uyuyan_hesaba_yanlis_parola_bile_haberdir():
    alarm = k3_uyuyan_hesap(yanlis("eski-vpn", YABANCI), hafiza(**{"eski-vpn": 197}))
    assert alarm.onem == "orta"


def test_k3_sinir():
    bellek = hafiza(ayse=1)
    bellek.profiller["ayse"].son_giris = OGLEN - UYKU
    assert k3_uyuyan_hesap(giris(), bellek)
    bellek.profiller["ayse"].son_giris = OGLEN - UYKU + DAKIKA
    assert k3_uyuyan_hesap(giris(), bellek) is None


def test_k3_izinden_donene_calmaz():
    assert k3_uyuyan_hesap(giris("elif"), hafiza(**{"elif": 22})) is None


def test_k3_gecmiste_hic_olmayan_hesap():
    assert k3_uyuyan_hesap(giris("yepyeni", YABANCI), hafiza(ayse=1)).onem == "yüksek"
    assert k3_uyuyan_hesap(yanlis("admin", YABANCI), hafiza(ayse=1)) is None, "internet gürültüsü alarm vermemeli"


# ---------------------------------------------------------------- K4: alışılmadık kaynak ya da saat (davranış)


def test_k4_tanidik_ag_ve_saat():
    assert k4_alisilmadik_giris(giris(), hafiza(ayse=1)) is None


def test_k4_ayni_agda_adres_degisebilir():
    assert k4_alisilmadik_giris(giris(kaynak="198.51.100.230"), hafiza(ayse=1)) is None


def test_k4_yeni_ag():
    alarm = k4_alisilmadik_giris(giris(kaynak=YABANCI), hafiza(ayse=1))
    assert alarm.teknik == "T1078" and alarm.onem == "orta"


def test_k4_alisilmadik_saat():
    assert k4_alisilmadik_giris(giris(zaman=OGLEN.replace(hour=3)), hafiza(ayse=1)).onem == "orta"


def test_k4_ikisi_birden():
    assert k4_alisilmadik_giris(giris(kaynak=YABANCI, zaman=OGLEN.replace(hour=3)), hafiza(ayse=1)).onem == "yüksek"


def test_k4_yanlis_parolaya_ve_gecmissiz_hesaba_calmaz():
    assert k4_alisilmadik_giris(yanlis(kaynak=YABANCI), hafiza(ayse=1)) is None
    assert k4_alisilmadik_giris(giris("yepyeni", YABANCI), hafiza(ayse=1)) is None
