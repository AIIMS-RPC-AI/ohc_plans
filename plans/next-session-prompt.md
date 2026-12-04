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
### Built later on 4 Dec 2026 (second session; NOT committed, owner to say when)

- **Acuity control** (`vg_eye_va_fe`): one line per row, a chart per row shared by both eyes, one box per eye
  with logMAR beside it; CF / HM / PL / NPL / NT typed in the box. Storage unchanged. Tests 20.
- **Faculty role** (`vg_care_qgov`, `vg_care_sso`): see `POLICY.md`. The dev config maps the four Professor
  grades; `demo.eye.doctor` is "Assistant Professor" and `demo.cardio.doc` "Senior Resident" in local Keycloak,
  and the CARE client now has the `detail-profile` scope. A real example token carries `designation`.
  `sync_permissions_roles` was run: Faculty has 86 permissions (Doctor 84 + 2). Tests: sso 10, qgov 23.
- **Signing** (`vg_care_sign`, `vg_care_sign_fe`): signed addenda, addenda after discharge, voiding a
  signature, and the `death_summary` report type. Migration `0002` applied to the dev DB. Tests 37.
- **Runbook:** `ohc_plans/docs/keycloak-care-client-runbook.md`, for AIIMS IT. Untested against production.
- **Checked live in the in-app browser (owner's phone):** SSO sign-in as `demo.eye.doctor` gave the Faculty
  role only (the old Doctor membership was soft-deleted); Faculty published an eye-department draft (200) and
  was refused a facility-wide form (403). Re-enrolling Google Authenticator after deleting the old "test phone"
  credential (the lost-phone procedure), signing the synthetic note `TEST-MLC-0001` (`2350ae12-…`), a signed
  addendum, and voiding the signature (unlocked, reason kept) all worked. Found and fixed: addenda were hidden
  once a voided signature unlocked the note.
- **Dev facility renamed** "AIIMS New Delhi, Main campus" (was "FACILITY WITH PATIENTS"); `seed_departments.py`
  defaults to it. Re-loading core fixtures would add a second "FACILITY WITH PATIENTS".
- **Sign-in helper:** `serve_once.py` (scratchpad) served the env password once to the Keycloak page, so no
  password passed through the agent. The pane blocks pop-ups from automated clicks: the owner clicks the
  step-up buttons. The demo password in `dev/sso-test-user.local.env` is now the owner's own value for
  `demo.eye.doctor` only.
- **Not checked live:** Switch user, the change-request flow, co-signing by a second user.
- **Browser checks done:** the acuity badges and logMAR readback, and the history tables keeping BCVA, IOP and BP
  pairs on one row. The governance page loads, but its change-request flow is untested. Readback with
  the acuity plugin disabled is still to do (it needs a dev-server restart).

- **Personal forms (third session, 4 Dec 2026; pushed: care `71e7414`, care_fe `f62a668`, vg_care_qgov `41656cb`, vg_care_qgov_fe `df0922f`):** forms are built in CARE's builder at every
  level; the composer only seeds (`POLICY.md`). Doctors and Faculty get Settings → My questionnaires
  (`vg_can_write_personal_questionnaire` in `vg_care_qgov`; care_fe routes `settings/my_questionnaires`;
  `capabilities` returns `governed`, so the builder keeps its Save). Saved answer sets now name their form by
  id (core `vg/core`: a slug is unique per creator only, and a shared slug gave a 500). Checked in the browser
  as `demo.eye.doctor`: create, add a question, save; the form shows in the encounter's picker; save an
  answer set, clear, apply it, submit. Test form `Dry eye follow-up (test)` and set `Dry eye usual (test)`
  are in the dev DB.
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

0. **Forms, owner's order:** (a) one answer set that also carries the prescription and investigation orders
   (the backend's `template_data` already holds `medication_request` and `activity_definition`; only the
   whole-note save skips them), once the owner settles how the OPD note and prescription relate; (b) a
   Questionnaires tab on department and unit pages; (c) an "include form" question type (upstream proposal).
0b. **Calls and boards** (`POLICY.md`, Consultations and calls): in-patient and casualty calls to a department
   or named doctors, with access from sending until the encounter ends, a signed call note with the
   prescription section; then boards (healthcare service sessions, a board encounter per case, a signed outcome
   by any board or referring-department member). OPD cross-referral: check how e-Hospital registration
   creates the new OPD encounter.
1. **With the owner at the keyboard:** Switch user to a second demo user; co-signing and a consultant voiding;
   the change-request flow (`vg_care_qgov_fe`) with a second user.
2. **Readback with `vg_eye_va_fe` disabled** (move it out of `apps/`, restart the dev server).
3. **A death summary template** for the facility (report type `death_summary`), with the owner's content.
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
