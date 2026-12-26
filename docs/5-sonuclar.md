# Tespit sonuçları (v1)

Bu tablolar `python araclar/olc.py ornekler/saldiri_kart.log ornekler/saldiri_gercek.log kayitlar/lab-saldiri.log kayitlar/elle-saldiri.log kayitlar/yayilma.log` komutunun çıktısıdır.

## Saldırı kayıtları

| Kayıt | Yakalandığı adım | İlk izden sonra | Saldırganın girişine göre | Çalan kurallar |
|---|---|---|---|---|
| saldiri_kart.log | 1. yanlış parolalar | 0 sn | 18 sn önce | K1, K2, K3, K4 |
| saldiri_gercek.log | 2. ilk giriş | 0 sn | 0 sn sonra | K1, K3, K4 |
| lab-saldiri.log | 1. yanlış parolalar | 0 sn | 22 sn önce | K1, K2, K3, K4 |
| elle-saldiri.log | 1. yanlış parolalar | 0 sn | 119 sn önce | K1, K2, K3, K4 |
| yayilma.log | 2. ilk giriş | 0 sn | 0 sn sonra | K1, K3, K4, K5, K6 |

## Saldırı olmayan günler

20 gün, 281 başarılı giriş, **5 yanlış alarm** (100 girişte 1.8), bunlardan yüksek önemli olan: 0

| Zaman | Hesap | Kural | Önem | Neden |
|---|---|---|---|---|
| 08.12 12:32 | mehmet | K4 | orta | yeni ağ |
| 09.12 14:15 | mehmet | K4 | orta | yeni ağ |
| 10.12 09:03 | mehmet | K4 | orta | yeni ağ |
| 11.12 23:47 | zeynep | K4 | orta | alışılmadık saat |
| 16.12 06:03 | fatma | K4 | orta | alışılmadık saat |

## Ne anlama geliyor?

- **Kaçırılan saldırı yok:** kayıttaki beş saldırının beşi de yakalandı. Beş kayıt az sayıdadır ve kuralların yazıldığı senaryolardır; bu, gerçek hayattaki kaçırma oranı değildir.
- **`elle-saldiri.log`** saldırının 26 Aralık 2026'da klavyeden, elle yapılan tekrarıdır. Beş yanlış parola iki dakikada denendi; ilk alarm, girişten 119 saniye önce çaldı.
- **`yayilma.log`** K5 ve K6'nın kaydıdır: saldırgan girdikten 2 saniye sonra başka hesaba geçince K6, dördüncü hesapta K5 çalıyor.
- **K5, K6 ve K7 eklenince yanlış alarm artmadı:** saldırısız 20 günde sayı yine 5.
- **K7 bu beş kayıtta susuyor**, çünkü `eski-vpn` hep yalnızca parolayla girerdi. Ofisten çalınmış parolayla giriş testinde ise çalan tek kural o.
- **Yanlış alarmların beşi de K4'ten:** otelden bağlanan bir çalışan, gece geç ve sabah erken bağlanan iki çalışan. Hepsi "orta" önemdedir.
- **Saldırısız günler üretilmiş örnek veridir.** Gerçek kurumda oran yeniden ölçülmelidir.
- **Saldırganın girişine göre geçen süre**, denemelerin ne hızda yapıldığına bağlıdır. Sabit kalan sonuç, ilk alarmın ilk yanlış parolada çalmasıdır.
