# Note template standard

**Status:** draft v2 for review.
**Date:** 3 December 2026.
**Applies to:** every clinical note template built for CARE in this workspace.
**Related:** [care-contribution-plan.md](./care-contribution-plan.md).

## The idea

Clinical notes are built in four layers:
- **a data dictionary** of governed, coded clinical fields;
- **building blocks**: reusable groups of those fields;
- **templates** that compose blocks into a standard note, defined at five levels: hospital, department, unit, clinic or
  OPD, and doctor;
- **blocks pulled in at runtime** while a note is being written.

**What it borrows:**
- **from openEHR:** governed archetypes, composed into templates;
- **from VistA CPRS:** standard note kinds, template tiers and signature rules.

**What it runs on:**
- the note: FHIR documents and India's ABDM profiles;
- fields: LOINC, SNOMED CT and UCUM;
- capture: CARE's own resources;
- research export: CDISC ODM.

**How facts and codes are marked:**
- Facts about CARE cite code in `~/workspace/ohc/care` and `care_fe`.
- **Codes marked "verify" were written from memory.** Check each one against the official LOINC, SNOMED or ABDM
  release before any template uses it.

## 0. Everything is a note

**One concept covers all clinical documentation:**
- an OPD note and a discharge summary;
- a glaucoma clinic intake form and its follow-up form;
- a WHO checklist and a handover.

Each is a **note definition**, and every note definition answers the same five questions:

| Facet | Question it answers | Examples | In CARE today |
| --- | --- | --- | --- |
| **1. Applicability** | **Where and when** is this note used, and by whom? | Glaucoma clinic, outpatient visits, doctors only, only for patients enrolled in the clinic | The questionnaire's owning organisation (`facility_organization`, `spec.py:289`) and subject (`patient`, `encounter` and others, `spec.py:89-95`). Encounter class and roles: to work out. |
| **2. Content** | **What fields** does it hold? | Blocks from the library, made of dictionary fields | Questions and groups, compiled from blocks (§3, §5) |
| **3. Layout** | **How** are they arranged? | Sections, paired and matrix layouts, display options | Sections and groups, `styling_metadata`, registered groups (§13) |
| **4. Validation** | **What makes it valid?** | Required fields, ranges, cross-field checks, **rules about other notes** | `required`, `answer_constraint`, `enable_when`, `formula`; plugin `validate` (browser only); submit-time `actions` |
| **5. Terminology** | **What does each field mean?** | LOINC question, SNOMED answers, UCUM unit | `Question.code`, `answer_value_set`, `unit` (§2) |

The rest of this standard is the detail of these five facets: the dictionary and blocks (content and terminology),
the five levels (applicability), and the composer, which assembles them.

### 0.1 Rules about other notes

Some validation looks beyond the note itself. For example:
- "a glaucoma follow-up only after the intake is complete";
- "at most one follow-up per day";
- "a post-op note only after an operative note".

| Rule | Kind |
| --- | --- |
| **Hard rule:** blocks saving, for a real clinical reason | Rare; each needs a written justification |
| **Soft rule (the default):** warns, and the clinician can proceed with a reason | Most sequence rules. Edge cases do happen (a patient seen twice in a day, an intake done on paper), so the default is to warn, never to block. |

**In CARE:**
- Submit-time actions evaluate a condition over the answers and some patient context, and can show a message
  (`QuestionnaireV2/README.md`, "Actions"; the instruction `show_message`).
- They **can't yet see the patient's other notes.** A context value such as "has a completed `<note>` for this
  patient", or "count of `<note>` today", would let these rules work. That's a proposal for the maintainers (§12).


