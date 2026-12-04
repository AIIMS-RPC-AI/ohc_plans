# Who is at the keyboard? Sign-in and step-up on shared ward PCs

Status: **planning**, 4 Dec 2026. Nothing here is built except Switch user (see "Done").

## The problem

Several clinicians share one ward PC during a shift. CARE records the signed-in user as the author of every note,
so work done in someone else's open session is filed under the wrong name. Signing must prove that the person
confirming a note is its author.

Switching must take a few seconds, or people stop doing it.

## Facts about AIIMS PCs (from the owner, 4 Dec 2026)

- **One shared Windows login per PC.**
- **No Bluetooth.**
- **Some have a camera.**
- **Adding a cheap USB fingerprint reader (about ₹500) or an NFC reader is acceptable.**
- **Doctors use their personal phones for sign-in.**
- **Decision (owner, 4 Dec 2026): option A, using Google Authenticator.**

## What the facts rule out

| Option | Why not |
| --- | --- |
| **Passkeys in Windows Hello** (PIN, face or fingerprint) | Windows Hello confirms the *Windows account*, not the person. With one shared login, every enrolled finger and the one PIN open every doctor's passkey on that PC. |
| **Passkeys in the browser profile** | Same problem: the profile is shared. |
| **Phone passkey via QR code** (cross-device) | The browser's own phone sign-in needs Bluetooth on the PC to prove the phone is nearby. |
| **A ₹500 fingerprint reader** | The reader matches through Windows Hello, so it has the shared-account problem above. Matching on our own server would mean storing staff fingerprints: biometric data under the DPDP Act 2023, a liability out of proportion to the benefit. |
| **Tapping a badge by its card number alone** | A card's UID is not a secret and cheap readers can copy it. It can say *who* is signing in (instead of typing a username), but never prove it. |

## Options that work here

| | A. Phone authenticator codes (OTP) | B. FIDO2 NFC card or key | C. AIIMS authenticator app (QR approve) |
| --- | --- | --- | --- |
| **How** | Password, then a 6-digit code from Google or Microsoft Authenticator or FreeOTP | Tap a personal FIDO2 card on the PC's NFC reader, enter its PIN | The PC shows a QR code; the doctor scans it in the app and approves with their phone fingerprint |
| **PC hardware** | None | A PC/SC NFC reader per PC (about ₹2,000-3,000; the ₹500 readers only read card numbers and can't do FIDO2) | None (the PC shows the code; the phone's camera reads it) |
| **Per doctor** | A phone | A FIDO2 card or key (about ₹1,500-3,500), replaced when lost | A phone with the app |
| **Phishing-resistant** | No | **Yes** | Only if the approval is bound to that PC's sign-in session (design work) |
| **Speed** | Slow: password plus code | Fast: tap plus 4-digit PIN | Fast: scan plus fingerprint |
| **Keycloak support** | Built in (OTP) | Built in (WebAuthn) | Custom authenticator (SPI) plus a mobile app: we build and maintain both |
| **Why a short PIN is acceptable** | n/a | The PIN is checked on the card, which locks after a few wrong tries and is useless without the card in hand | The phone's own lock |

## Recommendation

1. **Now, no build, no hardware: option A.** Require an authenticator code for **signing** notes, through Keycloak's
   step-up level. Login can stay password-only, because signing is where identity matters most.
2. **Pilot on one ward: option B.**
   - First check on one PC that Chrome or Edge on Windows signs in with an NFC FIDO2 card through the reader. Windows
     supports this, but confirm it on our model before buying.
   - If it works, B becomes the everyday way to sign in and to switch user: tap and PIN, a few seconds, no typing.
3. **Build option C only if B fails on cost or logistics.** It is the strongest no-hardware option, but it is a
   security product of its own, with a threat model, an external review, Android and iOS builds, and enrolment
   and recovery.
   - Build it as a Keycloak authenticator, not inside CARE. Identity then stays in one place, disabling a user in
     SSO disables the app, and other AIIMS systems can use it.
4. **Never** rely on Windows Hello or the shared browser profile on ward PCs.

