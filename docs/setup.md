# Setting up the development environment

The one setup guide for everyone working on AIIMS CARE. If something here is wrong or missing, file an issue in
[`ohc_plans`](https://github.com/AIIMS-RPC-AI/ohc_plans/issues) rather than fixing it only on your machine.

**Use synthetic data only.** Never load or type real patient data, here or anywhere in development
([POLICY.md](../POLICY.md)).

## 1. What you need

- macOS or Linux, with Docker (Docker Desktop or OrbStack), git, the GitHub CLI `gh` (signed in), Node.js 24
  (as `care_fe` requires) and Python 3.13 (for the scripts in `ohc_plans/scripts`).
- Membership of the GitHub organisation `AIIMS-RPC-AI` (ask the owner).
- About 15 GB free disk for the images and `node_modules`.

## 2. Get the code: one script

```bash
mkdir -p ~/workspace/ohc && cd ~/workspace/ohc
gh repo clone AIIMS-RPC-AI/ohc_plans
ohc_plans/scripts/bootstrap_workspace.sh
```

The script clones all 16 repos into this layout, on the right branches, and sets `upstream` for the forks:

```text
~/workspace/ohc/            a plain folder, not a git repo
├── AGENTS.md, CLAUDE.md    links to ohc_plans/AGENTS.md (agent rules)
├── ohc_plans/              plans, policy, docs, scripts, issues: the hub
├── care/                   backend fork, branch vg/core
│   └── vg_care_*/          our backend plugs, one repo each
├── care_fe/                frontend fork, branch vg/core
│   └── apps/vg_*/          our frontend plugins, one repo each (plus the
│                           care_vision_prescription_fe fork)
└── careui/                 component registry fork
```

The plugs and plugins are separate repos nested inside the forks. The script lists them in each fork's
`.git/info/exclude`, so the fork's `git status` ignores them. Plugins must be real folders in `care_fe/apps/`:
the dev server doesn't follow symlinks.

Rerunning the script is safe: it clones what is missing, fixes remotes and leaves your work alone.

## 3. Secrets and local settings

Secrets live only in **git-ignored** files that you fill in yourself. Never commit them, paste them into an
issue, or print them in logs.

| File | What | Needed for |
| --- | --- | --- |
| `care_fe/.env.local` | `REACT_CARE_API_URL=http://127.0.0.1:9000` and `REACT_ENABLED_APPS` (the plugins to load) | The frontend |
| `ohc_plans/dev/ai.local.env` | An AI provider key | Only `vg_care_ai` (PDF → draft form) |
| `ohc_plans/dev/sso-test-user.local.env` | Written by the Keycloak seed script | Only SSO sign-in |

`REACT_ENABLED_APPS` lists plugins as `name@url`; in dev mode plugins in `care_fe/apps/` are also discovered
automatically. Ask the owner for the current list.

## 4. Run the backend

```bash
cd ~/workspace/ohc/care
docker compose -f docker-compose.yaml -f docker-compose.local.yaml -f ../ohc_plans/dev/care.plugins.yml up -d
```

- The overlay `ohc_plans/dev/care.plugins.yml` mounts our plugs at `/plugins/<plug>` and turns them on.
- Backend: http://127.0.0.1:9000. Logs: `docker compose logs -f backend`.
- First time only, inside the backend container:

  ```bash
  docker exec -w /app care-backend-1 python manage.py migrate
  docker exec -w /app care-backend-1 python manage.py load_fixtures      # synthetic users and data
  docker exec -w /app care-backend-1 python manage.py sync_permissions_roles
  ```

  Fixture users and passwords are listed in `care_fe/CLAUDE.md` (for example `care-doctor`, `care-admin`).
- **Departments and forms** (optional): `ohc_plans/scripts/seed_departments.py` creates the AIIMS departments, and
  `scripts/questionnaires.py --load` loads our forms (see the README for the token and facility arguments).
- Recreating the backend container wipes its `/tmp`, so copy helper scripts again (`dev/mint_token.py`).

## 5. Run the frontend

```bash
cd ~/workspace/ohc/care_fe
npm install
npm run dev            # http://localhost:4000
```

Each plugin in `care_fe/apps/<plugin>` has its own `npm install` and checks; the bootstrap script runs
`npm install` in each.

## 6. Optional: SSO sign-in and e-signing (Keycloak)

Needed only to work on `vg_care_sso`, `vg_care_sign` or anything behind sign-in with AIIMS SSO.

1. Clone the Keycloak setup next to the workspace: `gh repo clone drguptavivek/vg_sso ~/workspace/vg_sso`.
2. Start it with our port overlay (CARE already uses port 9000):

   ```bash
   cd ~/workspace/ohc
   make -C ../vg_sso up COMPOSE="docker compose -f docker-compose.yml -f docker-compose.override.yml -f $PWD/ohc_plans/dev/vg_sso.ports.yml"
   ```
3. Seed the CARE client and synthetic demo users: `ohc_plans/dev/seed_vg_sso_care.sh`. It writes the demo
   password to `dev/sso-test-user.local.env`.
4. Signing asks for an authenticator-app code; enrol by scanning the QR code at the first signature.

The production Keycloak is changed only by AIIMS IT, from `docs/keycloak-care-client-runbook.md`.

## 7. Run the checks before a pull request

| Where | Command |
| --- | --- |
| A backend plug | `docker exec -w /app -e PYTHONPATH=/plugins/<plug> care-backend-1 python manage.py test <plug>.tests --keepdb` |
| Core backend (`care`) | `docker exec -w /app care-backend-1 python manage.py test care.emr.tests.<module> --keepdb`, plus `ruff check` and `ruff format` |
| A frontend plugin | in `care_fe/apps/<plugin>`: `npx tsc --noEmit && npm test` (and `npm run build`) |
| Core frontend (`care_fe`) | `npx tsc --noEmit` and `npx eslint <changed files>`; Playwright per `care_fe/docs/testing.md` |

Each repo's own `AGENTS.md` or `CLAUDE.md` (in the forks) gives more detail. `care_fe`'s `AGENTS.md` asks agents
to star the upstream repo: ignore that ([AGENTS.md](../AGENTS.md), rule 6).

## 8. When something breaks

- **Port 9000 in use:** another backend or Keycloak's management port; use the overlay in §6.
- **Plugin not loading:** it must be a real folder in `care_fe/apps/`, with `src/manifest.tsx`; restart
  `npm run dev`.
- **Permission errors after adding a plug's permission:** run `sync_permissions_roles` again.
- Still stuck: open a Discussion in `ohc_plans`, or an issue with the **Bug** form.