| # | Decision | Status |
| --- | --- | --- |
| 1 | **Data first.** Notes are structured, coded answers. Narrative is an output, plus one free-text section per note. | Decided |
| 2 | A fixed catalogue of note kinds (§6). Departments and other levels create templates only within a kind. | Recommended |
| 3 | A clinical documentation group owns the dictionary, the core blocks and the hospital templates. Each level owns its own additions. | Recommended; the owner starts as that group |
| 4 | **Signing, co-signing and addenda are required** (§9) | Decided |
| 5 | Drugs are captured once, as medication orders in the note. The prescription is printed from them. | Recommended |
| 6 | **Cloud speech-to-note is acceptable.** Trials use Gemma models on GCP and Eka models (§10). | Decided |
| 7 | **Forms are built in CARE's form builder,** at the institute, department, unit and personal levels. The repo and compiler (§5) only **seed** the forms we predefine; once imported, CARE's copy is the master (owner's decision, 4 Dec 2026). | Decided |
| 8 | **Fields: LOINC asks, SNOMED CT answers, UCUM measures** (§2) | Agreed; the SNOMED licence and terminology server are still open |
| 9 | **Every note template must export as a valid ABDM/FHIR document** (§7) | Decided |
| 10 | CDISC ODM export, so REDCap can import forms and data (§11) | Later |
| 11 | **Dictionary, then blocks, then templates at levels, then runtime pull-in** (this document) | Decided |

## 2. Layer 1: the data dictionary

**One governed entry per clinical field.** A field is defined once and reused everywhere.

| Attribute | Meaning | Standard |
| --- | --- | --- |
| `id` | A stable key, for example `vitals.bp.systolic` or `eye.iop` | Local |
| Label and help | What the clinician sees | i18n keys |
| Question code | What is asked or measured | **LOINC** |
| Data type | Decimal, integer, choice, text, date… | CARE `QuestionType` (`spec.py:59-75`) |
| Unit | For measured fields | **UCUM** |
| Answer value set | For coded answers | **SNOMED CT**, or a LOINC answer list |
| Body site and laterality | Whether the field is captured per site or per eye | SNOMED CT (`collect_body_site`) |
| Ranges and interpretation | Normal, abnormal and critical | CARE ObservationDefinition |
| Becomes | An Observation, a structured record, or text | — |
| **Scope** | **`life-history`** (belongs to the patient's lifetime: carried forward and reconciled) or **`episode`** (belongs to this visit) | Plan R19 |
| Version and status | Draft, active or retired | — |

**How it lives in CARE:**
- Measured and coded fields are published as **ObservationDefinitions**. These already hold the LOINC code, data
  type, UCUM unit, and qualified ranges with interpretation (`observation_definition/spec.py:147-150`). Coded answers
  are published as **value sets**.
- Diagnoses, procedures, drugs and allergies are not dictionary fields. They use CARE's **structured question
  types**, which are already SNOMED-coded.
- Narrative fields have no code. Their **section** carries a LOINC section code (§6).

**Rules:**
- **Coded fields use value sets, not `answer_option`.** Answer options hold plain values with no coding
  (`spec.py:116-118`).
- **Never define the same concept twice.** Before adding a field, search the dictionary by LOINC code.
- **Gaps:**
  - a question can't point at an ObservationDefinition; it only repeats the code, so the link is kept by the
    compiler (§5);
  - question codes accept LOINC only (`observation/valueset.py:10-11`), so a measured field with no LOINC code can't
    become an Observation. Both go to the maintainers (§12).
- **Open:**
  - the SNOMED CT licence: India is a SNOMED member through NRCeS; confirm the institution's affiliate status;
  - the terminology server: the default `SNOWSTORM_DEPLOYMENT_URL` (`config/settings/base.py:764`) points at a
    server elsewhere.

## 3. Layer 2: building blocks

**A block is a named, versioned group of dictionary fields that is clinically meaningful on its own.** Examples:
- BP panel;
- vitals set;
- pain score;
- GCS;
- ASA grade;
- visual acuity per eye;
- IOP per eye;
- slit-lamp anterior segment;
- wound check;
- airway assessment;
- SBAR item;
- discharge advice.

| Rule | Why |
| --- | --- |
| A block references dictionary fields by `id`; it never defines a field inline | One meaning per field |
| A block is used inside a **section** of a note kind (§6) | Keeps notes aligned across departments |
| A block declares the sections it fits | Stops a block landing in the wrong place |
| Blocks are versioned. A template pins a block version, and a new version never changes past notes. | Saved notes stay readable |
| Per-eye or per-side blocks flatten side × field into child questions | CARE allows no nested repeats (`registry.ts:123-126`) |
| **When a block needs a plugin:** a block that needs a custom layout (bilateral grids, charts, diagrams) is a **registered question group** in a CARE plugin, over the same dictionary fields | CARE renders plain groups automatically; layouts beyond that need code |

**How it lives in CARE:**
- **At design time,** a block is expanded into its template by the compiler (§5).
- **At runtime,** each block is also published as a **small standalone questionnaire,** so it can be pulled into
  any open note (§5.4).

## 4. Layer 3: templates at five levels

A template is one note kind's sections, filled with blocks. Each level adds to the one above it.

| Level | CARE home | May | May not |
| --- | --- | --- | --- |
| **Hospital (core)** | The facility's root organisation | Fix the sections of each note kind; set required blocks (identity, allergies, signature) | — |
| **Department** | `facility_organization` of type `dept` | Add department blocks to sections (for example, ophthalmology adds VA, IOP and slit lamp to the OPD consultation) | Remove or reorder sections; remove required blocks |
| **Unit** | A nested organisation (`team`) | Add or reorder optional blocks within a section; set defaults | Remove department-required blocks |
| **Clinic / OPD** | A nested organisation (`team`) | The same as a unit, for a particular clinic | The same |
| **Doctor** | The user | Personal default answers (CARE saved answer templates scoped to `users`); a list of favourite blocks | Change the structure |

Departments, units and teams in CARE already nest: `facility_organization` has a `parent` and an `org_type` of
`dept`, `team`, `role`, `root` or `other`. Questionnaires carry one `facility_organization`. Saved answer templates
carry `users` and `facility_organizations` (`questionnaire_response_template/spec.py:58-68`). They can also include
medication orders, service requests and activity definitions, which covers order sets. **Checked in a running
CARE on 4 Dec 2026** ([plan §6.1](./care-contribution-plan.md#61-phase-0-results-4-dec-2026)): **they don't.**
- A questionnaire is visible to members of its owning organisation **and of that organisation's ancestors**, so a
  department sees its units' questionnaires, but a unit doesn't see the department's.
- Saved answer templates are visible only to exact members of the named organisations, with no inheritance in either
  direction.

That was upstream CARE. **On care branch `vg/core` (4 Dec 2026), lower organisations now inherit:** a unit sees
its department's and the facility's questionnaires and saved answer templates; siblings still don't see each other's
([plan §6.1](./care-contribution-plan.md#61-phase-0-results-4-dec-2026)). So the compiler publishes each level once,
to its own organisation. Until that change is upstream, a deployment on stock CARE still needs the compiler to
publish to every organisation below (§5.3).

## 5. How it runs: the composer and CARE

### 5.1 Source of truth

A repo holds, as plain files:
- `dictionary/`: one file per field, or per domain;
- `blocks/`: one file per block;
- `templates/<level>/`: one file per note kind per level.

Each level's file lists only its **additions** to the level above. **The repo is only a seed** (owner's decision,
4 Dec 2026): clinicians build and change forms in CARE's form builder, and that is the master copy. The compiler
imports our predefined forms once; after that, edits in CARE are expected, and the compiler must not overwrite them
(re-importing a form that has changed in CARE needs a person's decision).

### 5.2 Compile

A small compiler takes the repo and, for each organisation in the tree and each note kind:
1. **Resolves inheritance:** core, plus department, plus unit, plus OPD.
2. **Expands blocks into fields,** copying each field's code, type, unit and value set from the dictionary.
3. **Checks the result:**
   - every field binds to the dictionary;
   - required blocks are present;
   - sections are in skeleton order;
   - the export is a valid ABDM/FHIR document (§7).
4. **Writes one CARE questionnaire,** with a slug of the form `<org>.<setting>.<kind>` and owned by that organisation.

This is the same pattern as the vcms-app XLSForm compiler (`vcms-app/packages/forms`).

### 5.3 Import

Publish the results through CARE's API, at three levels:
- **dictionary:** ObservationDefinitions and value sets;
- **questionnaires:** one per organisation per note kind, plus one per block;
- **saved answer templates:** one per level.

Each import is versioned and repeatable.

### 5.4 Runtime pull-in

**This already works in CARE.** A fill session can hold several questionnaires added during the session and submits
them as one batch (`care_fe/src/components/QuestionnaireV2/README.md`, `fill/`). Any block questionnaire can be
added to the note being written. A doctor's favourite blocks are shortcuts to these.

### 5.5 Later: "include block" in CARE itself

Propose to the maintainers a question type that **references a block questionnaire by slug and version**, resolved
when the form is rendered and submitted. Bring the compiler as working evidence. That would let admins compose in
the studio and retire the compiler.

## 6. Note kinds and section skeletons

Every template belongs to exactly one kind. The LOINC document codes are candidates and must be verified.

| Kind | Setting | ABDM profile for exchange | Candidate LOINC document code (verify) |
| --- | --- | --- | --- |
| OPD consultation note | OPD | OPConsultRecord | 11488-4 Consult note |
| Prescription | OPD and discharge | Prescription | (a FHIR Bundle of MedicationRequests; no note code) |
| Referral and inter-department consultation | Both | OPConsultRecord | 57133-1 Referral note |
| IPD admission (history and physical) | IPD | HealthDocumentRecord | 34117-2 History and physical note |
| Progress and daily note | IPD | HealthDocumentRecord | 11506-3 Progress note |
| Ward round note | IPD | HealthDocumentRecord | 11506-3 Progress note (round as a subtype) |
| Handover (SBAR) | IPD | Not exchanged (internal) | To find |
| Pre-operative assessment | IPD | HealthDocumentRecord | To find |
| Operative note | IPD | HealthDocumentRecord | 11504-8 Surgical operation note |
| Procedure note (minor procedures) | Both | HealthDocumentRecord | 28570-0 Procedure note |
| Anaesthesia record | IPD | HealthDocumentRecord | To find |
| Recovery (PACU) note | IPD | HealthDocumentRecord | To find |
| Post-operative note | IPD | HealthDocumentRecord | Progress note, or a post-op code if one exists |
| Discharge summary | IPD | DischargeSummaryRecord | 18842-5 Discharge summary |
| Clinic enrolment (intake / detailed assessment) | Specialty clinic | HealthDocumentRecord | To find (an initial-evaluation note code) |
| Clinic follow-up | Specialty clinic | OPConsultRecord or HealthDocumentRecord | To find (a follow-up note code) |

**Skeletons:**
- Each kind has **one fixed skeleton**: sections in a fixed order, each with a LOINC section code. It comes from the
  matching ABDM profile, or failing that, the matching C-CDA document.
- For example, the OPD consultation follows OPConsultRecord: chief complaints, allergies, medical history,
  examination, investigation advice, medications, procedures, referral, follow-up and plan (verify against the
  profile).
- **Every skeleton ends with a free-text section.**

CARE's `care-abdm` plugin already builds OPConsultRecord and DischargeSummaryRecord documents
(`ohcnetwork/care-abdm`, `backend/src/abdm/fhir/`). Reuse its mapping.

## 7. Exchange: ABDM/FHIR documents

- **Every compiled template must export as a valid FHIR document** (`Composition` plus Bundle) under its ABDM
  profile, and pass profile validation. The compiler checks this (§5.2).
- Note kinds with no ABDM profile of their own are exchanged as a HealthDocumentRecord, carrying their LOINC document
  code.

## 8. Slugs

| What | Format | Examples |
| --- | --- | --- |
| Templates | `<org>.<setting>.<kind>[.<role>]` | `gen.opd.consultation`, `ophth.ipd.operative`, `anaes.ipd.pre-op.anaesthetist` |
| Blocks | `block.<domain>.<name>` | `block.eye.va-distance`, `block.vitals.bp` |
| Dictionary fields | `<domain>.<concept>[.<part>]` | `vitals.bp.systolic`, `eye.iop` |

## 9. Signing, co-signing and addenda (required)

CARE has none of this today: no sign, co-sign, attestation or addendum in `care/emr/resources`. It is backend work,
shaped on FHIR, to propose to the maintainers early.

| Requirement | FHIR shape |
| --- | --- |
| A note is **draft** until its author signs it | `Composition.status`: `preliminary` until signed, then `final` |
| A signed note can't be edited | Server-enforced |
| A correction is an **addendum**, linked to the original | A new document related to the original (`relatesTo`); the original becomes `amended` |
| **Co-signature** where the author's role needs it (for example, a resident's IPD, operative and discharge notes) | `Composition.attester`, mode `legal` or `professional`; rules set per note kind and role |
| A note entered in error is withdrawn with a reason, never deleted | `entered-in-error`, with the reason recorded |
| Every signature is audited | `Provenance` |

**Until this lands,** OPD notes can go live; IPD, operative and discharge notes wait.

## 10. Speech to note

Notes are data first, so the scribe fills **dictionary fields**, not free text. The dictionary's labels and codes
give the model a precise target.

| Option | Status |
| --- | --- |
| **Eka** | `ohcnetwork/care_eka_scribe_fe` already exists and builds its AI template from the open form's fields |
| **Gemma on GCP** | No plugin yet. Adapt the scribe pattern (`care_filly_fe`, `care_eka_scribe_fe`) to call your own backend. |

**Conditions for both:**
- patient consent under the DPDP Act;
- a data-processing agreement with each provider;
- an Indian cloud region for audio and transcripts;
- the model version recorded on every note.

Gemma's open weights also allow moving it on-site later.

**Patient data inside notes** (CPRS "objects" such as active medications or the latest vitals): CARE's report
templates have data points (`care/emr/reports/context_builder/data_points`). Ask the maintainers about using them
inside notes.

## 11. Research export (later)

**Export:**
- A template exports as a CDISC ODM `FormDef`: blocks become `ItemGroupDef`s, and dictionary fields become
  `ItemDef`s, with LOINC and SNOMED codes as `Alias`. The dictionary makes this mapping mechanical.
- Responses export as ODM clinical data.

**REDCap:**
- REDCap can create a project from ODM XML and export as ODM. Test the round trip, and put the codes in the field
  annotations so they survive.
- REDCap can't pull live from CARE: its EHR connection needs a FHIR R4 server with SMART login, and CARE has only a
  terminology client (`care/emr/fhir/`).

**CDASH:** use CDASH names for dictionary fields that feed research.

## 12. Questions for the CARE maintainers

1. **Signing, co-signing and addenda** (§9): would they take it in core, and in what shape?
2. **An "include block" question type** (§5.5).
3. **Linking a question to an ObservationDefinition,** so the dictionary binding is explicit.
4. **Template inheritance down the organisation tree:** do lower organisations see higher ones' questionnaires and
   saved templates?
5. **A LOINC document code on questionnaires,** so each note kind is coded.
6. **Allowing SNOMED or local codes as question codes.**
7. **Patient-data placeholders inside notes.**
8. **Whether a shared dictionary and block library is wanted upstream** as a starter pack for all CARE sites.
9. **Apply a whole-note (condition) template** in the form-filling screens (plan §12, R1).
10. **Repeat last prescription and carry forward the last note,** with confirmation marks (plan §12, R2).
11. **Core question-type proposals** (§13.2): partial dates, scale and VAS display, macro text, and display options for
    choice and integer questions.
12. **Rules about other notes** (§0.1): give submit-time actions context about the patient's other notes (has a
    completed note of kind X; count of kind X today), so sequence rules can warn.

## 13. Question types: what EMR built, and where each goes in CARE

The EMR repo (MIT-licensed, tag `pre-care`) built field types that CARE's questionnaires lack. Each one's behaviour,
validation and edge cases become a **specification**: the code is rewritten in CARE's stack. The EMR sources are in
`~/workspace/EMR` (`docs/catalog/L1-*.md`, `L2-fields.md`, and `packages/emr-controller/src/l2-fields.models.ts`).

**What CARE has (checked 3 Dec 2026):**
- **Basic question types:** boolean, decimal, integer, string, text, display, date, date-time, time, choice (with
  value sets), URL, quantity and group (`care/emr/resources/questionnaire/spec.py:59-75`).
- **Structured types:** diagnosis, symptom, allergy, medication request and statement, procedure, service request,
  encounter, appointment, charge item and file.
- **Plugins:** they add **registered groups**, custom layouts over ordinary child questions.

### 13.1 Already covered, by configuration

| EMR type | In CARE |
| --- | --- |
| coded-input (SNOMED, ICD, LOINC chips) | A choice question with a value set and `repeats` |
| laterality-field (OD/OS/OU, right/left/bilateral) | A choice question with a SNOMED laterality value set, or `collect_body_site` |
| duration-input | A `quantity` question with UCUM time units |
| attachment-field, image-field | The structured file question |
| radio-group, checkbox-group, select, search-select | Choice questions; layout through `styling_metadata` |
| phone-input, address-field, identifier-entry | Registration screens, not notes |

### 13.2 Core proposals (useful in every department)

| EMR type | Why | Proposal |
| --- | --- | --- |
| **partial-date-field** | Uncertain history dates ("diabetic since 2015"); FHIR allows partial dates | A partial-date option on the date question |
| **scale-field, VAS, Likert** | Pain and symptom severity, captured properly | A slider or scale display for integer and decimal questions |
| **macro-text-field** (dot phrases) | The fastest free-text entry, and the CPRS staple | Macro expansion in text questions, from department and personal macro libraries, building on `Question.templates` |
| segmented-control, toggle-group, checkbox grid | One-tap entry for 2–5 options | Display options for choice questions, using careui components |
| numeric-stepper | Touch entry of counts and doses on tablets | A stepper display option for integer questions |

**Piloting before core adopts them:** a registered group wrapping a **single** child question can pilot a partial
date or VAS as a plugin.

### 13.3 A general-purpose "clinical layouts" plugin

| EMR type | Captures | Shape |
| --- | --- | --- |
| **paired-field** | Right/left, OD/OS, or systolic/diastolic on one row | A registered group of two children |
| **clinical-matrix**, specialty-exam-matrix, field-value-row (EMR L3) | Examination grids: structure × eye, or system × finding × remarks | A registered group of flattened children (no nested repeats) |
| **range-field** | Low–high values, such as a range of motion | A registered group of two children |
| **signature-capture-field** | A drawn signature on consent forms | Pad plus metadata over a file child. Separate from note signing (§9). |

### 13.4 Specialty plugins (ophthalmology)

| EMR type | Plan |
| --- | --- |
| **visual-acuity-field** | The pilot (plan phase 4) |
| **refraction-field** (measured sphere, cylinder, axis, add) | Extend `care_vision_prescription_fe`, or put it in the eye plugin; ask the maintainers |
| ocular-motility, gonioscopy, visual field, Hess chart (EMR L4) | Later items in the eye-care map |

### 13.5 Not needed

Layout and plumbing controls (field-frame, typed-field, button, card, dialog and similar). CARE and careui have
their own.
