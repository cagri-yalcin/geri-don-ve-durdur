# Kayıtlar

Lab'ın 26 Aralık 2026 tarihli üç çalışmasının ham kayıtları.

**Elle yapılan saldırı.** Önce sıradan trafik, sonra klavyeden girilen beş yanlış parola ve doğru parola. Araç Windows'ta canlı izledi.

| Dosya | İçerik |
|---|---|
| `elle-saldiri.log` | log sunucusunun topladığı kimlik doğrulama logu |
| `elle-saldiri.pcap` | sunucunun gördüğü SSH trafiği |
| `elle-alarmlar.jsonl` | aracın bu çalışmada canlı ürettiği alarmlar |
| `ekran/4-elle-saldirgan-girdi.png` | panelin o andaki görüntüsü, üst şeridi kırpıldı |

**Betikle oynatılan saldırı.** Aynı adımlar, altı yanlış parolayla.

| Dosya | İçerik |
|---|---|
| `lab-saldiri.log`, `lab-saldiri.pcap`, `lab-alarmlar.jsonl` | yukarıdaki üç kaydın betikli hâli |
| `ag-kapali.txt` | saldırgan makinesinin yönlendirme tablosu: `default` satırı yok |
| `ekran/` 1-3 | bu çalışma sırasında panelin görüntüleri |

**Yayılma.** Saldırgan doğru parolayla girer, sonra aynı adresten beş çalışan hesabını birer kez dener: `yayilma.log`, `yayilma.pcap`.

**Atlatma öz testi.** `atlatma-1-yavas.log` (yavaşlatma) ve `atlatma-2-rotasyon.log` (kaynak IP değiştirme). Ayrıntı: [`docs/6-atlatma-kaydi.md`](../docs/6-atlatma-kaydi.md).

**Ekran kaydı.** `ekran/panel-senaryolar.mp4`: panelde beş kayıtlı senaryonun arka arkaya oynaması, iki dakikadan biraz uzun.

`ornekler/` klasöründeki `saldiri_kart.log` ve `saldiri_gercek.log` da aynı lab'da betikle üretildi; testler onları kullanır.
