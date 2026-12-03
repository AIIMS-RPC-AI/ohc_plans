# Note template standard

**Status:** draft for review.
**Date:** 3 December 2026.
**Applies to:** every clinical note template built for CARE in this workspace.
**Related:** [care-contribution-plan.md](./care-contribution-plan.md).

This is a standard for how clinical notes are defined, coded, captured, signed and exchanged. It follows the
VistA CPRS approach: standard note types, a template library with tiers, and signature rules. It is built on
current standards:
- HL7 FHIR documents and the Indian ABDM profiles for the note;
- LOINC, SNOMED CT and UCUM for the fields;
- CDISC ODM for research export.

Facts about CARE are cited from code in `~/workspace/ohc/care` and `care_fe`. **Codes marked "verify" were written
from memory. Check each one against the official LOINC, SNOMED or ABDM release before any template uses it.**

## 1. Decisions

| # | Decision | Status |
| --- | --- | --- |
| 1 | **Data first.** Notes are structured, coded answers. Narrative text is an output, plus one free-text section per note. | Decided |
| 2 | A fixed catalogue of note kinds (§3); departments create titles only within a kind | Recommended |
| 3 | A clinical documentation group owns the core skeletons; departments own their sections' content | Recommended; the owner starts as that group |
| 4 | **Signing, co-signing and addenda are required** (§6) | Decided |
| 5 | Drugs are captured once, as medication orders inside the note; the prescription is printed from them | Recommended |
| 6 | **Cloud speech-to-note is acceptable.** Trials use Gemma models on GCP and Eka models (§7). | Decided |
| 7 | This standard lives in `ohc_plans` until it becomes an importable pack | Recommended |
| 8 | **Fields: LOINC asks, SNOMED CT answers, UCUM measures** (§4) | Agreed; the SNOMED licence and the terminology server are still open |
| 9 | **Every note template must export as a valid ABDM/FHIR document** (§5) | Decided |
| 10 | CDISC ODM export, so REDCap can import forms and data (§8) | Later |

## 2. Layers

| Layer | Standard | In CARE |
| --- | --- | --- |
| Note kind and sections | FHIR document (`Composition`), descended from C-CDA; ABDM profiles | Questionnaire, with section groups |
| Fields | LOINC (question), SNOMED CT (answer), UCUM (unit) | `Question.code` (LOINC only), `answer_value_set`, `unit` (`care/emr/resources/questionnaire/spec.py:151-186`) |
| Fast entry | Templates in tiers; speech | Saved answer templates; scribe plugins |
| Generated documents | Discharge summary and encounter report | Report templates (`care/emr/reports/report_types.py`) |
| Signature | FHIR `Composition.status`, `attester`, `Provenance` | **Missing:** proposed upstream (§6) |
| Research | CDISC ODM (and CDASH field names) | **Missing:** later (§8) |

## 3. Catalogue of note kinds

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

CARE's `care-abdm` plugin already builds OPConsultRecord and DischargeSummaryRecord documents
(`ohcnetwork/care-abdm`, `backend/src/abdm/fhir/`). Reuse its mapping, rather than inventing a new one.

### Naming: slugs

Use `<department>.<setting>.<kind>[.<role>]`. For example:
- `gen.opd.consultation`;
- `ophth.ipd.operative`;
- `anaes.ipd.pre-op.anaesthetist`;
- `nursing.ipd.handover`.

Titles shown to users can be friendlier, but the slug fixes the kind.

## 4. Fields and terminology

| Field type | Question code | Answer | Becomes |
| --- | --- | --- | --- |
| Measured or scored (vitals, IOP, visual acuity, labs, pain, GCS, ASA, APGAR) | LOINC | A number with a UCUM unit, or a LOINC answer list | An Observation that can be trended |
| Clinical finding (examination, operative findings, complications, anaesthesia events) | LOINC where one exists | A SNOMED CT value set, curated per department | An Observation, or a coded answer |
| Diagnosis, procedure, drug, allergy | CARE's structured question types | SNOMED CT (already used by CARE) | Condition, Procedure, MedicationRequest, AllergyIntolerance |
| Body site and laterality | `collect_body_site` | SNOMED CT (for example, right or left eye) | Part of the record |
| Narrative (history, impression, plan) | None on the text; the **section** carries a LOINC section code | Free text | Text in the document |

Rules:
- **Coded fields use value sets, not `answer_option`.** Answer options hold plain values with no coding
  (`spec.py:116-118`).
- **Every template ships with a binding table:** field, LOINC code, value set, unit, and whether it becomes an
  Observation.
