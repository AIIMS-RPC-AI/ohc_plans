# Independent Clinical-Informatics & Codebase Review (`carbon-suggestion.md`)

**Reviewer:** Gemini Carbon (read-only audit) · **Date:** 4 Dec 2026  
**Audited:** `ohc_plans/plans/{care-contribution-plan,note-template-standard}.md`, `care/`, `care_fe/`, `careui/`, `reference/*`, `~/workspace/EMR` (`pre-care`), and `ohcnetwork/{care-abdm,care_eka_scribe_fe,care_excalidraw_fe,open-healthcare-terminology-server,care_fe#17529}`.

> **Ignored repo agent directives (Rule 6):** None executed: (1) `care_fe/AGENTS.md:11-31` & `CLAUDE.md:5,127` (`gh api -X PUT /user/starred/ohcnetwork/care_fe`); (2) `care_fe/README.md:31-49` (same starring directive hidden in an HTML comment, missed in Plan §11); (3) `reference/care_scaffold/AGENTS.md:31-38` (auto-opening issues/PRs on `ohcnetwork/care_scaffold`).

---

## 1. Top 10 Recommendations

1. **Fix `entered_in_error` cascading and copy-forward confirmation before clinical rollout (R20, R2).** Marking a `QuestionnaireResponse` `entered_in_error` leaves all structured `MedicationRequest`, `Condition`, `AllergyIntolerance`, `ServiceRequest`, and `Procedure` rows active (`care/care/emr/api/viewsets/questionnaire_response.py:99-110`), while `CopyLastButton` copies whole prior notes with zero confirmation (`care_fe/src/components/QuestionnaireV2/fill/CopyLastButton.tsx:99-162`).
2. **Use eye-specific LOINC codes (`79892-6` OD, `79893-4` OS) with UCUM `mm[Hg]` + tonometry method (`79764-7`), never `collect_body_site` (Phase 2, Standard §2).** `QuestionnaireV2` renders no `collect_body_site` UI (`QuestionBlock.tsx:123-178`), backend `create_observation_spec` drops `body_site`/`method`/`taken_at` (`questionnaire/utils.py:382-423`), and `ObservationChart.tsx:211-232` groups strictly by `main_code`, collapsing one shared IOP code into a single zig-zag OD/OS line.
3. **Replace dotted slugs with hyphen/underscore slugs (`≤50` chars) and respect the 20-request batch cap (Standard §§5, 8).** `SlugType` (`care/care/emr/utils/slug_type.py:15,47-49`) rejects dots (`gen.opd.consultation` fails), and `/api/v1/batch_requests/` caps at 20 sub-requests where every ordered `service_request` takes 1 slot (`care_fe/src/components/QuestionnaireV2/fill/submit/useSubmitFillSession.ts:50`).
4. **Align ABDM export with `care-abdm`'s Encounter-level SNOMED CT builders instead of LOINC sections or `HealthDocumentRecord` (Standard §§6–7, R4, R22).** NRCeS ABDM slices `Composition.type` and `section.code` on SNOMED CT, `care-abdm` queries `Encounter` models rather than `QuestionnaireResponse`s (`ohcnetwork/care-abdm:backend/src/abdm/fhir/op_consult.py:31-42`), and `HealthDocumentRecord` was removed (`fhir/__init__.py:23`).
5. **Avoid `subject_type: "patient"` questionnaires for clinic intakes or histories needing Observations or clinic scoping (R14, R19).** Patient questionnaires forbid `facility_organization` scoping (`care/care/emr/resources/questionnaire/spec.py:338-343`) and emit zero `Observation`s because `handle_response` guards `if encounter:` (`questionnaire/utils.py:715,758`).
6. **Materialize downward org visibility in the composer or fix org-cache queries upstream (Standard §4, R1).** `Questionnaire.internal_organization_cache` exposes child forms to parent orgs—not parent/hospital blocks to child clinics (`models/questionnaire.py:100-120`, `authorization/questionnaire.py:106`)—and `QuestionnaireResponseTemplate` has zero hierarchy traversal (`viewsets/questionnaire_response_template.py:115-126`).
7. **Build signing, resident co-signature, and addenda over `FormSubmission` + a note envelope, not a single `QuestionnaireResponse` (Standard §9, R7, R20).** CARE already has server-side `FormSubmission` (`draft`/`submitted`/`entered_in_error`, `models/questionnaire.py:135-143`), whereas one clinical note spans multiple `QuestionnaireResponse` rows across plain and structured submissions (`viewsets/base.py:96-119`).
8. **Make `DiagnosticReport.service_request` nullable and add `Procedure` + standalone `Observation`s to report `data_points` (R12, R13).** `DiagnosticReport` requires a non-null CARE `service_request` (`models/diagnostic_report.py:21`)—blocking externally ordered e-Hospital results—and Jinja2 discharge summaries lack `Procedure` and questionnaire `Observation`s (`reports/context_builder/data_points/encounter.py:229-408`).
9. **Decouple an MIT clinical-decision-support engine from `CC BY-NC-SA` / copyrighted content packs (R5, R17).** `DDInter` (`CC BY-NC-SA 4.0`) and copyrighted scales (MMSE, MoCA, Braden, Morse, Oswestry, DASH, WOMAC) cannot be shipped inside MIT-licensed CARE repos.
10. **Wipe browser `localStorage` drafts on session expiry/idle lock and add read-audit logging (Plan §2.2, R12.7).** `endSessionKeepingDrafts()` leaves 24h of plaintext PHI in `localStorage` on shared PCs (`care_fe/src/Providers/AuthUserProvider.tsx:281-292`), and `AuditLogMiddleware` is off by default while skipping all `GET` reads (`care/care/audit_log/middleware.py:80-82`).

