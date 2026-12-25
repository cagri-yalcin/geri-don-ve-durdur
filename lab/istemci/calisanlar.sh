#!/bin/bash
# Sıradan bir gün: çalışanlar parola + anahtarla bağlanır, biri parolasını iki kez yanlış yazar.
# "Alarm vermemesi gereken" log buradan çıkar.

gir() {   # gir KİŞİ PAROLA
    SSHPASS="$2" sshpass -e ssh -i "/anahtarlar/$1" "$1@uzak-erisim" true
}

parola() { grep "^$1:" /hesaplar.txt | cut -d: -f2; }

gir ayse yanlis-yazdim
gir ayse yanlis-yazdim-2
for kisi in ayse mehmet zeynep burak elif nobetci; do
    gir "$kisi" "$(parola "$kisi")" && echo "$kisi girdi"
done
