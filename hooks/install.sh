#!/usr/bin/env bash
# Active les hooks git du projet (à lancer une fois par clone).
cd "$(dirname "$0")/.." && git config core.hooksPath hooks && chmod +x hooks/pre-commit hooks/prepare-commit-msg && echo "hooks activés"