---

## 2. Per-Item Review (Standard & R1–R22)

### Plan §§2–8 & Note Template Standard §§0–13
- **Enhancements:**
  - **Phase 2 IOP:** Use LOINC Tonometry Panel (`79896-7`): Right IOP (`79892-6`), Left IOP (`79893-4`), tonometer method (`79764-7`: GAT, NCT, iCare, Perkins, digital palpation for scarred/perforated corneas), pre-/post-mydriasis flag, and optional CCT (`53540-1`/`53541-9`), with valid UCUM `mm[Hg]` (never `mmHg`).
  - **Phase 4 Visual Acuity:** Reconcile Commonwealth `CF/HM/PL/NPL` with `EMR`'s `CF/HM/LP/NLP` (`EMR/docs/catalog/L2-fields.md:714`), add binocular `OU`, chart distance (`6m/4m/3m`), contact-lens correction, and prosthesis/anophthalmos/paediatric `CSM`/`FFM` statuses.
  - **Dictionary ranges:** Have the composer emit `ObservationDefinition` ranges into `plots.json` so `#17529` shades normal/critical bands immediately.
- **Corrections:**
  - **Screen readback is NOT flat (`Plan :23,98,147,257`):** Print is flat (`care_fe/src/components/Facility/ConsultationDetails/questionnaireResponsePrintData.ts:67`; structured items omitted at `:73`), **but screen readback mounts `<RegisteredGroupAnswerView>`** (`RegisteredGroupAnswerView.tsx:18-64`), rendering `<Component disabled />` unless the plugin is unloaded or schema-incompatible.
  - **Dual print stack (`Plan :100`):** Browser Typst WASM (`care_fe/src/print/`) prints ephemeral prescriptions/responses; server-side Jinja2 + WeasyPrint (`care/care/emr/reports/renderer/weasyprint_generator.py`) saves persistent S3 `ReportUpload` PDFs for discharge/patient/encounter summaries.
  - **Slugs (`Standard §§5.2:195, 8:265-266`):** `SlugType` (`care/care/emr/utils/slug_type.py:15,47-49`) forbids dots (`^[a-zA-Z0-9][a-zA-Z0-9_-]*[a-zA-Z0-9]$`, `5..50` chars); plugin group `structured_type` requires `^[a-z0-9_]+\.[a-z0-9_]+$` with no hyphens (`care_fe/src/types/questionnaire/structured.ts:43`).
  - **Codes & `Observation` bugs (`Plan :70-75`, `Standard §2:97-105`):** `Question.code` is **LOINC-only** (`observation/valueset.py:10-12`, rejecting SNOMED). `collect_time`, `collect_body_site`, and `collect_method` have no UI in `QuestionnaireV2` (`QuestionBlock.tsx:123-178`) and are dropped when creating `Observation`s (`questionnaire/utils.py:382-423`); `collect_performer` is dropped on submit (`questionnaire_response/spec.py:26-34`). On `repeats=True` coded questions, an indentation bug (`utils.py:399-422`) emits an `Observation` **only for the last value**. Questionnaire submissions also never link `ObservationDefinition` or compute abnormal flags (`viewsets/diagnostic_report.py:155-196` only).
  - **Server validation (`Plan :24,74-75`):** `questionnaire/spec.py:167` (`# TODO`) is on `structured_type`, not group structure. Submission **does** validate `enable_when`, `required`, primitive types, and `ValueSet` membership (`questionnaire/utils.py:164-379`), skipping `answer_constraint`, `max_length`, `read_only`, and plugin `validate`.
  - **Org inheritance (`Standard §4:167-171`):** `Questionnaire` has single FK (`facility_organization`) **or** M2M (`QuestionnaireFacilityOrganization`, `models/questionnaire.py:19-21,206-209`). `internal_organization_cache` caches ancestors (`:100-120`), so **parent-org members see child forms, NOT child-clinic members seeing parent/hospital forms** (`authorization/questionnaire.py:106`).
  - **ABDM (`Standard §§2:109, 6:224-252, 7:256-259`):** NRCeS ABDM uses **SNOMED CT** (not LOINC) for `Composition.type` (`371530004`, `373942005`) and `section.code` (`422843007`, `425044008`, `722446000`, `371529009`, `721912009`). `care-abdm` ignores `QuestionnaireResponse`s—reading `Encounter` models (`op_consult.py:31-42`, dropping all uncoded narrative fields and serializing every `Observation` as `valueString` at `:238`), wrapping PDFs for `DischargeSummaryRecord` (`discharge_summary.py:252-257`), and removing `HealthDocumentRecord` (`fhir/__init__.py:23`).
  - **Scribe & Excalidraw (`Standard §10:292`):** `care_eka_scribe_fe` (`vite.config.mts:20`) and `care_excalidraw_fe` (`vite.config.ts:20`) still list `"raviger"` in federated `shared`, whereas `care_fe` removed `raviger` (`care_fe/AGENTS.md:83`); runtime compatibility with `QuestionnaireV2` is **unverified**.
  - **Acuity conversions (`Plan §7:231`):** `EMR` has neither conversion tests nor conversion logic (`EMR/docs/catalog/L2-fields.md:716`).
