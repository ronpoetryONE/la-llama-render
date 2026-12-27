#!/bin/bash
# bajar.sh <run_id> <destino> [patrón]: baja en paralelo los artefactos de una ejecución y los descomprime
R=repos/ronpoetryone/la-llama-render; mkdir -p "$2"
gh api "$R/actions/runs/$1/artifacts?per_page=100" --jq '.artifacts[]|[.id,.name,.size_in_bytes]|@tsv' | grep -E "${3:-.}" | xargs -P 8 -L1 bash -c '
 for i in 1 2 3; do gh api '$R'/actions/artifacts/$0/zip > "'$2'/$1.zip" && unzip -qo "'$2'/$1.zip" -d "'$2'/$1" && rm "'$2'/$1.zip" && echo "$1 ok" && exit; sleep 3; done; echo "$1 FALLO"'