- **Gap to raise upstream:** question codes accept LOINC only (`care/emr/resources/observation/valueset.py:10-11`).
  A measured field with no LOINC code can't become an Observation. Ask whether SNOMED observable entities or local
  codes can be allowed.
- **Open:**
  - the SNOMED CT licence (India is a SNOMED member through NRCeS; confirm the institution's affiliate status);
  - which terminology server a local CARE uses: its own Snowstorm, or OHC's terminology server, which is marked as
    testing. The default `SNOWSTORM_DEPLOYMENT_URL` (`config/settings/base.py:764`) points at a server elsewhere.

## 5. Section skeletons

- Each note kind has **one fixed skeleton**: sections in a fixed order, each with a LOINC section code.
- The skeleton comes from the matching ABDM profile, or failing that, the matching C-CDA document. For example, the
  OPD consultation follows OPConsultRecord's sections: chief complaints, allergies, medical history, examination,
  investigation advice, medications, procedures, referral, follow-up and plan (verify the list against the
  profile).
- **Departments add questions only inside sections.** They never add or reorder sections.
- **Every skeleton ends with a free-text section** for what doesn't fit.
- **Test:** each template is exported to an ABDM/FHIR document, and the document must pass profile validation.

## 6. Signing, co-signing and addenda (required)

CARE has none of this today: no sign, co-sign, attestation or addendum in `care/emr/resources`. Propose it to the
maintainers early, as backend work, shaped on FHIR.

| Requirement | FHIR shape |
| --- | --- |
| A note is **draft** until its author signs it | `Composition.status`: `preliminary` until signed, then `final` |
| A signed note can't be edited | Server-enforced |
| A correction is an **addendum**, linked to the original | A new document related to the original (`relatesTo`), and the original marked `amended` |
| **Co-signature** is required where the author's role needs it (for example, a resident's IPD, operative and discharge notes need a consultant) | `Composition.attester` with mode `legal` or `professional`; who must co-sign is set per note kind and role |
| A note entered in error is withdrawn with a reason, never deleted | `entered-in-error`, with the reason recorded |
| Every signature is audited | `Provenance` |

**Until this lands:** OPD notes can go live; IPD, operative and discharge notes wait.

## 7. Fast entry

1. **Template tiers,** as in CPRS:
   - **core:** every department;
   - **department:** a CARE facility organisation;
   - **facility;**
   - **personal:** a doctor's own.
   
   The first three are versioned JSON, imported into CARE. Personal templates live only in CARE. CARE's saved
   answer templates already support user and department scope, and can carry medication orders, service requests
   and activity definitions (`questionnaire_response_template/spec.py:50-68`), which covers order sets.
2. **Per-question boilerplate** through `Question.templates` (`spec.py:133-137`).
3. **Speech to note.** Data first, so the scribe fills **structured fields**, not free text.
   - **Eka:** `ohcnetwork/care_eka_scribe_fe` already exists. It builds its AI template from the open form's fields.
   - **Gemma on GCP:** no plugin exists. Adapt the scribe pattern (`care_filly_fe` / `care_eka_scribe_fe`) to call
     your own backend.
   - **Conditions for both:**
     - patient consent under the DPDP Act;
     - a data-processing agreement with each provider;
     - an Indian cloud region for audio and transcripts;
     - log the model version that produced each note.
     
     Gemma's open weights also allow moving it on-site later.
   - **Stable, well-named sections (§5) make extraction more accurate.** That's another reason for fixed skeletons.
4. **Patient data inside notes** (CPRS "objects" such as active medications or the latest vitals): CARE's report
   templates have data points (`care/emr/reports/context_builder/data_points`). Ask the maintainers about using them
   inside notes.

## 8. Research export (later)

- Export a template as a CDISC ODM `FormDef`: groups become `ItemGroupDef`s, questions become `ItemDef`s, and LOINC
  and SNOMED codes go in as `Alias`.
- Export responses as ODM clinical data.
- **REDCap** can create a project from ODM XML and export as ODM. Test the round trip, because REDCap's own field
  types and logic map only partly. Put the codes in the field annotations so they survive.
- REDCap can't pull live from CARE: its EHR connection needs a FHIR R4 server with SMART login, and CARE has only
  a terminology client (`care/emr/fhir/`).
- Use **CDASH** field names on templates meant to feed research.

## 9. Questions for the CARE maintainers

1. Signing, co-signing and addenda (§6): would they take it in core, and in what shape?
2. A LOINC document code on questionnaires, so each note kind is coded.
3. Allowing SNOMED or local codes as question codes.
4. Patient-data placeholders inside notes.
5. Whether a shared "clinical notes pack" (skeletons, value sets and templates) is wanted upstream.
