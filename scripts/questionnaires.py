"""Institute-wide OPD/IPD questionnaires, scored instruments and checklists for CARE.

Writes each questionnaire as CARE questionnaire JSON (importable in the builder) to
ohc_plans/templates/questionnaires/, and with --load, creates or updates them through
the CARE API. Question ids are uuid5(slug:link_id), so a reload updates in place.

    python3 scripts/questionnaires.py                       # write JSON only
    python3 scripts/questionnaires.py --load --api http://127.0.0.1:9000 \
        --token "$TOKEN" --facility <uuid> [--dept-org <uuid>]

General questionnaires are facility-wide (auth_context "facility"): with the vg/core
downward-inheritance change every department and unit of the facility sees them.
Department material is owned by an organization: a spec's "owner" key is resolved from --org key=<uuid>
(--dept-org is the `eye` owner). Neurosurgery notes (ns-*) are owned by `neurosurgery`.
"""

import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request
import uuid

NS = uuid.UUID("6f1d6c3e-6c55-4c39-9a52-2f1b3a0c7e11")
OUT = pathlib.Path(__file__).resolve().parent.parent / "templates" / "questionnaires"

LOINC = "http://loinc.org"
UCUM = "http://unitsofmeasure.org"


# --- question helpers ------------------------------------------------------------
def _q(slug, link_id, text, qtype, **extra):
    q = {
        "id": str(uuid.uuid5(NS, f"{slug}:{link_id}")),
        "link_id": link_id,
        "text": text,
        "type": qtype,
    }
    q.update({k: v for k, v in extra.items() if v is not None})
    return q


def obs(slug, link_id, text, loinc, display, unit, qtype="decimal", **extra):
    """A coded Observation question (LOINC code, UCUM unit)."""
    return _q(
        slug,
        link_id,
        text,
        qtype,
        code={"system": LOINC, "code": loinc, "display": display},
        unit={"system": UCUM, "code": unit, "display": unit} if unit else None,
        is_observation=True,
        **extra,
    )


def choice(slug, link_id, text, options, repeats=None, **extra):
    return _q(
        slug,
        link_id,
        text,
        "choice",
        answer_option=[{"value": o} for o in options],
        repeats=repeats,
        **extra,
    )


def with_details(slug, q, triggers, label=None, qtype="string"):
    """[q, details] where the free-text `<link_id>_details` shows only for the trigger answers.

    triggers: option values (True/False for booleans) that count as abnormal/positive. Several
    triggers use enable_behavior "any" so a multi-select shows it when any one is picked (care_fe
    matches a condition against every selected value). Each trigger must equal an option exactly.
    """
    lid = q["link_id"]
    details = _q(
        slug,
        f"{lid}_details",
        f"{label or q['text']} \u2013 details",
        qtype,
        enable_when=[{"question": lid, "operator": "equals", "answer": t} for t in triggers],
        enable_behavior="any" if len(triggers) > 1 else None,
    )
    return [q, details]


def scored(slug, link_id, text, options):
    """Instrument item: option values are the item scores, displayed with labels."""
    return _q(
        slug,
        link_id,
        text,
        "choice",
        answer_option=[{"value": str(v), "display": label} for v, label in options],
        required=True,
    )


def group(slug, link_id, text, questions, **extra):
    return _q(slug, link_id, text, "group", questions=questions, **extra)


def structured(slug, link_id, text, stype, **extra):
    return _q(slug, link_id, text, "structured", structured_type=stype, **extra)


def snippets(*pairs):
    return [{"name": n, "content": c} for n, c in pairs]


