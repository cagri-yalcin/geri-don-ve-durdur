<p align="center"><img src="gorseller/banner.png" alt="Geri Dön ve Durdur: go back to 2021 and stop the Colonial Pipeline breach" width="100%"></p>

<p align="center">
  <a href="https://github.com/cagri-yalcin/geri-don-ve-durdur/actions/workflows/kontrol.yml"><img src="https://github.com/cagri-yalcin/geri-don-ve-durdur/actions/workflows/kontrol.yml/badge.svg" alt="CI status"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-18242b" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/dependencies-none-87939a" alt="No dependencies">
  <img src="https://img.shields.io/badge/ATT%26CK-T1078%20%C2%B7%20T1110%20%C2%B7%20T1133-a80f22" alt="MITRE ATT&CK T1078, T1110, T1133">
  <img src="https://img.shields.io/badge/lab-no%20internet%20access-f3b70c" alt="The lab has no internet access">
</p>

<p align="center"><b><a href="#-türkçe-özet">🇹🇷 Türkçe özet</a> · <a href="#quick-start">Quick start</a> · <a href="#the-seven-rules">Rules</a> · <a href="#results">Results</a> · <a href="#the-lab">Lab</a> · <a href="README.tr.md">Türkçe README</a></b></p>

On 29 April 2021 someone logged in to Colonial Pipeline's network with a VPN account that was no longer in use. The password was correct. Nobody asked for a second factor, and nobody noticed. Eight days later there was a ransom note on a screen, and a pipeline carrying almost half of the US East Coast's fuel was shut down.

<p align="center"><img src="gorseller/sekiz-gun.png" alt="Timeline from 29 April to 7 May 2021: login, data theft and ransom note. Colonial noticed on day eight; two rules match the first login" width="100%"></p>

This project rebuilds that login in a closed lab and answers one question: **if I had been there that day, which trace would have told me, and how early?**

<p align="center"><img src="gorseller/demo.gif" alt="The panel during a recorded attack: the first alert arrives on the first wrong password, then the panel turns red when the attacker gets in" width="820"></p>
<p align="center"><sub>A recorded lab attack, played 1.5× faster. The panel says so on screen. <a href="kayitlar/ekran/panel-senaryolar.mp4">Full video, five recorded scenarios</a></sub></p>

## 🇹🇷 Türkçe özet

**Ne?** 2021 Colonial Pipeline saldırısının ilk adımını — kapatılmamış, MFA'sız, atıl bir uzaktan erişim hesabıyla yapılan girişi — kapalı bir Docker lab'da yeniden canlandıran ve yakalayan bir tespit aracı. Unityverse Academy bireysel bitirme projesi, Olay 5.

**Neden davranışa bakıyor?** Saldırganın parolası doğruydu, ikinci adım sorulmadı; parolayı kontrol eden bir araç bu olayı göremezdi. Bu yüzden araç hesabın davranışına bakıyor ve her girişe yedi soru soruyor:

> **K1** MFA'sız parola · **K2** yanlışlardan sonra doğru · **K3** uyuyan hesap · **K4** alışılmadık giriş · **K5** çok hesaba parola denemesi · **K6** şüpheli adres yayılıyor · **K7** yöntem değişti

**Neler var?** Komut satırı aracı (`detector.py`), kapalı lab (Docker, internete çıkışsız), iki işletim sisteminde otomatik testler, 8 senaryolu canlı web paneli, Sigma kuralları ve ATT&CK Navigator katmanı.

**Atlatma günü.** Eğitmen bireysel yapmamı istedi; aracı kendim izin verilen tekniklerle denedim: yavaşlatma K2'yi atlattı ama K3 tuttu; kaynak IP değiştirme K5 ve K6'yı atlattı, bunun üzerine K5'i adresten bağımsız yaptım. Ayrıntı: [`docs/6-atlatma-kaydi.md`](docs/6-atlatma-kaydi.md).

**Diğer dört olay.** Log4Shell, Equifax, Heartbleed ve Mirai için — zafiyetli ortam kurup saldırı çalıştırmadan — savunmacı analiz: [`docs/9-diger-olaylar-analizi.md`](docs/9-diger-olaylar-analizi.md).

