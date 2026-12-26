// Alarm dosyasını saniyede bir okur, yeni alarmları ekler.
// Kanıt satırlarında hesap adı geçer ve onu saldırgan yazar: sayfaya her şey metin olarak konur, HTML olarak değil.

const ADIMLAR = [
  { ad: "Parola denemesi", gecmis: "2021 kaynaklarında geçmiyor" },
  { ad: "İlk giriş", gecmis: "29 Nisan 2021" },
  { ad: "İçeride dolaşma", gecmis: "29 Nisan sonrası" },
  { ad: "Veri çıkışı", gecmis: "6 Mayıs 2021" },
  { ad: "Fidye notu", gecmis: "7 Mayıs 2021", fark: "Colonial burada fark etti" },
];

// Alarm gelince ilk yapılacak iş, kural başına
const YAPILACAK = {
  K1: "Hesabın sahibini ara. O değilse oturumu kes ve hesabı kapat. Bu hesapta ikinci doğrulamayı zorunlu kıl.",
  K2: "Oturumu kes, parolayı değiştir. Aynı adresten başka hesap denenmiş mi bak.",
  K3: "Hesap hâlâ gerekli mi, sahibine sor. Gerekmiyorsa hemen kapat.",
  K4: "Hesabın sahibine sor: seyahatte mi, geç mi çalışıyor? Değilse oturumu kes.",
};
const HIZ = 8; // kayıt kaç kat hızlı oynar

const bul = (id) => document.getElementById(id);
const saat = (alarm) => alarm.zaman.slice(11, 19);
const girildi = (alarm) => /: Accepted /.test(alarm.kanit.at(-1));
const yuksek = (alarm) => alarm.onem === "yüksek";

function yap(etiket, sinif, metin) {
  const oge = document.createElement(etiket);
  if (sinif) oge.className = sinif;
  if (metin) oge.textContent = metin;
  return oge;
}

function sure(saniye) {
  if (saniye < 90) return `${Math.max(1, Math.round(saniye))} saniye`;
  if (saniye < 5400) return `${Math.round(saniye / 60)} dakika`;
  return `${Math.round(saniye / 3600)} saat`;
}

function hattiCiz(alarmlar) {
  const deneme = alarmlar.find((alarm) => !girildi(alarm));
  const giris = alarmlar.find((alarm) => girildi(alarm) && yuksek(alarm)) ?? alarmlar.find(girildi);
  bul("hat").replaceChildren(...ADIMLAR.map((adim, sira) => {
    const alarm = [deneme, giris][sira];
    const li = yap("li", alarm ? (yuksek(alarm) ? "yuksek" : "orta") : "");
    const boru = yap("div", "boru");
    boru.innerHTML = '<svg viewBox="0 0 66 45" aria-hidden="true"><path d="M3 5 63 40V5L3 40z"/></svg>';
    const gecmis = yap("div", "gecmis", adim.gecmis);
    if (adim.fark) gecmis.append(document.createElement("br"), yap("span", "fark", adim.fark));
    li.append(
      yap("div", "canli", alarm ? `${saat(alarm)}${alarm === alarmlar[0] ? " ilk alarm" : ""}` : ""),
      boru, yap("div", "ad", adim.ad), gecmis,
    );
    return li;
  }));
}

const kuralNo = (alarm) => alarm.kural.slice(0, 2);

function durumuYaz(alarmlar) {
  const ilk = alarmlar[0];
  const giris = alarmlar.find((alarm) => girildi(alarm) && yuksek(alarm));
  bul("durum").className = giris ? "yuksek" : "";
  bul("yap").hidden = !ilk;
  if (!ilk) {
    bul("cumle").textContent = "Alarm yok";
    bul("ek").textContent = "Kimlik doğrulama logu izleniyor.";
  } else if (giris) {
    const onceki = alarmlar.find((alarm) => alarm.hesap === giris.hesap);
    const fark = (new Date(giris.zaman) - new Date(onceki.zaman)) / 1000;
    bul("cumle").textContent = `${giris.hesap} hesabına girildi`;
    bul("ek").textContent = fark > 0
      ? `İlk alarm, saldırgan içeri girmeden ${sure(fark)} önce çaldı.`
      : "Alarm, ilk giriş satırıyla aynı anda çaldı.";
    bul("yap").textContent = "Şimdi yap: hesabın sahibini ara, oturumu kes, hesabı kapat.";
  } else if (girildi(ilk)) {
    bul("cumle").textContent = `${ilk.hesap} alışılmadık bir giriş yaptı`;
    bul("ek").textContent = "Orta önemde. Henüz doğrulanmadı.";
    bul("yap").textContent = "Şimdi yap: hesabın sahibine sor, bağlanan o mu?";
  } else {
    bul("cumle").textContent = `Biri ${ilk.hesap} hesabını deniyor`;
    bul("ek").textContent = "Henüz içeri giremedi.";
    bul("yap").textContent = "Şimdi yap: hesap kullanılmıyorsa hemen kapat.";
  }
  document.title = alarmlar.length ? `(${alarmlar.length}) Geri Dön ve Durdur` : "Geri Dön ve Durdur";
}

