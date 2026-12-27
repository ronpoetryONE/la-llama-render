#!/bin/bash
# baja cada candidato y corta seis tramos de 50 s a partir del minuto 2
mkdir -p ref; python3 -c "
import json
for k,v in json.load(open('medir/referencias.json')).items(): print(k, v.split('|')[-1])" | while read k v; do
  for s in _128kb.mp3 .mp3 _64kb.mp3; do curl -sSL --fail --retry 5 -o /tmp/r.mp3 "https://archive.org/download/$v$s" && break; done
  for i in 0 1 2 3 4 5; do ffmpeg -nostdin -v error -y -ss $((120+i*50)) -t 50 -i /tmp/r.mp3 -ac 1 -ar 24000 ref/${k}_$i.wav; done
done; ls -la ref
