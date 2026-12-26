# Diğer dört olayın analizi

Bu proje **Olay 5: Colonial Pipeline**'ı derinlemesine işliyor: tam bir tespit aracı (`detector.py`), kapalı bir lab, otomatik testler ve canlı panel. Yönergedeki diğer dört olay için ise **savunmacının gözünden bir analiz** hazırladım: zafiyetli ortam kurup saldırı çalıştırmadan, her olayın ne olduğu, hangi izi bıraktığı ve neyin durduracağı. Böylece "ben o gün orada olsaydım, hangi izle yakalardım?" sorusunu beşine de sormuş oluyorum.

> **Kapsam notu.** Aşağıdakiler analizdir, çalışan araç değil. Bu depodaki tespit aracı yalnızca Colonial olayını hedefler. Dört olay için de kaynak, kamuya açık resmî raporlardır; exploit kodu ya da zafiyetli hedef içermez.

---

## Log4Shell · Aralık 2021

**Ne oldu?** Çok yaygın kullanılan Log4j 2 günlükleme kütüphanesi, loglanan metin içindeki JNDI arama ifadelerini çözümlüyordu. Saldırgan, sunucunun loglayacağı sıradan bir alana (örneğin `User-Agent` başlığı) özel bir ifade yerleştirerek uygulamanın uzak bir sunucudan kod yüklemesini sağlayabiliyordu. Dünya genelinde milyonlarca sistem etkilendi.

- **ATT&CK:** T1190 Exploit Public-Facing Application.
- **Savunmacının göreceği iz:** Loglanan alanlarda JNDI arama kalıpları (`${jndi:…}` ve gizlenmiş türevleri); uygulama sunucusundan dışarıya beklenmeyen LDAP/RMI bağlantıları.
- **Nasıl yakalanır?** Gelen isteklerin metninde JNDI arama göstergelerini taramak; uygulama sunucusunun dışarı açtığı LDAP/RMI trafiğine alarm vermek.
- **Ne engellerdi?** Log4j'yi yamalamak ya da `JndiLookup` sınıfını kaldırmak; sunucunun giden bağlantılarını kısıtlamak.
- **Kaynak:** Cyber Safety Review Board, Log4j raporu (Temmuz 2022).

## Equifax · 2017

**Ne oldu?** Yaması çıkmış ama uygulanmamış bir Apache Struts 2 açığı (CVE-2017-5638) üzerinden, `Content-Type` başlığına yerleştirilen bir OGNL ifadesiyle uzaktan kod çalıştırıldı. Saldırganlar aylarca sistemde kaldı; yaklaşık 147 milyon kişinin kişisel verisi sızdırıldı.

- **ATT&CK:** T1190 Exploit Public-Facing Application.
- **Savunmacının göreceği iz:** İstek başlıklarında OGNL ifade göstergeleri (`%{…}` kalıbı); web sunucusu sürecinden başlatılan beklenmeyen komutlar.
- **Nasıl yakalanır?** Başlıklarda OGNL göstergelerini taramak; web servisinden doğan süreç başlatma anormalliklerini izlemek.
- **Ne engellerdi?** Düzenli yama yönetimi ve yamanın gerçekten uygulandığını denetlemek.
- **Kaynak:** ABD Sayıştayı (GAO), Equifax raporu GAO-18-559 (Ağustos 2018).

## Heartbleed · 2014

**Ne oldu?** OpenSSL'in TLS heartbeat uzantısındaki sınır denetimi hatası (CVE-2014-0160), saldırganın sunucu belleğinden parça parça veri (oturum bilgisi, hatta özel anahtar) okumasına izin verdi. Açık sessizdi: iz bırakmadan okunabiliyordu.

- **ATT&CK:** T1190 Exploit Public-Facing Application.
- **Savunmacının göreceği iz:** Bildirilen yük uzunluğu gerçek yükten büyük olan heartbeat istekleri; el sıkışma sonrası olağandışı sıklıkta heartbeat trafiği (ağ kaydında görünür).
- **Nasıl yakalanır?** Biçimsiz ya da aşırı büyük heartbeat isteklerini işaretlemek.
- **Ne engellerdi?** OpenSSL'i hızla yamalamak; sızmış olabilecek anahtar ve sertifikaları yenilemek.
- **Kaynak:** CISA uyarısı TA14-098A (Nisan 2014).

## Mirai · 2016

**Ne oldu?** Varsayılan parolası değiştirilmemiş kamera, modem gibi IoT cihazlarına telnet üzerinden sözlük saldırısıyla girilip dev bir botnet kuruldu. Bu botnet büyük ölçekli DDoS saldırılarında kullanıldı.

- **ATT&CK:** T1110 Brute Force, T1078.001 Default Accounts.
- **Savunmacının göreceği iz:** Kısa sürede çok sayıda telnet giriş denemesi; bilinen varsayılan kullanıcı/parola çiftleri; başarılı girişin ardından gelen dosya indirme komutları.
- **Nasıl yakalanır?** Telnet giriş denemelerine eşik koymak; bilinen varsayılan kimlik listesiyle karşılaştırmak; giriş sonrası indirme komutuna alarm vermek.
- **Ne engellerdi?** Kurulumda varsayılan parolayı değiştirmek; telnet'i tamamen kapatmak.
- **Kaynak:** CISA uyarısı TA16-288A (Ekim 2016).

---

## Beş olayın ortak dersi

| Olay | Kapı neden açıktı? | Ne kapatırdı? |
|---|---|---|
| Heartbleed, 2014 | Çok yaygın bir kütüphanede bellek hatası | Hızlı güncelleme, anahtar yenileme |
| Mirai, 2016 | Değişmemiş varsayılan parola | Kurulumda parolayı değiştirmek |
| Equifax, 2017 | Çıkmış ama uygulanmamış yama | Yamanın yapıldığını denetlemek |
| **Colonial, 2021** | **Kapatılmamış hesap, MFA yok** | **Hesabı kapatmak, MFA — [bu projede yapıldı](../README.tr.md)** |
| Log4Shell, 2021 | Her yere gömülü kütüphanede hata | Nerede kullanıldığını bilmek, hızlı yama |

Üçünde kapıyı açan, çaresi zaten bilinen bir eksikti: değişmemiş parola, uygulanmamış yama, kapatılmamış hesap. İkisinde (Heartbleed, Log4Shell) hata yeniydi ve farkı yamanın hızı belirledi. Beşinde de ilk soru aynı: **"Bizde nerede var?"** Hesaplarının, cihazlarının ve kütüphanelerinin listesini tutmayan bir kurum bu soruyu zamanında cevaplayamaz. Bu yüzden Colonial'ı seçtim ve onu uçtan uca bir araca dönüştürdüm.