function satir(alarm) {
  const li = yap("li", yuksek(alarm) ? "yuksek yeni" : "yeni");
  const kutu = yap("details");
  const ozet = yap("summary");
  ozet.append(
    yap("span", "saat", saat(alarm)), yap("span", "onem", alarm.onem),
    yap("span", "kural", alarm.kural), yap("span", "kim", `${alarm.hesap} ← ${alarm.kaynak}`),
  );
  const ic = yap("div", "ic");
  const bag = yap("a", "", `ATT&CK ${alarm.teknik}`);
  bag.href = `https://attack.mitre.org/techniques/${encodeURIComponent(alarm.teknik).replace(".", "/")}/`;
  const aciklama = yap("p", "", `${alarm.aciklama}. `);
  aciklama.append(bag);
  if (YAPILACAK[kuralNo(alarm)]) {
    const is = yap("p", "", YAPILACAK[kuralNo(alarm)]);
    is.prepend(yap("strong", "", "Şimdi yap: "));
    ic.append(aciklama, is);
  } else ic.append(aciklama);
  ic.append(yap("pre", "", alarm.kanit.join("\n")));
  kutu.append(ozet, ic);
  li.append(kutu);
  return li;
}

let gosterilen = 0;
let ekrandaki = [];
let kayitta = false;

function goster(alarmlar) {
  if (alarmlar.length < gosterilen) { // araç yeniden başlatılmış ya da kayda geçilmiş
    bul("alarmlar").replaceChildren();
    gosterilen = 0;
  }
  if (alarmlar.length === gosterilen && bul("hat").children.length && alarmlar.length) return;
  for (const alarm of alarmlar.slice(gosterilen)) bul("alarmlar").prepend(satir(alarm));
  gosterilen = alarmlar.length;
  ekrandaki = [...alarmlar];
  bul("bos").hidden = gosterilen > 0;
  bul("sayilar").hidden = bul("indir").hidden = !gosterilen;
  bul("sayilar").textContent = `${gosterilen} alarm, ${alarmlar.filter(yuksek).length} yüksek, `
    + `${new Set(alarmlar.map(kuralNo)).size} kural çaldı`;
  hattiCiz(alarmlar);
  durumuYaz(alarmlar);
}

async function bak() {
  try {
    const cevap = await fetch("/alarmlar", { cache: "no-store" });
    const metin = await cevap.text();
    if (kayitta) return;
    // Son satır yarım yazılmış olabilir; satır sonu gelene kadar beklenir
    goster(metin.slice(0, metin.lastIndexOf("\n") + 1).split("\n").filter(Boolean).map(JSON.parse));
    bul("baglanti").className = "";
    bul("baglanti").textContent = `İzleniyor, son bakış ${new Date().toLocaleTimeString("tr-TR")}`;
  } catch {
    if (kayitta) return;
    bul("baglanti").className = "kopuk";
    bul("baglanti").textContent = "Panel sunucusuna ulaşılamıyor";
  } finally {
    if (!kayitta) setTimeout(bak, 1000);
  }
}

const bekle = (ms) => new Promise((bitti) => setTimeout(bitti, ms));

function kayitGorunumu(acik) {
  kayitta = acik;
  bul("kayit-notu").hidden = bul("log-bolumu").hidden = !acik;
  bul("oynat").textContent = acik ? "Canlı izlemeye dön" : "Kayıtlı saldırıyı oynat";
  bul("log").textContent = "";
  goster([]);
}

let tur = 0; // eski oynatma, yenisi başlayınca ya da canlıya dönünce durur

async function kaydiOynat() {
  const benim = ++tur;
  kayitGorunumu(true);
  bul("baglanti").className = "";
  bul("baglanti").textContent = "Kayıt yükleniyor";
  try {
    const kayit = await (await fetch("/kayit", { cache: "no-store" })).json();
    const alarmlar = [];
    const ilkAn = new Date(kayit[0].zaman).getTime();
    const basladi = performance.now();
    const kayitSaati = () => ilkAn + (performance.now() - basladi) * HIZ;
    for (const adim of kayit) {
      // Satır sırası gelene kadar saat akar; kayıttaki bir saniye ekranda 1/8 saniye sürer
      while (kayitSaati() < new Date(adim.zaman).getTime()) {
        bul("baglanti").textContent = `Kayıt, saat ${new Date(kayitSaati()).toLocaleTimeString("tr-TR", { timeZone: "Europe/Istanbul" })}`;
        await bekle(Math.min(1000 / HIZ, (new Date(adim.zaman).getTime() - kayitSaati()) / HIZ));
        if (benim !== tur) return;
      }
      const log = bul("log");
      log.textContent += `${adim.satir}\n`;
      log.scrollTop = log.scrollHeight;
      bul("baglanti").textContent = `Kayıt, saat ${saat(adim)}`;
      if (adim.alarmlar.length) {
        alarmlar.push(...adim.alarmlar);
        goster(alarmlar);
      }
    }
    bul("baglanti").textContent = "Kayıt bitti";
  } catch {
    if (benim !== tur) return;
    bul("baglanti").className = "kopuk";
    bul("baglanti").textContent = "Kayıt açılamadı";
  }
}

bul("oynat").addEventListener("click", () => {
  if (!kayitta) return kaydiOynat();
  tur += 1;
  kayitGorunumu(false);
  bak();
});

bul("indir").addEventListener("click", () => {
  const bag = yap("a");
  bag.href = URL.createObjectURL(new Blob([JSON.stringify(ekrandaki, null, 2)], { type: "application/json" }));
  bag.download = kayitta ? "alarmlar-kayit.json" : "alarmlar.json";
  bag.click();
  URL.revokeObjectURL(bag.href);
});

bak();
