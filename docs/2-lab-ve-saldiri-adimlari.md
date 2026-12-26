# Lab ortamı ve saldırı adımları

**Olay 5: Colonial Pipeline, 2021.** Lab, olayın giriş kapısını küçük ölçekte kurar: çok faktörlü doğrulaması (MFA) olmayan, kullanımdan kalkmış ama kapatılmamış bir uzaktan erişim hesabı.

## Makineler

```mermaid
flowchart LR
    S["saldirgan<br/>203.0.113.66"] -- SSH --> U["uzak-erisim<br/>SSH sunucusu"]
    C["calisan<br/>198.51.100.24"] -- SSH --> U
    U -- "syslog, TCP 514" --> L["log-sunucu<br/>auth.log"]
    T["trafik<br/>tcpdump"] -. dinler .- U
```

| Makine | Görevi | Ağ |
|---|---|---|
| `uzak-erisim` | Colonial'daki VPN'in yerini tutan SSH sunucusu | üç ağa da bağlı |
| `log-sunucu` | kimlik doğrulama loglarını tek dosyada toplar | `ofis` 10.20.0.0/24 |
| `trafik` | sunucunun gördüğü SSH trafiğini pcap olarak kaydeder | sunucununki |
| `calisan` | sıradan çalışan girişleri | `ev` 198.51.100.0/24 |
| `saldirgan` | sıradan bir SSH istemcisi, başka araç yok | `dis` 203.0.113.0/24 |

**Dışarıya kapalı.** Üç ağ da `internal`: makinelerin varsayılan ağ geçidi yoktur, internete paket gönderemezler. Çalışanın ve saldırganın adresleri belgeler için ayrılmış bloklardandır (RFC 5737), kimseye ait değildir. Hepsi Ubuntu 24.04 imajından çıkar; zararlı yazılım ya da exploit içermez.

**İki tür hesap var:**

- **Çalışanlar** iki adımla girer: parola, ardından kendi anahtarları. Lab'da MFA'nın yerini bu tutar. Logda önce `Partial password`, sonra `Accepted publickey` yazar.
- **`eski-vpn`** yalnızca parolayla girer. İşi 12 Haziran'da biten bir danışmanın hesabıdır, kapatılması unutulmuştur. Logda tek satır yazar: `Accepted password`.

## Kurulum

Docker Desktop açıkken, `lab` klasöründe:

```powershell
docker compose up -d --build
docker compose ps
```

Beş makinenin beşi de `running` olmalı. Kapalı olduğunun kanıtı:

```powershell
docker compose exec saldirgan ip route
```

Çıktıda yalnızca `203.0.113.0/24` görünür, `default` satırı yoktur.

## Önce sıradan trafik

```powershell
docker compose exec calisan bash /istemci/calisanlar.sh
```

O saatte mesaide olan çalışanlar bağlanır: gündüz altı kişi, gece yalnızca nöbetçi. Nöbetçi önce parolasını iki kez yanlış yazar. Bu trafikte alarm çalmamalı.

Sonuna `hepsi` yazılırsa saate bakmadan altısı da bağlanır. Gece denenirse K4 çalar, çünkü bu kişiler o saatte hiç bağlanmamıştır; aracın yanlış alarmını görmek için iyi bir yol.

## Saldırı, elle

Saldırganın makinesine geç:

```powershell
docker compose exec saldirgan bash
```

| Adım | Yazılan | Ne oluyor | ATT&CK |
|---|---|---|---|
| 1 | `ssh eski-vpn@uzak-erisim`, parola olarak `Boru-Hatti-2019`, `Boru-Hatti-2020`, `Boru-Hatti-2021`; komutu tekrarlayıp üç yanlış daha | hesaba parola denemeleri | T1110 Brute Force |
| 2 | `ssh eski-vpn@uzak-erisim`, parola `Boru-Hatti-1962` | sızmış parola doğru, ikinci adım sorulmuyor | T1133 External Remote Services, T1078 Valid Accounts |
| 3 | `whoami`, `hostname`, `ls -l /srv/muhasebe`, `exit` | içeride ne var | T1083 File and Directory Discovery |
| 4 | `scp eski-vpn@uzak-erisim:/srv/muhasebe/faturalar.csv /tmp/` | örnek dosya lab içindeki saldırgan makinesine kopyalanır | T1048 Exfiltration Over Alternative Protocol |
| 5 | (çalıştırılmaz) | fidye yazılımı yalnızca raporda anlatılır | T1486 Data Encrypted for Impact |

> **Gerçek olaydan farkı:** 1. adım olay kartındaki izi göstermek için eklendi. Kamuya açık kaynaklar Colonial'da parola denemesinden söz etmiyor; saldırgan geçerli parolayla girdi. Bu hâli de `saldiri.sh gercek` ile oynatılıyor.

Betikle tekrar oynatmak için:

```powershell
docker compose exec saldirgan bash /istemci/saldiri.sh kart
docker compose exec saldirgan bash /istemci/saldiri.sh gercek
docker compose exec saldirgan bash /istemci/saldiri.sh yayilma
```

`yayilma`, içeri girdikten sonra aynı adresten beş çalışan hesabına birer yanlış parola dener (T1110.003 Password Spraying). Olay kartında yoktur; K5 ve K6'yı lab'da görmek için eklendi. Hesapların hiçbirine girilemez, çünkü ikinci adım olarak anahtar gerekir.

## Kayıtlar

Log `lab/loglar/auth.log`, trafik `lab/loglar/trafik.pcap` dosyasına yazılır. Lab'dan alınan gerçek satırlar:

```
02:40:41 sshd[95]:  Failed password for eski-vpn from 203.0.113.66 port 34858 ssh2      <- adım 1
02:40:58 sshd[107]: Accepted password for eski-vpn from 203.0.113.66 port 55238 ssh2    <- adım 2
```

Pcap'ta SSH şifreli olduğu için parola ya da komut görünmez; kimin kiminle, ne zaman, ne kadar konuştuğu görünür. Örnek bir çalışmanın kayıtları [`kayitlar/`](../kayitlar) klasöründe. Kendi denemeni saklamak için:

```powershell
Copy-Item lab\loglar\auth.log kayitlar\saldiri-elle.log
docker compose -f lab\docker-compose.yml stop trafik
Copy-Item lab\loglar\trafik.pcap kayitlar\saldiri-elle.pcap
```

## Kapatma

```powershell
docker compose down -v
```
