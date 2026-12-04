#!/usr/bin/env bash
# Vérifications avant de commencer (à lancer en arrivant, puis avant l'audit final).
# Usage : ./preflight.sh [modèle]   (défaut : qwen3.5:4b)
MODEL="${1:-qwen3.5:4b}"
OK=0; WARN=0; KO=0
ok()   { printf '  \033[32m✔\033[0m %s\n' "$1"; OK=$((OK+1)); }
warn() { printf '  \033[33m!\033[0m %s\n' "$1"; WARN=$((WARN+1)); }
ko()   { printf '  \033[31m✘\033[0m %s\n' "$1"; KO=$((KO+1)); }
export PATH="$HOME/.opencode/bin:$HOME/.local/bin:$PATH"
cd "$(dirname "$0")" || exit 1

echo "== Stack IA locale"
if curl -fs http://127.0.0.1:11434/api/version >/dev/null; then ok "Ollama répond"
else ko "Ollama ne répond pas → systemctl --user restart ollama  (ou : ollama serve)"; fi
if ollama list 2>/dev/null | awk '{print $1}' | grep -qx "$MODEL"; then ok "modèle $MODEL présent"
else ko "modèle $MODEL absent → ollama pull $MODEL"; fi
ENV=$(systemctl --user show ollama -p Environment 2>/dev/null)
for kv in OLLAMA_CONTEXT_LENGTH=65536 OLLAMA_KV_CACHE_TYPE=q8_0 OLLAMA_FLASH_ATTENTION=1; do
  [[ "$ENV" == *"$kv"* ]] && ok "$kv" || warn "$kv non défini dans le service ollama"
done
command -v opencode >/dev/null && ok "opencode $(opencode --version 2>/dev/null | head -1)" || ko "opencode introuvable"
[ -f opencode.json ] && python3 -c "import json;json.load(open('opencode.json'))" 2>/dev/null \
  && ok "opencode.json valide" || ko "opencode.json absent ou invalide"

echo "== Test réel du modèle (outil + réponse)"
T0=$(date +%s)
D=$(mktemp -d); echo '<img src="a.png">' > "$D/index.html"; cp opencode.json "$D/"
R=$(cd "$D" && timeout 300 opencode run --archived -m "ollama/$MODEL" "Lis index.html et indique le problème d'accessibilité de l'image." 2>&1)
rm -rf "$D"
if grep -q "Read" <<<"$R" && grep -qi "alt" <<<"$R"; then ok "le modèle utilise ses outils et trouve le alt manquant ($(( $(date +%s)-T0 )) s)"
else ko "réponse inattendue : $(tail -c 200 <<<"$R")"; fi
ollama ps 2>/dev/null | awk 'NR>1{print "    chargé : "$1"  "$3" "$4"  "$5" "$6}'

echo "== Machine"
BAT=$(ls -d /sys/class/power_supply/BAT* 2>/dev/null | head -1)
if [ -n "$BAT" ]; then
  ST=$(cat "$BAT/status"); CAP=$(cat "$BAT/capacity")
  [ "$ST" = "Discharging" ] && warn "sur batterie ($CAP %) : branche le chargeur, le GPU va tourner à fond" || ok "secteur ($ST, $CAP %)"
fi
FREE=$(df -Pk . | awk 'NR==2{print int($4/1024/1024)}')
[ "$FREE" -ge 10 ] && ok "disque : $FREE Go libres" || warn "disque : seulement $FREE Go libres"
MEM=$(awk '/MemAvailable/{print int($2/1024/1024)}' /proc/meminfo)
[ "$MEM" -ge 8 ] && ok "RAM disponible : $MEM Go" || warn "RAM disponible : $MEM Go → ferme navigateur/Discord (les modèles 9B débordent en RAM)"

echo "== Git / GitHub (le livrable)"
gh auth status >/dev/null 2>&1 && ok "gh connecté" || ko "gh non connecté → gh auth login"
git remote get-url origin >/dev/null 2>&1 && ok "remote : $(git remote get-url origin | sed -E 's#://[^/@]*@#://***@#')" || ko "pas de remote origin"
if git ls-remote --exit-code origin HEAD >/dev/null 2>&1; then ok "GitHub joignable (push possible)"
else ko "GitHub injoignable depuis ce réseau → partage de connexion du téléphone"; fi
{ [ "$(git config core.hooksPath)" = hooks ] || [ -x .git/hooks/pre-commit ]; } && ok "hook pre-commit actif (secrets / gros fichiers)" || warn "hook pre-commit absent → ./hooks/install.sh"
N=$(git status --porcelain | wc -l); [ "$N" -eq 0 ] && ok "rien en attente de commit" || warn "$N fichier(s) non commité(s)"
AHEAD=$(git rev-list --count @{u}..HEAD 2>/dev/null || echo 0)
[ "$AHEAD" -eq 0 ] && ok "tout est poussé" || warn "$AHEAD commit(s) non poussé(s) → git push"

echo
echo "Bilan : $OK ok, $WARN avertissement(s), $KO problème(s)"
[ "$KO" -eq 0 ]
