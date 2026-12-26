![Geri Dön ve Durdur](gorseller/banner.png)

# Geri Dön ve Durdur: Colonial Pipeline, 2021

[English README](README.md)

Unityverse Academy bireysel bitirme projesi · Olay 5 · İbrahim Çağrı Yalçın

29 Nisan 2021'de biri, Colonial Pipeline'ın ağına artık kullanılmayan bir VPN hesabıyla girdi. Parola doğruydu, ikinci bir doğrulama sorulmadı, kimse fark etmedi. Sekiz gün sonra ekranda fidye notu vardı ve ABD'nin doğu kıyısındaki yakıtın neredeyse yarısını taşıyan boru hattı durdu.

Bu depo o girişi kapalı bir lab'da yeniden canlandırır ve şu soruya cevap arayan bir tespit aracı içerir: **ben o gün orada olsaydım saldırıyı hangi adımda, hangi izle, kaçıncı dakikada durdururdum?**

> **Sonuç (v1):** saldırı ilk yanlış parolada, saldırgan içeri girmeden yakalanıyor. 2021'deki gibi parola ilk seferde doğruysa ilk girişte yakalanıyor. Saldırı içermeyen 20 günde 5 yanlış alarm var, hiçbiri yüksek önemde değil. Ayrıntı: [`docs/5-sonuclar.md`](docs/5-sonuclar.md).

![Kayıtlı bir saldırı sırasında panel: ilk yanlış parolada uyarı, girişte kırmızı](gorseller/demo.gif)

## Teslim edilenler

| Yönerge | Dosya |
|---|---|
| 1. Olay analizi ve ATT&CK haritası (Ek A) | [`docs/1-olay-analizi.pdf`](docs/1-olay-analizi.pdf) |
| 2. Lab ortamı ve saldırı adımları | [`lab/docker-compose.yml`](lab/docker-compose.yml), [`docs/2-lab-ve-saldiri-adimlari.md`](docs/2-lab-ve-saldiri-adimlari.md) |
| 3. Tasarım ve mimari diyagram | [`docs/3-tasarim.md`](docs/3-tasarim.md) |
| 4. Tespit aracı ve testler | [`detector.py`](detector.py), [`tespit/`](tespit), [`tests/`](tests) |
| Bonus: web paneli ve Sigma kuralları | [`panel.py`](panel.py), [`panel/`](panel), [`sigma/`](sigma), [ATT&CK katmanı](docs/attack-katmani.json) |
| 5. Sonuç tablosu ve atlatma kayıtları | [`docs/5-sonuclar.md`](docs/5-sonuclar.md), [`docs/6-atlatma-kaydi.md`](docs/6-atlatma-kaydi.md), [`kayitlar/`](kayitlar), [ekran kaydı](kayitlar/ekran/panel-senaryolar.mp4) |
| 6. Final raporu ve sunum | [`docs/7-final-raporu.pdf`](docs/7-final-raporu.pdf), [`docs/7-sunum.pdf`](docs/7-sunum.pdf) |
| Ek: Diğer dört olayın analizi | [`docs/9-diger-olaylar-analizi.md`](docs/9-diger-olaylar-analizi.md) |

## Kurulum

Python 3.10 ya da üstü yeterli, aracın ek kütüphanesi yok. Testler için pytest:

```
python -m pip install -r requirements.txt
```

## Kullanım

```
python detector.py --baseline ornekler/gecmis.log --input ornekler/saldiri_kart.log
```

| Seçenek | Ne yapar |
|---|---|
| `--input LOG` | incelenecek sshd logu |
| `--baseline LOG ...` | geçmiş loglar, eskiden yeniye; hesapların alışkanlıkları buradan öğrenilir. Verilmezse yalnızca K1 ve K2 çalışır |
| `--follow` | dosyanın sonunda durmaz, yeni satırları bekler (canlı izleme) |
| `--output DOSYA` | JSON alarmları dosyaya yazar, ekranda kısa özet gösterir |

Canlı izleme, lab açıkken. Geçmiş, 20 Aralık'a kadar uzansın diye iki log birden verilir:

```
python detector.py --baseline ornekler/gecmis.log ornekler/temiz.log --input lab/loglar/auth.log --follow --output alarmlar.jsonl
```

