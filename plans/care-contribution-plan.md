# Plan: build a composable EMR by extending CARE

**Status:** draft v2. Phase 0 is done (4 Dec 2026): CARE runs locally and the open items are verified (§6.1).
**Date:** 3 December 2026.
**Supersedes:** `EMR/docs/plans/react-native-web-only.md` (in `~/workspace/EMR`, tag `pre-care`). This plan moved
from `EMR/docs/plans/` to the `ohc_plans` repo (`~/workspace/ohc/ohc_plans/`) on 3 Dec 2026; see its [README](../README.md).

**Reviews folded into v2:**
- Codex Sol;
- Fable;
- Gemini Carbon;
- a survey of all 90 `ohcnetwork` repos.

§10 records where the reviews disagreed and how this plan settled it.

**What changed from v1:**
- **Talk to the maintainers before building.** This now comes before the pilot.
- **Add a "configuration only" route.** IOP can be captured and trended with no code.
- **Make the pilot smaller:** distance visual acuity only, using the catalog's full notation set.
- **Scaffold from `care_scaffold`, and run checks inside the plugin.** Dev mode hides build failures.
- **Correct the storage and print facts:**
  - registered groups print as flat question-and-answer lists;
  - Observations are stamped with server time;
  - validation runs only in the browser;
  - drafts stay in the browser (**corrected 4 Dec 2026:** server drafts also exist; see §6.1).
- **Fix the gap map:**
  - trend charts exist and are being rebuilt upstream (`care_fe#17529`);
  - triage, labs and queues are partial, not missing;
  - the first map covers only eye care, about 10 items.
- **Licence:** the EMR repo is now MIT-licensed (3 Dec 2026), so logic derived from it can go into CARE's MIT repos.

## 1. Goal and decision

The owner's goal is **a composable EMR with the facilities a doctor expects**.

**Scope (owner, 3 Dec 2026):** the **clinical part** of CARE.
- **In scope:**
  - capturing clinical data;
  - storing it as coded, structured records;
  - making it meaningfully available, as a **clinical data repository**, to colleagues treating the same patients.
- **Out of scope, for now:** registration, scheduling, ordering workflows, billing, inventory and pharmacy.
- **The hospital already runs an HMIS** for the patient registry and patient movement: admission, ward transfer and
  discharge. CARE receives patients and those events from the HMIS (§12, R11), rather than recording them itself.

Everything in this plan and in [note-template-standard.md](./note-template-standard.md) together forms the owner's
wish list. §12 indexes it.

The decision:
- Build it on **CARE**, Open Healthcare Network's EMR.
- Work in the forks in the `AIIMS-RPC-AI` organisation (`care`, `care_fe` and `careui`; moved from
  `drguptavivek` on 4 Dec 2026) and send changes upstream. The owner shares the maintainers' approach and
  expects their support.

What follows from that:
- **No more three-renderer work in this repo.** It is tagged `pre-care` and kept as a source of specifications:
  catalog designs, clinical rules, and the safety criteria in RULES.md C1 and K1–K8.
- **Code follows CARE's conventions, not this repo's.** Requirements are ported; code is not.
- **vcms-app keeps its vendored copy.** It is still needed for offline work on individual phones; see §2.5.
  **Confirmed by the owner on 3 Dec 2026.**

## 2. What CARE provides

### 2.1 Backend (`care`, Django)

- **About 60 resources shaped like FHIR** in `care/emr/resources`. There is **no VisionPrescription resource**.
- **Extensions** (`care/emr/extensions/base.py:10-21`): fields defined by a JSON schema, owned by `core` or a
  `plug`. They attach to account, encounter, patient, facility, schedule, resource request, payment
  reconciliation, product and supply resources.
- **Plugs:** the loader is in `care/plugs/` (`manager.py`, `plug.py`). Plugs are installed through
  `plug_config.py` and `install_plugins.py`.
- **When questionnaire answers become Observations:** only when a question carries a `code` (LOINC or SNOMED). A
  group marked `is_component` becomes one panel Observation (`care/emr/resources/questionnaire/utils.py:444-480`).
- **Timing:** each emitted Observation is stamped `effective_datetime = timezone.now()` (`utils.py:421`), the
  **server time**, not when the measurement was taken.
- **Validation:** the server does not check group structure yet (`questionnaire/spec.py:167`,
  `# TODO : Add validation later`).

### 2.2 Frontend (`care_fe`)

- **Stack:** React 19 on the browser DOM, Vite, Tailwind v4, shadcn on Base UI, TanStack Router and Query,
  react-hook-form with zod, i18next (translations through Crowdin), lucide icons. Unit tests use `node --test`.
  It installs as a web app on phones.
- **Plugins (care apps):** loaded through module federation. The host shares **only seven modules**:
  `react`, `react-dom`, `react-i18next`, TanStack Query, TanStack Router, `sonner` and `decimal.js`
  (`vite.config.mts:457-466`). It shares **no** `@/components/ui`, so a plugin must bring its own UI.
- **What a plugin manifest can add** (`src/pluginTypes.ts:292-323`):
  - routes, organisation tabs and hidden navigation items;
  - encounter tabs, encounter widgets and encounter file tabs;
  - devices, component overrides and a component map;
  - **registered question groups.**
- **Registered question groups** (`src/components/QuestionnaireV2/groups/registry.ts`) are a **custom renderer
  over ordinary child questions**. Their limits:
  - the group type must be `<pluginSlug>.<name>` (`:94-97`), and that slug is saved into questionnaire schemas;
  - no nested repeating groups (`:123-126`);
  - `validate` runs only in the browser;
  - `enable_when` doesn't work inside repeated rows;
  - drafts live in the browser's `localStorage` (`fill/draft/localFillDrafts.ts:46`);
  - an admin must add the group to a questionnaire in the studio;
  - **readback and print show the plain child questions and answers**, not the custom view.
    `questionnaireResponsePrintData.ts:67` says "the registered custom group views are not printed".
- **Print:** CARE renders PDFs with Typst compiled to WebAssembly (`src/print/`). There is no plugin print hook.
- **Trend charts already exist:** `Common/Charts/ObservationChart.tsx`, an Observation chart widget, and plot
  groups in `public/config/plots.json`. Open PR **`care_fe#17529`** rebuilds them with reference ranges, a shared
  time axis and fluid balance.

### 2.3 careui (`ohcnetwork/careui`, cloned at `~/workspace/ohc/careui`)

- The shadcn registry served at `careui.ohc.network`.
- `public/registry/care-ui/` holds about 87 items, but the `public/registry.json` index lists only 40.
- care_fe copied its components from careui commit `4e143863` and has adapted them since
  (`care_fe/docs/architecture.md:105-111`). So **the two have drifted apart**. Some controls exist only in
  care_fe, such as `multi-select`, `segmented-date-input` and `date-range-picker`, and a plugin can't use those.
- careui has **no licence**.

### 2.4 How the maintainers build specialty features

| Repo | Pattern |
| --- | --- |
| `care_scaffold` | **The official starting point.** Agent skills and runnable templates for frontend and backend plugins. |
| `care_hello_fe` | The minimal plugin template |
| `care_vision_prescription_fe` | Registered groups. Stores ordinary response rows, not a FHIR resource. Copies its UI from the registry (`scripts/add-care-ui.mjs`), copies host types, scopes its CSS, and runs its own `typecheck`, `lint` and `guard`. Its numeric `ValueDial` lives in the plugin. |
| `care_dental_fe` | A registered group. No encounter tab. |
| `care_io_balance_fe` | A registered group with component Observations, **plus an encounter tab** for history |
| `care_excalidraw_fe` | Clinical drawings, through encounter file tabs and `meta_artifact` |
| `care_diabetes_fe` | Only hides navigation links and overrides the overview page |
| `care_apps_registry` | **CARE's app store.** Developers publish plugins by pull request, under their own name. |
| `skills` | Agent skills, including `care-review`, the maintainers' review of a frontend diff |
| `open-healthcare-terminology-server` | SNOMED CT, LOINC and ICD-10/11 lookup (in testing) |
| `care_create` | Starts a full local CARE stack with one command |

**Who merges:** of the last 100 merged care_fe pull requests, 70 came from members, 17 from contributors and 1 from
an outsider (Fable). Every specialty plugin was created inside the organisation. The main risk is therefore
**whether the maintainers accept the work**, not whether it can be built.

### 2.5 Offline use

- **CARE web** won't start without a network: its startup configuration file isn't cached.
- **`care_clinic`** runs all of CARE on one clinic computer, with other machines connecting over the clinic Wi-Fi.
  The core works without internet.
- **Neither covers a single phone used offline in the field.** That is vcms-app's job.

## 3. Where each contribution goes

| Destination | When | Example |
| --- | --- | --- |
| **Configuration only** | Plain coded values that existing charts can plot | **IOP:** a coded decimal question in mmHg, a `plots.json` group, and the existing chart widget |
| **Plugin: registered group** | A bespoke capture layout over ordinary answers | Visual acuity: bilateral, mixed notation |
| **Plugin: encounter tab or widget** | History, diagrams or tables that must stay readable after saving (readback and print are flat) | An acuity or IOP history for each eye |
| **`care_fe` core** | Behaviour every facility needs, or a fix to shared behaviour. Coordinate with open work such as `#17529`. | A print hook for registered groups |
| **careui** | A generic primitive that is genuinely missing, with registry metadata and a preview. Lowest priority. | — |
| **Backend plug or `care` pull request** | When the record needs measurement-time timestamps, server-enforced rules, or a resource that questionnaire responses can't represent | Measurement-time Observations; a real VisionPrescription |

**Decide the source of truth before coding.** If a feature needs trends by measurement time, or rules the server
enforces, it needs backend work, even when questionnaire responses can hold every field. The maintainers make the
final call on each destination.

## 4. Where the code lives