**Sonuç.** Saldırı ilk yanlış parolada, saldırgan daha içeri girmeden yakalanıyor; 2021'deki gibi parola ilk seferde doğruysa ilk girişte. Saldırısız 20 günde 5 yanlış alarm, hiçbiri yüksek önemde değil.

Tam Türkçe anlatım: **[README.tr.md](README.tr.md)**.

## Demo

<table>
<tr>
<td width="50%"><img src="gorseller/yayilma.gif" alt="The attacker gets in, then tries employee accounts from the same address; rules K6 and K5 fire"><br><b>The attacker spreads.</b> K6 fires on the first new account, K5 on the fourth.</td>
<td width="50%"><img src="gorseller/sakin-gun.gif" alt="An ordinary day: many logins, one medium alert when an employee connects from a hotel"><br><b>An ordinary day.</b> No attack, one false alert: an employee at a hotel.</td>
</tr>
</table>

<details>
<summary><b>The whole screen after an attack</b></summary>
<p align="center"><img src="gorseller/panel-saldiri.png" alt="Full panel after the hand-typed attack, with the pipeline, the login log and all alerts"></p>
</details>

▶️ **[Watch the full recording](kayitlar/ekran/panel-senaryolar.mp4)**: five scenarios, a little over two minutes.

## Quick start

No Docker needed. Python 3.10 or newer is enough:

```
python panel.py alarmlar.jsonl
```

Open <http://localhost:8000> and press **Hepsini sırayla oynat** (play all). Eight scenarios run through the real detector: five recordings and three modelled on real breaches, with a countdown to every next login.

Prefer the terminal?

```
python detector.py --baseline ornekler/gecmis.log --input ornekler/saldiri_kart.log
```

<p align="center"><img src="gorseller/panel-ana-sayfa.png" alt="The panel's calm start page with the live login strip and the scenario cards" width="820"></p>

## The seven rules

| | Question it asks | Type | ATT&CK | Colonial, 2021 |
|---|---|---|---|---|
| 🔴 **K1** | Was a password alone enough, from outside the office? | signature | T1133 | would fire |
| 🟡 **K2** | Did 5 or more wrong passwords come first, within 10 minutes? | threshold | T1110 | not expected, the password was already right |
| 🔴 **K3** | Has the account been unused for 45 days or more? | behaviour | T1078 | would fire |
| 🟡 **K4** | Is the network or the hour new for this account? | behaviour | T1078 | unknown, never published |
| 🟡 **K5** | Have 4 or more employee accounts been tried within 10 minutes, even from different addresses? | threshold | T1110.003 | not expected |
| 🔴 **K6** | Is an address that raised a high alert now moving to another account? | correlation | T1078 | unknown, never published |
| 🔴 **K7** | Did an account that always used a second step log in with a password alone? | behaviour | T1078 | not expected, the account asked for no second step |

K2 alone, the rule most people write first, could have missed the real breach. That is why the detector also looks at the state of the account. K5 sees what K2 cannot, one guess on each of many accounts, and K6 answers the analyst's first question after an alert: *what else did this address touch?* K7 covers a gap found while reviewing K1: a stolen password used from inside the office.

Every alert is one line of JSON with time, source, rule, ATT&CK ID, severity and the log lines that prove it. Reasons behind each threshold, pseudocode and known limits: [`docs/3-tasarim.md`](docs/3-tasarim.md) (Turkish).

## Results

**Which rule sees what?** Eight scenarios, all in the panel. Tests check every row.

| Scenario | K1 | K2 | K3 | K4 | K5 | K6 | K7 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Colonial, 2021 | 🔴 | | 🔴 | 🔴 | | | |
| Wrong passwords first | 🔴 | 🔴 | 🔴 | 🔴 | | | |
| Typed by hand | 🔴 | 🔴 | 🔴 | 🟡 | | | |
| Attacker spreads | 🔴 | | 🔴 | 🔴 | 🟡 | 🟡 | |
| Microsoft, 2023 (sample data) | 🔴 | | 🔴 | 🟡 | | | |
| Change Healthcare, 2024 (sample data) | 🔴 | | | 🟡 | | | 🔴 |
| Snowflake customers, 2024 (sample data) | 🔴 | | | 🟡 | | 🔴 | 🔴 |
| An ordinary day, no attack | | | | 🟡 | | | |