## Canlı panel (bonus)

Alarmları tarayıcıda, olayın hangi adımında çaldıklarıyla birlikte gösterir. Lab açıkken iki pencerede:

```
python detector.py --baseline ornekler/gecmis.log ornekler/temiz.log --input lab/loglar/auth.log --follow --output alarmlar.jsonl
python panel.py alarmlar.jsonl
```

Sonra tarayıcıda <http://localhost:8000>. Her alarmda ne yapılacağı da yazar, alarmlar JSON olarak indirilebilir.

**Lab olmadan denemek için** yalnızca paneli aç ve "Kayıtlı senaryolar"dan birini seç: sıradan bir gün, olay kartındaki hâli, 2021'deki hâli, yayılan saldırgan ve elle yapılan saldırı. Altında Colonial'a benzeyen üç gerçek olay da var: Microsoft 2023, Change Healthcare 2024 ve Snowflake müşterileri 2024 ([`docs/8-dunyadan-olaylar.md`](docs/8-dunyadan-olaylar.md)). Onlar olaya göre üretilmiş örnek veridir. Log araçtan yeniden geçer, sıradaki girişe geri sayılır. Ekranda kayıt olduğu yazar.

Panel yalnızca aynı bilgisayardan açılır. Hesap adını saldırgan seçtiği için ekrana her şey düz metin olarak basılır; ada yazılan kod çalışmaz.

## Kurallar

| | Tür | ATT&CK | Ne zaman alarm verir |
|---|---|---|---|
| **K1** MFA'sız parola | imza | T1133 | ofis dışından yalnızca parolayla girilirse |
| **K2** yanlışlardan sonra doğru | eşik | T1110 | 10 dakikada en az 5 yanlış paroladan sonra doğru parola gelirse |
| **K3** uyuyan hesap | davranış | T1078 | 45 gündür kullanılmayan hesaba girilir ya da girilmeye çalışılırsa |
| **K4** alışılmadık giriş | davranış | T1078 | hesap tanımadığı bir ağdan ya da saatte girerse |
| **K5** çok hesaba parola denemesi | eşik | T1110.003 | 10 dakikada en az 4 farklı çalışan hesabı, farklı adreslerden de olsa, denenirse |
| **K6** şüpheli adres yayılıyor | ilişki | T1078 | yüksek alarm vermiş adres 24 saat içinde başka hesaba geçerse |
| **K7** yöntem değişti | davranış | T1078 | hep ikinci adımla giren hesap, bu kez yalnızca parolayla girerse |

Gerekçeler, eşiklerin dayanağı ve bilinen sınırlar: [`docs/3-tasarim.md`](docs/3-tasarim.md).

## Testler

```
python -m pytest
```

`ornekler/` klasöründe lab'dan iki saldırı logu, saldırı içermeyen iki log ve dünyadan olaylara göre üretilmiş üç log (`olay_*.log`) vardır. `saldiri_*.log` dosyaları lab'daki gerçek sshd'nin yazdığı satırlardır. `gecmis.log` ve `temiz.log` [`araclar/ornek_veri.py`](araclar/ornek_veri.py) ile üretilmiş uydurma veridir; hiçbir gerçek kişiye ya da kuruma ait bilgi içermez.

## Diğer dört olay (analiz)

Araç, lab ve panel yalnızca Colonial için — derin iş o. Yönergedeki diğer dört olayı (Log4Shell, Equifax, Heartbleed, Mirai) ise zafiyetli ortam kurup saldırı çalıştırmadan, **savunmacının gözünden analiz** ettim: ne oldu, hangi ATT&CK tekniği, hangi iz, ne engellerdi. Hepsi: [`docs/9-diger-olaylar-analizi.md`](docs/9-diger-olaylar-analizi.md). Beş olayda da ilk soru aynı: "bizde nerede var?" — Colonial'ı uçtan uca bir araca dönüştürdüm, diğerlerini analizde bıraktım.

## Güvenlik ve etik

Bütün saldırı adımları yalnızca bu lab'da, internete çıkışı olmayan ağlarda ve kendi kurduğumuz hedefe karşı yapılır. Exploit ya da zararlı yazılım yoktur. Fidye yazılımı aşaması yalnızca raporda anlatılır.
