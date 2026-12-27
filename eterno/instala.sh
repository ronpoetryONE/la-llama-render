#!/bin/bash
# instala paquetes de Ubuntu con límite de tiempo y reintentos: a veces el servidor de paquetes se cuelga
O="-o Acquire::Retries=3 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 -o DPkg::Lock::Timeout=60"
for i in 1 2 3 4; do
  sudo timeout -k 5 60 apt-get $O update -qq && sudo timeout -k 5 120 apt-get $O install -y -qq "$@" && exit 0
  echo "reintento $i, con otro servidor"; sudo sed -i "s#azure.archive.ubuntu.com#archive.ubuntu.com#g" /etc/apt/apt-mirrors.txt /etc/apt/sources.list /etc/apt/sources.list.d/* 2>/dev/null; sudo dpkg --configure -a; sleep 5
done; exit 1
