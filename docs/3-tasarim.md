# Araç tasarımı

## 1. Neye bakıyoruz, neden?

| Kaynak | Karar | Gerekçe |
|---|---|---|
| **Kimlik doğrulama logu** | kurallar buradan çalışır | Saldırgan geçerli kullanıcı adı ve parolayla girdi. Ortada zararlı içerik yok; iz, *kimin, nereden, ne zaman ve hangi yöntemle* girdiğinde. |
| Ağ trafiği | kanıt olarak kaydedilir, kural yazılmaz | SSH şifreli. Trafikte yalnızca iki adresin konuştuğu görünür, bunu log zaten söylüyor. |
| Süreçler | kapsam dışı | Süreç izi saldırgan içeri girdikten sonra oluşur. Hedefimiz daha erken adım. |

## 2. Akış

```mermaid
flowchart LR
    A["auth.log<br/>(dosya ya da canlı akış)"] --> B["okuyucu.py<br/>satır → olay"]
    G["gecmis.log<br/>(6 aylık geçmiş)"] --> H[("Hafıza<br/>ağlar, saatler, son giriş,<br/>yanlış denemeler")]
    B --> M["motor.py"]
    H <--> M
    M --> K["kurallar.py<br/>K1 · K2 · K3 · K4"]
    K --> J["alarm.py<br/>JSON alarm"]
```

**Girdi.** `okuyucu.py` yalnızca biten girişleri okur: `Accepted` ve `Failed`. İki adımlı girişin ilk yarısı olan `Partial` satırı atlanır.

**İşleme.** `motor.py` her olayı dört kuraldan geçirir.

**Çıktı.** Her alarm tek satır JSON'dur:

| Yönergedeki alan | JSON | Örnek |
|---|---|---|
| zaman damgası | `zaman` | `2026-12-26T02:40:58.844417+03:00` |
| kaynak | `kaynak` | `203.0.113.66` |
| kural adı | `kural` | `K1 ...` |
| ATT&CK teknik kimliği | `teknik` | `T1133` |
| önem derecesi | `onem` | `orta`, `yüksek` |
| kanıt | `kanit` | ilgili log satırları |
| (ek) hesap ve açıklama | `hesap`, `aciklama` | `eski-vpn` |

## 3. Kurallar

| | Tür | ATT&CK | Aradığı iz | Neden |
|---|---|---|---|---|
| **K1** MFA'sız parola | imza | T1133 | ofis dışından `Accepted password` | Colonial'daki açığın kendisi: tek adımla giriş. Çalışanlarda son adım anahtar olduğu için bu satır onlarda hiç oluşmaz. |
| **K2** yanlışlardan sonra doğru | eşik | T1110 | 10 dakikada en az 5 yanlış, ardından doğru parola | Olay kartındaki iz. Parolasını karıştıran çalışan 5'e pek ulaşmaz. |
| **K3** uyuyan hesap | davranış | T1078 | 45 gündür girilmemiş hesaba giriş **ya da deneme** | Colonial'da kullanılan hesap artık kullanımda değildi. Kimsenin dokunmaması gereken hesapta tek bir yanlış parola bile haberdir. |
| **K4** alışılmadık giriş | davranış | T1078 | hesabın tanımadığı ağ ya da saat | Parola çalınabilir, alışkanlık çalınmaz. |

**Eşiklerin dayanağı**

- **45 gün:** CIS Controls v8, 5.3 numaralı önlem: 45 gün kullanılmayan hesap silinmeli ya da kapatılmalı.
- **5 yanlış, 10 dakika:** Örnek verilerde bir çalışan 10 dakikada en çok 4 kez yanılıyor. Örnek veri uydurma olduğu için bu, başlangıç değeridir; gerçek kurumda kendi loglarından yeniden ölçülmelidir.
- **/24 ağ:** Ev bağlantısında adresin son sayısı sık değişir, ağ daha seyrek değişir.

### Sözde kod

**K1**

```
giriş başarısızsa ya da yöntem "password" değilse  -> alarm yok
adres ofis ağındaysa                              -> alarm yok
değilse                                           -> ALARM (yüksek)
```

**K2**

```
giriş yanlışsa: hesabın yanlışlar listesine ekle   -> alarm yok
giriş doğruysa:
    yakın = listede son 10 dakikaya düşen yanlışlar
    listeyi boşalt
    yakın 5'ten azsa                              -> alarm yok
    değilse                                       -> ALARM (yüksek), kanıt: yanlışlar + bu giriş
```

**K3**

```
hesabın geçmişi yoksa:
    giriş başarısızsa                             -> alarm yok (internet gürültüsü)
    başarılıysa                                   -> ALARM (yüksek)
son girişten beri 45 günden az geçmişse           -> alarm yok
değilse: giriş başarılıysa                        -> ALARM (yüksek)
         yalnızca denemeyse                       -> ALARM (orta)
```

**K4**

```
hesabın geçmişi yoksa ya da giriş başarısızsa     -> alarm yok
nedenler = []
ağ profilde yoksa   nedenler'e "yeni ağ" ekle
saat profilde yoksa nedenler'e "alışılmadık saat" ekle
neden yoksa                                       -> alarm yok
bir neden varsa                                   -> ALARM (orta)
iki neden varsa                                   -> ALARM (yüksek)
```

## 4. Tasarım kararları

1. **Yanlış denemeler hesaba göre sayılır, IP'ye göre değil.** Saldırgan IP'sini değiştirebilir, hedeflediği hesap aynı kalır.
2. **Uyuyan hesapta deneme de alarmdır.** Böylece ilk alarm, saldırgan içeri girmeden çalabilir.
3. **Alarm veren girişten öğrenilmez.** Öğrenilseydi saldırgan ikinci girişinde "tanıdık" olurdu.
4. **Aynı alarm saatte bir kez yazılır.** Anahtarda kural, hesap, kaynak ve önem vardır; önem yükselirse yeni alarm çıkar.
5. **Kullanıcı adına güvenilmez.** Adı saldırgan seçer ve içine sahte bir IP yazabilir; okuyucu satırdaki son `from ... port` bilgisini alır.

## 5. Bilinen sınırlar

- Araç günlüğe yazılanı görür. Log sunucusuna ulaşmayan satırı göremez.
- Geçmişi kirliyse, yani saldırgan geçmiş loglarda zaten varsa, onu "alışkanlık" sayar.
- K4, seyahate çıkan ya da gece çalışan çalışanda da çalar; bu yüzden tek başına "orta" önemdedir.
- Log zaman damgaları yıl ve saat dilimi içermelidir (ISO 8601). Eski `Dec 26 02:40:58` biçimi okunmaz, araç bunu uyarıyla bildirir.

## 6. Sigma karşılıkları

K1 ve K2'nin Sigma hâli [`sigma/`](../sigma) klasöründe. K2 iki aşamalı korelasyondur ve hesap adının logdan ayrıştırılmış olmasını ister. K3 ve K4 hesabın geçmişini tutmayı gerektirir; Sigma tek başına geçmiş tutmadığı için onların karşılığı yazılmadı.
