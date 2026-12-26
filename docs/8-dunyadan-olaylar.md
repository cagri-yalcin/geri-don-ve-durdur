# Dünyadan benzer olaylar

Colonial tek örnek değil. Aşağıdaki üç olayda da saldırgan bir açığı zorlamadı, **MFA istemeyen bir hesaba parolayla girdi**. Araç bu giriş biçimlerinde ne yapardı?

| Olay | Kaynakta yazan | Örnek veride çalan kurallar | Ne gösteriyor? |
|---|---|---|---|
| Microsoft, 2023 | Az sayıda hesapta, az sayıda parola denemesi. Sonra MFA'sız eski bir test hesabına giriş [1] | K3 ilk denemede, girişte K1, K3, K4 | Sayan kurallar (K2, K5) burada susuyor. Uyuyan hesaba bakan K3 yetişiyor |
| Change Healthcare, 2024 | Çalınmış parolayla, MFA'sız uzaktan erişim portalına giriş [2] | K1, K4, K7 | Hesap kullanımda sayılırsa K3 susuyor. K7, hesabın ikinci adımı hep kullandığını hatırlıyor |
| Snowflake müşterileri, 2024 | MFA'sız hesaplara çalınmış parolalarla giriş. Yaklaşık 165 kuruma haber verildi [3] | K1, K4, K6, K7 | Hiç yanlış parola yok. K6 aynı adresin ikinci hesabını bağlıyor |

**Üçünde de K1 çalıyor.** Ortak ders de bu: MFA'sız uzaktan giriş tek başına alarm sebebi olmalı, daha iyisi hiç mümkün olmamalı.

## Bu veri ne değildir?

- Gerçek log değildir. Kaynaklardan yalnızca girişin biçimi alındı; hesap adları, adresler, saatler ve deneme sayıları uydurmadır.
- Microsoft ve Snowflake olayları bulutta geçti, SSH'de değil. Aracın o kurumlarda çalışması için okuyucunun oradaki giriş kayıtlarına uyarlanması gerekirdi.
- Change Healthcare'de hesabın kullanımda olup olmadığı kaynaklarda yazmıyor. Örnekte kullanımda sayıldı, çünkü araç için zor olan bu.
- Snowflake saldırganı kurumlara ayrı ayrı girdi. Örnekte tek kurumun üç hesabı var.
- Üç olay da ilk altı kuralla yakalandı. Change Healthcare örneği yüksek alarmın yalnızca K1'e kaldığını gösterince K7 eklendi. Bu yüzden bu tablo bağımsız bir sınama değildir, yakalama oranı vermez.

Yeniden üretmek için: `python araclar/gercek_olaylar.py`. Panelde "Dünyadan benzer olaylar" başlığının altında oynuyorlar.

## Kaynaklar

1. Microsoft, [Midnight Blizzard: Guidance for responders on nation-state attack](https://www.microsoft.com/en-us/security/blog/2024/01/25/midnight-blizzard-guidance-for-responders-on-nation-state-attack/), 25 Ocak 2024
2. Andrew Witty (UnitedHealth Group), [Temsilciler Meclisi yazılı ifadesi](https://docs.house.gov/meetings/IF/IF02/20240501/117242/HHRG-118-IF02-Wstate-WittyS-20240501-U5.pdf), 1 Mayıs 2024
3. Mandiant, [UNC5537 Targets Snowflake Customer Instances for Data Theft and Extortion](https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion), 10 Haziran 2024
