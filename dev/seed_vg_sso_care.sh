#!/usr/bin/env bash
# Register CARE in a LOCAL vg_sso realm, with synthetic test data only:
#   - public PKCE client vg-care-local (client roles doctor, nurse, staff)
#   - department groups /Departments/Cardiology (dept_id 14) and
#     /Departments/R. P. Centre (Eye Centre) (dept_id 5), as in the department master
#   - synthetic demo users demo.eye.doctor, demo.eye.nurse, demo.cardio.doc,
#     demo.eye.staff and demo.no.role (no client role: signs in to CARE with no department access)
# The demo password is generated and written to dev/sso-test-user.local.env
# (git-ignored). Safe to re-run. Never point this at a production realm.
set -euo pipefail

VG_SSO="${VG_SSO:-$HOME/workspace/vg_sso}"
REALM="${REALM:-org-new-delhi}"
CLIENT="${CLIENT:-vg-care-local}"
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
    -s 'redirectUris=["'"$APP_URL"'/public/sso/callback","'"$APP_URL"'/sign/callback"]' \
    -s 'webOrigins=["'"$APP_URL"'"]' \
    -s 'attributes={"pkce.code.challenge.method":"S256","post.logout.redirect.uris":"'"$APP_URL"'/*"}' >/dev/null
  cid="$(kc get clients -r "$REALM" -q clientId="$CLIENT" --fields id --format csv --noquotes | head -1)"
fi
# Re-runs add the e-signing pop-up callback (vg_care_sign_fe) to an existing client,
# keeping whatever redirect URIs it already has.
for uri in "$APP_URL/public/sso/callback" "$APP_URL/sign/callback"; do
  existing="$(kc get "clients/$cid" -r "$REALM" --fields redirectUris --format csv --noquotes)"
  case ",$existing," in
    *",$uri,"*) ;;
    *) kc update "clients/$cid" -r "$REALM" \
         -s "redirectUris[$(printf '%s' "$existing" | tr ',' '\n' | grep -c .)]=$uri" ;;
  esac
done
for role in doctor nurse staff; do
  kc create "clients/$cid/roles" -r "$REALM" -s name="$role" >/dev/null 2>&1 || true
done

# --- LOCAL ONLY: vg_sso's realm browser flow sends an SMS OTP through the institute's
# real gateway, which a synthetic user can't receive. Opt in with LOCAL_SKIP_SMS_OTP=1:
# this client alone then uses Keycloak's built-in "browser" flow (password + TOTP if
# configured). The realm flow is untouched. Never set this on a real deployment.
if [[ "${LOCAL_SKIP_SMS_OTP:-0}" == "1" ]]; then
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

# --- synthetic demo users: dotted usernames, as vg_sso issues them. One generated
# password for all of them, written to the git-ignored local env file.
PASS="Sso-$(openssl rand -hex 8)-T1!"
seed_user() { # username first last role(or "") dept_group_id
  local uid
  uid="$(kc get users -r "$REALM" -q username="$1" -q exact=true --fields id --format csv --noquotes | head -1)"
  if [[ -z "$uid" ]]; then
    kc create users -r "$REALM" -s username="$1" -s enabled=true -s emailVerified=true \
      -s firstName="$2" -s lastName="$3" -s email="$1@care.test" >/dev/null
    uid="$(kc get users -r "$REALM" -q username="$1" -q exact=true --fields id --format csv --noquotes | head -1)"
  fi
  kc set-password -r "$REALM" --userid "$uid" --new-password "$PASS" >/dev/null
  kc update "users/$uid/groups/$5" -r "$REALM" -s realm="$REALM" -s userId="$uid" -s groupId="$5" -n >/dev/null
  [[ -n "$4" ]] && kc add-roles -r "$REALM" --uusername "$1" --cclientid "$CLIENT" --rolename "$4" >/dev/null
  echo "  $1 (${4:-no role})"
}
echo "client $CLIENT ($cid); depts cardiology=$cardio eye=$eye"
seed_user demo.eye.doctor  Demo EyeDoctor    doctor "$eye"
seed_user demo.eye.nurse   Demo EyeNurse     nurse  "$eye"
seed_user demo.cardio.doc  Demo CardioDoctor doctor "$cardio"
seed_user demo.eye.staff   Demo EyeStaff     staff  "$eye"
seed_user demo.no.role     Demo NoRole       ""     "$cardio"
printf 'SSO_DEMO_PASSWORD=%s\n' "$PASS" > "$HERE/sso-test-user.local.env"
echo "demo password written to $HERE/sso-test-user.local.env"
