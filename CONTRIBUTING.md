# Contributing to AIIMS CARE

This is the one guide for everyone, people and agents, working on any of the 16 repos in
[`AIIMS-RPC-AI`](https://github.com/AIIMS-RPC-AI). Other repos link here; they don't keep their own rules.

| Read first | What it holds |
| --- | --- |
| [POLICY.md](POLICY.md) | The rules in force: data, forms, signing, consults, flags, AI, repos |
| [docs/setup.md](docs/setup.md) | Setting up the environment |
| [AGENTS.md](AGENTS.md) | Rules for coding agents, which also apply to people |
| [plans/](plans/) | Designs and decisions; [care-contribution-plan.md](plans/care-contribution-plan.md) is the overall plan |

## The non-negotiables

1. **Synthetic data only.** No real patient data anywhere: code, tests, screenshots, issues, prompts to an AI.
2. **All repos are public.** Never commit or paste passwords, tokens, keys or `.env` contents. Secrets go only in
   git-ignored `ohc_plans/dev/*.local.env` files.
3. **Security problems are reported privately** ([SECURITY.md](SECURITY.md)), never in a public issue.
4. **Clinical content needs a source.** Codes (LOINC, SNOMED) are checked against their source, thresholds cite a
   paper or gazette, and forms and PROMs must be free to use with the licence cited.

## Where things go

- **All issues are filed in [`ohc_plans`](https://github.com/AIIMS-RPC-AI/ohc_plans/issues/new/choose)**, whichever
  repo the code is in. Issues are switched off in the other repos.
- **Everything is tracked on the [AIIMS CARE project board](https://github.com/orgs/AIIMS-RPC-AI/projects)**:
  status, priority, area, who is doing what.
- **Questions and early ideas:** [Discussions](https://github.com/AIIMS-RPC-AI/ohc_plans/discussions) in
  `ohc_plans`. Once one becomes work, it becomes an issue.
- **Code** goes in the repo it belongs to (see the layout in the [README](README.md)).

## How to file an issue

Open [a new issue](https://github.com/AIIMS-RPC-AI/ohc_plans/issues/new/choose) and pick a form:

| Form | Use it for |
| --- | --- |
| Bug | Something that worked, or should work, and doesn't |
| Feature or requirement | A clinical or technical need, with acceptance criteria |
| Clinical form or PROM | A new or changed questionnaire, with its source and licence |
| Policy decision | A question only the owner can decide |
| Upstream (CARE) | A problem or proposal for `ohcnetwork`, drafted here first |

Pick the **area** on the form; a triager sets the matching `area:` label. The form adds the issue to the board.

## How a change gets made

1. **Start from an issue** on the board. If there isn't one, file it first.
2. **Assign yourself** and move it to **In progress**. One person per issue; ask before taking someone else's.
3. **Branch** from the repo's working branch (`main`; `vg/core` in `care` and `care_fe`), named
   `<issue-number>-<short-name>`, for example `42-call-notes`.
4. **Commit** in small steps with clear messages that say what and why. Reference the issue:
   `Part of AIIMS-RPC-AI/ohc_plans#42`.
5. **Run that repo's checks** ([docs/setup.md §7](docs/setup.md#7-run-the-checks-before-a-pull-request)).
6. **Open a pull request** in that repo, with `Closes AIIMS-RPC-AI/ohc_plans#42` in the description and the
   template filled in. Move the issue to **In review**.
7. **Review:** the owner, or a reviewer the owner names for that area, approves it. Reply to every comment, by a
   change or an answer. (Who reviews which area is still to be decided.)
8. **Merge**, which closes the issue and moves it to **Done**.
9. **A decision made along the way** goes into POLICY.md in the same pull request, with the date and who decided.

A change that spans repos has one issue, and one pull request per repo, each linking it.

## Code conventions

- **Everything we add is `vg`-prefixed:** plug and plugin names, i18n keys, link_ids of registered groups,
  permission slugs.
- **Follow each repo's own conventions:** `care` and `care_fe` have their own `AGENTS.md`/`CLAUDE.md`, and their
  rules apply to their plugins (i18next keys, no `any`, no enums, react-hook-form with zod, `node --test`, absolute
  imports across directories).
- **Keep forms short:** about 10-15 questions plus a free-text `other_details`.
- **Port requirements, not code,** from other projects. EMR is MIT, so rewritten logic may be reused.
- **Don't change `reference/`** (read-only clones) or the forks' upstream files without a reason in the issue.

## Upstream (ohcnetwork)

Our work aims to go back to CARE. Pull requests to `ohcnetwork` are opened only when the owner asks. Draft the
issue here first with the **Upstream (CARE)** form.

## Conduct

Be respectful and assume good intent: see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
