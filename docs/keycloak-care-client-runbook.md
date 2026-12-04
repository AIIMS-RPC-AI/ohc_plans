# Runbook: CARE client and e-signing step-up in the AIIMS Keycloak

**For:** AIIMS IT, who change the production Keycloak (`vg_sso`). We don't touch it (owner's decision, 4 Dec 2026).
**Reference implementation:** `ohc_plans/dev/seed_vg_sso_care.sh`, which does the same on a local realm. Read
it alongside this page; every step below maps to a block there.

Replace `<CARE_URL>` with the CARE frontend's address (for example `https://care.aiims.edu`) and `<REALM>`
with the production realm.

## 1. Client

Create an OpenID Connect client, `care` (or reuse the agreed client ID), with:

| Setting | Value |
| --- | --- |
| Client authentication | Off (public client) |
| Standard flow | On. Direct access grants: off |
| PKCE | `S256` (Advanced → `pkce.code.challenge.method`) |
| Valid redirect URIs | `<CARE_URL>/public/sso/callback` (sign-in), `<CARE_URL>/sign/callback` (e-signing pop-up) |
| Valid post-logout redirect URIs | `<CARE_URL>/*` (Switch user) |
| Web origins | `<CARE_URL>` |

**Client roles:** `doctor`, `nurse`, `staff`. CARE maps them to its Doctor, Nurse and Staff roles
(`SSO_ROLE_MAP` in the `vg_care_sso` plug). Assign them to users or, better, to groups.

## 2. Client scopes

- **Default:** `profile`, `email`, `acr`, `roles`, `basic`, and the scope that carries `group_details`
  (`aiims-minimal` in the realm export). CARE reads every `dept_id` in `group_details` to give
  department access.
- **Optional:** `detail-profile`, which carries `designation` and `employment_type`. CARE requests it
  (`SSO_SCOPE`) and gives doctors of the four Professor grades its Faculty role, which also
  publishes their own departments' forms (`SSO_DESIGNATION_ROLE_MAP`).

## 3. Step-up flow for e-signing

Doctors sign in once with the usual factors and must enter an authenticator-app code (TOTP) at **every**
signature. CARE asks for this with `acr_values=signing`.

Create a top-level flow, `care-stepup`, by copying the realm's current browser flow, then arrange it as:

```text
care-stepup
├── Cookie                                   ALTERNATIVE
└── care-stepup-forms (sub-flow)             ALTERNATIVE
    ├── level 1 (sub-flow)                   CONDITIONAL
    │   ├── Condition - Level of Authentication  REQUIRED   level 1, max age 36000 s (10 h)
    │   ├── Username Password Form           REQUIRED
    │   ├── account-expiry-check-authenticator  REQUIRED   (the realm's own; keep it)
    │   └── <institute SMS OTP authenticator>   REQUIRED   (as in the realm's browser flow today)
    └── level 2 (sub-flow)                   CONDITIONAL
        ├── Condition - Level of Authentication  REQUIRED   level 2, max age 0
        └── OTP Form                         REQUIRED
```

- **Level 1** is the realm's normal sign-in. Copy its steps from the realm's **current** browser flow
  (`browser-expiry` in the February 2026 export): the password form, the account-expiry check, and the SMS
  step, which was added after that export, so its exact authenticator name isn't confirmed here.
  **Leave out the realm's "Conditional 2FA" sub-flow** (OTP whenever a user has one). Without that change,
  a doctor who enrols an authenticator for signing would also be asked for the code at every sign-in. The
  local script has no SMS step, because a synthetic user can't receive one.
- **Level 2** is the TOTP code. A max age of 0 means it is asked every time, even within one sign-in.

**Untested against production.** This flow was tested only on a local realm without the SMS step.
Try it on a staging copy of the realm first.

Then, on the CARE client:
- **Advanced → Authentication flow overrides → Browser flow:** `care-stepup`. This applies to this client
  only. Leave the realm flow alone.
- **Advanced → ACR to LoA mapping:** `signing` → `2`.

**Enrolment:** make sure the **Configure OTP** required action is enabled. A doctor without a code is asked to
scan a QR code with Google Authenticator at their first signature. OTP policy: TOTP, 6 digits, 30 s
(Keycloak's defaults). These are the settings Google Authenticator supports.

## 4. Check it

1. Sign in to CARE with SSO. You should be asked for the password and SMS code only.
2. Sign a note (for example the discharge summary). The pop-up should ask for the authenticator code only.
   A first-time user is asked to enrol it.
3. Sign a second note straight away. The code should be asked for again.
4. In CARE, the signature shows the signer. A sign-in without level 2 is refused (403).
5. Switch user (the user menu) should end the Keycloak session and return to the SSO sign-in page.

## 5. Helpdesk: lost or changed phone

Users → the doctor → **Credentials** → delete the **OTP** credential. At their next signature the doctor
enrols the new phone. No CARE change is needed.

## 6. Later

Back-channel logout. When CARE adds this endpoint, set **Backchannel logout URL** on the client to
`<CARE_URL>`'s API path for it, with "Backchannel logout session required" on. A disabled user's CARE
session then ends at once.
