#!/usr/bin/env bash
# Régénère .github/CO_AUTHORS depuis les collaborateurs GitHub du dépôt (adresses noreply, toujours reconnues par GitHub).
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp .github/CO_AUTHORS.XXXXXX)
trap 'rm -f "$tmp"' EXIT
{
  echo "# Co-auteurs ajoutés automatiquement à chaque commit (hooks/prepare-commit-msg)."
  echo "# Régénérer : ./hooks/sync-coauthors.sh   ·   format : Nom <email>"
  gh api graphql --paginate -F owner='{owner}' -F repo='{repo}' -f query='
    query($owner:String!, $repo:String!, $endCursor:String) {
      repository(owner:$owner,name:$repo) { collaborators(first:100,after:$endCursor) {
        nodes { login name databaseId } pageInfo { endCursor hasNextPage }
      } }
    }' --jq '.data.repository.collaborators.nodes[] | "\(.name // .login) <\(.databaseId)+\(.login)@users.noreply.github.com>"'
} > "$tmp"
mv "$tmp" .github/CO_AUTHORS
cat .github/CO_AUTHORS
