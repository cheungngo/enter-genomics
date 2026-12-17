#!/usr/bin/env bash
# EG-004: Non-squashed Git subtree import script preserving full commit ancestry
# of all seven upstream repositories into cheungngo/enter-genomics.
set -euo pipefail

declare -A REPOS=(
  ["enter-core"]="https://github.com/cheungngo/enter-core.git"
  ["enter-ldsc"]="https://github.com/cheungngo/enter-ldsc.git"
  ["enter-magma"]="https://github.com/cheungngo/enter-magma.git"
  ["enter-twas"]="https://github.com/cheungngo/enter-twas.git"
  ["enter-coloc"]="https://github.com/cheungngo/enter-coloc.git"
  ["enter-mr"]="https://github.com/cheungngo/enter-mr.git"
  ["cgr-enter"]="https://github.com/cheungngo/cgr-enter.git"
)

for name in enter-core enter-ldsc enter-magma enter-twas enter-coloc enter-mr cgr-enter; do
  url="${REPOS[$name]}"
  echo "=== Importing ${name} from ${url} ==="
  git remote add "legacy-${name}" "${url}" 2>/dev/null || true
  git fetch --no-tags "legacy-${name}" refs/heads/main:refs/remotes/"legacy-${name}"/main
  rev="$(git rev-parse refs/remotes/"legacy-${name}"/main)"
  if [ -d "packages/${name}" ]; then
    git rm -rf "packages/${name}"
    git commit -m "Prepare subtree slot for ${name}" || true
  fi
  git subtree add --prefix="packages/${name}" "${rev}"
  git tag -f "legacy/${name}/migration-baseline" "${rev}"
done

echo "All 7 histories imported with full commit ancestry."
