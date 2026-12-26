#!/bin/bash
# Sıradan trafik: çalışanlar parola + anahtarla bağlanır, nöbetçi önce parolasını iki kez yanlış yazar.
# "Alarm vermemesi gereken" log buradan çıkar.
#
#   calisanlar.sh         yalnızca şu an mesaide olanlar (gece yarısı tek başına nöbetçi)
#   calisanlar.sh hepsi   saate bakmadan altısı da; mesai dışında çalışırsa K4 yanlış alarm verir

# Kişi, ilk saat, son saat. ornekler/gecmis.log'daki alışkanlıklarla aynı.
MESAI="ayse 8 18
mehmet 7 19
zeynep 9 20
burak 8 17
elif 9 18
nobetci 0 24"

gir() {   # gir KİŞİ PAROLA
    SSHPASS="$2" sshpass -e ssh -i "/anahtarlar/$1" "$1@uzak-erisim" true < /dev/null
}

parola() { grep "^$1:" /hesaplar.txt | cut -d: -f2; }

gir nobetci yanlis-yazdim
gir nobetci yanlis-yazdim-2
saat=$((10#$(date +%H)))
while read -r kisi ilk son; do
    if [ "${1:-}" = hepsi ] || { [ "$saat" -ge "$ilk" ] && [ "$saat" -lt "$son" ]; }; then
        gir "$kisi" "$(parola "$kisi")" && echo "$kisi girdi"
    fi
done <<< "$MESAI"
