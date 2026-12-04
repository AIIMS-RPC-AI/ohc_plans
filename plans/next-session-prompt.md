# Prompt for the next session (updated 4 Dec 2026, after the backlog moved to issues)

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

Codex's last review is in `ohc_plans/plans/codex-review-2026-12-04_022243-IST.md`. Most findings have no
recorded status yet: see issue #13 before acting on any of them.

## Where the work is

- **Backlog:** issues in [`AIIMS-RPC-AI/ohc_plans`](https://github.com/AIIMS-RPC-AI/ohc_plans/issues), on the
  [AIIMS CARE board](https://github.com/orgs/AIIMS-RPC-AI/projects/1). Start from the **Needs owner decision**
  view and the `priority:P1` issues. Read an issue before working on it, and reference it in commits.
- **What is built and checked:** `plans/care-contribution-plan.md` (§6.4, "Phase 4 progress") and the review
  file's follow-up section. The detailed handover this file used to hold is in its git history (before the
  migration of 4 Dec 2026).
- **Running locally:** the backend in Docker with all 5 plugs and the care_fe dev server on `:4000`; start commands
  in `docs/setup.md`. Sign in through the browser as in `AGENTS.md`.
- **Open pull requests:** the CI pilots in `vg_care_sign_fe` and `vg_care_sign`; merging is the owner's.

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