# --- shared blocks ---------------------------------------------------------------
def vitals(s, bmi=True):
    qs = [
        obs(s, "pulse", "Pulse", "8867-4", "Heart rate", "/min", "integer"),
        obs(s, "sbp", "Systolic BP", "8480-6", "Systolic blood pressure", "mm[Hg]", "integer"),
        obs(s, "dbp", "Diastolic BP", "8462-4", "Diastolic blood pressure", "mm[Hg]", "integer"),
        obs(s, "rr", "Respiratory rate", "9279-1", "Respiratory rate", "/min", "integer"),
        obs(s, "temp", "Temperature", "8310-5", "Body temperature", "Cel"),
        obs(s, "spo2", "SpO2", "59408-5", "Oxygen saturation by pulse oximetry", "%", "integer"),
        obs(s, "weight", "Weight", "29463-7", "Body weight", "kg"),
        obs(s, "height", "Height", "8302-2", "Body height", "cm"),
    ]
    if bmi:
        qs.append(
            obs(
                s,
                "bmi",
                "BMI (calculated)",
                "39156-5",
                "Body mass index",
                "kg/m2",
                formula="round(weight / ((height / 100) * (height / 100)) * 10) / 10",
                read_only=True,
            )
        )
    return group(s, "vitals", "Vitals", qs, styling_metadata={"containerClasses": "grid sm:grid-cols-4"})


def past_history(s):
    return group(
        s,
        "past_history",
        "Past history",
        [
            *with_details(
                s,
                choice(
                    s,
                    "past_conditions",
                    "Known conditions",
                    ["Diabetes mellitus", "Hypertension", "Coronary artery disease",
                     "Asthma / COPD", "Tuberculosis", "Thyroid disease", "Epilepsy",
                     "Chronic kidney disease", "None"],
                    repeats=True,
                ),
                ["Diabetes mellitus", "Hypertension", "Coronary artery disease",
                 "Asthma / COPD", "Tuberculosis", "Thyroid disease", "Epilepsy",
                 "Chronic kidney disease"],
                qtype="text",
            ),
            _q(s, "past_other", "Other past history / surgeries", "text"),
        ],
    )


def general_exam(s):
    return group(
        s,
        "general_exam",
        "General examination",
        [
            *with_details(
                s,
                choice(
                    s,
                    "ge_findings",
                    "Findings",
                    ["Pallor", "Icterus", "Cyanosis", "Clubbing", "Lymphadenopathy",
                     "Pedal oedema", "None"],
                    repeats=True,
                ),
                ["Pallor", "Icterus", "Cyanosis", "Clubbing", "Lymphadenopathy", "Pedal oedema"],
                qtype="text",
            ),
            _q(s, "ge_notes", "Notes", "text"),
        ],
    )


def systemic_exam(s):
    return group(
        s,
        "systemic_exam",
        "Systemic examination",
        [
            _q(s, "cvs", "Cardiovascular", "text",
               templates=snippets(("Normal", "S1 S2 heard, no murmur."))),
            _q(s, "rs", "Respiratory", "text",
               templates=snippets(("Normal", "Bilateral air entry equal, no added sounds."))),
            _q(s, "abd", "Abdomen", "text",
               templates=snippets(("Normal", "Soft, non-tender, no organomegaly."))),
            _q(s, "cns", "Central nervous system", "text",
               templates=snippets(("Normal", "Conscious, oriented, no focal deficit."))),
        ],
    )


# --- questionnaires --------------------------------------------------------------
def opd_consultation():
    from questionnaires_followup import followup_block  # lazy: that module imports this one
    s = "gen-opd-consultation"
    return {
        "slug": s,
        "title": "OPD consultation (general)",
        "description": "Institute-wide OPD note: history, vitals, examination, diagnosis, prescription and advice.",
        "subject_type": "encounter",
        "questions": [
            structured(s, "complaints", "Chief complaints", "symptom"),
            _q(s, "hpi", "History of present illness", "text"),
            past_history(s),
            structured(s, "allergies", "Allergies", "allergy_intolerance"),
            structured(s, "current_meds", "Current medications", "medication_statement"),
            vitals(s),
            general_exam(s),
            systemic_exam(s),
            structured(s, "diagnosis", "Diagnosis", "diagnosis"),
            structured(s, "prescription", "Prescription", "medication_request"),
            _q(s, "investigations", "Investigations advised", "text",
               description="Free text. Orders are placed in the HMIS."),
            _q(s, "advice", "Advice", "text",
               templates=snippets(
                   ("Diet", "Low salt, low fat diet. Regular meals."),
                   ("Return if", "Return immediately if symptoms worsen, high fever, breathlessness or chest pain."),
               )),
            group(s, "follow_up", "Follow-up", [
                choice(s, "follow_up_in", "Review after", ["3 days", "1 week", "2 weeks", "1 month", "3 months", "As needed"]),
                _q(s, "follow_up_date", "Review date", "date"),
            ]),
            followup_block(s),
        ],
    }


