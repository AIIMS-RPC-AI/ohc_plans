# ohc_plans

Plans and workspace notes for building a composable EMR by extending [CARE](https://github.com/ohcnetwork), the EMR
from Open Healthcare Network. The work happens in forks, and changes go back upstream as pull requests.

**Working on this project?** Start with [CONTRIBUTING.md](CONTRIBUTING.md) (how we work, how to file an issue),
[docs/setup.md](docs/setup.md) (the environment: one bootstrap script) and [POLICY.md](POLICY.md) (the rules in
force). All issues live in this repo; progress is on the
[AIIMS CARE board](https://github.com/orgs/AIIMS-RPC-AI/projects/1). Security problems:
[SECURITY.md](SECURITY.md).

This repo lives at `~/workspace/ohc/ohc_plans/`. `~/workspace/ohc` is a plain folder, not a git repo. Every folder
inside it is a standalone git repo. Paths below are relative to `~/workspace/ohc`.

## Layout

| Path | What | `origin` | `upstream` | Branch |
| --- | --- | --- | --- | --- |
| `ohc_plans/` | This repo: plans, decisions, agent rules | `AIIMS-RPC-AI/ohc_plans` | none | `main` |
| `care/` | Backend (Django) | `AIIMS-RPC-AI/care` | `ohcnetwork/care` | `vg/core` (our work), `develop` |
| `care/<plug>/` | **Our backend plugs**, one git repo each | `AIIMS-RPC-AI/<plug>` | none | `main` |
| `care_fe/` | Frontend (React, Vite) | `AIIMS-RPC-AI/care_fe` | `ohcnetwork/care_fe` | `vg/core` (our work), `develop` |
| `care_fe/apps/<plugin>/` | **Our frontend plugins**, one git repo each | `AIIMS-RPC-AI/<plugin>` | none | `main` |
| `careui/` | Shared component registry (`careui.ohc.network`) | `AIIMS-RPC-AI/careui` | `ohcnetwork/careui` | `main` |
| `reference/` | A plain folder of read-only clones to learn from (see below) | `ohcnetwork/*` | none | default |

**Plugins must be real folders inside `care_fe/apps/`.** The dev server finds plugins only there and does not
follow symlinks. `care_fe/.git/info/exclude` lists `/apps/`, so they never show up in care_fe's git status.

**Backend plugs** live in `care/<plug>/` and are listed in `care/.git/info/exclude`. The dev overlay mounts them at
`/plugins/<plug>`. All plugin repos are public.

| Backend plug | Frontend plugin | What |
| --- | --- | --- |
| `vg_care_sso` | `vg_care_sso_fe` | Keycloak SSO sign-in |
| `vg_care_ai` | (in care_fe core) | PDF → draft questionnaire (Claude or Gemini); needs a key in `dev/ai.local.env` |
| `vg_care_sign` | `vg_care_sign_fe` | Signing and co-signing with step-up SSO, record locks, addenda |
| `vg_care_qgov` | `vg_care_qgov_fe` | Form Editor and Form Publisher roles, change requests, publishing |
| `vg_care_task` | `vg_care_task_fe` | Follow-up tasks with a due date, created from a note's `vg_followup` group |
| none | `vg_annotation_fe` | Image annotation in the file gallery |
| none | `vg_eye_va_fe` | Paired OD/OS visual acuity → logMAR, with advisory WHO and LVA flags |
| none | `care_vision_prescription_fe` | Spectacle and contact-lens prescription (FHIR VisionPrescription). An `ohcnetwork` plugin used as-is: a fork, so not `vg`-prefixed; `upstream` is set |

## Running locally

Full setup, from a clean machine: [docs/setup.md](docs/setup.md). Day to day:

```bash
cd care && docker compose -f docker-compose.yaml -f docker-compose.local.yaml -f ../ohc_plans/dev/care.plugins.yml up -d backend celery
cd care_fe && npm run dev        # http://localhost:4000, API at http://127.0.0.1:9000
```

- **Plug tests:**
  `docker exec -w /app -e PYTHONPATH=/plugins/<plug> care-backend-1 python manage.py test <plug>.tests --keepdb`.
- **Frontend plugin checks**, in `care_fe/apps/<plugin>`: `npx tsc --noEmit && npm test`.
- **Dev API token:** see the header of `dev/mint_token.py`.
- **Keycloak realm and test user:** `dev/seed_vg_sso_care.sh`, `dev/vg_sso.ports.yml` and the git-ignored
  `dev/sso-test-user.local.env`.

## Questionnaire generators

`scripts/questionnaires*.py` build our forms as JSON in `templates/questionnaires/`. `--load` upserts them through the
API:

```bash
python3 scripts/questionnaires.py --load --api http://127.0.0.1:9000 --token "$TOKEN" --facility <uuid>
```

| Script | Forms |
| --- | --- |
| `questionnaires.py` | Entry point, plus OPD and IPD notes |
| `questionnaires_prom.py` | PROMs: PHQ, AUDIT, RAND-36, IND-VFQ-33 |
| `questionnaires_safety.py` | Pharmacovigilance and patient-safety incidents |
| `questionnaires_mlc.py` | Medico-legal cases |
| `questionnaires_consult.py` | Cross-consults |
| `questionnaires_carelevel.py` | Care level |
| `questionnaires_eye.py` | Eye: visual acuity, cataract |
| `questionnaires_neurosurgery.py` | Neurosurgery notes, anaesthesia and recovery records |
| `questionnaires_followup.py` | The shared follow-up block |

`answer_templates.py` drafts neurosurgery answer templates, and `seed_departments.py` creates departments from the vg_sso realm export.

## Reference clones

| Repo | Why |
| --- | --- |
| `reference/care_scaffold` | The official plugin starting point: agent skills and templates |
| `reference/care_vision_prescription_fe` | A registered question group with UI copied from careui, scoped CSS and plugin-local checks |
| `reference/care_io_balance_fe` | A registered group plus an encounter tab and component Observations |
| `reference/skills` | Maintainer review skills (`care-review` and others) |

Update them with `git -C reference/<repo> pull`. Never commit to them.

## Day to day

- **Sync a fork before starting:** `git -C care_fe fetch upstream && git -C care_fe rebase upstream/develop`, then
  `git -C care_fe push origin develop`.
- **One branch per pull request.** In care_fe, name it `issues/{#}/{name}` (care_fe `AGENTS.md`).
- **Before a pull request:** run the plugin's or repo's own `typecheck`, `lint`, `build` and tests, then the
  `care-review` skill.
- **Policies in force:** [POLICY.md](POLICY.md).
- **The plan:** [plans/care-contribution-plan.md](plans/care-contribution-plan.md).
- **The note template standard:** [plans/note-template-standard.md](plans/note-template-standard.md).
- **Latest review:** [plans/codex-review-2026-12-04_022243-IST.md](plans/codex-review-2026-12-04_022243-IST.md), with
  its prompt in [plans/codex-review-prompt.md](plans/codex-review-prompt.md).
- **Sign-in on shared PCs (planning):** [plans/shared-pc-identity.md](plans/shared-pc-identity.md).
- **Next session:** [plans/next-session-prompt.md](plans/next-session-prompt.md).

**Agents:** `~/workspace/ohc/AGENTS.md` and `~/workspace/ohc/CLAUDE.md` are symlinks to [AGENTS.md](AGENTS.md), so a
session started in `~/workspace/ohc` or any repo below it picks up the workspace rules. On a new machine, recreate
them:

```bash
cd ~/workspace/ohc && ln -s ohc_plans/AGENTS.md AGENTS.md && ln -s ohc_plans/AGENTS.md CLAUDE.md
```

## Related folders outside `~/workspace/ohc`

- `~/workspace/EMR`: the old EMR component library, tagged `pre-care`. Use it only as a source of specifications:
  catalog designs, clinical rules and safety criteria.
- `~/workspace/vcms-app`: the offline phone app. It keeps its own vendored copy of EMR packages.
