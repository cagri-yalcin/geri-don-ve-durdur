// Girişleri ve alarmları saniyede bir okur; kayıtlı senaryoları da aynı ekranda oynatır.
// Hesap adını saldırgan yazar: sayfaya her şey metin olarak konur, HTML olarak değil.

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
  K5: "Adresi güvenlik duvarında engelle. Denenen hesapların parolalarını kontrol et.",
  K6: "Adresi hemen engelle. Bu adresten açılmış bütün oturumları kes, dokunduğu hesapları incele.",
  K7: "Oturumu kes, parolayı değiştir. İkinci adımın neden atlanabildiğini bul ve kapat.",
};

const SENARYOLAR = [
  { ad: "siradan-gun", baslik: "Sıradan bir gün", ne: "Saldırı yok. Bir çalışan otelden bağlanıyor, araç yanlış alarm veriyor.", tur: "Üretilmiş örnek veri.", sure: 24 },
  { ad: "olay-karti", baslik: "Önce yanlış parolalar", ne: "Olay kartındaki hâli: saldırgan parolaları deniyor, sonra doğrusunu buluyor.", tur: "Lab kaydı, betikle.", sure: 18 },
  { ad: "colonial-2021", baslik: "Colonial, 2021", ne: "Parola ilk seferde doğru. Yanlış deneme arayan bir araç bunu kaçırırdı.", tur: "Lab kaydı, betikle.", sure: 8 },
  { ad: "yayilma", baslik: "Saldırgan yayılıyor", ne: "İçeri girdikten sonra aynı adresten çalışan hesaplarını deniyor.", tur: "Lab kaydı, betikle.", sure: 15 },
  { ad: "elle", baslik: "Elle yapılan saldırı", ne: "Parolalar klavyeden girildi, 26 Aralık 2026.", tur: "Lab kaydı.", sure: 31 },
];
// Yalnızca girişin biçimi kaynaklardan; adlar, adresler ve saatler uydurma (docs/8-dunyadan-olaylar.md)
const DUNYADAN = [
  { ad: "microsoft-2023", baslik: "Microsoft, 2023", ne: "Birkaç hesapta tek tük deneme, sonra MFA'sız eski bir test hesabına giriş.", tur: "Olaya göre üretilmiş örnek veri.", sure: 18 },
  { ad: "change-2024", baslik: "Change Healthcare, 2024", ne: "Çalınmış parola, MFA'sız uzaktan erişim. Hesap bu kez uyumuyor, kullanımda.", tur: "Olaya göre üretilmiş örnek veri.", sure: 14 },
  { ad: "snowflake-2024", baslik: "Snowflake müşterileri, 2024", ne: "Çalınmış parolalarla birçok hesaba, her birine ilk seferde giriş.", tur: "Olaya göre üretilmiş örnek veri.", sure: 14 },
];
const YENI = 10 * 60 * 1000; // bundan eski alarm, sayfa açıldığında geçmiş olay sayılır
const PENCERE = 10 * 60 * 1000; // canlı akışta görünen süre

