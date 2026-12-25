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
from .okuyucu import Olay

OFIS_AGI = "10.20.0.0/24"  # K1: buradan parolayla giriş serbest
ESIK = 5  # K2: kaç yanlış parola
PENCERE = timedelta(minutes=10)  # K2: ne kadar süre içinde
UYKU = timedelta(days=45)  # K3: kaç gün kullanılmayan hesap "uyuyor" sayılır


@dataclass
class Profil:
    """Bir hesabın alışkanlıkları."""

    aglar: set[str] = field(default_factory=set)  # {"198.51.100.0/24", ...}
    saatler: set[int] = field(default_factory=set)  # {8, 9, 10, ...}
    son_giris: datetime | None = None


class Hafiza:
    """Aracın bildikleri."""

    def __init__(self) -> None:
        self.profiller: dict[str, Profil] = {}  # hesap adı -> Profil
        self.yanlislar: dict[str, list[Olay]] = defaultdict(list)  # hesap adı -> yanlış denemeler

    def ogren(self, olay: Olay) -> None:
        """Başarılı bir girişi hesabın profiline işler: ağ, saat ve son giriş zamanı."""
        raise NotImplementedError("Hafiza.ogren henüz yazılmadı")


def ornek_root_girisi(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """ÖRNEK, araçta kullanılmıyor. Dört kural da bu kalıpta yazılır."""
    if not olay.basarili:
        return None
    if olay.hesap != "root":
        return None
    return alarm_yaz(
        olay,
        kural="Örnek: root girişi",
        teknik="T1078",
        onem="yüksek",
        aciklama="root hesabıyla doğrudan giriş yapıldı",
    )


def k1_mfasiz_parola(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K1, imza, T1133. Dışarıdan, yalnızca parolayla girilmiş.

    Çalışanların son adımı anahtar olduğu için onlarda "Accepted publickey" yazar.
    "Accepted password" tek adımla girildiğini gösterir: Colonial'daki açığın kendisi.
    """
    raise NotImplementedError("K1 henüz yazılmadı")


def k2_yanlislardan_sonra_dogru(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K2, eşik, T1110. PENCERE içinde en az ESIK yanlış paroladan sonra doğru parola.

    Yanlışlar hesaba göre sayılır, IP'ye göre değil: saldırgan IP değiştirse de hesap aynıdır.
    Kanıtta yanlış denemelerin satırları da bulunur.
    """
    raise NotImplementedError("K2 henüz yazılmadı")


def k3_uyuyan_hesap(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K3, davranış, T1078. En az UYKU süredir girilmemiş hesaba dokunulmuş.

    Giriş başarılıysa önem "yüksek", yanlış denemeyse "orta": saldırgan daha içeri girmeden haber verir.
    Geçmişte hiç görülmemiş bir hesap içeri girerse o da "yüksek"tir; girememişse sıradan internet
    gürültüsüdür, alarm vermez.
    """
    raise NotImplementedError("K3 henüz yazılmadı")


def k4_alisilmadik_giris(olay: Olay, hafiza: Hafiza) -> Alarm | None:
    """K4, davranış, T1078. Hesap tanınmayan bir ağdan ya da alışılmadık bir saatte girmiş.

    Biri tutuyorsa önem "orta", ikisi birden tutuyorsa "yüksek". Geçmişi olmayan hesap K3'ün işidir.
    """
    raise NotImplementedError("K4 henüz yazılmadı")


KURALLAR = [k1_mfasiz_parola, k2_yanlislardan_sonra_dogru, k3_uyuyan_hesap, k4_alisilmadik_giris]
GECMIS_ISTEYEN = {k3_uyuyan_hesap, k4_alisilmadik_giris}  # --baseline verilmezse çalışmazlar
