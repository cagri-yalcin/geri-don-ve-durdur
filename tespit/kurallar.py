"""Tespit kuralları: aracın çekirdeği.

Her kural bir giriş olayına (olay) ve aracın hafızasına (hafiza) bakar.
Şüpheli bir şey görürse Alarm, görmezse None döndürür.

    olay.zaman     datetime     olay.hesap     "eski-vpn"
    olay.kaynak    "203.0..."   olay.basarili  True / False
    olay.yontem    "password"   olay.satir     logdaki satırın kendisi

Alarmın kural adı numarasıyla başlar: "K1 ...", "K2 ...". Testler ve sonuç tablosu buna bakar.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from .alarm import Alarm, alarm_yaz
from .okuyucu import Olay, ag

OFIS_AGI = "10.20.0.0/24"  # K1: buradan parolayla giriş serbest
ESIK = 5  # K2: kaç yanlış parola
PENCERE = timedelta(minutes=10)  # K2 ve K5: ne kadar süre içinde
UYKU = timedelta(days=45)  # K3: kaç gün kullanılmayan hesap "uyuyor" sayılır
HESAP_ESIGI = 4  # K5: kaç farklı çalışan hesabı yanlış parola alırsa
SUPHE = timedelta(hours=24)  # K6: yüksek alarm veren adres ne kadar süre şüpheli kalır


@dataclass
class Profil:
    """Bir hesabın alışkanlıkları."""

    aglar: set[str] = field(default_factory=set)  # {"198.51.100.0/24", ...}
    saatler: set[int] = field(default_factory=set)  # {8, 9, 10, ...}
    yontemler: set[str] = field(default_factory=set)  # {"publickey"}
    son_giris: datetime | None = None


class Hafiza:
    """Aracın bildikleri."""

    def __init__(self) -> None:
        self.profiller: dict[str, Profil] = {}  # hesap adı -> Profil
        self.yanlislar: dict[str, list[Olay]] = defaultdict(list)  # hesap adı -> yanlış denemeler
        self.taramalar: list[Olay] = []  # bilinen hesaplara gelen yakın yanlış denemeler (adresten bağımsız)
        self.supheliler: dict[str, Alarm] = {}  # adres -> onu şüpheli yapan yüksek alarm
        self.yayilanlar: set[str] = set()  # başka hesabı denediği bildirilmiş adresler

    def ogren(self, olay: Olay) -> None:
        """Başarılı bir girişi hesabın profiline işler: ağ, saat, yöntem ve son giriş zamanı."""
        profil = self.profiller.setdefault(olay.hesap, Profil())
        profil.aglar.add(ag(olay.kaynak))
        profil.saatler.add(olay.zaman.hour)
        profil.yontemler.add(olay.yontem)
        profil.son_giris = olay.zaman

    def isaretle(self, alarm: Alarm) -> None:
        """Yüksek alarm veren adresi şüpheli yazar; K6 onu SUPHE boyunca izler. Süresi dolmuşsa yeniden başlatır."""
        if alarm.onem != "yüksek":
            return
        ilk = self.supheliler.get(alarm.kaynak)
        if ilk is None or alarm.zaman - ilk.zaman > SUPHE:
            self.supheliler[alarm.kaynak] = alarm
            self.yayilanlar.discard(alarm.kaynak)


def k1_mfasiz_parola(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K1, imza, T1133. Dışarıdan, yalnızca parolayla girilmiş.

    Çalışanların son adımı anahtar olduğu için onlarda "Accepted publickey" yazar.
    "Accepted password" tek adımla girildiğini gösterir: Colonial'daki açığın kendisi.
    """
    if not olay.basarili or olay.yontem != "password":
        return None
    if ag(olay.kaynak) == OFIS_AGI:
        return None
    return alarm_yaz(
        olay,
        kural="K1 MFA'sız parola girişi",
        teknik="T1133",
        onem="yüksek",
        aciklama="ofis dışından yalnızca parolayla girildi",
    )


