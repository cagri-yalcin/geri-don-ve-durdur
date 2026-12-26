"""Lab'daki sıradan trafik (calisanlar.sh) saat kaçta çalıştırılırsa çalıştırılsın alarm vermemeli."""

import re
from datetime import datetime
from pathlib import Path

from yardimci import EV, TURKIYE, giris

from araclar.ornek_veri import KISILER
from detector import olaylar
from tespit.motor import Motor

KOK = Path(__file__).resolve().parent.parent
BETIK = (KOK / "lab/istemci/calisanlar.sh").read_text(encoding="utf-8")
MESAI = {
    kisi: (int(ilk), int(son)) for kisi, ilk, son in re.findall(r"^(?:MESAI=\")?(\w+) (\d+) (\d+)\"?$", BETIK, re.M)
}


def test_lab_mesai_saatleri_ornek_gecmisle_ayni():
    assert len(MESAI) == 6
    assert MESAI == {kisi: KISILER[kisi][1:3] for kisi in MESAI}


def test_lab_siradan_trafik_her_saatte_sessiz():
    gecmis = [olay for ad in ("gecmis.log", "temiz.log") for olay in olaylar(KOK / "ornekler" / ad)]
    for saat in range(24):
        motor = Motor(gecmis)
        an = datetime(2026, 12, 27, saat, 30, tzinfo=TURKIYE)
        for kisi, (ilk, son) in MESAI.items():
            if ilk <= saat < son:
                assert not motor.incele(giris(kisi, EV, an)), f"{kisi}, saat {saat}"
