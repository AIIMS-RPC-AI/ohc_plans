# Prompt for the next session (written 4 Dec 2026)

Copy everything below the line into a new session started in `~/workspace/ohc`.

---

You are continuing work on CARE (OHC EMR), extended for AIIMS New Delhi. Clinical scope only: the HMIS
(e-Hospital) owns registration, ADT, billing, pharmacy and labs.

Read these first:
1. `AGENTS.md`, for the rules and gotchas.
2. `ohc_plans/README.md`, for the layout, the plugs and how to run them.
3. `ohc_plans/POLICY.md`, for the policies in force.
4. `ohc_plans/plans/care-contribution-plan.md` §6.4 and "Phase 4 progress".

Leave Codex's last review alone: it is done. Its fixed and deferred findings are in
`ohc_plans/plans/codex-review-2026-12-04_022243-IST.md`.

## State at handover

- All 14 repos are committed and pushed and in sync with `origin`:
  - `care` and `care_fe` on `vg/core`;
  - `ohc_plans` on `main`;
  - 11 public plugin repos on `main`.
- **Backend tests pass:** vg_care_task 15, vg_care_qgov 22, vg_care_sign 29.
- **Frontend tests pass:** care_fe unit 67, vg_eye_va_fe 18, and every plugin's own tests.
- The backend runs in Docker with all 5 plugs (start command in the README).
- The care_fe dev server (`:4000`) may not be running. Start it if you need the UI.

## Waiting on the owner (ask; don't assume)

1. ~~Keycloak `/sign/callback`~~: done on 4 Dec 2026, with the authenticator-code step-up
   (`plans/shared-pc-identity.md`). The old note follows: re-running `ohc_plans/dev/seed_vg_sso_care.sh` adds the redirect URI that step-up
   signing needs. It changes realm security, so get an explicit OK first.
2. **Anthropic key.** The owner copies it into the git-ignored `ohc_plans/dev/ai.local.env`; never read `.env`
   files. Then add an `env_file` for it to `dev/care.plugins.yml` for `vg_care_ai`.
3. **Gemini.** The owner names the GCP service-account file.
4. **Form-publishing rule.** Today only Form Publisher, Admin and Facility Admin can publish. The owner hasn't
   confirmed this is what they want.
5. **Consult targets.** Non-clinical consult targets should be deactivated; the owner hasn't decided which.

## Next work, in order

1. **Check in the browser** what so far has only unit tests:
   - acuity flag badges, and the logMAR readback in `vg_eye_va_fe`;
   - the readback with that plugin disabled;
   - the history table keeping a note's paired OD/OS and BP readings on one row;
   - the governance UI (`vg_care_qgov_fe`);
   - once item 1 above is approved, step-up signing end to end.
2. **Fix the deferred review items needed before clinical use:**
   - addenda after discharge are blocked (N2);
   - an addendum should need the same step-up sign-in (11);
   - there is no way to supersede a signature made in error (N3).
3. **Write docs in `ohc_plans/docs/`**, one technical and one operational page per plug:
   - what it does and its config;
   - permissions and roles;
   - known limits.
4. **Draft upstream issue text** (don't file it) for review findings 1, 7, 14 and 31, which are in CARE core.

## Decisions already made (don't reopen)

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
