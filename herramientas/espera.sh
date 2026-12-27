#!/bin/bash
# espera.sh <run_id> [patrón de trabajos]: termina cuando esos trabajos terminan; imprime su resultado
while :; do J=$(gh api "repos/ronpoetryone/la-llama-render/actions/runs/$1/jobs?per_page=100" --jq '.jobs[]|[.name,.status,.conclusion]|@tsv' 2>/dev/null | grep -E "${2:-.}")
 [ -n "$J" ] && ! grep -qE "queued|in_progress|waiting|pending" <<<"$J" && break; sleep 20; done; echo "$J" | cut -f3 | sort | uniq -c; echo "$J" | grep -v success