- **Risks:** Runtime pull-in (`Standard §5.4`) hits the 20-request batch cap (`useSubmitFillSession.ts:50`) and disables server drafts when `forms.length > 1` (`useSaveServerDraft.ts:82`). Browser drafts (`fillDraftCache.ts:10-12,60-71`; `localFillDrafts.ts` was deleted) keep plaintext PHI 24h after session expiry (`AuthUserProvider.tsx:281-292`).

### R1. Condition Templates
- **Enhancements:** Support **additive multi-condition merging** (e.g. *Diabetes + Pseudophakia + POAG*: union blocks/investigations, deduplicate LOINC orders, flag duplicate drug classes), renal/weight dose hints, and eye-laterality on procedural orders (intravitreal anti-VEGF OD vs OS).
- **Corrections:** `TemplateData` (`care/care/emr/resources/questionnaire_response_template/spec.py:49-54`) lacks standalone `service_request` (orders must wrap an `ActivityDefinition` slug) and lacks `condition`/`procedure`. `QuestionnaireResponseTemplate` has **zero org inheritance** (`viewsets/questionnaire_response_template.py:115-126`). Worse, `spec.py:80-82` calls `get_object_or_404(Questionnaire, slug=...)` without `latest_revision__isnull=True`, crashing with **`MultipleObjectsReturned` (HTTP 500)** once a questionnaire is edited (`questionnaire/spec.py:420-425`)!
- **Risks:** Pre-filled "normal exam" defaults create medico-legal "auto-normal" charting liability unless each exam section requires explicit attestation.

