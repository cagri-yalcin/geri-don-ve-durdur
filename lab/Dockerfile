# Lab'ın bütün makineleri bu dosyadan çıkar. Hiçbirinde zararlı yazılım yoktur.
FROM ubuntu:24.04 AS temel
ENV DEBIAN_FRONTEND=noninteractive TZ=Europe/Istanbul
RUN apt-get update \
 && apt-get install -y --no-install-recommends tzdata iproute2 \
 && ln -sf /usr/share/zoneinfo/Europe/Istanbul /etc/localtime \
 && rm -rf /var/lib/apt/lists/*

# Kimlik doğrulama loglarının toplandığı sunucu. Trafik kaydı da bu imajla yapılır.
FROM temel AS log-sunucu
RUN apt-get update \
 && apt-get install -y --no-install-recommends rsyslog tcpdump \
 && rm -rf /var/lib/apt/lists/*
COPY log-sunucu/rsyslog.conf /etc/rsyslog.conf
CMD ["rsyslogd", "-n"]

# Uzaktan erişim sunucusu: Colonial'daki VPN'in yerini tutan SSH
FROM temel AS uzak-erisim
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-server rsyslog \
 && rm -rf /var/lib/apt/lists/* \
 # Konteynere özgü iki pürüz: biri bazı makinelerde girişi engelliyor, öteki loga boş uyarı yazıyor
 && sed -i 's/^session *required *pam_loginuid.so/session optional pam_loginuid.so/' /etc/pam.d/sshd \
 && touch /etc/default/locale
COPY uzak-erisim/sshd_config /etc/ssh/sshd_config
COPY uzak-erisim/rsyslog.conf /etc/rsyslog.conf
COPY uzak-erisim/basla.sh /basla.sh
COPY hesaplar.txt /tmp/hesaplar.txt
RUN cut -d: -f1 /tmp/hesaplar.txt | xargs -n1 useradd -m -s /bin/bash \
 && chpasswd < /tmp/hesaplar.txt && rm /tmp/hesaplar.txt \
 && mkdir -p /srv/muhasebe \
 && printf 'fatura,firma,tutar\n1001,Örnek Lojistik,12500\n1002,Deneme Petrol,98200\n' > /srv/muhasebe/faturalar.csv
CMD ["bash", "/basla.sh"]

# Çalışanın ve saldırganın bilgisayarı: ikisinde de yalnızca sıradan bir SSH istemcisi var
FROM temel AS istemci
RUN apt-get update \
 && apt-get install -y --no-install-recommends openssh-client sshpass \
 && rm -rf /var/lib/apt/lists/* \
 # Lab yeniden kurulunca sunucunun kimliği değişir; ssh her seferinde sormasın
 && printf 'Host *\n  StrictHostKeyChecking no\n  UserKnownHostsFile /dev/null\n  LogLevel ERROR\n' > /etc/ssh/ssh_config.d/lab.conf
CMD ["sleep", "infinity"]
