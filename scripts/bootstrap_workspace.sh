#!/usr/bin/env bash
# Set up (or repair) the AIIMS CARE workspace: clone the 16 repos into the nested layout, set remotes,
# hide the nested repos from the forks' git status, link AGENTS.md, and install npm packages.
#
#   ohc_plans/scripts/bootstrap_workspace.sh [--no-install]
#
# The workspace is the folder that contains ohc_plans/ (normally ~/workspace/ohc). Safe to rerun: it clones
# only what is missing, fixes remotes, and never touches branches or work in existing clones.
# See docs/setup.md.
set -euo pipefail

ORG="AIIMS-RPC-AI"
INSTALL=1
[[ "${1:-}" == "--no-install" ]] && INSTALL=0

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
echo "Workspace: $ROOT"

PLUGS=(vg_care_ai vg_care_qgov vg_care_sign vg_care_sso vg_care_task)
PLUGINS=(vg_annotation_fe vg_care_qgov_fe vg_care_sign_fe vg_care_sso_fe vg_care_task_fe vg_eye_va_fe)

# clone <repo> <path> <branch> [upstream-url]
clone() {
  local repo="$1" path="$2" branch="$3" upstream="${4:-}"
  local url="https://github.com/$ORG/$repo.git"
  if [[ -d "$path/.git" ]]; then
    # Keep the person's own URL form (HTTPS or SSH) if it already points at the organisation.
    git -C "$path" remote get-url origin | grep -q "$ORG/$repo" || git -C "$path" remote set-url origin "$url"
    echo "  ok      $path"
  else
    git clone --quiet --branch "$branch" "$url" "$path"
    echo "  cloned  $path ($branch)"
  fi
  if [[ -n "$upstream" ]]; then
    git -C "$path" remote get-url upstream >/dev/null 2>&1 \
      && git -C "$path" remote set-url upstream "$upstream" \
      || git -C "$path" remote add upstream "$upstream"
  fi
}

# exclude <fork> <entry>: keep a nested repo out of the fork's git status
exclude() {
  local file="$1/.git/info/exclude"
  mkdir -p "$(dirname "$file")"
  grep -qxF "$2" "$file" 2>/dev/null || echo "$2" >>"$file"
}

echo "Repos:"
clone ohc_plans ohc_plans main
clone care care vg/core https://github.com/ohcnetwork/care.git
clone care_fe care_fe vg/core https://github.com/ohcnetwork/care_fe.git
clone careui careui main https://github.com/ohcnetwork/careui.git
for p in "${PLUGS[@]}"; do
  exclude care "/$p/"
  clone "$p" "care/$p" main
done
exclude care_fe "/apps/"
for p in "${PLUGINS[@]}"; do
  clone "$p" "care_fe/apps/$p" main
done
# Upstream CARE plugin we use as-is (a fork, not vg-prefixed): spectacle and contact-lens Rx.
clone care_vision_prescription_fe care_fe/apps/care_vision_prescription_fe main \
  https://github.com/ohcnetwork/care_vision_prescription_fe.git

echo "Agent rules:"
for f in AGENTS.md CLAUDE.md; do
  if [[ -e "$f" && ! -L "$f" ]]; then
    echo "  skip    $f exists and is not a link; leaving it"
  else
    ln -sfn ohc_plans/AGENTS.md "$f"
    echo "  linked  $f -> ohc_plans/AGENTS.md"
  fi
done

if [[ "$INSTALL" == 1 ]]; then
  echo "npm install:"
  for d in care_fe "${PLUGINS[@]/#/care_fe/apps/}" care_fe/apps/care_vision_prescription_fe; do
    (cd "$d" && npm install --silent --no-fund --no-audit >/dev/null) && echo "  done    $d"
  done
fi

cat <<'EOF'

Next (docs/setup.md):
  1. Create care_fe/.env.local (REACT_CARE_API_URL=http://127.0.0.1:9000); never commit it.
  2. Start the backend: cd care && docker compose -f docker-compose.yaml -f docker-compose.local.yaml \
       -f ../ohc_plans/dev/care.plugins.yml up -d   (first time: migrate, load_fixtures, sync_permissions_roles)
  3. Start the frontend: cd care_fe && npm run dev   -> http://localhost:4000
EOF
