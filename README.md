# OHC workspace

Everything for building a composable EMR by extending [CARE](https://github.com/ohcnetwork), the EMR from Open
Healthcare Network. The work happens in forks, and changes go back upstream as pull requests.

This folder is a small git repo for notes and plans only. Each repo inside it is a separate git repo, ignored by
this one.

## Layout

| Path | What | `origin` | `upstream` | Branch |
| --- | --- | --- | --- | --- |
| `care/` | Backend (Django) | `drguptavivek/care` | `ohcnetwork/care` | `develop` |
| `care_fe/` | Frontend (React, Vite) | `drguptavivek/care_fe` | `ohcnetwork/care_fe` | `develop` |
| `care_fe/apps/<plugin>/` | **Our plugins**, one git repo each | `drguptavivek/<plugin>` | none | `main` |
| `careui/` | Shared component registry (`careui.ohc.network`) | `drguptavivek/careui` | `ohcnetwork/careui` | `main` |
| `reference/` | Read-only clones to learn from (see below) | `ohcnetwork/*` | none | default |
| `plans/` | Plans and decisions | this repo | none | `main` |

**Plugins must be real folders inside `care_fe/apps/`.** The dev server finds plugins only there and does not
follow symlinks. `care_fe/.git/info/exclude` lists `/apps/`, so they never show up in care_fe's git status.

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
- **The plan:** [plans/care-contribution-plan.md](plans/care-contribution-plan.md).

## Related folders outside this one

- `~/workspace/EMR`: the old EMR component library, tagged `pre-care`. Use it only as a source of specifications:
  catalog designs, clinical rules and safety criteria.
- `~/workspace/vcms-app`: the offline phone app. It keeps its own vendored copy of EMR packages.
