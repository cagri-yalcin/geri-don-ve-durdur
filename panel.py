"""Web paneli: aracın yazdığı alarmları tarayıcıda canlı gösterir.

python panel.py alarmlar.jsonl
tarayıcıda http://localhost:8000
"""

from __future__ import annotations

import argparse
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from detector import olaylar
from tespit.motor import Motor

KOK = Path(__file__).resolve().parent
SAYFA = KOK / "panel"
KAYIT = KOK / "kayitlar" / "elle-saldiri.log"
GECMIS = (KOK / "ornekler" / "gecmis.log", KOK / "ornekler" / "temiz.log")


def kaydi_isle() -> list[dict]:
    """Kayıtlı saldırıyı araçtan yeniden geçirir: her giriş satırı ve o satırda çalan alarmlar."""
    motor = Motor(olay for log in GECMIS for olay in olaylar(log))
    return [
        {
            "zaman": olay.zaman.isoformat(),
            "satir": olay.satir,
            "alarmlar": [json.loads(alarm.json()) for alarm in motor.incele(olay)],
        }
        for olay in olaylar(KAYIT)
    ]


class Istek(SimpleHTTPRequestHandler):
    def __init__(self, *gelen, alarmlar: Path, **ayar) -> None:
        self.alarmlar = alarmlar
        super().__init__(*gelen, directory=str(SAYFA), **ayar)

    def do_GET(self) -> None:
        if self.path == "/alarmlar":
            govde = self.alarmlar.read_bytes() if self.alarmlar.is_file() else b""
            self.gonder(govde, "application/x-ndjson")
        elif self.path == "/kayit":
            self.gonder(json.dumps(kaydi_isle(), ensure_ascii=False).encode("utf-8"), "application/json")
        else:
            super().do_GET()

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


def sunucu(alarmlar: Path, kapi: int) -> ThreadingHTTPServer:
    # 127.0.0.1: panel yalnızca bu bilgisayardan açılır, ağdaki başkası göremez
    return ThreadingHTTPServer(("127.0.0.1", kapi), partial(Istek, alarmlar=alarmlar))


def main() -> int:
    ayristirici = argparse.ArgumentParser(prog="panel.py", description="Alarmları tarayıcıda canlı gösterir.")
    ayristirici.add_argument("alarmlar", type=Path, metavar="DOSYA", help="detector.py --output ile yazılan dosya")
    ayristirici.add_argument("--port", type=int, default=8000)
    secenek = ayristirici.parse_args()
    print(f"panel: http://localhost:{secenek.port}  (kapatmak için Ctrl+C)", flush=True)
    try:
        sunucu(secenek.alarmlar, secenek.port).serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