🔴 high, 🟡 medium. K4 turns high when both the network and the hour are new; the scripted attacks ran at night. The last row is a false alert, and it stays medium.

**How early?**

| Recording | Caught at | First alert | Rules |
|---|---|---|---|
| Wrong passwords first | first wrong password | 18 s **before** the attacker got in | K1 K2 K3 K4 |
| Colonial, 2021: right password at once | first login | same second | K1 K3 K4 |
| Lab, scripted, watched live | first wrong password | 22 s before | K1 K2 K3 K4 |
| Lab, typed by hand, watched live | first wrong password | 119 s before | K1 K2 K3 K4 |
| Lab, scripted: the attacker spreads after getting in | first login | same second | K1 K3 K4, then K6 and K5 |
| 20 days without an attack | | 5 false alerts in 281 logins, none high | K4 |

The seconds depend on how fast someone types. What stays the same: the first alert comes with the first wrong password. Adding K5, K6 and K7 did not add a single false alert. Five recordings are few, and the rules were written for these scenarios, so this is not a real-world detection rate. The 20 quiet days are generated sample data. Full tables: [`docs/5-sonuclar.md`](docs/5-sonuclar.md).

## Colonial was not the only one

Three later breaches started the same way: a password, and no second factor. Their login patterns are replayed as sample data, not real logs.

