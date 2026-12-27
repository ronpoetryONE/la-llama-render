#!/bin/bash
# instala paquetes de Ubuntu con límite de tiempo y reintentos: a veces el servidor de paquetes se cuelga
O="-o Acquire::Retries=3 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 -o DPkg::Lock::Timeout=60"
for i in 1 2 3 4; do
  sudo timeout -k 5 100 apt-get $O update -qq && sudo timeout -k 5 240 apt-get $O install -y -qq "$@" && exit 0
  echo "reintento $i"; sudo dpkg --configure -a; sleep 5
done; exit 1
