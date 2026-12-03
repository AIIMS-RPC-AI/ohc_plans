#!/usr/bin/env bash
# Register CARE in a LOCAL vg_sso realm, with synthetic test data only:
#   - public PKCE client care-localhost-4000 (client roles doctor, nurse, staff)
#   - department groups /Departments/Cardiology (dept_id 14) and
#     /Departments/R. P. Centre (Eye Centre) (dept_id 5), as in the department master
#   - a synthetic user sso-test-doctor: doctor role, member of the eye centre
# The test user's password is generated and written to dev/sso-test-user.local.env
# (git-ignored). Safe to re-run. Never point this at a production realm.
set -euo pipefail

VG_SSO="${VG_SSO:-$HOME/workspace/vg_sso}"
REALM="${REALM:-org-new-delhi}"
CLIENT="${CLIENT:-care-localhost-4000}"
APP_URL="${APP_URL:-http://localhost:4000}"
HERE="$(cd "$(dirname "$0")" && pwd)"
CFG=/tmp/kcadm-master-admin.config
kc() { docker exec vg-keycloak /opt/keycloak/bin/kcadm.sh "$@" --config "$CFG"; }

make -s -C "$VG_SSO" kcadm-login >/dev/null

# --- client
cid="$(kc get clients -r "$REALM" -q clientId="$CLIENT" --fields id --format csv --noquotes | head -1)"
if [[ -z "$cid" ]]; then
  kc create clients -r "$REALM" \
    -s clientId="$CLIENT" -s name="CARE (local)" -s enabled=true \
    -s publicClient=true -s standardFlowEnabled=true -s directAccessGrantsEnabled=false \
    -s 'redirectUris=["'"$APP_URL"'/public/sso/callback"]' \
    -s 'webOrigins=["'"$APP_URL"'"]' \
    -s 'attributes={"pkce.code.challenge.method":"S256","post.logout.redirect.uris":"'"$APP_URL"'/*"}' >/dev/null
  cid="$(kc get clients -r "$REALM" -q clientId="$CLIENT" --fields id --format csv --noquotes | head -1)"
fi
for role in doctor nurse staff; do
  kc create "clients/$cid/roles" -r "$REALM" -s name="$role" >/dev/null 2>&1 || true
done

# --- LOCAL ONLY: vg_sso's realm browser flow sends an SMS OTP through the institute's
# real gateway, which a synthetic user can't receive. With LOCAL_SKIP_SMS_OTP=1 (default
# here) this client alone uses Keycloak's built-in "browser" flow (password + TOTP if
# configured). The realm flow is untouched. Never set this on a real deployment.
if [[ "${LOCAL_SKIP_SMS_OTP:-1}" == "1" ]]; then
  flow_id="$(kc get authentication/flows -r "$REALM" --fields id,alias --format csv --noquotes | awk -F, '$2=="browser"{print $1}')"
  kc update "clients/$cid" -r "$REALM" -s 'authenticationFlowBindingOverrides={"browser":"'"$flow_id"'"}' >/dev/null
  echo "LOCAL: $CLIENT bypasses SMS OTP (browser flow override)"
fi

# --- department groups (names and dept_id from the vg_sso department master)
dept_root="$(kc get groups -r "$REALM" -q search=Departments --fields id,name --format csv --noquotes | awk -F, '$2=="Departments"{print $1}' | head -1)"
if [[ -z "$dept_root" ]]; then
  kc create groups -r "$REALM" -s name=Departments >/dev/null
  dept_root="$(kc get groups -r "$REALM" -q search=Departments --fields id,name --format csv --noquotes | awk -F, '$2=="Departments"{print $1}' | head -1)"
fi
ensure_dept() { # name dept_id
  local id
  id="$(kc get "groups/$dept_root/children" -r "$REALM" --fields id,name --format csv --noquotes | awk -F, -v n="$1" '$2==n{print $1}' | head -1)"
  if [[ -z "$id" ]]; then
    kc create "groups/$dept_root/children" -r "$REALM" -s name="$1" -s 'attributes={"dept_id":["'"$2"'"]}' >/dev/null
    id="$(kc get "groups/$dept_root/children" -r "$REALM" --fields id,name --format csv --noquotes | awk -F, -v n="$1" '$2==n{print $1}' | head -1)"
  fi
  echo "$id"
}
cardio="$(ensure_dept "Cardiology" 14)"
eye="$(ensure_dept "R. P. Centre (Eye Centre)" 5)"

# --- synthetic test user
USER=sso-test-doctor
uid="$(kc get users -r "$REALM" -q username="$USER" -q exact=true --fields id --format csv --noquotes | head -1)"
if [[ -z "$uid" ]]; then
  kc create users -r "$REALM" -s username="$USER" -s enabled=true -s emailVerified=true \
    -s firstName=Sso -s lastName=Testdoctor -s email="$USER@care.test" >/dev/null
  uid="$(kc get users -r "$REALM" -q username="$USER" -q exact=true --fields id --format csv --noquotes | head -1)"
fi
PASS="Sso-$(openssl rand -hex 8)-T1!"
kc set-password -r "$REALM" --userid "$uid" --new-password "$PASS" >/dev/null
kc update "users/$uid/groups/$eye" -r "$REALM" -s realm="$REALM" -s userId="$uid" -s groupId="$eye" -n >/dev/null
kc add-roles -r "$REALM" --uusername "$USER" --cclientid "$CLIENT" --rolename doctor >/dev/null
printf 'SSO_TEST_USERNAME=%s\nSSO_TEST_PASSWORD=%s\n' "$USER" "$PASS" > "$HERE/sso-test-user.local.env"
echo "client $CLIENT ($cid); depts cardiology=$cardio eye=$eye; user $USER ($uid)"
echo "test credentials written to $HERE/sso-test-user.local.env"