def k2_yanlislardan_sonra_dogru(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K2, eşik, T1110. PENCERE içinde en az ESIK yanlış paroladan sonra doğru parola.

    Yanlışlar hesaba göre sayılır, IP'ye göre değil: saldırgan IP değiştirse de hesap aynıdır.
    Kanıtta yanlış denemelerin satırları da bulunur.
    """
    yanlislar = hafiza.yanlislar[olay.hesap]
    if not olay.basarili:
        # Süresi geçenler atılır; yoksa hafıza internet gürültüsüyle dolar
        hafiza.yanlislar[olay.hesap] = [y for y in yanlislar if olay.zaman - y.zaman <= PENCERE] + [olay]
        return None
    yakin = [yanlis for yanlis in yanlislar if olay.zaman - yanlis.zaman <= PENCERE]
    yanlislar.clear()  # doğru giriş sayacı sıfırlar
    if len(yakin) < ESIK:
        return None
    return alarm_yaz(
        olay,
        kural="K2 Yanlışlardan sonra doğru parola",
        teknik="T1110",
        onem="yüksek",
        aciklama=f"{len(yakin)} yanlış denemeden sonra girildi",
        kanit=[yanlis.satir for yanlis in yakin] + [olay.satir],
    )


def k3_uyuyan_hesap(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K3, davranış, T1078. En az UYKU süredir girilmemiş hesaba dokunulmuş.

    Giriş başarılıysa önem "yüksek", yanlış denemeyse "orta": saldırgan daha içeri girmeden haber verir.
    Geçmişte hiç görülmemiş bir hesap içeri girerse o da "yüksek"tir; girememişse sıradan internet
    gürültüsüdür, alarm vermez.
    """
    profil = hafiza.profiller.get(olay.hesap)
    if profil is None:
        if not olay.basarili:
            return None
        aciklama = "geçmişte hiç görülmemiş hesap"
    else:
        bos_sure = olay.zaman - profil.son_giris
        if bos_sure < UYKU:
            return None
        aciklama = f"{bos_sure.days} gündür kullanılmıyordu"
    return alarm_yaz(
        olay,
        kural="K3 Uyuyan hesap",
        teknik="T1078",
        onem="yüksek" if olay.basarili else "orta",
        aciklama=aciklama,
    )


def k4_alisilmadik_giris(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K4, davranış, T1078. Hesap tanınmayan bir ağdan ya da alışılmadık bir saatte girmiş.

    Biri tutuyorsa önem "orta", ikisi birden tutuyorsa "yüksek". Geçmişi olmayan hesap K3'ün işidir.
    """
    profil = hafiza.profiller.get(olay.hesap)
    if profil is None or not olay.basarili:
        return None
    nedenler = []
    if ag(olay.kaynak) not in profil.aglar:
        nedenler.append("yeni ağ")
    if olay.zaman.hour not in profil.saatler:
        nedenler.append("alışılmadık saat")
    if not nedenler:
        return None
    return alarm_yaz(
        olay,
        kural="K4 Alışılmadık giriş",
        teknik="T1078",
        onem="yüksek" if len(nedenler) == 2 else "orta",
        aciklama=" ve ".join(nedenler),
    )


def k5_cok_hesaba_deneme(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K5, eşik, T1110.003. PENCERE içinde en az HESAP_ESIGI farklı çalışan hesabı yanlış parola almış.

    Kaynak adrese bakmaz: saldırgan her hesabı farklı adresten dense bile hedeflediği hesaplar aynı
    kalır. Her hesaba bir iki deneme düştüğü için K2 bunu göremez. Yalnızca var olan hesaplar sayılır:
    "admin", "ubuntu" gibi adları deneyen internet gürültüsü alarm vermez.
    """
    if olay.basarili or olay.hesap not in hafiza.profiller:
        return None
    yakin = [y for y in hafiza.taramalar if olay.zaman - y.zaman <= PENCERE] + [olay]
    hafiza.taramalar = yakin
    hesaplar = {yanlis.hesap for yanlis in yakin}
    if len(hesaplar) < HESAP_ESIGI:
        return None
    hafiza.taramalar = []  # aynı denemeler ikinci kez bildirilmesin
    return alarm_yaz(
        olay,
        kural="K5 Çok hesaba parola denemesi",
        teknik="T1110.003",
        onem="orta",
        aciklama=f"{len(hesaplar)} farklı hesap kısa sürede denendi: {', '.join(sorted(hesaplar))}",
        kanit=[yanlis.satir for yanlis in yakin],
    )


def k6_supheli_adres_yayiliyor(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K6, ilişki, T1078. Yüksek alarm vermiş bir adres, SUPHE içinde başka bir hesaba geçmiş.

    Denemeyse "orta" ve adres başına bir kez, içeri girmişse "yüksek". Analistin alarmdan sonraki
    ilk sorusunu kendiliğinden cevaplar: aynı adres başka kimi denedi?
    """
    ilk = hafiza.supheliler.get(olay.kaynak)
    if ilk is None or olay.hesap == ilk.hesap or olay.hesap not in hafiza.profiller:
        return None
    if olay.zaman - ilk.zaman > SUPHE or (not olay.basarili and olay.kaynak in hafiza.yayilanlar):
        return None
    hafiza.yayilanlar.add(olay.kaynak)
    ne_oldu = "hesabına girdi" if olay.basarili else "hesabını deniyor"
    return alarm_yaz(
        olay,
        kural="K6 Şüpheli adres yayılıyor",
        teknik="T1078",
        onem="yüksek" if olay.basarili else "orta",
        aciklama=f"{ilk.hesap} hesabında alarm veren adres, {olay.hesap} {ne_oldu}",
        kanit=[ilk.kanit[-1], olay.satir],
    )


def k7_yontem_degisti(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K7, davranış, T1078. Hep ikinci adımla giren hesap, bu kez yalnızca parolayla girmiş.

    K1 ofis ağına bakmaz. Saldırgan çalınmış parolayı ofisten kullanırsa K1 susar, saat de tanıdıksa
    K4 susar. Bu kural adrese değil, hesabın giriş yöntemine baktığı için onu da görür.
    """
    profil = hafiza.profiller.get(olay.hesap)
    if profil is None or not olay.basarili:
        return None
    if olay.yontem != "password" or "password" in profil.yontemler:
        return None
    return alarm_yaz(
        olay,
        kural="K7 Yöntem değişti",
        teknik="T1078",
        onem="yüksek",
        aciklama="hep ikinci adımla giriyordu, bu kez yalnızca parolayla girdi",
    )


KURALLAR = [
    k1_mfasiz_parola,
    k2_yanlislardan_sonra_dogru,
    k3_uyuyan_hesap,
    k4_alisilmadik_giris,
    k5_cok_hesaba_deneme,
    k6_supheli_adres_yayiliyor,
    k7_yontem_degisti,
]
# --baseline verilmezse çalışmazlar
GECMIS_ISTEYEN = {
    k3_uyuyan_hesap,
    k4_alisilmadik_giris,
    k5_cok_hesaba_deneme,
    k6_supheli_adres_yayiliyor,
    k7_yontem_degisti,
}
