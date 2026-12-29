#!/bin/zsh
# zsh lancer.sh controle|principal : lots de 3 minutes derrière le verrou commun, reprise en relançant la même commande.
cd "${0:h}/.."
while true; do
  /usr/bin/lockf -k "$HOME/Library/Caches/souffle-bench/heavy.lock" /usr/bin/caffeinate -i python3 -I -B scripts/mesurer.py "plan-$1.jsonl" "brut/$1.jsonl" --tenue 180
  code=$?
  [[ $code -eq 10 ]] || exit $code
  sleep 5
done
