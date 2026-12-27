#!/bin/zsh
# Phase B : ./nuit.sh 1 (fr en ru uk) ou ./nuit.sh 2 (de es it nl pl pt-BR). Relancer la même commande après une coupure : chaque série reprend.
# Copie de souffle-benchmark/scripts/nuit.sh. Deux différences : les résultats vont dans phase-b/ de ce dossier, et la mémoire n'est pas refaite (phase A). Le contrôle à blanc est celui de souffle-benchmark, pour suivre ses changements.
cd "${0:h}" || exit 1
JEU=$SOUFFLE_QA_AUDIO/petit-jeu
case "$1" in
  1) export LANGUES=fr,en,ru,uk ;;
  2) export LANGUES=de,es,it,nl,pl,pt-BR ;;
  *) echo "usage : nuit.sh 1|2"; exit 1 ;;
esac
export RES="$(cd ../.. && pwd)/phase-b" PLAN=$JEU/plan-propre.jsonl
mkdir -p "$RES/journal" "$RES/brut"
J=$RES/journal/nuit-$1.txt
ORIG=$SOUFFLE_BENCHMARK/scripts
for f in passe1.py serie.py langue_imposee.py; do cmp -s $f $ORIG/$f || { echo "$f a changé dans souffle-benchmark : comparer avant de lancer"; exit 1; }; done
python3 -B $ORIG/a_blanc.py --empreintes >> "$J" 2>&1 || { echo "contrôle à blanc raté, voir $J"; exit 1; }
RATE=0
pas() {
  echo "$(date '+%F %T') DEBUT $*" >> "$J"
  "$@" >> "$J" 2>&1
  local c=$?; (( c )) && RATE=1
  echo "$(date '+%F %T') CODE $c $*" >> "$J"
}
pas python3 -B ../pause.py passe1.py --sortie "$RES/brut/propre.jsonl"
pas python3 -B ../pause.py langue_imposee.py
PLAN=$JEU/plan-variantes.jsonl pas python3 -B ../pause.py passe1.py --sortie "$RES/brut/variantes.jsonl"
exit $RATE
