#!/bin/zsh
# Deux profils d'essai pour l'app, à part de ceux de la phase B. Clones APFS : aucune place prise, sources jamais modifiées.
set -eu
AS="$HOME/Library/Application Support"
APP="$SOUFFLE_QA_AUDIO/resultats/2026-12-24-cbeee7b6-banc/app/Soufflé banc.app/Contents/MacOS/souffle"
for s in "" "-v3nouveau"; do
  A="$AS/com.souffle.desktop.banc$s"; B="$AS/com.souffle.desktop.bancmemoire$s"
  if [[ ! -e "$B" ]]; then mkdir -p "$B"; cp -cR "$A/models" "$B/models"; fi
  # Crée la base vide sans ouvrir l'app : la réunion demandée n'existe pas, la commande échoue après avoir créé la base.
  [[ -e "$B/souffle.db" ]] || SOUFFLE_APP_IDENTIFIER=com.souffle.desktop.bancmemoire$s "$APP" --compact-meeting aucune --json || true
  touch "$B/.permissions_onboarded" "$B/.setup_onboarded" "$B/.onboarding_markers_seeded"
  sqlite3 "$B/souffle.db" "select count(*)||' reglages' from settings"
done

# Profil témoin, sans modèle utilisable : le fichier Whisper est vide (1 Go de trous). Le chargement échoue tout de suite, l'app reste ouverte sans modèle, et rien n'est téléchargé.
B="$AS/com.souffle.desktop.bancmemoire-sansmodele"; F="$B/models/whisper/turbo/whisper-rs/ggml-large-v3-turbo.bin"
if [[ ! -e "$F" ]]; then mkdir -p "${F:h}"; truncate -s 1000000000 "$F"; fi
[[ -e "$B/souffle.db" ]] || SOUFFLE_APP_IDENTIFIER=com.souffle.desktop.bancmemoire-sansmodele "$APP" --compact-meeting aucune --json || true
touch "$B/.permissions_onboarded" "$B/.setup_onboarded" "$B/.onboarding_markers_seeded"