def ipd_admission():
    from questionnaires_consult import on_call_block  # lazy: that module imports this one
    from questionnaires_followup import followup_block
    s = "gen-ipd-admission-note"
    return {
        "slug": s,
        "title": "IPD admission note (general)",
        "description": "Institute-wide admission clerking note.",
        "subject_type": "encounter",
        "questions": [
            choice(s, "admission_type", "Admission type", ["Elective", "Emergency", "Transfer in"], required=True),
            _q(s, "reason", "Reason for admission", "text", required=True),
            on_call_block(s),
            structured(s, "complaints", "Presenting complaints", "symptom"),
            _q(s, "hpi", "History of present illness", "text"),
            past_history(s),
            structured(s, "allergies", "Allergies", "allergy_intolerance"),
            structured(s, "home_meds", "Medications before admission", "medication_statement"),
            group(s, "personal", "Personal history", [
                *with_details(s, choice(s, "tobacco", "Tobacco", ["Never", "Current", "Former"]),
                              ["Current", "Former"], label="Tobacco (type, quantity, duration)"),
                *with_details(s, choice(s, "alcohol", "Alcohol", ["Never", "Current", "Former"]),
                              ["Current", "Former"], label="Alcohol (quantity, duration)"),
                _q(s, "personal_notes", "Notes", "string"),
            ]),
            vitals(s),
            general_exam(s),
            systemic_exam(s),
            *with_details(s, choice(s, "condition", "Condition at admission", ["Stable", "Serious", "Critical"], required=True),
                          ["Serious", "Critical"]),
            structured(s, "diagnosis", "Provisional diagnosis", "diagnosis"),
            structured(s, "orders_rx", "Medications started", "medication_request"),
            _q(s, "plan", "Plan", "text"),
            followup_block(s),
        ],
    }


def ipd_progress():
    from questionnaires_consult import on_call_block  # lazy: that module imports this one
    from questionnaires_followup import followup_block
    s = "gen-ipd-progress-note"
    return {
        "slug": s,
        "title": "IPD daily progress note (SOAP)",
        "description": "Institute-wide daily ward round note.",
        "subject_type": "encounter",
        "questions": [
            _q(s, "round_time", "Round date and time", "dateTime", required=True),
            choice(s, "round_type", "Round", ["Morning", "Evening", "Night", "Consultant round"]),
            on_call_block(s),
            _q(s, "subjective", "Subjective", "text"),
            vitals(s, bmi=False),
            group(s, "fluids", "Intake and output (last 24 h)", [
                obs(s, "intake", "Total intake", "9108-2", "Fluid intake total 24 hour", "mL", "integer"),
                obs(s, "output", "Urine output", "9187-6", "Urine output", "mL", "integer"),
            ]),
            _q(s, "objective", "Examination", "text"),
            structured(s, "diagnosis", "Assessment", "diagnosis"),
            structured(s, "rx", "Medication changes", "medication_request"),
            _q(s, "plan", "Plan", "text"),
            _q(s, "discharge_planned", "Discharge planned", "boolean"),
            _q(s, "expected_discharge", "Expected discharge date", "date",
               enable_when=[{"question": "discharge_planned", "operator": "equals", "answer": True}]),
            followup_block(s),
        ],
    }