const bul = (id) => document.getElementById(id);
const an = (kayit) => new Date(kayit.zaman).getTime();
const saatYaz = (ms) => new Date(ms).toLocaleTimeString("tr-TR", { timeZone: "Europe/Istanbul" });
const saat = (kayit) => saatYaz(an(kayit));
const girildi = (alarm) => /: Accepted /.test(alarm.kanit.at(-1));
const yuksek = (alarm) => alarm.onem === "yüksek";
const kuralNo = (alarm) => alarm.kural.slice(0, 2);
const bekle = (ms) => new Promise((bitti) => setTimeout(bitti, ms));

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
  const giris = alarmlar.find((alarm) => girildi(alarm) && yuksek(alarm)) ?? alarmlar.find(girildi);
  const deneme = alarmlar.find((alarm) => !girildi(alarm) && (!giris || an(alarm) < an(giris)));
  const yayilma = alarmlar.find((alarm) => kuralNo(alarm) === "K6");
  bul("hat").replaceChildren(...ADIMLAR.map((adim, sira) => {
    const alarm = [deneme, giris, yayilma][sira];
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

function durumuYaz(alarmlar, bos) {
  const ilk = alarmlar[0];
  const giris = alarmlar.find((alarm) => girildi(alarm) && yuksek(alarm));
  bul("durum").className = giris ? "yuksek" : "";
  bul("yap").hidden = !ilk;
  if (!ilk) {
    bul("cumle").textContent = "Alarm yok";
    bul("ek").textContent = bos;
  } else if (giris) {
    const fark = (an(giris) - an(alarmlar.find((alarm) => alarm.hesap === giris.hesap))) / 1000;
    bul("cumle").textContent = `${giris.hesap} hesabına girildi`;
    bul("ek").textContent = fark > 0
      ? `İlk alarm, saldırgan içeri girmeden ${sure(fark)} önce çaldı.`
      : "Alarm, ilk giriş satırıyla aynı anda çaldı.";
    bul("yap").textContent = "Şimdi yap: hesabın sahibini ara, oturumu kes, hesabı kapat.";
    if (alarmlar.some((alarm) => kuralNo(alarm) === "K6")) {
      bul("ek").textContent += " Saldırgan şimdi başka hesaplara geçiyor.";
      bul("yap").textContent = "Şimdi yap: adresi engelle, oturumları kes, dokunduğu hesapları incele.";
    }
  } else if (girildi(ilk)) {
    bul("cumle").textContent = `${ilk.hesap} alışılmadık bir giriş yaptı`;
    bul("ek").textContent = "Orta önemde. Henüz doğrulanmadı.";
    bul("yap").textContent = "Şimdi yap: hesabın sahibine sor, bağlanan o mu?";
  } else if (kuralNo(ilk) === "K5") {
    bul("cumle").textContent = "Biri çalışan hesaplarını tek tek deniyor";
    bul("ek").textContent = "Henüz içeri giremedi.";
    bul("yap").textContent = "Şimdi yap: adresi güvenlik duvarında engelle.";
  } else {
    bul("cumle").textContent = `Biri ${ilk.hesap} hesabını deniyor`;
    bul("ek").textContent = "Henüz içeri giremedi.";
    bul("yap").textContent = "Şimdi yap: hesap kullanılmıyorsa hemen kapat.";
  }
  document.title = ilk ? `(${alarmlar.length}) Geri Dön ve Durdur` : "Geri Dön ve Durdur";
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

// ---------------------------------------------------------------- ekran

let ekrandaki = []; // listede duran alarmlar
let cizilen = "";

function alarmlariGoster(alarmlar, bos) {
  const imza = `${bos}|${alarmlar.length}|${alarmlar[0]?.zaman}`;
  if (imza === cizilen) return;
  cizilen = imza;
  if (alarmlar.length < ekrandaki.length || alarmlar[0]?.zaman !== ekrandaki[0]?.zaman) {
    bul("alarmlar").replaceChildren();
    ekrandaki = [];
  }
  for (const alarm of alarmlar.slice(ekrandaki.length)) bul("alarmlar").prepend(satir(alarm));
  ekrandaki = [...alarmlar];
  bul("alarm-bolumu").hidden = !alarmlar.length;
  bul("sayilar").textContent = `${alarmlar.length} alarm, ${alarmlar.filter(yuksek).length} yüksek, `
    + `${new Set(alarmlar.map(kuralNo)).size} kural çaldı`;
  hattiCiz(alarmlar);
  durumuYaz(alarmlar, bos);
}

let girisImzasi = "";

function girisleriGoster(girisler, alarmlar, bas, son) {
  // Bir giriş bir çizgi: uzun gri girdi, kısa gri yanlış parola, renkli alarm
  const onem = new Map();
  for (const alarm of alarmlar) if (yuksek(alarm) || !onem.has(alarm.zaman)) onem.set(alarm.zaman, yuksek(alarm) ? "yuksek" : "orta");
  const sinif = (giris) => `${giris.basarili ? "girdi" : "yanlis"} ${onem.get(giris.zaman) ?? ""}`;
  bul("akis").replaceChildren(...girisler.filter((giris) => an(giris) >= bas && an(giris) <= son).map((giris) => {
    const cizgi = yap("i", sinif(giris));
    cizgi.style.left = `${((an(giris) - bas) / (son - bas || 1)) * 100}%`;
    return cizgi;
  }));
  bul("eksen-bas").textContent = saatYaz(bas);
  bul("eksen-son").textContent = saatYaz(son);
  const imza = `${girisler.length}|${girisler.at(-1)?.zaman}|${alarmlar.length}`;
  if (imza === girisImzasi) return;
  girisImzasi = imza;
  const yanlis = girisler.filter((giris) => !giris.basarili).length;
  bul("giris-sayilari").textContent = girisler.length ? `${girisler.length - yanlis} başarılı, ${yanlis} yanlış parola` : "";
  bul("giris-bos").hidden = girisler.length > 0;
  bul("girisler").hidden = !girisler.length;
  bul("girisler").replaceChildren(...girisler.slice(-6).reverse().map((giris) => {
    const li = yap("li", sinif(giris));
    li.append(
      yap("span", "saat", saat(giris)), yap("span", "sonuc", giris.basarili ? "girdi" : "yanlış parola"),
      yap("span", "kim", `${giris.hesap} ← ${giris.kaynak}`),
    );
    return li;
  }));
}

function sayacYaz(ad, saniye) {
  bul("sayac").hidden = !ad;
  bul("sayac-ad").textContent = ad ?? "";
  bul("sayac-sn").textContent = ad ? `${Math.max(1, Math.ceil(saniye))}` : "";
}

// ---------------------------------------------------------------- canlı izleme

let tur = 0; // her görünüm değişiminde artar; eski döngü kendini durdurur
const acilis = Date.now();

async function canli() {
  const benim = ++tur;
  bul("kayit-notu").hidden = bul("don").hidden = true;
  bul("senaryolar").hidden = false;
  sayacYaz(null);
  while (benim === tur) {
    try {
      const [metin, girisler] = await Promise.all([
        fetch("/alarmlar").then((cevap) => cevap.text()),
        fetch("/girisler").then((cevap) => cevap.json()),
      ]);
      if (benim !== tur) return;
      // Son satır yarım yazılmış olabilir; satır sonu gelene kadar beklenir
      const hepsi = metin.slice(0, metin.lastIndexOf("\n") + 1).split("\n").filter(Boolean).map(JSON.parse);
      const yeni = hepsi.filter((alarm) => an(alarm) > acilis - YENI);
      const eski = hepsi.findLast((alarm) => yuksek(alarm)) ?? hepsi.at(-1);
      const bos = eski
        ? `Girişler izleniyor. Son olay ${new Date(eski.zaman).toLocaleDateString("tr-TR", { day: "numeric", month: "long" })}, ${saat(eski).slice(0, 5)}: ${eski.hesap}.`
        : "Girişler izleniyor.";
      alarmlariGoster(yeni, bos);
      bul("hat-bolumu").hidden = !yeni.length;
      girisleriGoster(girisler, hepsi, Date.now() - PENCERE, Date.now());
      bul("baglanti").className = "";
      bul("baglanti").textContent = `Canlı, saat ${saatYaz(Date.now())}`;
    } catch {
      if (benim !== tur) return;
      bul("baglanti").className = "kopuk";
      bul("baglanti").textContent = "Panel sunucusuna ulaşılamıyor";
    }
    await bekle(1000);
  }
}

// ---------------------------------------------------------------- kayıtlı senaryolar

function hizYaz(hiz) {
  if (hiz >= 1.5) return `${Math.round(hiz)} kat hızlı oynuyor`;
  return hiz < 0.7 ? "yavaş çekim oynuyor" : "gerçek hızında oynuyor";
}

async function oynat(secilen, benim, sira) {
  const kayit = await (await fetch(`/senaryo/${secilen.ad}`)).json();
  if (benim !== tur) return;
  const ilk = an(kayit[0]);
  const son = Math.max(an(kayit.at(-1)), ilk + 1);
  const hiz = (son - ilk) / 1000 / secilen.sure; // kayıttaki saniye / ekrandaki saniye
  const alarmlar = [];
  bul("kayit-notu").textContent = `${sira}Kayıt, canlı değil. ${secilen.baslik}: ${secilen.tur} ${hizYaz(hiz)[0].toUpperCase()}${hizYaz(hiz).slice(1)}.`;
  alarmlariGoster([], secilen.ne);
  girisleriGoster([], [], ilk, son);
  bul("giris-bos").hidden = true;

  for (let kalan = 3; kalan > 0; kalan -= 1) {
    bul("baglanti").textContent = `Kayıt, saat ${saatYaz(ilk)}`;
    sayacYaz("Başlıyor", kalan);
    await bekle(1000);
    if (benim !== tur) return;
  }
  const basladi = performance.now();
  const simdi = () => ilk + (performance.now() - basladi) * hiz;
  for (const [no, giris] of kayit.entries()) {
    while (simdi() < an(giris)) {
      const kalan = (an(giris) - simdi()) / hiz; // ekran süresi, ms
      bul("baglanti").textContent = `Kayıt, saat ${saatYaz(simdi())}`;
      if (kalan > 700) sayacYaz("Sıradaki giriş", kalan / 1000);
      await bekle(Math.min(100, kalan));
      if (benim !== tur) return;
    }
    alarmlar.push(...giris.alarmlar);
    girisleriGoster(kayit.slice(0, no + 1), alarmlar, ilk, son);
    alarmlariGoster(alarmlar, secilen.ne);
  }
  sayacYaz(null);
  bul("baglanti").textContent = "Kayıt bitti";
}

async function oynatListe(liste) {
  const benim = ++tur;
  bul("kayit-notu").hidden = bul("don").hidden = bul("hat-bolumu").hidden = false;
  bul("senaryolar").hidden = true;
  bul("baglanti").className = "";
  scrollTo({ top: 0 });
  try {
    for (const [no, secilen] of liste.entries()) {
      await oynat(secilen, benim, liste.length > 1 ? `${no + 1}/${liste.length}. ` : "");
      if (benim !== tur) return;
      for (let kalan = 6; no < liste.length - 1 && kalan > 0; kalan -= 1) {
        sayacYaz(`Sıradaki: ${liste[no + 1].baslik}`, kalan);
        await bekle(1000);
        if (benim !== tur) return;
      }
    }
    bul("senaryolar").hidden = false; // bitince yenisi seçilebilir
  } catch {
    if (benim !== tur) return;
    sayacYaz(null);
    bul("baglanti").className = "kopuk";
    bul("baglanti").textContent = "Kayıt açılamadı";
  }
}

// ---------------------------------------------------------------- düğmeler

const kart = (secilen) => {
  const li = yap("li");
  const dugme = yap("button");
  dugme.type = "button";
  dugme.append(yap("strong", "", secilen.baslik), yap("span", "", secilen.ne), yap("small", "", `${secilen.tur} ${secilen.sure} saniye.`));
  dugme.addEventListener("click", () => oynatListe([secilen]));
  li.append(dugme);
  return li;
};
bul("senaryo-listesi").append(...SENARYOLAR.map(kart));
bul("dunya-listesi").append(...DUNYADAN.map(kart));
bul("hepsi").addEventListener("click", () => oynatListe([...SENARYOLAR, ...DUNYADAN]));
bul("don").addEventListener("click", canli);
bul("indir").addEventListener("click", () => {
  const bag = yap("a");
  bag.href = URL.createObjectURL(new Blob([JSON.stringify(ekrandaki, null, 2)], { type: "application/json" }));
  bag.download = bul("don").hidden ? "alarmlar.json" : "alarmlar-kayit.json";
  bag.click();
  URL.revokeObjectURL(bag.href);
});

canli();