The PC camera isn't needed for any option. It would matter only for a reversed C (the PC scans a code on the
phone), which is weaker because a photo of the phone's screen could be replayed.

## Logout in both directions

- **CARE to Keycloak (done):** Switch user and the SSO button end the Keycloak session, through RP-initiated logout
  with `id_token_hint`. Without this, the next SSO click signed the previous user back in. It works with an expired
  hint too (tested on 4 Dec 2026).
- **Keycloak to CARE (to build): back-channel logout.** In the client settings, set the *Backchannel logout URL* to
  a new `vg_care_sso` endpoint.
  - Keycloak then tells CARE when a session ends, for example on logout from another app, an admin ending the
    session, account disablement (offboarding) or the idle timeout. CARE revokes that session's refresh tokens.
  - Until then, a disabled user's CARE tokens keep working until they expire.
  - Prefer back-channel to front-channel. Front-channel loads a hidden page in the browser and often breaks under
    third-party-cookie rules.

## Also to build

- **Idle lock:** after N minutes without input, end the CARE session but keep drafts (the host's
  `endSessionKeepingDrafts`). The screen then offers "Continue as …" or "Switch user".
  - Pick N with the wards. 5-10 minutes is common.
  - A lock that only covers the screen isn't enough while the token sits in `localStorage`.
- **Name on every form:** show the signed-in user's name prominently on note forms, so a wrong session is obvious
  before typing.

## Questions still open

1. ~~Phones~~: answered. Doctors use personal phones, and the owner chose Google Authenticator (option A).
2. **Hardware budget for B:** who pays for readers and cards, and who replaces lost cards (IT or the department)?
3. **Rules for signing:** does the medical records department or legal team set any? For example, which notes need
   a co-signature, or an IT Act digital signature for medico-legal documents.
4. **Who changes the Keycloak realm:** OTP and WebAuthn policies, the step-up flow, the back-channel URL. Is it us
   or AIIMS IT?

## Option A: what it takes (built and tested on local Keycloak, 4 Dec 2026)

- **Keycloak OTP policy:** TOTP, HmacSHA1, 6 digits, 30 seconds (Keycloak's default, which Google Authenticator
  supports).
- **Enrolment:** the "Configure OTP" required action. At their next sign-in each doctor scans a QR code with Google
  Authenticator.
  - Recovery: if a phone is lost or changed, an admin deletes the OTP credential in Keycloak and the doctor enrols
    again. That needs a written procedure for the helpdesk.
- **Step-up for signing:**
  - The browser flow gets a "Level of Authentication" condition: level 1 is the password, level 2 adds the OTP code.
  - The realm maps the `acr` value `signing` to level 2.
  - `vg_care_sign_fe` asks for `acr_values=signing`, and `vg_care_sign` refuses an id_token whose `acr` isn't
    `signing`.
- **Realm changes:** all through `dev/seed_vg_sso_care.sh`, run on 4 Dec 2026 with the owner's OK.
  - The OTP policy was already Keycloak's default.
  - Flow `care-stepup`, bound to the CARE client only:
    - the SSO cookie (an existing sign-in is reused unless a higher level is asked for);
    - level 1, the password, max age 10 h;
    - level 2, the OTP code, max age 0.
  - The client's `acr.loa.map` is `{"signing": "2"}`.
  - The `/sign/callback` redirect URI.
- **Tested live against Keycloak with a synthetic user:**
  - the password is asked once;
  - plain SSO reuses it;
  - the signing step-up asks only for the code, enrolling Google Authenticator the first time;
  - the id_token carries `acr=signing` and a fresh `auth_time`;
  - CARE signed the note (201);
  - a password-only token was refused (403).
- **On a real deployment,** the institute's SMS step from its own browser flow has to be added to level 1. The
  override replaces that flow for this client.

## Done

- **Authenticator code at every signature** (option A): `vg_care_sign` requires `acr=signing` (`VG_SIGN_REQUIRED_ACR`),
  and `vg_care_sign_fe` asks for it. Not yet clicked through in the browser.

- **Switch user** in the user menu (`vg_care_sso_fe` commit `28b8025`, not yet pushed). Tested live on 4 Dec 2026.
