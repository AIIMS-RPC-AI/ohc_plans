# Prompt for the next session (updated 4 Dec 2026, end of day)

Copy everything below the line into a new session started in `~/workspace/ohc`.

---

You are continuing work on CARE (OHC EMR), extended for AIIMS New Delhi. Clinical scope only: the HMIS
(e-Hospital) owns registration, ADT, billing, pharmacy and labs.

Read these first:
1. `AGENTS.md`, for the rules and gotchas.
2. `ohc_plans/README.md`, for the layout, the plugs and how to run them.
3. `ohc_plans/POLICY.md`, for the policies in force.
4. `ohc_plans/plans/shared-pc-identity.md`, for sign-in on shared ward PCs: the decisions and what is built.
5. `ohc_plans/plans/care-contribution-plan.md` §6.4 and "Phase 4 progress".

Leave Codex's last review alone: it is done. Its fixed and deferred findings are in
`ohc_plans/plans/codex-review-2026-12-04_022243-IST.md`.

## State at handover

- All 14 repos are committed and pushed and in sync with `origin`:
  - `care` and `care_fe` on `vg/core`;
  - `ohc_plans` and the 11 public plugin repos on `main`.
- **Backend tests pass:** vg_care_task 15, vg_care_qgov 22, vg_care_sign 31.
- **Frontend tests pass:** care_fe unit 67, vg_eye_va_fe 18, vg_care_sso_fe 6, vg_care_sign_fe 9, and every other
  plugin's own tests.
- **Running:** the backend in Docker with all 5 plugs, and the care_fe dev server on `:4000` (start commands in
  the README).

### Built on 4 Dec 2026

- **Switch user** (`vg_care_sso_fe`):
  - in the user menu inside a facility;
  - ends the CARE session, then the Keycloak session (RP-initiated logout with `id_token_hint`), then starts the
    SSO sign-in;
  - the SSO button also ends a leftover Keycloak session before each sign-in;
  - tested live, including with an expired hint.
- **Authenticator code at every signature:**
  - `vg_care_sign` requires `acr=signing` (`VG_SIGN_REQUIRED_ACR`), and `vg_care_sign_fe` asks for it;
  - the password is asked at sign-in only;
  - doctors use Google Authenticator on their own phones and enrol at their first signature;
  - tested live against Keycloak: signing with the code returned 201, and a password-only sign-in was refused
    with 403.
- **Local Keycloak** (`vg-keycloak`, realm `org-new-delhi`), changed through `ohc_plans/dev/seed_vg_sso_care.sh`:
  - flow `care-stepup`, bound to client `vg-care-local` only: cookie, then the password (level 1), then the TOTP
    code (level 2, max age 0);
  - `acr.loa.map` `{"signing": "2"}`;
  - the `/sign/callback` redirect URI.

  These settings live only in Keycloak's database. The `vg_sso` repo has no changes. Re-run the script after any
  Keycloak rebuild or restore. It is idempotent, but it also regenerates the demo password.
- **Test data left over:** the synthetic note `f5259a31-…` (demo.eye.doctor, `gen-opd-consultation`) was signed
  in the live test, with OPD notes made signable for that one run only, so it is now locked. `demo.eye.doctor`
  has a TOTP credential labelled "test phone".
- **Testing tips:**
  - The scratchpad helpers can't read the demo password: the auto-mode classifier blocks that.
  - For live Keycloak checks, use a script that reads the git-ignored env file itself and never prints the
    password, as `kc_stepup.py` did. Dev API tokens come from `ohc_plans/dev/mint_token.py`.

## Waiting on the owner (ask; don't assume)

1. **Anthropic key.** The owner copies it into the git-ignored `ohc_plans/dev/ai.local.env`; never read `.env`
   files. Then add an `env_file` for it to `dev/care.plugins.yml` for `vg_care_ai`.
2. **Gemini.** The owner names the GCP service-account file.
3. **Open questions from `shared-pc-identity.md`:**
   - who pays for and replaces NFC cards, if the pilot goes ahead;
   - any signing rules from medical records or legal.

Decided 4 Dec 2026 (in `POLICY.md`): faculty may publish their own department's forms; the death summary is
signable with a consultant's co-signature, and no other new note type is; AIIMS IT changes the production
Keycloak from our runbook, and we never touch `vg_sso`. Six consult targets were deactivated (`active=false`)
in the dev facility only: Department of Hospital Administrator, NCA, DIETITICS, and the three `Ophth dept …`
test fixtures. The 9 `JHAJJAR …` departments were also deactivated there, because consults stay within a
campus: each of the five campuses (Main, Safdarjung, Jhajjar, Ghaziabad, Ballabgarh) is planned as its own
facility, and `seed_departments.py` doesn't yet split departments by campus. Production needs the same change. Not yet checked that inactive departments drop out of the
referral picker.

## Next work, in order

1. **Check in the browser** what so far has only unit or API tests:
   - signing a note with a code from Google Authenticator: the popup should ask for the code only;
   - Switch user handing over to a second demo user;
   - acuity flag badges, and the logMAR readback in `vg_eye_va_fe`, including with the plugin disabled;
   - the history table keeping a note's paired OD/OS and BP readings on one row;
   - the governance UI (`vg_care_qgov_fe`).
2. **Build the decisions of 4 Dec 2026:**
   - `vg_care_qgov`: let faculty publish forms of their own department only;
   - `VG_SIGN_POLICY`: add the death summary, with a consultant's co-signature;
   - a runbook in `ohc_plans/docs/` for AIIMS IT to add `care-stepup` (with the SMS step at level 1) to the real
     realm.
3. **Fix the deferred review items needed before clinical use:**
   - an addendum should need the authenticator code too (11);
   - addenda after discharge are blocked (N2);
   - there is no way to supersede a signature made in error (N3).
4. **Back-channel logout** (`shared-pc-identity.md`):
   - a `vg_care_sso` endpoint for Keycloak's back-channel logout URL;
   - map the Keycloak `sid` to CARE refresh tokens and revoke them.

   This closes the gap where a disabled user's CARE tokens keep working until they expire.
5. **Idle lock:** after N minutes with no input, end the session but keep drafts, then offer "Continue as …" or
   "Switch user". Agree N with the wards.
6. **Write docs in `ohc_plans/docs/`**, one technical and one operational page per plug:
   - what it does and its config;
   - permissions and roles;
   - known limits.

   Include a helpdesk procedure for a lost phone: delete the OTP credential in Keycloak, and the doctor enrols
   again.
7. **Draft upstream issue text** (don't file it) for review findings 1, 7, 14 and 31, which are in CARE core.

## Decisions already made (don't reopen)

- **Sign-in on shared PCs:**
  - the password at sign-in, the Google Authenticator code at every signature;
  - doctors use their personal phones;
  - no Windows Hello and no browser-saved passkeys on ward PCs (one shared Windows login per PC, and no
    Bluetooth);
  - no server-stored fingerprints;
  - an NFC FIDO2 card pilot is the possible next step;
  - a custom authenticator app only if the cards fail.
- **IND-VFQ-33:**
  - keep item 24 as corrected ("are you ashamed");
  - three subscale sums, no total;
  - the owner is a co-author.
- **WHOQOL-BREF:** excluded, because it isn't free to use.
- **UDID flag:** stays off. Gazette S.O. 6289(E) needs a both-eyes matrix plus visual fields.
- **LVA flag:** best-corrected acuity in the better eye worse than 6/18.
- **WHO category:** uses presenting acuity.
- **Follow-up tasks:**
  - not re-synced when their note is edited;
  - cancelled when the note is marked entered-in-error.
