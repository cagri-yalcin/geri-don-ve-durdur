// Alarm dosyasını saniyede bir okur, yeni alarmları ekler.
// Kanıt satırlarında hesap adı geçer ve onu saldırgan yazar: sayfaya her şey metin olarak konur, HTML olarak değil.

const ADIMLAR = [
  { ad: "Parola denemesi", gecmis: "2021 kaynaklarında geçmiyor" },
  { ad: "İlk giriş", gecmis: "29 Nisan 2021" },
  { ad: "İçeride dolaşma", gecmis: "29 Nisan sonrası" },
  { ad: "Veri çıkışı", gecmis: "6 Mayıs 2021" },
  { ad: "Fidye notu", gecmis: "7 Mayıs 2021", fark: "Colonial burada fark etti" },
];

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

function durumuYaz(alarmlar) {
  const ilk = alarmlar[0];
  const giris = alarmlar.find((alarm) => girildi(alarm) && yuksek(alarm));
  bul("durum").className = giris ? "yuksek" : "";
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
  } else if (girildi(ilk)) {
    bul("cumle").textContent = `${ilk.hesap} alışılmadık bir giriş yaptı`;
    bul("ek").textContent = "Orta önemde. Kendisine sorulup doğrulanmalı.";
  } else {
    bul("cumle").textContent = `Biri ${ilk.hesap} hesabını deniyor`;
    bul("ek").textContent = "Henüz içeri giremedi.";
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
  ic.append(aciklama, yap("pre", "", alarm.kanit.join("\n")));
  kutu.append(ozet, ic);
  li.append(kutu);
  return li;
}

let gosterilen = 0;

async function bak() {
  try {
    const cevap = await fetch("/alarmlar", { cache: "no-store" });
    const metin = await cevap.text();
    // Son satır yarım yazılmış olabilir; satır sonu gelene kadar beklenir
    const alarmlar = metin.slice(0, metin.lastIndexOf("\n") + 1).split("\n").filter(Boolean).map(JSON.parse);
    if (alarmlar.length < gosterilen) { // araç yeniden başlatılmış
      bul("alarmlar").replaceChildren();
      gosterilen = 0;
    }
    if (alarmlar.length !== gosterilen || !bul("hat").children.length) {
      for (const alarm of alarmlar.slice(gosterilen)) bul("alarmlar").prepend(satir(alarm));
      gosterilen = alarmlar.length;
      bul("bos").hidden = gosterilen > 0;
      hattiCiz(alarmlar);
      durumuYaz(alarmlar);
    }
    bul("baglanti").className = "";
    bul("baglanti").textContent = `İzleniyor, son bakış ${new Date().toLocaleTimeString("tr-TR")}`;
  } catch {
    bul("baglanti").className = "kopuk";
    bul("baglanti").textContent = "Panel sunucusuna ulaşılamıyor";
  }
  setTimeout(bak, 1000);
}

bak();