def discharge_note():
    s = "gen-ipd-discharge-note"
    return {
        "slug": s,
        "title": "Discharge note (general)",
        "description": "Clinical content of the discharge summary; the summary itself prints from a report template.",
        "subject_type": "encounter",
        "questions": [
            structured(s, "final_diagnosis", "Final diagnosis", "diagnosis"),
            structured(s, "procedures", "Procedures done", "procedure"),
            _q(s, "course", "Course in hospital", "text", required=True),
            *with_details(s, choice(s, "condition", "Condition at discharge", ["Improved", "Same", "Worse", "Left against medical advice", "Referred"], required=True),
                          ["Worse", "Left against medical advice", "Referred"]),
            structured(s, "discharge_rx", "Discharge medications", "medication_request"),
            _q(s, "advice", "Advice on discharge", "text"),
            _q(s, "follow_up_date", "Follow-up date", "date"),
        ],
    }


def phq9():
    s = "inst-phq-9"
    freq = [(0, "Not at all"), (1, "Several days"), (2, "More than half the days"), (3, "Nearly every day")]
    items = [
        "Little interest or pleasure in doing things",
        "Feeling down, depressed, or hopeless",
        "Trouble falling or staying asleep, or sleeping too much",
        "Feeling tired or having little energy",
        "Poor appetite or overeating",
        "Feeling bad about yourself \u2014 or that you are a failure or have let yourself or your family down",
        "Trouble concentrating on things, such as reading the newspaper or watching television",
        "Moving or speaking so slowly that other people could have noticed? Or the opposite \u2014 being so fidgety or restless that you have been moving around a lot more than usual",
        "Thoughts that you would be better off dead or of hurting yourself in some way",
    ]
    from questionnaires_prom import prom_header  # lazy: that module imports this one
    qs = [prom_header(s),
          _q(s, "phq9_stem", "Over the last 2 weeks, how often have you been bothered by any of the following problems?", "display"),
          *[scored(s, f"phq9_{i}", t, freq) for i, t in enumerate(items, 1)]]
    qs.append(obs(s, "phq9_total", "PHQ-9 total score", "44261-6", "Patient Health Questionnaire 9 item (PHQ-9) total score [Reported]",
                  None, "integer", read_only=True,
                  formula="sum(" + ", ".join(f"phq9_{i}" for i in range(1, 10)) + ")"))
    qs.append(choice(s, "phq9_difficulty",
                     "If you checked off any problems, how difficult have these problems made it for you to do your work, take care of things at home, or get along with other people?",
                     ["Not difficult at all", "Somewhat difficult", "Very difficult", "Extremely difficult"]))
    return {
        "slug": s,
        "title": "PHQ-9 (depression)",
        "description": "Over the last 2 weeks. 0-4 minimal, 5-9 mild, 10-14 moderate, 15-19 moderately severe, 20-27 severe. Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.",
        "subject_type": "encounter",
        "questions": qs,
    }


def gad7():
    s = "inst-gad-7"
    freq = [(0, "Not at all"), (1, "Several days"), (2, "More than half the days"), (3, "Nearly every day")]
    items = [
        "Feeling nervous, anxious or on edge",
        "Not being able to stop or control worrying",
        "Worrying too much about different things",
        "Trouble relaxing",
        "Being so restless that it is hard to sit still",
        "Becoming easily annoyed or irritable",
        "Feeling afraid as if something awful might happen",
    ]
    from questionnaires_prom import prom_header  # lazy: that module imports this one
    qs = [prom_header(s),
          _q(s, "gad7_stem", "Over the last 2 weeks, how often have you been bothered by the following problems?", "display"),
          *[scored(s, f"gad7_{i}", t, freq) for i, t in enumerate(items, 1)]]
    qs.append(obs(s, "gad7_total", "GAD-7 total score", "70274-6", "Generalized anxiety disorder 7 item (GAD-7) total score [Reported.PHQ]",
                  None, "integer", read_only=True,
                  formula="sum(" + ", ".join(f"gad7_{i}" for i in range(1, 8)) + ")"))
    return {
        "slug": s,
        "title": "GAD-7 (anxiety)",
        "description": "Over the last 2 weeks. 0-4 minimal, 5-9 mild, 10-14 moderate, 15-21 severe. Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.",
        "subject_type": "encounter",
        "questions": qs,
    }


