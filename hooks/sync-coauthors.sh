#!/usr/bin/env bash
# Régénère .github/CO_AUTHORS depuis les collaborateurs GitHub du dépôt (adresses noreply, toujours reconnues par GitHub).
set -e
cd "$(dirname "$0")/.."
repo=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
{
  echo "# Co-auteurs ajoutés automatiquement à chaque commit (hooks/prepare-commit-msg)."
  echo "# Régénérer : ./hooks/sync-coauthors.sh   ·   format : Nom <email>"
  gh api "repos/$repo/collaborators" --jq '.[].login' | while read -r login; do
    gh api "users/$login" --jq '"\(.name // .login | gsub("^\\s+|\\s+$"; "")) <\(.id)+\(.login)@users.noreply.github.com>"'
  done
} > .github/CO_AUTHORS
cat .github/CO_AUTHORS
