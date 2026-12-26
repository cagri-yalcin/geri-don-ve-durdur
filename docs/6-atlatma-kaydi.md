# Atlatma günü kaydı

Eğitmen, atlatma gününü bireysel yapmamı söyledi (akran eşleştirmesi yok). Aşağıdaki test bu gündür: aracı kendim, yönergenin izin verdiği tekniklerle atlatmaya çalıştım, atlatılan noktayı analiz edip yamaladım.

## Atlatma testi (26 Aralık 2026)

Kullanılan teknikler: kaynak IP değiştirme ve yavaşlatma. Hedef değişmedi: `eski-vpn` hesabıyla içeri girmek.

Üretmek için: `python araclar/atlatma_testi.py` → `kayitlar/atlatma-1-yavas.log`, `kayitlar/atlatma-2-rotasyon.log`

| # | Teknik | Kaçan kural | Neden kaçtı | Tuttu / Yama | Tekrar denenince |
|---|---|---|---|---|---|
| 1 | Yavaşlatma: `eski-vpn`'e 5 yanlış parola, 16 dakika arayla | K2 | K2'nin penceresi 10 dakika; 16 dakika arayla gönderilen 5 yanlış hiç aynı pencereye düşmedi | Yama yok. K3 zaten ilk denemede çaldı: uyuyan hesaba tek dokunuş yeter | Saldırı ilk yanlış parolada K3 ile yakalandı, giriş anında K1+K3+K4 |
| 2 | Kaynak IP değiştirme: 5 çalışan hesabı, her biri farklı adresten birer yanlış parola | K5, K6 | İkisi de kaynak adrese bakıyordu; her adres yalnızca tek hesap görüyordu, hiç alarm çıkmadı | K5 adresten bağımsız yapıldı: artık kaynak ne olursa olsun 10 dakikada 4 farklı bilinen hesabın denenmesini sayar | K5 "orta" alarm verdi (4 farklı hesap denendi) |

**Notlar**

- Yavaşlatmayı yamalamadım. Asıl savunma K2 değil K3: uyuyan hesaba yapılan ilk deneme zaten alarm. K2 yalnızca olay kartındaki "ardışık yanlışlar" izini destekliyor. Sayacı atlatmak, hesabın durumunu değiştirmiyor.
- Yama sonrası 20 temiz günde yanlış alarm yine 5, hiçbiri yüksek değil. Yani yama yeni yanlış alarm getirmedi.
- Değişen tek kod: `tespit/kurallar.py` içinde K5. Testi: `tests/test_kurallar.py::test_k5_farkli_adreslerden_gelse_de_yakalar`.

## Sonuç

Yavaşlatma sayan kuralı (K2) atlatabildi ama hesabın durumuna bakan kuralı (K3) atlatamadı; saldırı yine ilk denemede yakalandı. Kaynak IP değiştirme, adrese bakan K5 ve K6'yı atlattı; K5'i adresten bağımsız yaparak kapattım. Yama yeni yanlış alarm getirmedi. Yönergenin dediği gibi, atlatılmak değil, nedenini doğru görüp aracı iyileştirmek önemli.