def gcs():
    s = "inst-gcs"
    return {
        "slug": s,
        "title": "Glasgow Coma Scale",
        "description": "Record the best response. Total 3-15.",
        "subject_type": "encounter",
        "questions": [
            scored(s, "gcs_eye", "Eye opening", [(4, "Spontaneous"), (3, "To sound"), (2, "To pressure"), (1, "None")]),
            scored(s, "gcs_verbal", "Verbal response", [(5, "Oriented"), (4, "Confused"), (3, "Words"), (2, "Sounds"), (1, "None")]),
            scored(s, "gcs_motor", "Motor response", [(6, "Obeys commands"), (5, "Localising"), (4, "Normal flexion"), (3, "Abnormal flexion"), (2, "Extension"), (1, "None")]),
            obs(s, "gcs_total", "GCS total", "9269-2", "Glasgow coma score total", None, "integer",
                read_only=True, formula="gcs_eye + gcs_verbal + gcs_motor"),
        ],
    }


def who_surgical_safety():
    s = "inst-who-surgical-safety"
    yn = ["Yes", "No", "Not applicable"]
    return {
        "slug": s,
        "title": "WHO Surgical Safety Checklist",
        "description": "Adapted from the WHO Surgical Safety Checklist (2009). Check WHO's reuse terms before publishing outside the institute.",
        "subject_type": "encounter",
        "questions": [
            group(s, "sign_in", "Sign in (before induction of anaesthesia)", [
                *with_details(s, choice(s, "si_identity", "Patient has confirmed identity, site, procedure and consent", yn, required=True), ["No"]),
                *with_details(s, choice(s, "si_site_marked", "Site marked", yn), ["No"]),
                *with_details(s, choice(s, "si_anaesthesia_check", "Anaesthesia safety check completed", yn), ["No"]),
                *with_details(s, choice(s, "si_oximeter", "Pulse oximeter on patient and functioning", yn), ["No"]),
                *with_details(s, choice(s, "si_allergy", "Known allergy", ["No", "Yes"]), ["Yes"]),
                *with_details(s, choice(s, "si_airway", "Difficult airway or aspiration risk", ["No", "Yes, equipment and assistance available"]), ["Yes, equipment and assistance available"]),
                *with_details(s, choice(s, "si_blood_loss", "Risk of >500 ml blood loss (7 ml/kg in children)", ["No", "Yes, two IVs / central access and fluids planned"]), ["Yes, two IVs / central access and fluids planned"]),
            ]),
            group(s, "time_out", "Time out (before skin incision)", [
                *with_details(s, choice(s, "to_team", "All team members introduced by name and role", yn), ["No"]),
                *with_details(s, choice(s, "to_confirm", "Patient, site and procedure confirmed", yn, required=True), ["No"]),
                *with_details(s, choice(s, "to_antibiotic", "Antibiotic prophylaxis given within the last 60 minutes", yn), ["No"]),
                _q(s, "to_critical_events", "Anticipated critical events (surgeon, anaesthetist, nursing)", "text"),
                *with_details(s, choice(s, "to_imaging", "Essential imaging displayed", yn), ["No"]),
            ]),
            group(s, "sign_out", "Sign out (before patient leaves the operating room)", [
                _q(s, "so_procedure", "Name of the procedure recorded", "string"),
                *with_details(s, choice(s, "so_counts", "Instrument, sponge and needle counts correct", yn, required=True), ["No"]),
                *with_details(s, choice(s, "so_specimen", "Specimen labelled (including patient name)", yn), ["No"]),
                *with_details(s, choice(s, "so_equipment", "Equipment problems to be addressed", ["No", "Yes"]), ["Yes"]),
                _q(s, "so_recovery", "Key concerns for recovery and management", "text"),
            ]),
        ],
    }


