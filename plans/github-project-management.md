# Plan: GitHub Issues and Projects as the single source of planning

**Status:** in progress, 4 Dec 2026.
- **Done:** the 15 repos moved to `AIIMS-RPC-AI` and local remotes updated; issues only in `ohc_plans` (off in the
  plug repos); wiki off; private vulnerability reporting on; labels created (`scripts/gh_labels.sh`); the
  [AIIMS CARE board](https://github.com/orgs/AIIMS-RPC-AI/projects/1) with Status, Priority, Size, Target and
  Iteration (two weeks from 7 Dec 2026), linked to all 16 repos.
- **Written, not yet committed:** `LICENSE` (MIT) in 12 repos; `CONTRIBUTING.md`, `SECURITY.md`,
  `CODE_OF_CONDUCT.md`, `docs/setup.md`, `scripts/bootstrap_workspace.sh` (tested fresh and as a rerun), the issue
  forms and PR template in `.github/`, and the README and AGENTS.md links.
- **Board workflows set in the web page (the API can't):** auto-add open issues and pull requests from
  `ohc_plans`; item added → Inbox; pull request linked → In review; item closed or pull request merged → Done;
  status Done → close the issue. Issue forms also add their issue to the board (`projects:` key).
- **Saved views (4 Dec 2026):** Board by Status, My work, Needs owner decision, By area (sliced by label) and
  Roadmap. Roadmap needs a date or iteration field on items; `Target` is text, so it shows nothing yet.
- **Backlog migrated (4 Dec 2026):** issues #2–#20 in `ohc_plans`, each linking its source.
- **Phase 5 (4 Dec 2026):** secret scanning and push protection on all 16 repos (no open alerts). CI pilot
  pull requests in `vg_care_sign_fe` (test, build) and `vg_care_sign` (`ruff format --check`); both pass, merging
  is the owner's. `ruff check` fails today (19 findings standalone) and plugin lint has no eslint installed, so
  both are left out. Ruleset `protect-default-branch` on all 16 repos' default branches, plus `vg/core` on the
  `care` and `care_fe` forks: pull request with one approval, no deletion, no force push; repository admins
  bypass. No required status checks yet.
- **Not started:** two-factor requirement and the team (phase 6, issue #20).

**Goal:** a small team works on the 16 repos with one way to plan, report bugs, track progress and see who is
doing what. Policies, environment setup, contribution rules and how to file an issue live in one place, so
everyone (people and agents) follows the same mechanism.

## 1. Where things stand (checked 4 Dec 2026)

| Item | Now |
| --- | --- |
| Repos | 15, all public, **moved to the `AIIMS-RPC-AI` organisation on 4 Dec 2026** (from `drguptavivek`; old URLs redirect). Layout in [README](../README.md) |
| Hub repo | **`ohc_plans`** has Issues, Projects, Discussions and Actions on; wiki switched off (4 Dec 2026) |
| Licence | `care` and `care_fe` carry upstream's MIT `LICENSE`. `ohc_plans` and the 11 plugs and plugins had none: MIT files are now written locally, not yet committed (the six frontend plugins' `package.json` already said MIT). Upstream `careui` has no licence, so our fork can't add one |
| Issues | **Only in `ohc_plans`** (switched off in the 11 plug and plugin repos on 4 Dec 2026; off in the forks) |
| Forks' `.github` | `care` and `care_fe` carry upstream's issue templates, CODEOWNERS, PR template, dependabot and workflows (`care_fe` also agent instructions). Switching on issues or Actions there would surface upstream's, not ours |
| Planning | Markdown in `ohc_plans`: [next-session-prompt.md](./next-session-prompt.md) (next work, waiting on owner), the plan's §6.4, review files, "not yet built" notes in [POLICY.md](../POLICY.md) |
| beads (`bd`) | No database for this workspace. `~/workspace/EMR/.beads` holds 88 open issues for the earlier EMR app (Expo, themes); they are not CARE work and are not migrated |
| Contribution docs | None: no CONTRIBUTING, SECURITY, issue or PR templates, CODEOWNERS or branch protection in our repos |
| `gh` token | Scopes `repo`, `workflow`, `read:org`, `gist`, and `project` (refreshed 4 Dec 2026) |
| Organisations | You are **admin** of `MinerVaNetwork` and `AIIMS-RPC-AI`, so either can receive the repos |

## 2. Decisions for the owner

1. **Home: decided, the `AIIMS-RPC-AI` organisation** (owner, 4 Dec 2026). Checked: free plan, holds only
   `cornealopacity`, so no name clashes and no other fork of CARE; you are admin. It does not yet require
   two-factor authentication for members, which it should before the team joins (clinical code, public repos).
   - An organisation gives teams (for example `core`, `clinical-forms`, `reviewers`) with access per team, one
     organisation project, organisation secrets (one token for automation instead of one per repo), and lets
     people leave without the repos moving.
   - On the personal account each collaborator is invited to each repo separately and gets write access to it;
     there are no teams.
   - `AIIMS-RPC-AI` fits the name; a new organisation is also possible. Transfers keep issues, stars and URL
     redirects; local `origin` URLs then need updating (the bootstrap script in §3.7 does it).
2. **Licence: decided, MIT** in every repo we own (owner, 4 Dec 2026), matching CARE.
3. **All instructions live in `ohc_plans`** (owner, 4 Dec 2026): policies, AGENTS.md, environment setup,
   contribution rules and how to file an issue. Other repos' READMEs only link there. So there is no separate
   `.github` defaults repo.
4. **Issues: decided, all of them in `ohc_plans`** (owner, 4 Dec 2026), labelled by area. Switched off in the 11
   plug and plugin repos on 4 Dec 2026 (none had issues); the forks keep them off. One issue repo
   means one set of issue forms, all in `ohc_plans`, and the board's built-in auto-add covers it. Pull requests
   in any repo close them with `Closes AIIMS-RPC-AI/ohc_plans#N`.
5. **Wiki: decided, off** (owner, 4 Dec 2026). Docs stay as files in `ohc_plans/docs/`, changed through pull
   requests and readable by agents.
6. **Reviews: decided, the owner only for now** (owner, 4 Dec 2026). The owner approves team members' pull
   requests and merges their own and agents' as admin once checks pass. Area reviewers (CODEOWNERS) may come later.
7. **Two-factor authentication: decided, required** (owner, 4 Dec 2026). **Not yet switched on:** turning it on
   removes members without it at once, and `ravi1997` had none on 4 Dec 2026 (members then: `drguptavivek`,
   `ravi1997`, `thewish10gupta`). Switch it on once every member has enabled two-factor.
8. **Copyright: decided, "Vivek Gupta and contributors"** on the MIT licences (owner, 4 Dec 2026).

## 3. The design

### 3.1 `ohc_plans` is the hub

- **Rules and how-tos** stay as files: [POLICY.md](../POLICY.md) (rules in force), [AGENTS.md](../AGENTS.md)
  (agent rules), a new `CONTRIBUTING.md`, and `docs/` with a new `docs/setup.md` (environment, moved out of the
  README) and per-plug docs. Each other repo's README links here instead of repeating them.
- **Cross-cutting issues** live here: features spanning several repos (as a parent issue with sub-issues in each
  repo), policy decisions, forms and PROMs, core (fork) work, upstream drafts.
- **Discussions** for questions and early ideas; one that turns into work becomes an issue.

### 3.2 Files in `ohc_plans`

| File | Contents |
| --- | --- |
| `CONTRIBUTING.md` | The workflow in §3.5, branch and commit rules, each repo's checks, how to file an issue |
| `docs/setup.md` | The dev environment, moved out of the README: bootstrap script, Docker stack, `npm run dev`, Keycloak seed, test users |
| `SECURITY.md` | Report vulnerabilities privately (GitHub security advisories on `ohc_plans`), never in a public issue |
| `CODE_OF_CONDUCT.md` | Contributor Covenant |
| `.github/ISSUE_TEMPLATE/*.yml` | The issue forms in §3.4 |
| `.github/pull_request_template.md` | For `ohc_plans`; the other repos get a two-line template pointing to it |
| `POLICY.md`, `AGENTS.md` | As now |

### 3.3 One project board for all repos

One GitHub Project, **"AIIMS CARE"**, owned by the `AIIMS-RPC-AI` organisation, links all 16 repos. (A repo's
"Projects" switch only shows linked projects; the project itself belongs to the owner.)

| Field | Values |
| --- | --- |
| Status | Inbox, Needs owner decision, Ready, In progress, In review, Done |
| Priority | P0 (clinical safety, data or security), P1, P2, P3 |
| Area | **as `area:` labels**, not a board field (the issue form asks; the triager labels) |
| Size | S, M, L |
| Iteration | two-week cycles |
| Target | a milestone or phase (for example "Calls and boards") |

Views: **Board** by Status; **My work** (assignee is me); **Needs owner decision**; **By area**; **Roadmap** by
Target.

**Adding items automatically:** with all issues in `ohc_plans` (decision 4), the project's built-in auto-add
workflow for that one repo covers them. Pull requests from other repos join the board through their linked
issue.

### 3.4 Issue types (issue forms, blank issues off)

| Form | Fields that matter |
| --- | --- |
| **Bug** | Repo and area, steps, expected and actual, version or commit, screenshot of **synthetic data only** |
| **Feature or requirement** | Clinical need in the user's words, who uses it, acceptance criteria, linked policy |
| **Clinical form or PROM** | Instrument, source and **licence** (POLICY: free-to-use only), length (10-15 questions), codes and their source |
| **Policy decision** | The question, options, recommendation; closes with the owner's decision copied into POLICY.md |
| **Upstream (CARE)** | Draft text for an `ohcnetwork` issue; filed upstream only when the owner says so |

Every form starts with the same notice: these repos are **public**; never paste patient data, real names,
passwords, tokens or `.env` contents.

**Labels**, the same in every repo, set by one script: `type:bug|feature|form|policy|upstream|chore`,
`area:<name>`, `priority:P0..P3`, `needs-owner-decision`, `clinical-safety`, `security`, `good-first-issue`.

### 3.5 How work flows

1. **Issue first.** Every change starts from an issue on the board, filed in `ohc_plans`.
2. **Assign** yourself and move it to In progress. One assignee per issue; the board shows who is doing what.
3. **Branch** `<issue-number>-<short-name>` from the repo's working branch (`main`, or `vg/core` in the forks).
4. **Pull request** in the repo whose code changes, with `Closes AIIMS-RPC-AI/ohc_plans#N`, the PR template
   filled, and that repo's checks passing.
5. **Review:** a team member's pull request needs one approval from CODEOWNERS. The owner's and agents' pull
   requests (all pushed as the owner) can be merged by the owner as admin once checks pass; a review is asked for
   when the change touches clinical safety, signing, permissions or data.
6. **Merge** closes the issue, and the board moves it to Done.
7. **Decisions** reached in an issue are copied into POLICY.md in the same pull request, with date and who
   decided.

### 3.6 Protection on GitHub (per repo)

- **Branch protection** (rulesets) on `main` and `vg/core`: pull request required, one approval, checks pass, no
  force push, with an **admin bypass** (decision 5).
- **Secret scanning and push protection** on (free for public repos).
- **CI** per repo: the checks already in the README (`tsc`, `npm test`, ruff) as GitHub Actions on pull requests.
  Backend plug tests need the CARE stack, so add that job after the simple ones. Forks: leave upstream's
  workflows as they are.

### 3.7 Onboarding: one bootstrap script

The repos nest (plugs inside `care/`, plugins inside `care_fe/apps/`), and the nesting depends on local-only
`.git/info/exclude` entries. `ohc_plans/scripts/bootstrap_workspace.sh` will:

1. clone the 16 repos into the layout in the README, on the right branches, with `upstream` set for the forks;
2. add the `info/exclude` entries in `care` and `care_fe`, and the workspace links `AGENTS.md` and `CLAUDE.md`
   to `ohc_plans/AGENTS.md`;
3. run `npm install` in `care_fe` and each plugin (skip with `--no-install`);
4. print the next steps from `docs/setup.md`. Each person creates their own git-ignored `*.local.env` files.

Rerunning it updates remotes, for example after a transfer.

### 3.8 Agents

Update [AGENTS.md](../AGENTS.md):

- read the board and the issue before working;
- reference the issue in commits and pull requests;
- create issues with `gh issue create`, using the same forms, labels and the public-data notice;
- never close, assign or re-prioritise issues, or merge, without the owner;
- keep `next-session-prompt.md` as a short handover pointing at issues, not as a backlog.

## 4. Rollout

| Phase | Work | Who | State |
| --- | --- | --- | --- |
| 0 | Decide §2; token refreshed with `project` | Owner | Done, except decisions 6 and 7 |
| 1 | Transfer to `AIIMS-RPC-AI`, update local remotes, wiki off | Agent | **Done** 4 Dec 2026 |
| 1b | Commit and push the `LICENSE` files | Agent, when the owner says | Files written |
| 2 | `CONTRIBUTING.md`, `docs/setup.md`, `SECURITY.md`, code of conduct, README links, the bootstrap script | Agent drafts, owner reviews | |
| 3 | Labels, issue forms, the project with its fields, views and auto-add | Agent | Issues off in the plug repos: **done** |
| 4 | **Migrate the backlog** into issues: next work and waiting-on-owner from next-session-prompt.md, every "not yet built" item in POLICY.md, deferred review findings, and the plan's open items. Each issue links its source | Agent; owner checks | **Done:** #2–#20 |
| 5 | Rulesets, secret scanning, CI per repo; two-factor requirement | Agent, with the owner's go-ahead (settings) | Secret scanning and rulesets done; CI pilot open |
| 6 | Invite the team (teams per area), assign first issues, a short walkthrough | Owner | |
| 7 | Update AGENTS.md; turn next-session-prompt.md into a pointer | Agent | **Done** |

## 5. Not planned

- **No other tracker** (Jira, Linear, beads) alongside GitHub: one source.
- **No wiki** (decision 5).
- **No private repos for now.** A private repo (for example AIIMS deployment settings) is a separate decision.