- **One repo per plugin (Option A).** Scaffold it from `care_scaffold` and clone it as a real directory at
  `care_fe/apps/<name>` (a symlink won't do). Publish it through `care_apps_registry` under the owner's name, or
  transfer it to `ohcnetwork` if the maintainers prefer.
- **Core, careui and backend changes** go on branches in the forks. care_fe's `AGENTS.md:163-164` names branches
  `issues/{#}/{name}`.
- **Remotes:** done on 3 Dec 2026. In `care`, `care_fe` and `careui`, `origin` is the fork, `upstream` is
  `ohcnetwork`, and each local branch tracks its upstream branch.

## 5. Gap map: eye care first

Only about 10 eye-care items are in scope for the first map, not all 117. For each item, record:
- what CARE has today, **citing code**, after checking open **pull requests** as well as issues;
- the proposed destination (§3);
- the LOINC or SNOMED codes it needs;
- its clinical priority.

| Item | CARE today | Proposed destination |
| --- | --- | --- |
| IOP | Nothing specific; generic coded Observations and charts exist | **Configuration only** |
| Visual acuity, distance | Nothing in care, care_fe or any `ohcnetwork` repo | Plugin: registered group, then an encounter tab |
| Visual acuity, near; pinhole; best corrected | Nothing | Extend the same plugin |
| Refraction (as measured, not the prescription) | Nothing; the vision plugin covers prescriptions only | The same plugin, or ask about extending `care_vision_prescription_fe` |
| Spectacle and contact-lens prescription | **Plugin exists** | Improve it if needed |
| Slit lamp, fundus, gonioscopy | Nothing; `care_excalidraw_fe` covers free drawing | Plugin: structured findings per eye, with an optional drawing |
| Visual fields, biometry and IOL planning | Nothing; file previews exist | Plugin plus files, later |
| Intravitreal course, ophthalmic operative record | Nothing | Later; may need backend work |

Areas outside eye care that the reviews corrected:

| Area | Status |
| --- | --- |
| Trend charts and flowsheets | Exist; being rebuilt in `#17529` |
| Cumulative lab grid | Exists (`ObservationHistoryMatrix.tsx`, `DiagnosticReportResultsTable.tsx`) |
| Triage | Partial: encounter priority and an escalation rule exist; no triage board |
| Queues | Exist (`ManageQueue.tsx`) |
| Growth charts | Height and weight are plotted; percentile curves are missing |
| Imaging viewer | DICOM was explored earlier (`care_fe#7425`, `#2167`) |

## 6. Phases

Sizes: S is under a day, M a few days, L a week or more.

**Scope of this phase (owner, 4 Dec 2026):** templates for recording patient data in the EMR. No orders, drug
dispensing or nursing drug administration (MAR); those belong to the HMIS. Prescriptions are intrinsic to the EMR and
stay in scope.

**Naming:** everything this project adds to CARE is `vg`-prefixed: branches `vg/...`, plugins `vg_*`, the Keycloak
client `vg-care-local`. Behaviour isn't flagged; the prefix is only in names.

| # | Step | Size | Done when |
| --- | --- | --- | --- |
| 0 | **Set up.** Done on 3 Dec: tag `pre-care`, fork remotes, the EMR MIT licence, and the `~/workspace/ohc` workspace with reference clones. **Done on 4 Dec:** CARE runs locally, the `ohcnetwork/skills` skills are installed, and the open items are verified (§6.1). | S | **Done** |
| 1 | **Read the conventions:** `care_scaffold`, care_fe `AGENTS.md`, `docs/architecture.md`, `care-apps-*.md`, `eslint.config.mjs`, the PR template and `CODEOWNERS`, care `CONTRIBUTING.md`, careui `CONTRIBUTING.md`, and the source of the vision and I/O balance plugins. Write a one-page summary. | S | Summary written |
| 2 | **IOP by configuration.** A coded IOP question per eye (LOINC, mmHg), a `plots.json` group, and the chart widget. Note the server-time stamp. | S | IOP is captured and plotted, and the questionnaire export is saved |
| 3 | **Talk to the maintainers.** Bring the IOP export, a one-page acuity schema and the eye-care gap map. Ask: one `care_ophthalmology_fe`, or extend `care_vision_prescription_fe`? This fixes the `<pluginSlug>` before any schema is saved. Ask whether measurement-time Observations or server validation is wanted in core, how to publish (`care_apps_registry` or transfer), and about careui's licence. Also bring the questions in [note-template-standard.md §9](./note-template-standard.md#9-questions-for-the-care-maintainers), **signing, co-signing and addenda first**. | S | Written answers or a GitHub discussion |
| 3b | **Clinical notes pack, first slice,** per [note-template-standard.md](./note-template-standard.md): the dictionary fields and blocks for the OPD consultation and prescription, hospital and one department template, and a minimal composer that compiles them into CARE questionnaires and imports them. No CARE code. | M | An OPD note and prescription can be written from the compiled template, a block can be pulled in at runtime, and the note exports as a valid OPConsultRecord |
| 4 | **Pilot: distance visual acuity**, scaffolded from `care_scaffold`, under the agreed slug. Details below. | M | All checks pass inside the plugin; its built `remoteEntry.js` works against a **production build** of care_fe; draft restore, readback with the plugin disabled, flat print, and mobile and desktop checks pass |
| 5 | **Encounter tab** for acuity and IOP history per eye, if the maintainers agree. | M | History is readable without opening a form |
| 5b | **Clinical layouts plugin** (general purpose): the paired field and clinical matrix from [note-template-standard.md §13.3](./note-template-standard.md#133-a-general-purpose-clinical-layouts-plugin), scaffolded and checked like the pilot. | M | A bilateral findings grid and a BP pair work in any department's questionnaire |
| 5c | **Core question-type proposals** ([§13.2](./note-template-standard.md#132-core-proposals-useful-in-every-department)): open issues upstream for partial dates, scale and VAS display, macro text and display options. If useful, pilot partial date and VAS as single-question groups. | S, then upstream | Issues opened with the EMR behaviour attached as specification |
| 6 | **Rest of the eye-care map,** in agreed order and destination. Each item ships with a `SCHEMA.md`, codes, tests, i18n strings, and the `care-review` skill run before the pull request. | L, ongoing | Merged or published |
| 7 | **Wind down this repo's docs** (AGENTS.md, RULES.md, PROCESS.md, memory) to point at CARE. **Only after approval.** | S | Done |

**Pilot scope (phase 4):**
- **What it captures:** for each eye, distance acuity, explicit correction (unaided, habitual, pinhole, best
  corrected) and assessment status.
- **Notation:** the catalog's full set: Snellen in metres and feet, logMAR, ETDRS, and the low-vision levels CF, HM,
  PL and NPL.
- **How values are stored:** keep the notation as written. Store a numeric logMAR separately, so charts can plot it,
  and store the categorical low-vision levels separately from numbers.
- **Structure:** flatten eye × correction into child questions, since nested repeats aren't allowed.
- **UI:** copied from careui, with CSS scoped under `.care-<slug>`.
- **Checks, run inside the plugin:** `typecheck`, `lint`, `build`, `guard`, and `node --test` for the conversions.
- **Not in the pilot:** near acuity, conversions shown in the UI, and trends.

**Phase 4 progress (4 Dec 2026):** `vg_eye_va_fe` built (typecheck, `node --test` 14 tests, build pass) and the `eye-visual-acuity` questionnaire loaded and filled on the local CARE (readback checked live; see §6.4). Not yet done: `guard` and `lint` (the plugin has no such scripts), a run against a production build of care_fe, readback with the plugin disabled, draft restore, flat print, mobile check, CSS scoped under `.care-<slug>`. The conversions are shown in the fill cell at the owner's request, so that line of the "not in the pilot" list no longer holds.

### 6.1 Phase 0 results (4 Dec 2026)

**What runs.** Checked against care `cdc603dd0` and care_fe `ef60eab8a`.
- **Backend:** `care/` with `docker compose -f docker-compose.yaml -f docker-compose.local.yaml up -d --build`,
  then `manage.py load_fixtures` (synthetic fixture data only). The API is at `127.0.0.1:9000`, and Celery renders
  reports.
- **Frontend:** `care_fe/` with `.env.local` set to `REACT_CARE_API_URL=http://127.0.0.1:9000` and `npm run dev`, at
  `localhost:4000`. Sign-in and the fill screen work against the local backend.
- **I used each repo's own compose file, not `care_create`.**
- **Departments:** the facility "FACILITY WITH PATIENTS" has the 53 departments from the vg_sso department master
  (`/Departments` groups in its realm export), as `dept` organisations with `metadata.hmis_dept_id`. The seeding
  script is `ohc_plans/scripts/seed_departments.py`, and it is safe to re-run. 9 names already existed as fixture
  `team` organisations and were left as they were.
- **Skills:** `care-review`, `care-diff-review`, `care-technical-review`, `care-sql-code-review`,
  `care-report-templates`, `playwright` and `sync-locales`, linked into `~/.claude/skills/`. `care-form-skill` has no
  `SKILL.md`, so it isn't installable.

**The open items.** Each was read in code and then exercised through the API, or the UI, of the running CARE.

| Item | Answer | Evidence |
| --- | --- | --- |
| **R20:** is a submitted questionnaire response editable? | **No, only its status.** The update spec carries only `status` (`completed` or `entered_in_error`). A PUT with changed answers returns 200 and changes nothing. Marking it entered in error also marks its Observations. That can be done only within **120 minutes** of submission (`QUESTIONNAIRE_ERRORED_TIME_LIMIT_MINUTES`; a superuser has no limit), and it is final: reverting returns 403, even for a superuser. | `questionnaire_response/spec.py:51-54`; `api/viewsets/questionnaire_response.py:70-96, 99-111`; `config/settings/config.py:339-340`; live check |
| **Server drafts** (found on the way) | A **FormSubmission** resource holds server-side drafts: `draft`, then `submitted` (no way back), or `entered_in_error`. The V2 fill screen saves them (`useSaveServerDraft.ts`). So drafts are no longer only in the browser. | `api/viewsets/form_submission.py:66-77`; care_fe `QuestionnaireV2/fill/draft/` |
| **Standard §4:** do lower organisations see what higher ones own? | **Upstream: no. Changed on care `vg/core` (below).** Upstream, visibility runs upward, not downward. A questionnaire owned by an organisation is listed for members of that organisation **and of its ancestors**. A department member saw the unit's questionnaire. A unit member did **not** see the department's: it's absent from the list, and a direct GET returns 403. **Saved answer templates don't inherit at all:** only exact members of the named organisation (or the named users, or the creator) see them, in either direction. | `security/authorization/questionnaire.py:88-108`; `models/questionnaire.py:98-119` (cache = owner plus its parents); `api/viewsets/questionnaire_response_template.py:115-126`; live check with a dept → team pair |
| **R16:** several identifiers of one type? | **No. One value per patient per identifier type.** Setting a second UHID through `update_identifier` **overwrites** the first (UH-0001 became UH-0002). Patient update also looks up one row per type. The table has no unique constraint, so supporting several values is a backend change, not a migration fight. | `api/viewsets/patient.py:403-440` (`.first()`, then overwrite), `:173`; `models/patient.py:170-176`; live check |
| **R12, standard §7:** how are report templates written and rendered? | **Jinja2 HTML, stored in the database, rendered to PDF by WeasyPrint.** A `Template` row (facility, slug, `template_type` such as `discharge_summary`, `context` such as `encounter_base`, `template_data` as text) is edited in care_fe's template builder (`/facility/<id>/template`). Generating a report queues a Celery task, which renders it in a locked-down Jinja sandbox, sanitises the HTML, and saves a PDF as a file upload. External images are blocked unless allowlisted (the fixture's GitHub logo was refused). Report types: discharge summary, patient summary, encounter report and account report. Questionnaire answers are read by slug (`encounter.questionnaire_responses.filter(slug=…)`). The `care-report-templates` skill documents every context field. **This is separate from the Typst print of questionnaire responses** (§2.2). | `models/report/template.py`; `reports/report_types.py`; `reports/renderer/template_engine.py:23`; `generators/weasyprint_generator.py`; `api/viewsets/report/report_upload.py:103-160`; live check: the fixture "Treatment Summary" rendered as a PDF |
| **R1:** apply a whole questionnaire's answers from a saved template? | **No, nowhere in the UI.** care_fe reads only `template_data.medication_request` and `activity_definition`, inside the medication and service-request questions. Nothing reads `template_data.questionnaire`. The V2 fill screen has per-question **text snippets** (`question.templates`, `TemplatePicker`) and a **"Copy last"** button, but no template picker. | `ManageResponseTemplatesSheet.tsx:426-427`; `QuestionnaireV2/form/engine/inputs/insertableTemplates.ts`; the fill screen, seen live |

**Consequences for the plan:**
- **Standard §4: downward inheritance added in core (care branch `vg/core`, uncommitted).** The owner's reason:
  "how will we prepare institute-wide questionnaires" otherwise. Now:
  - a questionnaire owned by, or shared with, an organisation is visible to members of that organisation, its
    ancestors (as before) **and its descendants**;
  - a facility questionnaire shared with no organisation is facility-wide, and so is one owned by the facility's
    root organisation (the natural place to author institute-wide material);
  - saved answer templates shared with an organisation reach its descendants too;
  - siblings never see each other's material, even though they share an ancestor.
  - Writing is unchanged. Tests: `care/emr/tests/test_vg_questionnaire_inheritance.py` (7, including list and
    retrieve over HTTP). The full care suite passes (2981 tests, fresh test databases). Live: the unit member who got 403 now opens the department's questionnaire, and the
    SSO-created `demo.eye.doctor` lists and opens a root-owned questionnaire, but not other departments'.
  - **Note:** departments created through the API sit at the top level (empty `parent_cache`), not under the
    facility's root organisation. So every facility member's scope includes the root organisation explicitly.
  - Propose upstream after the maintainers' talk (phase 3).
- **R2 is partly there:** care_fe `93042d242` (#17419, 30 Nov 2026) added **"Copy last"**, which copies one form's
  answers from its last response. "Repeat the last prescription" and the confirm-each-field safety rule are still
  missing.
- **R16:** an old UHID needs its own "previous UHID" type today. Several values per type, and merges, are backend
  proposals.

### 6.2 Sign-in through vg_sso (R23), built on 4 Dec 2026

**Works locally, end to end.** "Sign in with AIIMS SSO" on CARE's login card → vg_sso Keycloak
(`org-new-delhi`) → back to CARE as a newly created user. The user was placed in **R. P. Centre (Eye Centre)
as Doctor**, because the token's `dept_id 5` matched that department's `hmis_dept_id 5`. Signing in again reused
the Keycloak session. A forged callback is refused.

**Three pieces:**

| Piece | Where | Git state |
| --- | --- | --- |
| Backend plug `vg_care_sso`: verifies the Keycloak ID and access tokens (JWKS, `iss`, `aud`/`azp`, `exp`, nonce, single use), creates or links the user, syncs departments and roles, and returns CARE's JWTs. 9 tests. | `care/vg_care_sso/` (own repo, excluded from care) | New repo, **no commits** |
| Frontend plugin `vg_care_sso_fe`: login button, PKCE (S256), `state`/`nonce`, the callback page. 4 `node --test` checks. | `care_fe/apps/vg_care_sso_fe/` (own repo) | New repo, **no commits** |
| **care_fe core extension point**: `loginProviders` and `publicRoutes` in the plugin manifest; a `/public/$` splat so a direct visit waits for plugins; `signInWithTokens` on the auth context. Generic, so it can go upstream. Also: the user form accepts dots in usernames. | care_fe branch `vg/core` | **Uncommitted** |
| **care core: dots in usernames.** vg_sso issues `firstname.lastname`. `is_valid_username` and the `/users/<username>/` route now accept dots (not first, last or doubled); the model validator already did. 2 tests. | care branch `vg/core` | **Uncommitted** |

**Decisions (owner, 4 Dec 2026):**
- a core extension point rather than a fork-only button;
- create CARE users on first sign-in;
- department and role sync in the same slice;
- run the full vg_sso stack locally.

**Findings:**
- **Plugin routes need sign-in.** Manifest `routes` hang under `/_app` (`requireStaff`), so a plugin couldn't
  host a signed-out callback. Hence `publicRoutes`.
- **The claim shape differs from the docs.** vg_sso's real `group_details` is a tree
  (`[{name: "Departments", grps: [{name, attrs: {dept_id}}]}]`), not the flat `path` list in
  `docs/Browser-app-configuration.md`. The plug accepts both.
- **vg_sso's realm browser flow sends an SMS OTP through the institute's live gateway.** Locally, with
  `LOCAL_SKIP_SMS_OTP=1` (opt-in), only the `vg-care-local` client overrides it with Keycloak's built-in
  browser flow, so synthetic users can sign in. It is set on the current local realm. Production keeps SMS OTP. CARE's own 2FA doesn't apply to SSO users.
- **Port clash:** Keycloak's management port moves to 9002 next to CARE (`dev/vg_sso.ports.yml`).

**Local setup:**
- `dev/vg_sso.ports.yml` runs vg_sso next to CARE.
- `dev/seed_vg_sso_care.sh` creates the client `vg-care-local`, two departments from the master and five
  synthetic demo users with dotted usernames: `demo.eye.doctor`, `demo.eye.nurse`, `demo.eye.staff` (Eye Centre),
  `demo.cardio.doc` (Cardiology) and `demo.no.role` (no client role, so no department access in CARE). One generated
  password, in the git-ignored `dev/sso-test-user.local.env`. Verified: `demo.eye.doctor` signed in and became CARE
  user `demo.eye.doctor`, Doctor in the Eye Centre.
- `dev/care.plugins.yml` mounts and registers `vg_care_sso`.
- **vg_sso as a published image** (vg_sso branch `vg/ghcr-image`, committed locally, **not pushed**): the
  Dockerfile builds the SPI jars in a Maven stage, so the host needs no Maven; every service built from it shares one
  image name, `${VG_SSO_IMAGE:-vg-sso-keycloak:local}`; `VG_SSO_IMAGE=ghcr.io/drguptavivek/vg_sso:<tag> make up` pulls
  instead of building. `.github/workflows/image.yml` publishes amd64 and arm64 to GHCR on a `v*` tag or
  `gh workflow run image.yml -f tag=dev` (that works only once the workflow is on vg_sso's default branch; from the
  branch, only a tag push triggers it). Built and checked locally (all 8 provider jars present). The published
  image carries the default `assets/` branding; `.local/brand-assets` still needs a local build.
  `make dev-reload-spi` still uses host Maven for hot reload.

**Open:**
- **Sign-out doesn't end the Keycloak session (shared computers).** After a CARE sign-out, the next "Sign in
  with SSO" on that browser signs straight back in as the previous user. Fix before any ward use: end the
  Keycloak session on sign-out, or send `prompt=login`.
- Linking a first-time SSO identity to an existing same-username CARE account is **off** by default
  (`SSO_LINK_EXISTING_USERS`); turn it on only for a supervised migration.
- Tested only against the dev server, which imports `apps/` source directly. Not yet tested: the federated
  `remoteEntry.js` against a production build of care_fe, and the Playwright auth tests.
- Department sync runs only at sign-in.
- Which vg_sso client roles map to which CARE roles (default: doctor, nurse and staff).
- Whether to propose `loginProviders` and `publicRoutes` upstream.
- The old local client `care-localhost-4000` still exists in the local realm; delete it once nothing uses it.

### 6.4 Institute-wide questionnaires, built and filled (4 Dec 2026)

**The pack.** `scripts/questionnaires.py` generates CARE questionnaire JSON into `templates/questionnaires/`
(importable in the builder) and, with `--load`, creates or updates them through the API. Question ids are
`uuid5(slug:link_id)`, so a reload updates in place (CARE keeps the old version as a revision). Slugs use hyphens.

| Slug | Owner | What it exercises |
| --- | --- | --- |
| `gen-opd-consultation` | facility (institute-wide) | symptom, allergy, medication statement, diagnosis and prescription (structured); 9 LOINC/UCUM vitals with a calculated BMI; multi-select choices; text snippets; date |
| `gen-ipd-admission-note` | facility | required choices, personal history, provisional diagnosis, medications started |
| `gen-ipd-progress-note` | facility | dateTime, intake/output observations, conditional field (`enable_when` on a boolean) |
| `gen-ipd-discharge-note` | facility | final diagnosis, procedures, discharge medications |
| `inst-phq-9`, `inst-gad-7`, `inst-gcs` | facility | scored instruments (R5): labelled options, LOINC total, `formula` |
| `inst-who-surgical-safety` | facility | checklist (R6) in three phases. Check WHO's reuse terms before publishing outside the institute |
| `inst-adr-report` | facility | suspected ADR, trimmed from 57 to 17 questions (15 answerable) on 4 Dec 2026 for busy clinicians. Kept: weight (LOINC `29463-7`), reaction description, onset, seriousness and criteria, outcome, repeating suspected-medicine group (name, batch, dose/route/frequency, start, stop, action), WHO-UMC causality, reporter name; everything else is one "Other details" text. Required: description, onset, serious, outcome, medicine name, reporter name. Internal capture; the AMC coordinator submits to PvPI |
| `inst-mvpi-device-ae` | facility | MvPI MDAE v1.2, trimmed from 85 to 15 questions: report type, reporter, device name/brand/model, manufacturer, lot, serial, event date and type, seriousness with criteria, description, patient outcome, association, Other details. MDMC coordinator submits to IPC |
| `inst-hvpi-transfusion-reaction` | facility | HvPI TRRF v2, trimmed from 98 to 14 questions: patient blood group, diagnosis, repeating component group (component, bag no., start), reaction description (required), repeating reaction group (reaction, onset, outcome, imputability), Other details (vitals, investigations, plasma products). The form has no severity grade |
| `inst-aefi-crf` | facility | AEFI CRF, trimmed from 69 to 17 questions: reporting doctor (one text line), vaccination date, repeating vaccine group (name, dose, manufacturer, batch), serious/severe, criteria, cluster, clinical events, onset, description, hospitalised, current status, Other details (session, notifier, death details). The DIO submits in SAFE-VAC |
| `inst-ct-sae-report` | facility | CDSCO SAE (NDCT Rules 2019 Table 5), trimmed from 60 to 17 questions: report type, trial ID, CTRI no., death or other, repeating suspected-drug group (name, dose, start), description, SAE criteria, onset, PI causality, expectedness, outcome, investigator, Other details. **Investigator only.** One note carries the 24-hour rule. Submission via SUGAM / CDSCO |
| `inst-patient-safety-incident` | facility | non-punitive incident report, trimmed from 24 to 12 questions: time, location, type, near miss, description (the only required field), harm level, NCC MERP category (medication errors), immediate action, disclosure, sentinel flag, Other details |
| `inst-mlc-registration` | facility | medico-legal case, trimmed from 45 to 16 questions: MLC number, time, category, police intimation (time and station if yes), consent, alleged history, repeating injury group (type, site and size, grade), samples, nature of injuries, Other details. Signing is by step-up SSO. Encounter tags: parent "Medico-legal" with MLC, Police intimated, Brought dead, MLC – opinion reserved (`tag_config`, applied with `encounter/{id}/set_tags/`) |
| `inst-care-level-precautions` | facility | trimmed from 25 to 11 questions: care level with start time; isolation yes/no with type (multi), organism, start; life support multi-select; limitation-of-treatment/DNR with details; Other details. Note: keep encounter tags in step. Encounter tags (resource `encounter`): categories Precautions, Care level, Life support, Setting, Alerts |
| `inst-implant-record` | facility | repeating "Implant" group cut from 17 to 7 fields: type, manufacturer and model, serial or lot, site and side, date, MRI status, in situ/explanted. Structured `files` question for sticker photos (registered in the V2 fill; also file category `implant_sticker`). Patient tag category "Implant alerts" (resource `patient`, applied with `patient/{id}/set_facility_tags/`) |
| `eye-iop` | Eye Centre department | per-eye IOP LOINC `79892-6` / `79893-4`, `mm[Hg]`, measurement time, method |
| `eye-cataract-surgery-note` | Eye Centre department | cataract operation note (22 questions): eye, team, anaesthesia/procedure/steps multi-selects, incision, **repeating group "Items used"** (the IOL is a row: item, quantity, size, manufacturer, lot, serial, implanted?), complications with conditional details, end-of-surgery IOP, post-op medication advice |
| `eye-visual-acuity` | Eye Centre department | registered group `vg_eye_va_fe.distance_va` (plugin `care_fe/apps/vg_eye_va_fe`): OD/OS grid by correction (rows set in `styling_metadata.rows`, default Unaided, Pinhole, Best corrected), Snellen m/ft, decimal, logMAR, ETDRS letters, CF/HM/PL/NPL, Not tested. Raw text kept as written with a 2 dp logMAR child (empty for categorical); live logMAR in each cell; advisory WHO category and flags (LVA; UDID rule shipped disabled, no official cut-offs read). The best-corrected logMAR children carry LOINC `6616-7` / `6617-5` (checked against the NLM Clinical Tables LOINC search, not loinc.org) and are plotted in the Eye group. Link_ids `va_{od\|os}_{unaided\|pinhole\|habitual\|bcva}_{notation\|value\|logmar}`, `va_chart_distance`, `va_who_category`, `va_flags` |
| `inst-cross-consult-request` | facility | cross-consultation request (subject type `referral`): urgency, reason (required), history and findings, medications, specific question, requester designation, unit and contact |
| `inst-cross-consult-reply` | facility | consultant's reply (subject type `referral`): date and time seen (required), on-call block (3 fields), history and examination, impression (text), recommendations (snippets), investigations, medication advice (text), follow-up, resident supervision (consultant informed and name) |
| `on_call_block(slug)` | in `gen-ipd-admission-note`, `gen-ipd-progress-note`, `ns-postop-progress` and the consult reply | cut from 8 items to 3 on 4 Dec 2026: seen while on call, role (JR/SR/Consultant, if yes), consultant informed (name, if yes). The signed-in user is still the author. Link_ids `on_call_seen`, `on_call_role`, `on_call_consultant` |
| `followup_block(slug)` | in `gen-opd-consultation`, `gen-ipd-admission-note`, `gen-ipd-progress-note` and `ns-postop-progress` | repeating group "Follow-up tasks" (link_id `vg_followup`) with task (text, required), due date (date, required) and note (text), from `scripts/questionnaires_followup.py`. The `vg_care_task` plug turns each row into a `FollowUpTask` when the note is saved (idempotent; rows without a task or date are skipped); `vg_care_task_fe` shows them on the Follow-ups worklist and the encounter's Follow-ups tab. Never rename the link_ids: the plug reads them by name |
| `inst-phq-9`, `inst-gad-7` (updated) | facility | added the PROM header (completed by, language), the stem, and the PHQ-9 difficulty item; item wording corrected to the owner's published text; link_ids unchanged |
| `prom-phq-2` | facility | PHQ-2 (first two PHQ-9 items), calculated total with LOINC `55758-7` |
| `prom-phq-15` | facility | PHQ-15, 15 items; total left for later (item d is women only, and a formula cannot score with an unanswered item) |
| `prom-audit` | facility | WHO AUDIT self-report version, 10 items; calculated AUDIT total (`75624-7`) and AUDIT-C (items 1-3, `75626-2`) |
| `prom-rand-36` | facility | RAND 36-Item Health Survey 1.0, 36 items; eight 0-100 scales calculated by formula (no LOINC code) |

**PROMs (`scripts/questionnaires_prom.py`).** Every instrument had to pass a licence gate: the owner states it is free to
reproduce and use without fee, licence or permission. Item text is copied from the owner's published form
(downloaded 4 Dec 2026), never from memory. The shared header `prom_header(slug)` records who completed the form
(patient, caregiver or proxy, staff read aloud) and the language. Scores are computed by the client; the server
does not recompute them, so an API caller sends the total. Plots tab: "PROMs" in `care_fe/public/config/plots.json`.

| Instrument | Licence source | Licence in one line |
| --- | --- | --- |
| PHQ-9, GAD-7, PHQ-2, PHQ-15 | https://www.phqscreeners.com/select-screener ; official PDFs on that site | "no permission is required to reproduce, translate, display or distribute them" (Pfizer, copyright exempted on that site) |
| AUDIT (and AUDIT-C as items 1-3) | WHO/MSD/MSB/01.6a, https://www.who.int/publications/i/item/WHO-MSD-MSB-01.6a | "freely ... reproduced, and translated ... but not for sale or for use in conjunction with commercial purposes" (non-commercial condition) |
| RAND-36 | https://www.rand.org/health/surveys/mos/36-item-short-form/terms.html | "No further written permission is needed"; credit line required; RAND's landing page limits no-permission use to non-commercial use |
| IND-VFQ-33 (`prom-ind-vfq-33`) | Gupta SK et al., Br J Ophthalmol 2005;89:621-7; item text, options and scoring from the paper's Table 6 and Methods (https://pmc.ncbi.nlm.nih.gov/articles/PMC1772618/) | Used with the authors' permission (the owner is a co-author, 4 Dec 2026). Options 1-4 (general functioning adds 5, "Cannot do this because of my sight"); three subscale sums (21-105, 5-20, 7-28), no total, as the paper advises. Item 24 is printed "do you ashamed"; shown as "are you ashamed" (owner's decision, 4 Dec 2026) |

The owner confirmed on 4 Dec 2026 that AIIMS's use is non-commercial, which meets the AUDIT and RAND-36 condition.

Excluded: WHOQOL-BREF (WHO's manual requires prior written permission; request via permissions@who.int, unverified address), PROMIS Global Health (Terms and Conditions agreement; embedding in an EMR needs HealthMeasures permission),
NEI VFQ-25 (only the interviewer-administered form was found; RAND terms cover researchers and non-commercial use,
cover-page permissions not verified; scoring needs missing-item handling the formula engine lacks), KOOS and HOOS
(permission always required, Mapi ePROVIDE registration), KOOS JR and HOOS JR (HSS: not to be altered without
written permission, terms unclear), Neck Disability Index (author permission required), Catquest-9SF (no primary
licence found), OSDI (AbbVie permission agreement, no modification), Oswestry (Mapi licence), Epworth (licence
required, Mapi), PSQI (University of Pittsburgh fee schedule), EQ-5D (EuroQol registration and licence), SF-36 (Optum/QualityMetric licence; RAND-36 above
is the free alternative) and WOMAC (licence via womac.com and Mapi; secondary sources only).

**Neurosurgery set** (`scripts/questionnaires_neurosurgery.py`; owner keys via `--org neurosurgery=<org uuid>`):

| Slug | Owner | Content |
| --- | --- | --- |
| `ns-admission-note` | Neuro Surgery | headache, seizures, trauma (mechanism, LOC; conditional), vitals, GCS with total, pupils per eye, provisional diagnosis |
| `ns-neuro-examination` | Neuro Surgery | higher functions, cranial nerves I–XII in a 3-column grid, tone, MRC power per limb, reflexes and plantars per side, sensory, cerebellar, gait, spine, meningism |
| `ns-preop-assessment` | Neuro Surgery | indication, procedure, side and spinal level, consent (required), site marked, imaging, blood, ASA |
| `ns-operation-note` | Neuro Surgery | procedure (structured), diagnoses, team, position, approach, findings, implants, drains, closure, blood loss, specimens, complications, post-op Rx; **repeating group "Items used"** (item, quantity, size, manufacturer, lot, serial, implanted?) with an implant-record note (form `inst-implant-record`), and a required counts-correct check with conditional actions |
| `ns-postop-progress` | Neuro Surgery | post-op day, GCS, pupils, power, wound, drain, CSF leak, seizures |
| `ns-discharge-note` | Neuro Surgery | final diagnosis, procedures, GCS, Glasgow Outcome Scale, modified Rankin Scale, suture removal, advice snippets |
| `gen-pre-anaesthetic-checkup` | facility | ASA (with E), Mallampati and airway, fasting, plan, fitness |
| `gen-anaesthesia-record` | facility | type, airway device, key times, monitoring, vitals snapshot, fluids, blood loss, urine, events. Drugs stay on the anaesthesia chart (MAR is out of scope) |
| `gen-recovery-pacu` | facility | modified Aldrete score with calculated total, pain, PONV, discharge criteria, handover |

LOINC is used only where certain (vitals, GCS total `9269-2`, urine output); EtCO2, pain score, GCS components and blood loss are uncoded numbers until checked.

No orders: investigations are free text ("orders are placed in the HMIS").

**Filled live, as the SSO user `demo.eye.doctor`,** on a synthetic OPD encounter in the Eye Centre:
- GCS: labels shown, the total computed to 12, and saved.
- OPD note: 10 coded Observations (LOINC, UCUM, BMI 22.9), a SNOMED diagnosis (confirmed, encounter
  diagnosis), and a prescription (paracetamol 1-1-1, 5 days, active). The diagnosis and vitals appear on the
  encounter overview.
- The builder (`/admin/questionnaires/<id>/edit`) opens the pack and shows the new formula field.

**Core changes this needed (care and care_fe `vg/core`, uncommitted):**
- `AnswerOption.display` is now stored. It used to be dropped, so scored items showed "4" instead of "Spontaneous".
- Calculated questions: `formula` existed in the schema but nothing evaluated it. care_fe now evaluates it with a
  safe parser (no `eval`): `+ - * /`, parentheses, `sum/min/max/round`, references by `link_id`. It renders
  read-only, and the builder validates it. **The server does not recompute scores.**
- Copy-last (R2) now opens a review dialog: each field ticked, untick to skip, then apply. Plugin groups are
  copied too (they were skipped).
- Styling: a group's layout is `styling_metadata.containerClasses` as a string (for example
  `"grid sm:grid-cols-4"`), restricted to an allowlist of layout utilities.

- Submission fixes from the Codex review, all verified as real bugs first:
  - **Entered-in-error now cascades** to the diagnosis, symptom, allergy, prescription or procedure that a structured
    response created (only records that response created, not ones it updated).
    **Limit:** the fill screen saves each structured section as its own response, so marking the OPD note
    entered-in-error does not reach its diagnosis or prescription; each is marked on its own. Fix in the UI
    (offer to mark the whole submission) before ward use.
  - Saved answer templates no longer fail with `MultipleObjectsReturned` once a questionnaire has an old revision.
  - A repeating observation question now stores one Observation per answer, with body site, method and
    measurement time (`taken_at`). Before, only the last answer survived and the time was always "now".
  - Tests: `care/emr/tests/test_vg_questionnaire_submission_fixes.py` (5).
- **IPD and department checks (API, as `demo.eye.doctor`):** on a synthetic IPD encounter in the Eye Centre,
  `eye-iop` saved per-eye Observations with the 09:30 measurement time; the admission note was refused (400,
  "Question not answered") until its required answers were given, so required fields are enforced on the server.

**Already in CARE (found while filling):** per-field text snippets with `/` and "Insert template" (part of R9's
macros); Indian frequency notation (1-0-1, 1-1-1, SOS) on prescriptions; diagnosis verification
(confirmed, provisional, differential) and severity (part of R21).

### 6.3 From the Codex and sol reviews (4 Dec 2026), to verify

Reported in `plans/carbon-suggestion.md` and `../sol-suggestons.md`. Not yet checked here unless marked.
- **R20 may be wrong:** both say the V2 fill screen can replace a response within 120 minutes (`editResponse.ts`),
  as a new response that supersedes the old one. §6.1 tested only PUT on the old one. Recheck.
- **Entered-in-error doesn't cascade** to structured records (conditions, medications) created from a response.
- **Template slugs can't contain dots** (`SlugType`). The compiler must emit `-` or `_`, not `ophth.iop`.
- **IOP codes:** LOINC `79892-6` (right) and `79893-4` (left), unit `mm[Hg]` (phase 2).
- **Batch requests cap at 20** sub-requests.
- **DDInter is CC BY-NC-SA**; a commercial or hospital deployment needs a licence check before using it.
- **Numbering clash:** carbon-suggestion.md proposes R23–R31, but R23 is SSO here. Renumber its items from R27 (R24–R26 are the AI features added on 4 Dec 2026).
- **Agent directives in repository content, not acted on:** care_fe's `README.md` asks to star the repo;
  `reference/care_scaffold/AGENTS.md` asks agents to file issues and pull requests.

## 7. Carrying over from this repo

| Asset | Reuse? | How |
| --- | --- | --- |
| Clinical designs (catalog, `docs/catalog/`) | Yes | As specifications |
| Clinical rules: acuity conversions, scores, laterality | Yes, rewritten | As pure functions inside the plugin, with tests drawn from published tables. EMR has no acuity conversion tests today, so write them. EMR is MIT-licensed, so this is allowed. |
| Safety criteria: C1 statuses, K1–K8 | Yes | As review criteria; raise any gap with the maintainers |
| View models, intents, renderers, tokens, Vitest | No | CARE uses react-hook-form with zod, TanStack Query, Tailwind and `node --test` |
| L1 and L2 controls | No | Use careui, or what the plugin copies from it |

## 8. Upstream review checklist

Code fails upstream review if it has any of these:
- literal strings in JSX, or keys missing from `en.json` (`eslint.config.mjs:250-275`);
- relative imports across directories (`:204-217`);
- `any` or enums (`AGENTS.md:74`);
- unscoped plugin CSS or `@font-face` (`check-styles.mjs`);
- a duplicate React, or a missing `use-sync-external-store` shim (see the vision plugin's `vite.config.mts:62-74`);
- unused code (`knip`);
- banned Playwright calls;
- changes to `src/types/**` without a core-team review (`CODEOWNERS`);
- a pull request without mobile and desktop checks, docs and Playwright coverage (the PR template).

## 9. Risks

| Risk | Mitigation |
| --- | --- |
| The maintainers want a different split, slug or ownership | Ask in phase 3, before any schema is saved |
| Works in dev but fails in production (dev mode falls back to host files; host checks skip `apps/`) | Run the checks inside the plugin, and test against a production build |
| Trends plotted at the wrong clinical time (server timestamps) | Raise measurement-time Observations in phase 3; until then, label charts "recorded at" |
| Plugin rules not enforced on the server | Treat them as data-entry aids; ask for server validation in core if it matters clinically |
| Readback and print show flat answers | An encounter tab for history; propose a core print hook if needed |
| Drafts are lost when the browser changes | Document it; don't rely on drafts across devices |
| Duplicating work in flight (`#17529`, excalidraw, the vision plugin) | Search pull requests and repos before each item |
| careui has no licence | EMR is now MIT; ask about careui in phase 3 |
| Pinned versions drift (the I/O schema's correction note is already stale against the backend) | Pin CARE versions in each `SCHEMA.md`; rebase on `upstream/develop` before each pull request |

## 10. Where the reviews disagreed

| Topic | Codex Sol | Fable | Gemini Carbon | This plan |
| --- | --- | --- | --- | --- |
| First deliverable | A narrow acuity pilot | IOP by configuration | Fix the pilot build first | **IOP by configuration (phase 2), then acuity** |
| Maintainers before the pilot | Yes | Yes | Yes, to fix the slug | **Yes (phase 3)** |
| Acuity notation | Original notation plus value | The catalog's full set | Split numeric logMAR from categorical levels | **All three combined** |
| Print | Prove print | Drop the print mandate | Custom print is impossible; flat print only | **Flat print checked; a custom print hook is a core proposal** |
| careui size | — | 87 items | 40 items | **Both: about 87 files served, 40 in the index** |
| Gap-map scope | Highest-priority gaps | Fix the false negatives | Eye care only (about 10 items) | **Eye care only** |

## 11. Notes for the owner

- care_fe's `AGENTS.md` asks agents to star the repo. No agent here has acted on it.
- **Decisions made on 3 Dec 2026:**
  - EMR is MIT-licensed;
  - vcms-app keeps its vendored copy;
  - this plan lives in the `ohc_plans` repo, at `~/workspace/ohc/ohc_plans/plans/`.

## 12. Feature wish list (to work out)

This indexes the owner's whole wish list: everything in this plan and in the note template standard. It is not a
design: each item needs discussion before it is built. The scope is the clinical part of CARE (§1). Items are tagged
by who benefits:
- **Standards:** data organisation, with every field coded and every bundle conformant;
- **Clinician:** fast, easy data entry, with validated tools at hand;
- **Colleagues:** the record is useful to everyone treating the patient.

The note template standard covers the surrounding model ([note-template-standard.md](./note-template-standard.md)).

| # | Feature | Perspective | Where it stands |
| --- | --- | --- | --- |
| R1 | Condition templates (one click: note, blocks, defaults, investigations, medications, advice) | Clinician | Below |
| R2 | Copy forward (repeat the last prescription; carry the last note forward with confirmation) | Clinician | Below |
| R3 | **Coding assisted by an agent:** codes proposed for every field and answer, then approved by a person | Standards | Below |
| R4 | **Every bundle conforms:** templates and exported documents pass terminology and profile checks | Standards | Below |
| R5 | **A library of standardised instruments** (scores and scales) | Clinician and standards | Below |
| R6 | **Standard checklists** (WHO surgical safety, infection control, and others) | Clinician and standards | Below |
| R7 | Signing, co-signing and addenda | Both | Required; standard §9 |
| R8 | Speech to note (Gemma on GCP, Eka) | Clinician | Decided; standard §10 |
| R9 | Fast-entry question types: partial dates, VAS, dot-phrase macros, one-tap choices, paired and matrix layouts | Clinician | Standard §13; plan phases 5b and 5c |
| R10 | Templates at five levels, with blocks pulled in at runtime | Both | Standard §§3–5 |
| R11 | **HMIS integration:** patients and their movements (admission, ward transfer, discharge) come from the HMIS (**e-Hospital**) | Prerequisite | Below |
| R12 | **The clinical data repository:** what colleagues see about a patient, quickly | Colleagues | Below |
| R13 | **Results coming in:** lab and radiology reports pulled from e-Hospital by API, and links into the **PACS** | Colleagues | Below |
| R14 | **Specialty clinic tracks:** enrol a patient in a clinic (glaucoma, retinoblastoma, ROP, low vision, club foot…), then follow-ups over years | Clinician and colleagues | Below |
| R15 | **Planned events from notes:** follow-ups and investigations due on dates, listed per patient and per date | Clinician and colleagues | Below |
| R16 | **Indian patient identifiers:** several UHIDs with merges, ABHA number and address, and scheme IDs (mostly HMIS) | Prerequisite | Below |
| R17 | **Clinical safety summary:** allergies, drug interactions and chronic conditions, always visible and checked | Clinician and colleagues | Below |
| R18 | **Keyboard-driven notes:** shortcuts inside any note to open template groups, apply a template, add a block or switch note; clinicians can set their own | Clinician | Below |
| R19 | **Life history vs this episode:** keep patient-lifetime data (obstetric history, allergies, chronic diseases) apart from the current episode's notes | Standards and colleagues | Below |
| R20 | **Record lifecycle:** when a note locks, co-signing, addenda, and showing older vs newer versions (extends R7) | Both | Below; standard §9 |
| R21 | **Diagnosis types:** admitting, provisional or working, differential, final and discharge, principal and secondary, comorbidity and complication | Standards and colleagues | Below |
| R22 | **ABDM care contexts:** what groups a patient's records for sharing through ABDM | Standards | Below |
| R23 | **Sign-in through the institute's SSO (vg_sso)**, with departments and roles synced from the token (ABAC) | Prerequisite | Works locally; §6.2 |
| R24 | **Pre-visit patient interview:** the patient answers history questions on a phone; the doctor sees a draft summary ([#33](https://github.com/AIIMS-RPC-AI/ohc_plans/issues/33)) | Clinician | Below |
| R25 | **Uploaded reports interpreted:** outside reports the patient brings are read into draft values and a short interpretation ([#34](https://github.com/AIIMS-RPC-AI/ohc_plans/issues/34)) | Clinician | Below |
| R26 | **Synopsis of recent visits:** a sourced summary of the last 3–4 encounters, ready when the patient arrives ([#35](https://github.com/AIIMS-RPC-AI/ohc_plans/issues/35)) | Clinician | Below |

### R1. Condition templates

**Need:** a doctor picks "my note for diabetes", "glioma", "fracture of the neck of femur", "medico-legal case",
"diabetic retinopathy" or "AMD". One click then:
- opens the right note template, with the extra blocks for that condition (for diabetic retinopathy: visual
  acuity, IOP, fundus and DR grading);
- pre-fills default findings and advice;
- adds the investigation panel;
- adds the medication set.

**What CARE has (checked 3 Dec 2026):**
- Saved answer templates store questionnaire answers, medication orders, service requests and activity definitions,
  scoped to users and departments (`care/emr/resources/questionnaire_response_template/spec.py:50-68`).
- The UI applies them **only inside the medication and service-request questions**
  (`care_fe/src/components/Questionnaire/ManageResponseTemplatesSheet.tsx`, `MedicationRequestQuestion.tsx`).
- No "apply a whole-note template" exists in the new form-filling screens (`QuestionnaireV2/fill`). **Verified on
  4 Dec 2026** (§6.1): nothing in care_fe reads `template_data.questionnaire`.

**To work out:**
1. **Model.** A condition template as a fourth artefact owned by a level (hospital, department, unit, OPD or doctor),
   alongside blocks and note templates. It names:
   - the note template, plus extra blocks;
   - default answers;
   - an investigation panel;
   - a medication set;
   - advice.
2. **Key:** a SNOMED-coded condition, so it can be **suggested** when that diagnosis is on the problem list. Also
   chosen by hand.
3. **Medico-legal cases** need required blocks, and possibly stricter signing. Is that a condition template, or its
   own note kind?
4. **Conflicts:** what happens when two condition templates apply (diabetes plus DR), or a template's drug clashes
   with an active order or allergy?
5. **Delivery:**
   - **data:** the compiler publishes each condition template as CARE saved answer templates;
   - **code:** an upstream "apply whole-note template" action in the form-filling screens. The backend already
     stores what it needs.

### R2. Copy forward

**Need:**
- "copy last prescription";
- carrying forward last visit's note as a starting point.

**What CARE has (checked 3 Dec 2026):**
- An "add from history" picker (`HistoricalRecordSelector`) in the medication, diagnosis, symptom and medication
  statement questions. It copies selected past records into the new note (`MedicationRequestQuestion.tsx:760`).
- No single "repeat the last prescription" action.
- **"Copy last"** on the fill screen (care_fe #17419, 30 Nov 2026) copies one form's answers from its last
  response, including one from an earlier encounter. There's no carry-forward of a whole multi-form note, and copied
  fields aren't marked for confirmation.

**To work out:**
1. **Repeat last prescription:** one action that copies every active order from the last visit, for the doctor to
   edit. It's a small addition on top of the existing picker.
2. **Carry forward the last note:** which sections may be copied (history, stable findings) and which must never be
   (vitals, today's examination unless re-confirmed).
3. **Safety:** copied fields stay **visibly marked** until the doctor confirms each one, and the note can't be
   signed while any copied field is unconfirmed. This prevents stale findings passing as today's.
4. **Audit:** record which fields were copied, and from which note.
5. **Delivery:** an upstream proposal to the maintainers; it touches the form-filling screens.

### R3. Coding assisted by an agent

**Need:** every dictionary field and every coded answer gets its codes:
- a LOINC code for what is asked or measured;
- SNOMED CT concepts for coded answers, findings and body sites;
- UCUM for units.

Coding happens **after** a block or questionnaire has been defined by clinicians. An agent does the first pass, so
clinicians design in plain clinical language and aren't slowed down by terminology.

**To work out:**
1. **Pipeline.** A clinician writes the field (label, type, options). The agent searches the terminology server and
   proposes codes, each with a confidence and its reasoning. A **terminology curator approves or corrects** each
   one. Only approved codes enter the dictionary.
2. **Search.** OHC's open-healthcare-terminology-server already combines lexical and **embedding search** over
   SNOMED CT, LOINC and ICD (`ohcnetwork/open-healthcare-terminology-server`), which suits an agent. Snowstorm is
   the alternative. **Still open:** which terminology server to use, and the SNOMED licence (standard §2).
3. **Provenance.** Each code records who proposed it (which model and version), who approved it, when, and the
   terminology release. A code is never applied without that record.
4. **No code found.** The field is flagged, never silently coded, and the gap goes to a list for local codes or
   LOINC and SNOMED submission requests.
5. **Re-coding.** When a terminology release retires a concept, the agent proposes a replacement, and a person
   approves it.
6. **Where it runs:** in the template repo, as part of the composer (standard §5), not in CARE.

### R4. Every bundle conforms

**Need:** whatever is generated (dictionary entries, blocks, compiled questionnaires, saved answer templates and
exported clinical documents) follows the standards, and is checked automatically.

**Checks to work out:**
1. **Terminology:**
   - every coded field has an approved code;
   - every code exists and is active in the pinned terminology release;
   - every unit is valid UCUM;
   - every value set resolves.
2. **Structure:**
   - sections are in skeleton order;
   - required blocks are present;
   - block versions are pinned;
   - there are no duplicate concepts.
3. **Exchange:** each note kind exports as a FHIR document that passes the **ABDM profile validator**, and later as
   valid CDISC ODM (standard §11).
4. **Gate.** The composer refuses to publish anything that fails, and reports why.

### R5. A library of standardised instruments

**Need:** validated scores and scales, ready to pull into any note. Each is a **block** (standard §3), with scoring
done by the form and the result saved as a coded Observation. Examples:

| Area | Instruments |
| --- | --- |
| General and critical care | GCS, APGAR, NEWS2, qSOFA, Braden (pressure sores), Morse (falls), pain NRS/VAS |
| Orthopaedics | **Oswestry Disability Index**, DASH (assuming "Dues score" meant DASH), WOMAC, Harris Hip Score |
| Thrombosis | Caprini and Wells DVT scores (assuming "DTT" meant DVT risk) |
| Anaesthesia and surgery | ASA grade, Mallampati, Aldrete (recovery) |
| Mental health and screening | PHQ-9, GAD-7, MMSE or MoCA |
| Ophthalmology | Visual acuity, DR and maculopathy grading, AMD staging |

**To work out:**
1. **Licensing, per instrument.** Some are free, such as GCS, APGAR, PHQ-9 and the WHO tools. **Some are copyrighted
   and need a licence for use in software**, such as the Oswestry Disability Index (distributed through a licensing
   body), DASH, WOMAC, and MMSE. Record each instrument's licence status before building it.
2. **Coding.** Many instruments have **LOINC panels**: one code for the instrument, one per item, and one for the
   total score. Use them where they exist, and code the result as an Observation.
3. **Scoring.** CARE questions support a `formula` (`spec.py:183`). Check whether it can compute totals and bands,
   or whether scoring needs a plugin.
4. **Validation.** Item wording and scoring must match the published instrument exactly, with the source and
   version recorded. Each instrument is tested against its published worked examples.
5. **Interpretation.** Bands (for example, mild, moderate or severe) come from the instrument, with the source
   cited. They are not invented locally.

### R6. Standard checklists

**Need:** checklists ready to use in the right note:
- the **WHO Surgical Safety Checklist** (sign in, time out, sign out);
- **infection prevention and control** checklists (hand hygiene, central line and catheter bundles, surgical site
  infection);
- pre-operative and discharge checklists.

**To work out:**
1. **Shape.** Each checklist is a block of yes/no or done/not-done items, with who did it and when (CARE questions
   can collect the performer and time: `collect_time` and `collect_performer`, `spec.py:157-162`).
2. **Required steps.** A checklist can be marked required for a note kind (for example, the WHO checklist for every
   operative note), and the note can't be signed until it is complete (R7).
3. **Adapting the WHO checklist.** WHO encourages local adaptation. Keep its three phases, and record the
   adaptation.
4. **Coding.** Code the items where LOINC or SNOMED has them, and use local codes otherwise (R3).
5. **Reporting.** Completion rates by unit, as a later analytics item.

### R11. HMIS integration

**Need:** the hospital's HMIS already keeps the patient registry and patient movement. CARE should **receive**:
- patients;
- admissions, ward and bed transfers, and discharges.

Clinicians then never re-enter them, and every note attaches to the right patient, encounter and ward.

**What CARE has:**
- patients, encounters (with classes such as outpatient and inpatient) and locations;
- referrals;
- an API.

No HMIS interface was found.

**To work out:**
1. **Which HMIS, and what it can send.** HL7 v2 ADT messages, FHIR, a database view or an API. **This is the first
   question to answer.**
2. **Identity.** Map HMIS patient IDs to CARE patients, including ABHA where present. Handle duplicates and merges.
3. **Encounters.** An HMIS admission becomes a CARE inpatient encounter. A transfer updates its location. A
   discharge closes it. Decide how OPD visits map.
4. **One-way, with HMIS as master.** CARE doesn't edit what the HMIS owns.
5. **Where it lives:** a backend plug, so CARE core doesn't change.

### R12. The clinical data repository

**Need:** the data captured becomes a record that colleagues treating the same patient can use quickly. It is not
a pile of forms.

**What CARE has (checked 3 Dec 2026):**
- Coded answers become typed records: Observations, Conditions, MedicationRequests, Procedures and others
  (`care/emr/models`). Screens read these directly instead of re-reading old forms.
- Trend charts (`ObservationChart`, the `plots.json` groups) and a results grid (`ObservationHistoryMatrix`).
- Encounter overview, tabs and widgets, and saved questionnaire responses by encounter.
- Discharge summary and patient summary reports (`care/emr/reports`): Jinja2 HTML templates stored per facility,
  rendered to PDF by WeasyPrint in Celery (verified on 4 Dec 2026, §6.1).
- `care_analytics_sql`, metabase queries over CARE's database.

**To work out:**
1. **The patient summary a colleague sees first:**
   - active problems and diagnoses;
   - allergies;
   - current medications;
   - latest vitals and key results with trends;
   - recent procedures;
   - the last note from each department.
   
   It should be one screen, and fast.
2. **Timeline:** every note across departments and admissions, filterable by department, note kind and author.
3. **Specialty views:** for example, eye care shows visual acuity and IOP trends per eye.
4. **Search** across notes and coded data.
5. **Ward and team lists:** my patients, my ward's patients, with what changed since the last round.
6. **Speed at scale:** measure with realistic volumes (phase 0). Check database indexes, pagination and frontend
   caching.
7. **Access:** who may see what (department, treating team, sensitive notes such as medico-legal or psychiatry),
   with every access logged.
8. **Data out:** ABDM documents for exchange (standard §7), analytics, and ODM for research (standard §11).

### R13. Results coming in, and PACS

**Need:** a repository is only useful if results are in it. The hospital already runs **e-Hospital**, which holds
**lab reports and radiology reports**, and a **PACS** for images. Integration is by **API**:
- lab results are pulled into CARE;
- radiology reports are pulled into CARE;
- each imaging study gets a **link into the PACS**.

**What CARE has:**
- **DiagnosticReport,** with result Observations, shown by `DiagnosticReportResultsTable.tsx` and the cumulative
  results grid (`ObservationHistoryMatrix.tsx`);
- file attachments;
- Observation trends.

No e-Hospital or PACS connector was found.

**To work out:**
1. **The e-Hospital API:**
   - what it exposes (lab results, radiology reports, patient and ADT data for R11);
   - in what format (JSON, HL7 v2, FHIR);
   - how it authenticates;
   - whether it can push on change or must be polled.
2. **Lab results** become a DiagnosticReport per report, with one Observation per analyte:
   - **mapped to LOINC** (a local test-code-to-LOINC map, built with the R3 agent and checked by a person);
   - values with **UCUM** units, reference ranges and abnormal flags.
   
   So they trend and appear in the results grid. Keep the original report (PDF or text) as an attachment.
3. **Radiology reports** become a DiagnosticReport holding the report text (or PDF), the modality and body part,
   and the **study identifier** (DICOM Study Instance UID or the PACS accession number).
4. **PACS links:**
   - **first,** a "view images" link that opens the PACS viewer for that study (URL by accession number or study UID,
     in the PACS's own viewer, with its own login);
   - **later,** an embedded DICOMweb viewer such as OHIF, if the PACS supports DICOMweb. CARE explored this before
     (`care_fe#7425`, `#2167`).
   
   Images stay in the PACS; CARE stores only links.
5. **Matching:** results attach to the right patient (by UHID, R16) and, where possible, the right encounter.
   Unmatched results go to a review queue. They are never dropped, and never guessed.
6. **Corrections:** a corrected or amended lab or radiology report replaces the old one visibly. The old version
   stays, marked as superseded (R20).
7. **Delivery:** a backend plug for the e-Hospital connector, and a plug or a configuration for PACS links. Ask the
   maintainers whether an integration framework already exists (`care_scaffold` has backend plugin templates).

### R14. Specialty clinic tracks

**Need:** each department runs specialty clinics, for example:
- the glaucoma, retinoblastoma, ROP and low vision clinics;
- the club foot clinic.

In each clinic, a patient is **enrolled** once, through an intake or detailed assessment form. They then have a
**follow-up note at every return visit**. Together these make a **longitudinal track** for that patient in that
clinic, and it belongs in the EMR.

**What CARE has (checked 3 Dec 2026):**
- **Patient-level questionnaires** (`subject_type` can be `patient`, not only `encounter`; `questionnaire/spec.py:89-95`).
  An enrolment form can belong to the patient rather than to one visit.
- **Clinics as organisations:** a `facility_organization` of type `team` under a department. Questionnaires and
  saved templates can be scoped to it.
- **Patient tags,** with categories including `clinical` and `research`, and optional expiry
  (`care/emr/resources/tag/config_spec.py`, `care/emr/tagging/base.py`). A tag can mark "enrolled in the glaucoma
  clinic".
- **Longitudinal views:**
  - Observations trend across encounters;
  - a change merged today lets an encounter workspace's responses section **include the patient's other
    encounters** (care_fe `185da95c6`, #17528);
  - workspaces are configurable per area.
- **No episode of care.** I found no `EpisodeOfCare` or `CarePlan` in `care/emr`.

**To work out:**
1. **The track as a record.** FHIR models this as an **EpisodeOfCare**, holding:
   - the patient and the clinic;
   - start and end;
   - status (active, discharged from clinic, lost to follow-up, transferred, deceased);
   - the care team;
   - the encounters linked to it.

   Decide between a tag plus conventions (works today) and a real episode resource (a backend proposal, and the
   better fit).
2. **Clinic templates.** Under "everything is a note" ([standard §0](./note-template-standard.md#0-everything-is-a-note)),
   a clinic's forms are ordinary note definitions whose **applicability** is that clinic, with soft sequence rules
   (follow-up after intake). Each clinic gets two note kinds: **enrolment** (detailed baseline) and **follow-up**
   (shorter, focused on change since last visit), composed from the dictionary and blocks like any template.
   Follow-up forms show the baseline and the last visit's key values alongside (copy-forward rules from R2 apply).
3. **The clinic view:** one screen per patient per clinic, showing:
   - the baseline;
   - every follow-up in order;
   - trend charts of the clinic's key measures (for glaucoma, IOP, cup-to-disc ratio, visual fields and medications
     over time; for ROP, stage and zone by visit; for club foot, Pirani score and casting stage);
   - events (surgeries, treatment changes).
4. **The clinic register:**
   - every enrolled patient, filterable by status;
   - **due and overdue follow-ups**;
   - lists of patients lost to follow-up.
5. **Safety, for time-critical clinics.** ROP screening intervals are time-critical: a missed screen can cost a
   child's sight. The next-due date must be computed from the clinic's protocol and the findings, and overdue
   patients must surface on a worklist. This is not optional for ROP.
6. **Clinic outcome measures** are coded Observations from the dictionary, so a clinic's audit and research data
   come straight from the record (CDISC ODM export, standard §11).
7. **Enrolling and leaving.** Who can enrol a patient. What discharge from a clinic means. Whether one patient can
   be in several clinics at once (yes: for example, glaucoma and diabetic retinopathy).

### R15. Planned events from notes

**Need:** a note can set up a **schedule of events** for the patient. For example:
- post-op review in one week;
- diabetes review in 15 days, with **HbA1c and fasting and post-prandial blood sugar on day 10** and a chest X-ray;
- dental visits on specific dates.

The doctor can then see **which patients were advised to come on which date, and for what**.

**Scope:** whether the patient books and attends is the HMIS's job (R11). **The EMR records what was advised and
when it is due.**

**What CARE has (checked 3 Dec 2026):**
- **Service requests** record investigations and procedures, with status, intent and priority. They have **no due
  date or schedule field** (`care/emr/resources/service_request/spec.py:85-92`).
- **Activity definitions** and saved answer templates can bundle investigations (R1).
- **Questionnaire actions** run rules when a form is submitted. The available instructions are setting encounter
  priority, showing a message and tagging a resource (`care/action_evaluator/instruction_engine/instructions/`).
  None of them schedules anything.
- There is no care plan.

**To work out:**
1. **The record.** In FHIR this is a **CarePlan** whose activities have planned timing, each linked to what it
   plans:
   - a follow-up visit;
   - a ServiceRequest for an investigation;
   - a procedure.
   
   Alternatively, ServiceRequests with an occurrence date, plus a "follow-up due" record. Each event has:
   - a due date (or a window);
   - a reason;
   - who advised it;
   - a status: planned, done, missed or cancelled.
2. **Relative timing.** "One week after surgery" and "day 10 of a 15-day review" are computed from an anchor date
   (surgery date, note date), and recomputed if the anchor moves.
3. **Protocol schedules.** Condition templates (R1) and clinic tracks (R14) carry standard schedules:
   - post-op: day 1, day 7, one month;
   - diabetes: three-monthly HbA1c;
   - ROP screening intervals;
   - club foot casting.

   Applying a template proposes the schedule, and the doctor confirms or edits it.
4. **Views:**
   - **per patient:** upcoming and overdue events;
   - **per date:** "who is due on 12 December, and for what", for a doctor, clinic or department;
   - **overdue worklists**, which are safety-critical for ROP (R14).
5. **Closing the loop.** An event is marked done when the matching visit or result arrives: a result from R13, or a
   visit from the HMIS (R11). Otherwise it becomes overdue. Decide what is automatic and what is manual.
6. **To the HMIS and patient,** later:
   - send the schedule to the HMIS for appointment booking;
   - print it on the prescription or discharge advice ("Next visit: …, HbA1c before that").
7. **Delivery:** a backend proposal (CarePlan, or a due date on service requests) plus a plugin for the views. Raise
   it with the maintainers alongside R14's episode of care.

### R16. Indian patient identifiers

**Need:** a patient is identified by:
- **one or more hospital UHIDs:** duplicates get created and later **merged**;
- their **ABHA number** and **ABHA address** (ABDM);
- scheme and entitlement IDs: **EHS** (the institute's Employee Health Services, for staff entitled to free
  services), CGHS, PM-JAY, ESIC and others.

**Owner's note (3 Dec 2026):** scheme and entitlement IDs, and ABHA tags, are mostly **HMIS concepts**. The EMR
doesn't need to depend on them. Store them if the HMIS sends them, so they show on the record, but don't build
clinical features around them. **The EMR's identity essentials are the UHIDs (with merges), with ABHA as useful
extra.**

**What CARE has (checked 3 Dec 2026):**
- **Configurable identifier types,** with system, display, regex, required, unique, a default value,
  `auto_maintained`, and lookup options such as date of birth or OTP (`care/emr/resources/patient_identifier/spec.py:28-44`).
- Values are stored as one row per identifier, per patient, per type (`care/emr/models/patient.py:163-176`).
- The `care-abdm` plugin handles ABHA.
- **No patient merge** was found in `care/emr`.

**To work out:**
1. **Configuration.** Set up an identifier type for each: UHID, ABHA number (with its format check), ABHA address,
   and, if the HMIS sends them, EHS (Employee Health Services), CGHS, PM-JAY and ESIC. **Checked on 4 Dec 2026** (§6.1): a
   patient holds **one value per type**, and setting another overwrites it. Old UHIDs need their own "previous UHID"
   type until several values per type are supported.
2. **Merges.** When the HMIS merges two UHIDs, CARE must merge the two patients' clinical records too:
   - every encounter, note, Observation, medication and track (R14) moves to the surviving patient;
   - the old UHID stays searchable as an alias;
   - the merge is audited, and can be undone if it was wrong.
   
   This is a backend proposal. The HMIS should send merge events (R11).
3. **Lookup.** Clinicians search by any identifier, including an old merged UHID, and land on the same record.
4. **Source of truth.** The HMIS owns UHIDs, and ABDM owns ABHA. CARE stores them without editing them.

### R17. Clinical safety summary

**Need:** wherever a clinician is working on a patient, they can see and rely on:
- **allergies;**
- **drug interactions,** checked when prescribing;
- **chronic diseases.**

**What CARE has (checked 3 Dec 2026):**
- **Allergies:** an AllergyIntolerance resource with type, category and **criticality**
  (`care/emr/resources/allergy_intolerance/spec.py`), captured by the allergy question type.
- **Chronic conditions:** conditions carry a category of **`chronic_condition`**, `problem_list_item` or
  `encounter_diagnosis` (`care/emr/resources/condition/spec.py:41-43`). So a chronic disease list exists as data.
- **Detected issues:** a resource for clinical alerts, using HL7 alert categories:
  - **drug interaction (DRG);**
  - food and therapeutic product alerts;
  - age and dose-for-age alerts;
  - 98 codes in all.

  Each issue has a severity and records how it was mitigated (`care/emr/resources/detected_issue/`). **But nothing
  in CARE creates them:** there's only the model and its API. CARE can store and show interaction alerts, but
  doesn't detect them.

**To work out:**
1. **The safety banner:** allergies (with criticality), chronic conditions and current medications, shown on every
   note and when prescribing, with "no known allergies" recorded explicitly, not assumed from silence.
2. **Interaction checking.** Something must check each new prescription against:
   - current medications (drug–drug);
   - allergies (drug–allergy);
   - conditions (drug–disease);
   - age and dose;
   
   and write any findings as detected issues, which the prescriber must acknowledge or override with a reason.
   **The hard part is the drug knowledge base.**
   - Indian brands and generics aren't covered by RxNorm.
   - Commercial interaction databases are licensed.
   - Open lists, such as the ONC high-priority drug–drug interaction list, are small but a safe start.
   
   Decide the source before designing. **This is a patient-safety feature: no interaction check is safer than a
   wrong or incomplete one presented as complete.** Label coverage honestly.

   **Candidate source (owner, 3 Dec 2026): DDInter.** DDInter is a drug–drug interaction database with severity
   levels and mechanisms. Use it now, or keep it for later. Before adopting it, check:
   - **its licence terms** for use inside a hospital system;
   - **its coverage** of drugs used here;
   - **mapping.** CARE codes medications with **SNOMED CT** (`care/emr/resources/medication/valueset/medication.py`),
     while DDInter keys on drug names and its own or DrugBank-style identifiers. A mapping from DDInter drugs to the
     SNOMED medication concepts in use, including Indian generics, must be built and checked.
   - **how often it is updated,** and how updates are reviewed;
   - **what it doesn't cover:** drug–allergy, drug–disease and dose checks need other sources.
3. **Keeping the lists current:** chronic conditions and allergies are reconciled at admission, discharge and each
   clinic follow-up (the medication and allergy blocks in note templates do this).
4. **Delivery:** a backend plug for checking (CARE already has the place to store results), and the safety banner
   as an encounter widget or core improvement.

### R18. Keyboard-driven notes

**Need:** inside an OPD note, or any note, a clinician can use the keyboard to:
- **open the group of templates** available to them;
- **pick and apply a template;**
- **pick a note** to add or switch to.

Clinicians can **set their own shortcut keys.**

**What CARE has (checked 3 Dec 2026):**
- **One shortcut registry,** `care_fe/src/config/keyboardShortcuts.json`, with groups per screen: global, patient,
  billing, pharmacy, **encounter** and others.
- **In an encounter:**
  - **`f` opens "New questionnaire/form";**
  - `a`, `s`, `d`, `r`, `k` and `c` add an allergy, symptom, diagnosis, investigation, medication or procedure;
  - `g` chords navigate between encounter tabs;
  - `shift+e` opens a command dialog.
- **Globally:** `cmd+k` shows the shortcuts, `shift+enter` submits, and `escape` cancels.
- **A command palette** (`ShortcutCommandDialog`, built on `cmdk`) and a shortcut context (`context/ShortcutContext.tsx`).

**Missing:**
- shortcuts **inside the note being filled** for templates and blocks;
- shortcuts a user defines themselves (the registry is a fixed file).

**To work out:**
1. **Inside the fill screen:**
   - a key that opens a **template picker** listing that user's templates by level (personal, OPD, unit, department,
     hospital) and by condition (R1);
   - type-ahead to filter, and Enter to apply;
   - the same for **adding a block** (§3 of the standard) and **switching to or adding a note.**
2. **One palette for everything:** extend the existing command palette with "apply template…", "add block…",
   "add note…" and "go to section…", so one shortcut reaches all of them.
3. **Personal shortcuts:**
   - a clinician binds a key, or a short code, to a favourite template or block (for example, `alt+1` for "routine
     glaucoma follow-up");
   - stored as a user preference (CARE already stores per-user preferences, as `care_ask_fe` does);
   - checked against the registry, so it can't override a built-in key.
4. **Section navigation:** jump between a note's sections from the keyboard (next and previous section, or go to a
   section by number).
5. **Discoverability:** `cmd+k` lists the shortcuts active in the current screen, including personal ones.
6. **Accessibility:** every shortcut has a visible, clickable equivalent. No shortcut-only features, and no single
   letter keys that fire while a clinician is typing in a field.
7. **Delivery:** a care_fe core change, since the registry and palette are core. Propose it alongside R1's
   "apply whole-note template".

### R19. Life history vs this episode

**Need:** keep data that belongs to the **patient's whole life** apart from data that belongs to **the current
episode**:
- **life history:** obstetric history, allergies, chronic diseases, past surgeries, family and social history,
  immunisations, long-term medications;
- **episode:** today's complaints, examination, plan, and this admission's notes.

Life-history data must be visible, and kept current, across every visit and department. Episode data stays with
its visit.

**What CARE has (checked 3 Dec 2026):**
- **Conditions** distinguish `chronic_condition` and `problem_list_item` (life history) from
  `encounter_diagnosis` (episode). A condition's encounter is optional (`care/emr/models/condition.py`).
- **Questionnaires** can be patient-level, not tied to a visit (`subject_type: patient`).
- **But AllergyIntolerance, MedicationStatement, Observation and Procedure each require an encounter**
  (`care/emr/models/*.py`). A life-history fact recorded during a visit is stored against that visit. It is still
  readable patient-wide, because lists query by patient.
- **No obstetric history resource.** It would be Observations (LOINC has obstetric history codes, such as gravida
  and para) or a patient-level questionnaire.

**To work out:**
1. **A scope on every dictionary field:**
   - `life-history`: carried forward, reconciled, shown in the safety summary (R17);
   - `episode`: belongs to this visit only.
   
   This is added to the dictionary in the standard (§2).
2. **Blocks inherit scope.** A note can contain both: an OPD note's "allergies" block updates the life history, and
   its "today's examination" block stays with the visit. The note shows which is which.
3. **Reconciliation, not re-entry:** at each visit, life-history blocks open pre-filled with the current state.
   The clinician confirms, adds or ends items. Allergies and chronic conditions are never silently copied as new
   records.
4. **One current view:** a patient-level "life history" panel (obstetric, surgical, family, social, allergies,
   chronic conditions, immunisations) that every department sees. It feeds the R12 summary.
5. **Ask the maintainers** whether allergies, medication statements and procedures could have an optional encounter
   when recorded as history.

### R20. Record lifecycle: locking, co-signing, addenda and versions

**Need:** clear rules for when a note becomes permanent, how it is co-signed, how an addendum is added, and how
colleagues can tell **older from newer**. This extends R7. The detailed FHIR shape is in the standard (§9).

**What CARE has (checked 3 Dec 2026):**
- **Once submitted, a questionnaire response appears to accept only a status change** (completed or entered in
  error; `questionnaire_response/spec.py:51-54`). Marking it entered in error **also marks its Observations as
  entered in error** (`api/viewsets/questionnaire_response.py:99-110`). So saved answers are already effectively
  immutable. **Verified on 4 Dec 2026** (§6.1): answers can't be edited; "entered in error" is allowed only within
  120 minutes and can't be undone.
- Responses carry a `revision`, and questionnaires have versions (`models/questionnaire.py`). All records carry a
  `history` field (`models/base.py:9`).
- **There is no draft, signing, co-signing or addendum.**

**To work out:**
1. **The states:** draft (the author can edit; autosaved), then **signed** (locked), then co-signed where required,
   then **amended** (an addendum was added), or **entered in error**.
2. **When a note locks:**
   - on signing;
   - an unsigned draft is flagged after a set time (for example, 24 hours), and listed on the author's and
     supervisor's worklists;
   - a policy decides whether it ever auto-locks unsigned.
3. **Co-signing:** rules per note kind and author role (for example, a resident's IPD, operative and discharge
   notes need a consultant). Co-signing doesn't change the content; the co-signer can add an addendum.
4. **Addenda:** a new, signed entry linked to the original. It's shown **directly beneath it, in time order,
   clearly labelled** "Addendum by …, on …".
5. **Older vs newer:**
   - **the timeline sorts by clinical time,** when the care happened, and **also shows the recorded time**, when it
     was written, wherever they differ (late entries are labelled);
   - **amended notes** show a badge and their addenda;
   - **superseded versions** (a corrected lab report, an edited draft) stay viewable, behind the current one;
   - **entered-in-error notes** stay visible, struck through, with the reason, but are excluded from summaries and
     trends.
6. **Audit:** every state change records who, when and why (FHIR `Provenance`).
7. **Delivery:** backend work in core (statuses, signing, rules), plus the timeline display. **This is the first
   thing to raise with the maintainers.** IPD, operative and discharge notes wait for it.

### R21. Diagnosis types

**Need:** record diagnoses by their role in care:
- **admitting** diagnosis;
- **provisional** (working or presumptive) and **differential** diagnoses;
- **final** and **discharge** diagnoses;
- **principal** and **secondary**;
- **comorbidities** and **complications**;
- pre- and post-operative diagnoses.

A colleague must be able to see how a diagnosis evolved over an admission.

**What CARE has (checked 3 Dec 2026):**
- Conditions carry a **verification status**: `unconfirmed`, `provisional`, `differential`, `confirmed`, `refuted`
  or `entered_in_error` (`care/emr/resources/condition/spec.py:32-37`).
- Conditions carry a **category**: `encounter_diagnosis`, `problem_list_item` or `chronic_condition` (R19).
- The diagnosis question type records them, SNOMED-coded.
- **No "use" or rank on an encounter's diagnoses** (admitting, discharge, principal) was found.

**To work out:**
1. **Two separate axes, as in FHIR:**
   - **certainty**, on the Condition itself: provisional, differential, confirmed, refuted. CARE has this.
   - **role in this encounter**, on the encounter's diagnosis list: admission, discharge, pre-op, post-op,
     comorbidity, complication, billing, plus a **rank** for principal and secondary. This is FHIR
     `Encounter.diagnosis.use` and `rank`, which CARE lacks: a backend proposal.
2. **Evolution:** a provisional diagnosis that is later confirmed or refuted keeps its history. The admission note
   shows the admitting diagnosis, and the discharge summary shows the final diagnosis, both linked to the same
   episode.
3. **Note kinds set the role:** the admission note's diagnosis block records admitting diagnoses; the discharge
   summary's records discharge diagnoses, principal first. ABDM's DischargeSummaryRecord and the discharge summary
   report (`care/emr/reports`) then use them.
4. **Coding:** SNOMED CT for the clinical record; ICD-10 (or ICD-11) for reporting and claims, mapped from SNOMED
   rather than entered twice.

### R22. ABDM care contexts

**Need:** know what a **care context** is under ABDM, and track them for each patient, so records can be shared
correctly.

**What a care context is.** Under ABDM, a care context is **a unit of a patient's health records at a provider**,
usually **one visit or one admission**. The provider (as a Health Information Provider) **links** each care
context to the patient's ABHA. Each has:
- a reference number and a display label, with no clinical detail in the label;
- the record types (HI types) it holds: OPConsultRecord, DischargeSummaryRecord, Prescription, DiagnosticReport and
  others.

When the patient consents, a requester receives the records of the care contexts covered by that consent.

**What CARE has:** OHC's `care-abdm` plugin already links care contexts. It builds the display from the
**encounter class and date** (`backend/src/abdm/hip/rules.py:41`), so **one care context per CARE encounter**. It
also handles the HIP flows: linking, consent and data sharing (`backend/src/abdm/hip/`).

**To work out:**
1. **Granularity:**
   - one care context per OPD visit, and one per admission (covering all its daily notes)?
   - and for specialty clinic tracks (R14): one per visit, or one per enrolment?
   
   Follow care-abdm's encounter rule unless there's a reason not to.
2. **What each care context holds:** which note kinds map to which HI types (standard §6). For example, OPD
   consultation and prescription are OPConsultRecord plus Prescription; admission notes, progress notes and
   discharge are DischargeSummaryRecord plus documents.
3. **When to link:** at the end of a visit, or at discharge, once the notes are signed (R20). Unsigned drafts are
   never shared.
4. **Results from e-Hospital (R13):** decide whether they become part of CARE's care contexts, or whether e-Hospital
   links its own. Avoid sharing the same report twice.
5. **Corrections:** when a shared note gets an addendum or is marked entered in error, decide how the change reaches
   ABDM.

### R24. Pre-visit patient interview

**Need:** the patient is interviewed on their phone after registration, so the doctor starts the consult already
knowing the main complaint and a short history. Raised by a neurosurgery consultant on 4 Dec 2026.

**Plan:**
1. After registration (and the ABHA check, R16), the patient gets a link to a short, adaptive history interview in
   their language.
2. Answers are saved as a patient-reported QuestionnaireResponse on the upcoming OPD encounter (R19 decides which
   answers are life history and which belong to this episode).
3. The AI summary (chief complaint, duration, key symptoms, current medicines, allergies) is prepared as soon as the
   interview ends, labelled as an AI draft, and the doctor accepts, edits or discards it.

**To work out:** the patient-facing surface (CARE's patient login or a separate app), languages, and consent wording.

### R25. Uploaded reports interpreted

**Need:** when the patient brings outside reports, the doctor sees the key values, what is abnormal and the trend
against earlier results, without reading every page.

**Plan:**
1. An uploaded report is read into draft values, each linked to the page it came from.
2. A value is flagged abnormal only against the reference range printed on the report or a cited source.
3. The doctor confirms values before they are saved as Observations or a DiagnosticReport. The interpretation text
   is labelled as an AI draft and is never a diagnosis.

R13 covers results from e-Hospital and the PACS; this is for documents from outside. Externally ordered results are
blocked today by the non-null `DiagnosticReport.service_request` (carbon-suggestion.md, item 8).

### R26. Synopsis of recent visits

**Need:** for a follow-up patient, a synopsis of the last 3–4 encounters (symptoms over time, findings, diagnoses,
what was prescribed and what changed), so the doctor does not open each old note or paper prescription.

**Plan:**
1. Ship a structured timeline first, without AI: past diagnoses, prescriptions and key findings by visit.
2. Add the AI synopsis on top. It is prepared ahead of the visit (once the patient is registered or checked in for
   the OPD), every statement links to its source, and entered-in-error records are left out (R20).
3. It is shown, not saved; the doctor may copy parts into the note.

Builds on R2 (copy forward), R12 (the patient summary) and R14 (follow-up forms showing the baseline and last visit).

**AI for R24–R26:** POLICY.md (AI) allows patient data to go only to an approved enterprise inference provider,
either run locally or in the cloud under an enterprise data-security agreement. Outputs may be prepared as soon as the
patient is registered, and stay drafts until a clinician reviews them.