def eye_iop():
    s = "eye-iop"
    methods = ["Goldmann applanation", "Non-contact (air puff)", "Rebound (iCare)", "Tonopen", "Perkins"]
    return {
        "slug": s,
        "title": "Intraocular pressure (per eye)",
        "description": "Eye-specific LOINC codes, so trends stay per eye.",
        "subject_type": "encounter",
        "owner": "eye",
        "questions": [
            obs(s, "iop_od", "IOP right eye (OD)", "79892-6", "Right eye Intraocular pressure", "mm[Hg]", "integer", collect_time=True),
            obs(s, "iop_os", "IOP left eye (OS)", "79893-4", "Left eye Intraocular pressure", "mm[Hg]", "integer", collect_time=True),
            choice(s, "iop_method", "Method", methods, required=True),
            _q(s, "iop_notes", "Notes (CCT, time since drops)", "string"),
        ],
    }


ALL = [opd_consultation, ipd_admission, ipd_progress, discharge_note,
       phq9, gad7, gcs, who_surgical_safety, eye_iop]

# Imported last: the module needs the helpers above. Alias keeps `python questionnaires.py` from
# importing this file twice.
sys.modules.setdefault("questionnaires", sys.modules[__name__])
from questionnaires_neurosurgery import ALL as _NS  # noqa: E402

ALL += _NS

from questionnaires_safety import ALL as _SAFETY  # noqa: E402

ALL += _SAFETY

from questionnaires_mlc import ALL as _MLC  # noqa: E402

ALL += _MLC

from questionnaires_consult import ALL as _CONSULT  # noqa: E402

ALL += _CONSULT

from questionnaires_carelevel import ALL as _CARELEVEL  # noqa: E402

ALL += _CARELEVEL

from questionnaires_eye import ALL as _EYE  # noqa: E402

ALL += _EYE

from questionnaires_prom import ALL as _PROM  # noqa: E402

ALL += _PROM


# --- loading ---------------------------------------------------------------------
def api(base, token, method, path, body=None):
    req = urllib.request.Request(
        base.rstrip("/") + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as r:  # noqa: S310 - local CARE API
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def load(args, spec):
    owner = spec.pop("owner", None)
    body = {**spec, "status": "active", "version": "1.0"}
    if owner:
        body.update(auth_context="facility_organization", facility_organization=args.orgs[owner])
    else:
        body.update(auth_context="facility", facility=args.facility)
    status, found = api(args.api, args.token, "GET",
                        f"/api/v1/questionnaire/?facility={args.facility}&limit=100&title={urllib.request.quote(spec['title'])}")
    existing = [r for r in found.get("results", []) if r.get("slug") == spec["slug"]]
    if existing:
        status, out = api(args.api, args.token, "PUT", f"/api/v1/questionnaire/{existing[0]['id']}/", body)
        verb = "updated"
    else:
        status, out = api(args.api, args.token, "POST", "/api/v1/questionnaire/", body)
        verb = "created"
    ok = status in (200, 201)
    print(f"{'OK ' if ok else 'ERR'} {status} {verb if ok else ''} {spec['slug']}" + ("" if ok else f"\n    {json.dumps(out)[:800]}"))
    return ok


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--load", action="store_true")
    p.add_argument("--api", default="http://127.0.0.1:9000")
    p.add_argument("--token")
    p.add_argument("--facility")
    p.add_argument("--dept-org", help="owner organization of the eye specs (same as --org eye=<uuid>)")
    p.add_argument("--org", action="append", default=[], metavar="KEY=UUID", help="owner organization, repeatable")
    p.add_argument("--only", help="comma-separated slugs")
    args = p.parse_args()
    args.orgs = dict(o.split("=", 1) for o in args.org)
    if args.dept_org:
        args.orgs.setdefault("eye", args.dept_org)
    OUT.mkdir(parents=True, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    ok = True
    for make in ALL:
        spec = make()
        if only and spec["slug"] not in only:
            continue
        (OUT / f"{spec['slug']}.json").write_text(json.dumps({k: v for k, v in spec.items() if k != "owner"}, indent=2) + "\n")
        if args.load:
            ok &= load(args, spec)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
