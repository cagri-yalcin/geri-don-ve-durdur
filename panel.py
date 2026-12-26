"""Web paneli: girişleri ve aracın alarmlarını tarayıcıda canlı gösterir, kayıtlı senaryoları oynatır.

python panel.py alarmlar.jsonl
tarayıcıda http://localhost:8000
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from detector import olaylar
from tespit.motor import Motor
from tespit.okuyucu import Olay, oku

KOK = Path(__file__).resolve().parent
SAYFA = KOK / "panel"
CANLI_LOG = KOK / "lab" / "loglar" / "auth.log"
GECMIS = (KOK / "ornekler" / "gecmis.log", KOK / "ornekler" / "temiz.log")
SON_PARCA = 256 * 1024  # canlı logun yalnızca sonu okunur

# ad: (dosya, yalnızca bu gün). Sayfadaki sıra ve açıklamalar panel.js içinde.
SENARYOLAR = {
    "siradan-gun": (KOK / "ornekler" / "temiz.log", date(2026, 12, 8)),
    "olay-karti": (KOK / "ornekler" / "saldiri_kart.log", None),
    "colonial-2021": (KOK / "ornekler" / "saldiri_gercek.log", None),
    "yayilma": (KOK / "kayitlar" / "yayilma.log", None),
    "elle": (KOK / "kayitlar" / "elle-saldiri.log", None),
    "change-2024": (KOK / "ornekler" / "olay_change_2024.log", None),
    "microsoft-2023": (KOK / "ornekler" / "olay_microsoft_2023.log", None),
    "snowflake-2024": (KOK / "ornekler" / "olay_snowflake_2024.log", None),
}


def giris(olay: Olay) -> dict:
    return {
        "zaman": olay.zaman.isoformat(),
        "hesap": olay.hesap,
        "kaynak": olay.kaynak,
        "basarili": olay.basarili,
        "satir": olay.satir,
    }


def senaryo(ad: str) -> list[dict]:
    """Kaydı araçtan yeniden geçirir: her giriş ve o girişte çalan alarmlar."""
    dosya, gun = SENARYOLAR[ad]
    kayit = [olay for olay in olaylar(dosya) if gun is None or olay.zaman.date() == gun]
    # Araç yalnızca kayıttan önceki günleri bilir
    motor = Motor(olay for log in GECMIS for olay in olaylar(log) if olay.zaman < kayit[0].zaman)
    return [giris(olay) | {"alarmlar": [json.loads(a.json()) for a in motor.incele(olay)]} for olay in kayit]


def canli_girisler(log: Path) -> list[dict]:
    if not log.is_file():
        return []
    with log.open("rb") as dosya:
        boy = dosya.seek(0, 2)
        dosya.seek(max(0, boy - SON_PARCA))
        satirlar = dosya.read().decode("utf-8", errors="replace").split("\n")[:-1]  # son satır yarım olabilir
    if boy > SON_PARCA:
        satirlar = satirlar[1:]
    return [giris(olay) for satir in satirlar if (olay := oku(satir.rstrip("\r")))][-300:]


class Istek(SimpleHTTPRequestHandler):
    def __init__(self, *gelen, alarmlar: Path, log: Path, **ayar) -> None:
        self.alarmlar, self.log = alarmlar, log
        super().__init__(*gelen, directory=str(SAYFA), **ayar)

    def do_GET(self) -> None:
        ad = self.path.removeprefix("/senaryo/")
        if self.path == "/alarmlar":
            self.gonder(self.alarmlar.read_bytes() if self.alarmlar.is_file() else b"", "application/x-ndjson")
        elif self.path == "/girisler":
            self.json_gonder(canli_girisler(self.log))
        elif ad != self.path and ad in SENARYOLAR:
            self.json_gonder(senaryo(ad))
        else:
            super().do_GET()

    def json_gonder(self, veri: list[dict]) -> None:
        self.gonder(json.dumps(veri, ensure_ascii=False).encode("utf-8"), "application/json")

    def gonder(self, govde: bytes, tur: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", f"{tur}; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")  # tarayıcı eski sayfayı göstermesin
        super().end_headers()

    def log_message(self, *_) -> None:
        pass  # sayfa saniyede bir soruyor, ekran dolmasın


def sunucu(alarmlar: Path, kapi: int, log: Path = CANLI_LOG) -> ThreadingHTTPServer:
    # 127.0.0.1: panel yalnızca bu bilgisayardan açılır, ağdaki başkası göremez
    return ThreadingHTTPServer(("127.0.0.1", kapi), partial(Istek, alarmlar=alarmlar, log=log))


def main() -> int:
    ayristirici = argparse.ArgumentParser(prog="panel.py", description="Girişleri ve alarmları tarayıcıda gösterir.")
    ayristirici.add_argument("alarmlar", type=Path, metavar="DOSYA", help="detector.py --output ile yazılan dosya")
    ayristirici.add_argument("--log", type=Path, default=CANLI_LOG, help="canlı giriş logu (varsayılan: lab'ınki)")
    ayristirici.add_argument("--port", type=int, default=8000)
    secenek = ayristirici.parse_args()
    print(f"panel: http://localhost:{secenek.port}  (kapatmak için Ctrl+C)", flush=True)
    try:
        sunucu(secenek.alarmlar, secenek.port, secenek.log).serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