| Breach | What the sources describe | What fires | What it shows |
|---|---|---|---|
| **Microsoft, 2023** | A few guesses on a few accounts, then a legacy test account without MFA ([Microsoft](https://www.microsoft.com/en-us/security/blog/2024/01/25/midnight-blizzard-guidance-for-responders-on-nation-state-attack/)) | K3, then K1 K3 K4 | The counting rules stay silent. The dormant account gives it away |
| **Change Healthcare, 2024** | Stolen credentials on a remote access portal without MFA ([testimony](https://docs.house.gov/meetings/IF/IF02/20240501/117242/HHRG-118-IF02-Wstate-WittyS-20240501-U5.pdf)) | K1 K4 K7 | With an account in daily use K3 stays silent. This one led to K7 |
| **Snowflake customers, 2024** | Stolen credentials on accounts without MFA, about 165 organisations notified ([Mandiant](https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion)) | K1 K4 K6 K7 | Not one wrong password. K6 links the accounts |

The first six rules already caught all three, and K1 fires in each. Names, addresses, times and counts are invented, and two of these breaches happened in the cloud, not over SSH: [`docs/8-dunyadan-olaylar.md`](docs/8-dunyadan-olaylar.md) (Turkish).

## The assignment's other four incidents

The built tool, lab and panel are all for Colonial — that is the deep work. For the four other incidents in the brief I wrote a **defensive analysis** instead: no vulnerable lab and no exploit, just what happened, the ATT&CK technique, the trace a defender would watch for, and what would have stopped it. Full write-up: [`docs/9-diger-olaylar-analizi.md`](docs/9-diger-olaylar-analizi.md) (Turkish).

| Incident | ATT&CK | What would have stopped it |
|---|---|---|
| Heartbleed, 2014 | T1190 | Patch OpenSSL, rotate keys |
| Mirai, 2016 | T1110 · T1078.001 | Change default passwords, disable telnet |
| Equifax, 2017 | T1190 | Apply and verify the Struts patch |
| Log4Shell, 2021 | T1190 | Patch Log4j, restrict app-server egress |

All five share one first question — *where do we have this?* Colonial is the one I turned into a full tool.

## How it fits together

```mermaid
flowchart TB
  subgraph lab["🐳 Closed lab: three internal networks, no way out"]
    A["Attacker<br/>plain SSH client"] -->|password| S["Remote access server<br/>stands in for the VPN"]
    E["Employees<br/>password + key"] --> S
    S -->|syslog| L["Log server"]
    S -.-> P["pcap"]
  end
  H["Past logs<br/>six months of habits"] --> D
  L --> D["Detector<br/>seven rules"]
  D -->|JSON| W["Web panel"]
  classDef red fill:#a80f22,stroke:#18242b,color:#fff
  classDef yellow fill:#f3b70c,stroke:#18242b,color:#18242b
  classDef grey fill:#e3e7e7,stroke:#87939a,color:#18242b
  class A red
  class D,W yellow
  class E,S,L,P,H grey
```

- An account that raised an alert teaches the detector nothing. Otherwise an attacker would look familiar on the second login.
- Wrong passwords are counted per account, not per address, because the attacker picks the address.
- Account names are written by the attacker, so the panel prints them as plain text and never as HTML.

## How the big products do it

| Idea | In a product | Here |
|---|---|---|
| Failures, then a success | [Elastic's SSH rule](https://www.elastic.co/guide/en/security/8.19/potential-successful-ssh-brute-force-attack.html) ties them together by source address and user, within 15 seconds | K2 ties them by account only, within 10 minutes, so changing the address does not reset the count |
| A login unlike the user's past ones | [Microsoft Entra ID Protection](https://learn.microsoft.com/en-us/entra/id-protection/concept-identity-protection-risks) compares each sign-in with the user's history | K4 does it with two properties: network and hour |
| Sharing coverage | [ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/) layers | [`docs/attack-katmani.json`](docs/attack-katmani.json), open it with "Open Existing Layer" |
| Portable rules | [Sigma](https://sigmahq.io/) | [`sigma/`](sigma): K1, K2 and K5. The others need account history or earlier alerts, which Sigma does not keep |

Those products cover far more than this one. The comparison is about the idea, not the size.

## The lab

Docker is needed only here.

```
cd lab
docker compose up -d --build
docker compose exec calisan bash /istemci/calisanlar.sh     # ordinary logins, no alert expected
docker compose exec saldirgan bash                          # you are the attacker now
```

Five machines on three `internal` networks. None of them has a default route, and CI checks that on every push. There is no exploit and no malware: the attack is a correct password on a forgotten account. Steps: [`docs/2-lab-ve-saldiri-adimlari.md`](docs/2-lab-ve-saldiri-adimlari.md) (Turkish).

Watch it live from the project folder, in two terminals:

```
python detector.py --baseline ornekler/gecmis.log ornekler/temiz.log --input lab/loglar/auth.log --follow --output alarmlar.jsonl
python panel.py alarmlar.jsonl
```

## What is where

| Path | What it holds |
|---|---|
| [`detector.py`](detector.py), [`tespit/`](tespit) | command line, log reader, rules, engine |
| [`panel.py`](panel.py), [`panel/`](panel) | web panel |
| [`tests/`](tests) | tests with attack and clean data, run on Linux and Windows |
| [`kayitlar/`](kayitlar) | raw logs, pcap files, alerts, screenshots and video from the lab |
| [`docs/1-olay-analizi.pdf`](docs/1-olay-analizi.pdf) | incident analysis with sources (Turkish) |
| [`docs/6-atlatma-kaydi.md`](docs/6-atlatma-kaydi.md) | evasion day (self-conducted, as the instructor directed) |
| [`docs/7-final-raporu.pdf`](docs/7-final-raporu.pdf), [`docs/7-sunum.pdf`](docs/7-sunum.pdf) | final report and slides (PDF) |
| [`docs/9-diger-olaylar-analizi.md`](docs/9-diger-olaylar-analizi.md) | defensive analysis of the other four incidents (Turkish) |

```
python -m pip install -r requirements.txt   # pytest only
python -m pytest
```

## Limits

- It sees only lines that reach the log server.
- An attacker already present in the past logs counts as a habit.
- K4 also fires for people who travel or work late, so alone it is only medium.
- K6 follows an address, so an attacker who returns from a new one breaks the link to earlier alerts. K5 counts per account, and the account-state rules still work (see the evasion self-test, [`docs/6-atlatma-kaydi.md`](docs/6-atlatma-kaydi.md)).
- It reads sshd logs with ISO 8601 timestamps. A real VPN needs its own reader.

---

Individual graduation project at Unityverse Academy, by **İbrahim Çağrı Yalçın**. All attack steps were run only inside this lab, against a target built for it.