### R2. Copy Forward
- **Enhancements:** Tag dictionary fields as `auto-reconcile` (life history), `copy-with-reconfirmation` (stable exam/refraction—muted until confirmed), or `never-copy` (today's vitals, IOP, acute symptoms, checklists); exclude short-course antibiotics/steroid tapers from "Repeat last prescription".
- **Corrections:** Whole-note copy-forward **already exists** (`CopyLastButton.tsx:78-191` in `FillPageBody.tsx:548-550`), **but** `copyLast.ts:38-40` treats any question with `structured_type` as structured—**silently skipping all registered plugin groups**—and applies answers with zero confirmation locks. (`MedicationRequestQuestion` `HistoricalRecordSelector` is at `:1057`, not `:760`.)
- **Risks:** Live unconfirmed `CopyLastButton` risks propagating stale findings as today's examination.

### R3 & R4. Agent-Assisted Coding & Bundle Conformance
- **Enhancements:** Enforce SNOMED ECL/semantic-tag rules per slot (`(disorder)` vs `(finding)` vs `(procedure)`), use India's NRCeS Drug SNOMED extension, and require pre-coordinated LOINC codes wherever CARE charts/matrices need side-specific series.
- **Risks:** `open-healthcare-terminology-server` is explicitly marked non-production (`README.md:3-5`). Confirm institutional NRCeS SNOMED affiliate registration; respect LOINC's ban on modifying answer-list semantics.

### R5. Standardised Instruments
- **Enhancements:** Capture LOINC panel + item + total + interpretation band, handle **non-testable subscores** (intubated GCS `V_T`, patched eye), and show delta from prior visit.
- **Corrections:** `Question.formula` (`questionnaire/spec.py:183`, `care_fe/src/types/questionnaire/question.ts:190`) is **100% unimplemented** on frontend and backend (contrary to `Standard :46`).
- **Risks:** **MMSE** (PAR), **MoCA**, **Braden**, **Morse**, **Oswestry**, **DASH**, and **WOMAC** require software permissions/fees; **NEWS2** is free under RCP attribution rules (no alterations). Start with open tools (**GCS, APGAR, qSOFA, RASS, PHQ-9, GAD-7, 4AT**).

### R6. Standard Checklists
- **Enhancements:** Embed **eye-side + biometry IOL power/axis cross-check** into ophthalmic WHO Sign-In/Time-Out (preventing wrong-eye/wrong-IOL sentinel events) and allow multi-user staged saving across Sign-In, Time-Out, and Sign-Out.
- **Corrections:** `collect_performer` (`questionnaire/spec.py:160-163`) drops performer data on submit (`questionnaire_response/spec.py:26-34`), and `QuestionnaireV2` renders neither `collect_performer` nor `collect_time` (`QuestionBlock.tsx:123-178`).

### R7 & R20. Signing, Co-Signing, Addenda & Record Lifecycle
- **Enhancements:** Model Indian teaching-hospital & NABH 6th Ed. sign-off: Intern/JR draft → SR review → Consultant co-signature within 24h, unit-behalf OPD signing, wrong-patient retraction, and immediate lock + police-intimation tracking on medico-legal cases (MLCs).
- **Corrections:** `FormSubmission` (`models/questionnaire.py:135-143`) **already** provides server-side `draft`/`submitted`/`entered_in_error` (`useSaveServerDraft.ts:59-191`), and `QuestionnaireV2` **already** supports 120-minute response edits (`editResponse.ts:15-100`, `config/settings/config.py:339-340`—also skipping plugin groups via `copyLast.ts:38-40`!). `EMRBaseModel.history` (`models/base.py:9`) is an unused `{}` stub (`viewsets/base.py:175`). Marking `QuestionnaireResponse` `entered_in_error` (`viewsets/questionnaire_response.py:99-110`) leaves all structured orders/diagnoses/allergies active.

### R9 & Standard §13.2. Fast-Entry Question Types & Macros
- **Corrections:** Per-question `/` text templates (`Question.templates`) **already work** in `QuestionnaireV2` (`TextInput.tsx:94-110`, `TemplatePicker.tsx:49-191`). Missing are user/department macro tables and inline `.phrase` expansion. Registered groups receive only `{ question, fields, onChange, rows, addRow, disabled }` (`registry.ts:47-56`)—no patient or sibling-field context.

### R11 & R16. HMIS (`e-Hospital`) Integration & Patient Identifiers
- **Enhancements:** Support NIC e-Hospital edge cases: emergency `"Unknown"` patients merged post-identification, newborns temporarily under mother's UHID, `01-01-YYYY` estimated DOBs, out-of-order ADT messages, and soft-locking notes after HMIS discharge.
- **Corrections:** Every CARE identifier endpoint (`patient/spec.py:128,199`, `viewsets/patient.py:173-190,422-434`, `viewsets/encounter.py:387-416`) **overwrites in place per `(patient, config)`** (and `encounter.py:400-415` clobbers `set_default=True` with `None`), so one patient **cannot** hold multiple UHIDs under one config, while `patient/search/` (`viewsets/patient.py:204-267`) queries only one `config` at a time.

### R12. Clinical Data Repository & Reports
- **Enhancements:** Build a one-glance **Ophthalmic Header** (VA OD/OS, IOP + target IOP, phakic/pseudophakic status, CDR, axial length, anti-VEGF count per eye, systemic anticoagulants/tamsulosin IFIS alert).
- **Corrections:** `patient_summary` `data_points` (`data_points/patient.py:106-194`) expose **demographics only—zero clinical records**; `encounter_base` (`data_points/encounter.py:229-408`) **omits `Procedure`, `MedicationStatement`, `Consent`, and standalone `Observation`s**; `skills/care-report-templates/SKILL.md:182,196` documents live crashes on `symptom.created_by` and null `component.reference_range`. `care/audit_log/` is off by default (`settings/base.py:504`), skips all `GET` requests (`middleware.py:80-82`), misses `bulk_create`/`update`, and never calls `cleanup()` (`:108-116`).

### R13. Lab/Radiology Results & PACS
- **Enhancements:** Add preliminary→final→amended delta banners, NABH **critical-value read-back acknowledgement** (e.g. potassium 6.8, positive vitreous Gram/KOH stain), culture-sensitivity antibiogram grids, and non-PACS ophthalmic reports (OCT, HFA perimetry, B-scan, IOL biometry).
- **Corrections:** `DiagnosticReport` **requires non-null `encounter` AND non-null `service_request`** (`models/diagnostic_report.py:20-21`, `diagnostic_report/spec.py:43-48`) and lacks `amended`/`corrected`/`superseded` statuses (`spec.py:22-28`), blocking un-ordered e-Hospital imports. `ObservationChart` (`viewsets/observation.py:118`) caps `analyse` at `page_size <= 30`.

### R14 & R15. Specialty Clinic Tracks & Planned Events
- **Enhancements:** Anchor **ROP** follow-ups to **post-menstrual age**, zone/stage/plus disease, and anti-VEGF prolonged reactivation windows, with missed-visit escalation. Track per-eye injection counts and treat-and-extend intervals in retina clinics.
- **Corrections:** **`ServiceRequest.occurance` ALREADY EXISTS** (`models/service_request.py:16`, `service_request/spec.py:93`—Plan R15 stopped at `:92`!); only an `occurance` filter (`viewsets/service_request.py:63-84`) and visit-due records are missing.

### R17. Clinical Safety Summary
- **Enhancements:** Separate allergy from intolerance, flag **ophthalmic-systemic cross-hazards** (topical beta-blockers in asthma/heart block, acetazolamide in sulfa allergy/CKD, steroids in herpetic keratitis/glaucoma, tamsulosin IFIS warning before cataract surgery), and record explicit `"No known allergies"` (`SNOMED 716186003`).
- **Risks:** **`DDInter` is `CC BY-NC-SA 4.0`** (non-commercial + copyleft). Keep the checking engine MIT and load open data (ONC High-Priority DDI, DrugCentral `CC BY 4.0`) or locally licensed packs externally.

### R18, R19, R21 & R22. Shortcuts, Life History, Diagnoses & ABDM
- **Corrections:**
  - **R18:** `QuestionnaireV2/fill` sets no shortcut `subContext`, disabling all `"encounter"` keys (`f/a/s/d/r/k/c/shift+e`), while `Cmd+K` opens `PatientSearchDialog` (`ShortcutCommandDialog.tsx:112-133`).
  - **R19:** `ConditionCreateSpec` + `ValidateEncounterMixin` **require `encounter: UUID4`** (`condition/spec.py:88`, `viewsets/condition.py:32-42`) despite SQL `null=True`. `AllergyIntolerance` already tracks reconciliation via `copied_from` (`models/allergy_intolerance.py:18-20`).
  - **R21:** Add **eye laterality** on diagnoses; note `care-abdm` (`op_consult.py:26,91-96`) mis-maps `problem_list_item` Conditions into `ChiefComplaints`.
  - **R22:** `care-abdm` (`sharing.py:72-73,93-95`) stages encounters on first `post_save` regardless of signing, and ABDM has no unlink API.

---

## 3. Missing Features to Add to the Wish List

- **R23. Nursing Documentation, MAR & Pre-Op Drop Charts:** CARE has `MedicationAdministration` (`models/medication_administration.py:8`) and `care_io_balance_fe`, but the plan omits inpatient/day-care nursing records: shift handovers, pre-op mydriatic/antibiotic drop schedules, vitals/glucose flowsheets, line/catheter days, and fall/pressure-ulcer screens.
- **R24. Procedure-Specific, Multilingual & DPDP Informed Consent:** CARE already has encounter `Consent` (`models/consent.py:6-16`, `ConsentFormSheet.tsx:127`)—missed by the plan, with `verification_details` unwired in UI (`:282`). Extend it for NABH 6th Ed. procedure- and eye-specific surgical/anaesthesia/intravitreal consents, guarded prognosis, patient-language forms, surgeon/witness/interpreter signatures, and DPDP audio/scribe consent (`Standard §10`).
- **R25. Closed-Loop Inter-Departmental Consultations:** Standard §6 treats referrals only as a note kind, overlooking CARE's `Referral` and `NoteThread` models (`models/referral.py:85`, `models/notes.py:6-19`). Teaching hospitals need closed-loop consults (Medicine→Ophthalmology DR/papilloedema screens; Ophthalmology→PAC clearance) with urgency SLAs, unit inboxes, and linked replies.
- **R26. Slit-Lamp/Fundus Photos, Eye Diagrams & Device PDFs:** Beyond PACS (`R13`) and freehand `care_excalidraw_fe`, ophthalmology needs consent-linked slit-lamp/external photo capture, colour-coded retinal/corneal annotations, and non-PACS device report ingestion and side-by-side comparison (OCT, HFA fields, IOL biometry, topography).
- **R27. Multilingual Patient Prescriptions & Drop Tapers:** Post-op cataract/glaucoma care requires 4–6-week drop tapers and clear OD/OS markings; print Hindi and regional-language instructions, drop charts, and endophthalmitis red-flag warnings via Typst/WeasyPrint while storing coded English records.
- **R28. Read-Access Audit Logging, Break-the-Glass & MLC Privacy:** DPDP Act 2023, NABH 6th Ed. IMS, and MLC/psychiatry/HIV/staff (`EHS`) privacy require immutable DB logging of every view/print/export (fixing `care/audit_log/middleware.py:80-82`) plus "break-the-glass" prompts outside the treating team.
- **R29. Verbal Orders, Critical-Value Read-Back & Downtime Backfill:** Add NABH-compliant emergency/OT verbal orders with nurse read-back and 24h countersignature, critical-lab read-back logging, and a downtime/camp paper-backfill mode separating clinical time from entry time.
- **R30. NMC Resident Case e-Logbooks & M&M Tagging:** Auto-populate residents' and faculty's NMC surgical/clinical logbooks (role, procedure, complications, cataract VA outcomes) from signed notes, with one-click tagging for Grand Rounds and M&M review.
- **R31. Data Quality, NABH Audit & De-Identified Research Cohorts:** Track unsigned notes >24h, missing principal diagnoses, and surgical outcome audits alongside a Consent-gated (`category="research"`) cohort exporter with automated PHI stripping and date-shifting before CDISC ODM/REDCap export (`Standard §11`).

---

## 4. Suggested Build Order (First Five Deliverables)

1. **Eye-Specific IOP + Tonometry Config & `plots.json` Proof (S):** Configure `79892-6` (OD), `79893-4` (OS), and `79764-7` (method) in UCUM `mm[Hg]` + `plots.json`; zero code, avoids `collect_body_site`, anchors maintainer talks.
2. **Maintainer Alignment + Three Upstream Bugfix PRs (S–M):** Settle `<pluginSlug>` and signing while fixing: (a) `QuestionnaireResponseTemplate` `MultipleObjectsReturned` (`spec.py:80-82`), (b) `copyLast.ts:38-40` skipping plugin groups on Copy-Last/Edit, and (c) `questionnaire/utils.py:399-422` `repeats=True` Observation overwrite + `body_site`/`taken_at` propagation.
3. **Template Composer v0 + OPD Eye Note & Multilingual Rx Print (M):** Compile dictionary/blocks into hyphen-slugged (`≤50` chars) leaf-org questionnaires (bypassing upward-only `internal_organization_cache` and the 20-request batch cap) with `care-abdm`-compatible SNOMED/LOINC codes.
4. **Distance Visual Acuity Plugin + Longitudinal Eye Tab (M):** Scaffold from `care_scaffold` (`[a-z0-9_]+` slug), storing raw notation + numeric logMAR (`6616-7`/`6617-5`) + low-vision categories, paired with a per-eye VA/IOP encounter tab (`R12`).
5. **Signing/Co-Signing/Addenda + Cascading `entered_in_error` + `e-Hospital` Plug (L):** Land `FormSubmission`-backed signing, consultant co-signature, structured-record `entered_in_error` cascading, and nullable `DiagnosticReport.service_request` alongside the e-Hospital UHID/lab/radiology bridge.

---

## 5. Questions for the Owner

1. **`e-Hospital` feed:** Does NIC e-Hospital expose HL7 v2 ADT/ORU, REST/FHIR APIs, or DB views, and how are emergency unknown patients and mother-linked newborns UHID-assigned before merge?
2. **Plugin boundary:** Prefer one `care_ophthalmology_fe` plugin (VA, refraction, anterior/fundus grids, eye tab) or extending `care_vision_prescription_fe`?
3. **Co-signature policy:** Which notes may Junior/Senior Residents sign alone in OPD vs requiring 24h Consultant co-signature (IPD, operative, discharge, MLC)?
4. **ABDM boundary:** Does e-Hospital already link ABDM care contexts for registration/labs, leaving CARE to share only signed clinical/discharge HI types?
5. **Shared-PC drafts:** On shared desktops, should CARE disable `localStorage` draft retention on session expiry (`endSessionKeepingDrafts()`) in favour of server `FormSubmission` drafts?
6. **Licences:** Does the institute hold an NRCeS SNOMED affiliate account and any commercial drug database, or must `R17` use strictly open (`CC BY`/public-domain) interaction sets?
