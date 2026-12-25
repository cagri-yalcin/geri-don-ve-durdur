#!/bin/bash
# Uzaktan erişim sunucusunu açar.
set -eu

# Çalışanların ikinci adımı: bu lab için üretilen, başka yerde geçmeyen anahtarlar
for kisi in ayse mehmet zeynep burak elif nobetci; do
    [ -f "/anahtarlar/$kisi" ] || ssh-keygen -q -t ed25519 -N '' -C "$kisi@lab" -f "/anahtarlar/$kisi"
done

mkdir -p /run/sshd
rm -f /run/rsyslogd.pid
rsyslogd
exec /usr/sbin/sshd -D
