#!/usr/bin/env bash
# Create or update the issue labels in ohc_plans (all issues live there). Safe to rerun.
#   ohc_plans/scripts/gh_labels.sh [--prune-defaults]
# --prune-defaults deletes GitHub's default labels that ours replace (only when no issue uses them).
set -euo pipefail
REPO="AIIMS-RPC-AI/ohc_plans"

label() { gh label create "$1" -R "$REPO" --color "$2" --description "$3" --force >/dev/null && echo "  $1"; }

echo "Type:"
label "type:bug"      d73a4a "Something doesn't work"
label "type:feature"  0e8a16 "A clinical or technical need"
label "type:form"     5319e7 "A questionnaire or PROM"
label "type:policy"   fbca04 "A decision for the owner"
label "type:upstream" 1d76db "Draft for ohcnetwork"
label "type:chore"    c5def5 "Maintenance, tooling, docs"

echo "Priority:"
label "priority:P0" b60205 "Clinical safety, data or security: drop other work"
label "priority:P1" d93f0b "Needed for the next milestone"
label "priority:P2" fbca04 "Planned"
label "priority:P3" c2e0c6 "Nice to have"

echo "Area:"
for a in ohc_plans core-backend core-frontend careui sso signing qgov tasks ai eye-va annotation forms consults infra; do
  label "area:$a" ededed "Area: $a"
done

echo "Flags:"
label "needs-owner-decision" fbca04 "Blocked on the owner"
label "clinical-safety"      b60205 "Could affect patient care"
label "security"             b60205 "Security or privacy"
label "good-first-issue"     7057ff "Good for a newcomer"

if [[ "${1:-}" == "--prune-defaults" ]]; then
  echo "Pruning defaults:"
  for d in "bug" "enhancement" "documentation" "good first issue" "help wanted"; do
    used=$(gh issue list -R "$REPO" --label "$d" --state all --limit 1 --json number -q length 2>/dev/null || echo 0)
    if [[ "$used" == 0 ]]; then gh label delete "$d" -R "$REPO" --yes >/dev/null 2>&1 && echo "  deleted $d" || true
    else echo "  kept $d (in use)"; fi
  done
fi
